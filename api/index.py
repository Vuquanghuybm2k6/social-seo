"""Vercel Serverless HTTP + MCP (JSON-RPC 2.0) endpoint for all 56 forum apps."""

from __future__ import annotations

import importlib
import inspect
import json
import os
import re
from urllib.parse import urlsplit
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any

from apps.common import BaseForumClient
from apps.diagnostics import ToolFailure, check_login_redirect, failure_report, stage
from apps.discourse_base import DiscourseClient
from apps.xenforo_base import XenForoClient
from apps.link_manager import ContentSuggester, LinkMonitor


def _discover_apps() -> dict[str, type[BaseForumClient]]:
    apps_dir = Path(__file__).resolve().parent.parent / "apps"
    skip = {"__pycache__", "link_manager"}
    found: dict[str, type[BaseForumClient]] = {}
    for d in sorted(apps_dir.iterdir()):
        if not d.is_dir() or d.name in skip:
            continue
        mod = importlib.import_module(f"apps.{d.name}")
        for _, obj in inspect.getmembers(mod, inspect.isclass):
            if issubclass(obj, BaseForumClient) and obj is not BaseForumClient and getattr(obj, "app_name", "") == d.name:
                found[d.name] = obj
                break
    return found


APPS = _discover_apps()
APP_SCHEMA = {"type": "string", "enum": sorted(APPS)}
VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
VIBLO_OPTIONS = {
    "tags": {"type": "array", "items": {"type": "string"}},
    "category_id": {"type": "integer", "default": 2},
    "locale": {"type": "string", "default": "vi"},
    "publish": {"type": "boolean", "default": True},
}


def app_info(name: str) -> dict[str, Any]:
    if name not in APPS:
        raise ValueError(f"Unknown app: {name}")
    cls = APPS[name]
    options = {"list_posts": ["page", "limit"], "get_post": ["target"],
               "comment": ["target", "message"], "create_post": ["title", "message"]}
    if issubclass(cls, XenForoClient):
        target = "Required forum path"
        options["get_post"].append("page")
    elif name == "tinhte":
        target = "Required forum ID"
        options["get_post"].extend(["page", "limit"])
    elif name == "viblo":
        target = "Unused. Set category_id instead."
        options["create_post"].extend(VIBLO_OPTIONS)
    elif name == "hackernews":
        target = "Unused for text posts"
        options["get_post"].append("max_comments")
    else:
        target = "Optional numeric category ID"
    if name not in ("hackernews", "viblo"):
        options["create_post"].append("target")
    return {"app": name, "base_url": cls.base_url, "create_post_target": target,
            "tools": {"forum_" + k: v for k, v in options.items() if callable(getattr(cls, k, None))}}


MCP_TOOLS = [
    {
        "name": "forum_list_posts",
        "description": "Use mode=list_apps to discover apps without an app argument, mode=capabilities with app for supported tools and parameters, or mode=posts (default) with app for recent posts.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "mode": {"type": "string", "enum": ["posts", "list_apps", "capabilities"], "default": "posts"},
                "app": APP_SCHEMA,
                "page": {"type": "integer", "default": 1},
                "limit": {"type": "integer", "minimum": 1, "maximum": 100, "default": 10},
            },
        },
    },
    {
        "name": "forum_get_post",
        "description": "Get post/thread details and comments.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "app": APP_SCHEMA,
                "target": {"type": "string"},
                "page": {"type": "integer", "minimum": 1, "description": "XenForo or Tinhte"},
                "limit": {"type": "integer", "minimum": 1, "description": "Tinhte only"},
                "max_comments": {"type": "integer", "minimum": 0, "description": "Hacker News only"},
            },
            "required": ["app", "target"],
        },
    },
    {
        "name": "forum_comment",
        "description": "Post a comment/reply on a forum thread (requires cookies).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "app": APP_SCHEMA,
                "target": {"type": "string"},
                "message": {"type": "string"},
                "cookies": {"type": "array", "items": {"type": "object"}},
            },
            "required": ["app", "target", "message"],
        },
    },
    {
        "name": "forum_create_post",
        "description": "Create a new post/thread on a forum (requires cookies).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "app": APP_SCHEMA,
                "title": {"type": "string"},
                "message": {"type": "string"},
                "target": {"type": "string", "description": "XenForo forum path or Tinhte forum ID required. Optional Discourse category ID. Omit for Hacker News and Viblo."},
                **{k: {**v, "description": "Viblo only"} for k, v in VIBLO_OPTIONS.items()},
                "cookies": {"type": "array", "items": {"type": "object"}},
            },
            "required": ["app", "title", "message"],
        },
    },
    {
        "name": "forum_suggest_refs",
        "description": "Suggest relevant published posts/comments from Content Registry.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "topic": {"type": "string", "default": ""},
                "limit": {"type": "integer", "default": 5},
            },
            "required": ["text"],
        },
    },
    {
        "name": "forum_monitor_link",
        "description": "Check if a URL is alive and inspect rel attributes (nofollow/ugc/sponsored).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string"},
                "target_href": {"type": "string", "default": ""},
            },
            "required": ["url"],
        },
    },
]


def _load_client(app_name: str, cookies: list[dict[str, Any]] | None = None) -> BaseForumClient:
    if app_name not in APPS:
        raise ValueError(f"Unknown app: {app_name}")
    client = APPS[app_name]()
    if cookies:
        for item in cookies:
            client.session.cookies.set(
                item["name"], item["value"], domain=item.get("domain", ""), path=item.get("path", "/")
            )
    else:
        client.load_cookies()
    return client


def _write_client(args):
    client = _load_client(args["app"], args.get("cookies"))
    if not client.session.cookies:
        raise ToolFailure("AUTH_REQUIRED")
    client.session.hooks["response"].append(check_login_redirect)
    stage.set("prepare")
    return client


def execute_tool(name: str, args: dict[str, Any]) -> Any:
    if name == "forum_list_posts":
        mode = args.get("mode", "posts")
        if mode == "list_apps":
            return {"apps_count": len(APPS), "apps": sorted(APPS)}
        if mode == "capabilities":
            return app_info(args["app"])
        if mode != "posts":
            raise ValueError("Unknown list mode")
        c = _load_client(args["app"])
        page = max(1, int(args.get("page", 1)))
        limit = int(args.get("limit", 10))
        if not 1 <= limit <= 100:
            raise ToolFailure("INVALID_ARGUMENTS")
        if isinstance(c, DiscourseClient) or c.app_name == "daynhauhoc":
            page -= 1
        if c.app_name in ("hackernews", "tinhte", "viblo"):
            return c.list_posts(page=page, limit=limit)[:limit]
        return c.list_posts(page=page)[:limit]
    if name == "forum_get_post":
        c = _load_client(args["app"])
        fields = app_info(c.app_name)["tools"][name]
        return c.get_post(args["target"], **{k: args[k] for k in fields if k != "target" and k in args})
    if name == "forum_comment":
        c = _write_client(args)
        return c.comment(args["target"], args["message"])  # type: ignore[attr-defined]
    if name == "forum_create_post":
        title, message = args["title"], args["message"]
        target = str(args.get("target", "")).strip()
        options = {k: args[k] for k in VIBLO_OPTIONS if k in args}
        app = args["app"]
        if app == "tinhte" and not target.isdigit():
            raise ToolFailure("INVALID_TARGET")
        if issubclass(APPS[app], XenForoClient) and not target:
            raise ToolFailure("INVALID_TARGET")
        if (issubclass(APPS[app], DiscourseClient) or app == "daynhauhoc") and target and not target.isdigit():
            raise ToolFailure("INVALID_TARGET")
        if options and app != "viblo":
            raise ValueError("Viblo options supplied for a different app")
        c = _write_client(args)
        if c.app_name == "hackernews":
            return c.create_post(title, message)
        if c.app_name == "viblo":
            if "publish" in options and not isinstance(options["publish"], bool):
                raise ValueError("publish must be a boolean")
            return c.create_post(title, message, **options)
        if isinstance(c, DiscourseClient) or c.app_name == "daynhauhoc":
            return c.create_post(title, message, category=int(target) if target else None)
        if not target:
            raise ValueError(app_info(c.app_name)["create_post_target"])
        return c.create_post(target, title, message)
    if name == "forum_suggest_refs":
        return ContentSuggester().suggest(args["text"], topic=args.get("topic", ""), limit=int(args.get("limit", 5)))
    if name == "forum_monitor_link":
        return LinkMonitor().check_url(args["url"], target_href=args.get("target_href") or None)
    raise ValueError(f"Unknown tool: {name}")


SCHEMAS = {t["name"]: t["inputSchema"] for t in MCP_TOOLS}


def run_tool(name, args):
    """Return (value, diagnostic) for either transport. Reset state after each call."""
    token = stage.set("validate")
    tool = name if isinstance(name, str) and name in SCHEMAS else None
    app = args.get("app") if isinstance(args, dict) else None
    app = app if isinstance(app, str) and app in APPS else None
    try:
        if not tool or not isinstance(args, dict):
            raise ToolFailure("INVALID_ARGUMENTS")
        schema = SCHEMAS[tool]
        if "app" in schema["properties"] and not app and not (
            tool == "forum_list_posts" and args.get("mode") == "list_apps"
        ):
            raise ToolFailure("INVALID_APP")
        for key in schema.get("required", []):
            if not isinstance(args.get(key), str) or not args[key].strip():
                raise ToolFailure("INVALID_ARGUMENTS")
        for key, field in schema["properties"].items():
            if key not in args:
                continue
            value = args[key]
            expected = {"integer": int, "string": str, "boolean": bool, "array": list}[field["type"]]
            if type(value) is not expected or ("enum" in field and value not in field["enum"]):
                raise ToolFailure("INVALID_ARGUMENTS")
            if expected is int and value < field.get("minimum", 1):
                raise ToolFailure("INVALID_ARGUMENTS")
        if not isinstance(args.get("tags", []), list) or not all(isinstance(t, str) for t in args.get("tags", [])):
            raise ToolFailure("INVALID_ARGUMENTS")
        if not isinstance(args.get("cookies", []), list):
            raise ToolFailure("INVALID_ARGUMENTS")
        for item in args.get("cookies", []):
            if not isinstance(item, dict) or not all(
                isinstance(item.get(k), str) for k in ("name", "value")
            ) or not all(isinstance(item.get(k, ""), str) for k in ("domain", "path")):
                raise ToolFailure("INVALID_ARGUMENTS")
        if tool not in ("forum_comment", "forum_create_post"):
            stage.set("read")
        return execute_tool(tool, args), None
    except Exception as exc:
        return None, failure_report(exc, tool, app)
    finally:
        stage.reset(token)


def handle_rpc(data: dict[str, Any]) -> dict[str, Any] | None:
    method = data.get("method")
    if "id" not in data:
        return None
    response = {"jsonrpc": "2.0", "id": data["id"]}
    params = data.get("params") or {}
    if method == "initialize":
        version = params.get("protocolVersion")
        result = {"protocolVersion": version if version in VERSIONS else VERSIONS[0],
                  "capabilities": {"tools": {}},
                  "serverInfo": {"name": "redai-social-seo", "version": "1.2.0"}}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": MCP_TOOLS}
    elif method == "tools/call":
        if not isinstance(params, dict):
            params = {}
        value, error = run_tool(params.get("name"), params.get("arguments", {}))
        result = {"content": [{"type": "text", "text": json.dumps(error or value, ensure_ascii=False)}]}
        if error:
            result["isError"] = True
    else:
        return {**response, "error": {"code": -32601, "message": f"Method not found: {method}"}}
    return {**response, "result": result}


REDAI_ORIGIN = re.compile(
    r"https://(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)*redai\.vn(?::443)?",
    re.ASCII | re.IGNORECASE,
)


class handler(BaseHTTPRequestHandler):
    def _check_origin(self) -> bool:
        origin = self.headers.get("Origin")
        if not origin:
            return True
        allowed = {x.strip() for x in os.getenv("MCP_ALLOWED_ORIGINS", "").split(",")}
        host = self.headers.get("Host")
        if (REDAI_ORIGIN.fullmatch(origin) or origin in allowed
                or origin in (f"https://{host}", f"http://{host}")):
            self.allowed_origin = origin
            return True
        self.send_error(403, "Origin not allowed")
        return False

    def end_headers(self) -> None:
        self.send_header("Vary", "Origin, Accept")
        if getattr(self, "allowed_origin", None):
            self.send_header("Access-Control-Allow-Origin", self.allowed_origin)
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers",
                             "Content-Type, Accept, Authorization, MCP-Protocol-Version, MCP-Session-Id, Last-Event-ID")
        super().end_headers()

    def do_OPTIONS(self) -> None:
        if self._check_origin():
            self.send_response(204)
            self.end_headers()

    def _send_json(self, code: int, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if not self._check_origin():
            return
        if urlsplit(self.path).path.rstrip("/") == "/mcp" or "text/event-stream" in self.headers.get("Accept", ""):
            self.send_response(405)
            self.send_header("Allow", "POST, OPTIONS")
            self.end_headers()
            return
        apps = sorted(APPS)
        self._send_json(200, {"status": "ok", "service": "redai-social-seo", "apps_count": len(apps), "apps": apps, "mcp_endpoint": "/mcp"})

    def do_POST(self) -> None:
        if not self._check_origin():
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length) if length > 0 else b"{}")
        except ValueError:
            self._send_json(400, {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
            return
        if not isinstance(data, dict):
            self._send_json(400, {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}})
            return
        if urlsplit(self.path).path.rstrip("/") == "/mcp" or "jsonrpc" in data:
            if self.headers.get("MCP-Protocol-Version", VERSIONS[0]) not in VERSIONS:
                self._send_json(400, {"error": "Unsupported MCP protocol version"})
                return
            response = handle_rpc(data)
            if response is None:
                self.send_response(202)
                self.end_headers()
            else:
                self._send_json(200, response)
            return

        # Generic /api/run
        value, error = run_tool(data.get("tool"), data.get("arguments", {}))
        if error:
            self._send_json(400, {"ok": False, "error": error["code"], "diagnostic": error})
        else:
            self._send_json(200, {"ok": True, "result": value})
