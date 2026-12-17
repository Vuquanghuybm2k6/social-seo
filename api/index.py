"""Vercel Serverless HTTP + MCP (JSON-RPC 2.0) endpoint for all 56 forum apps."""

from __future__ import annotations

import importlib
import inspect
import json
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any

from apps.common import BaseForumClient
from apps.link_manager import ContentLinkManager, ContentRegistry, ContentSuggester, LinkMonitor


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


MCP_TOOLS = [
    {
        "name": "forum_list_posts",
        "description": "List recent posts/threads from a forum app.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "app": {"type": "string"},
                "page": {"type": "integer", "default": 1},
                "limit": {"type": "integer", "default": 10},
            },
            "required": ["app"],
        },
    },
    {
        "name": "forum_get_post",
        "description": "Get post/thread details and comments.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "app": {"type": "string"},
                "target": {"type": "string"},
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
                "app": {"type": "string"},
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
                "app": {"type": "string"},
                "title": {"type": "string"},
                "message": {"type": "string"},
                "target": {"type": "string", "default": ""},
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
    apps = _discover_apps()
    if app_name not in apps:
        raise ValueError(f"Unknown app: {app_name}")
    client = apps[app_name]()
    if cookies:
        for item in cookies:
            client.session.cookies.set(
                item["name"], item["value"], domain=item.get("domain", ""), path=item.get("path", "/")
            )
    else:
        client.load_cookies()
    return client


def execute_tool(name: str, args: dict[str, Any]) -> Any:
    if name == "forum_list_posts":
        c = _load_client(args["app"])
        page = int(args.get("page", 1))
        limit = int(args.get("limit", 10))
        if c.__class__.__bases__[0].__name__ == "DiscourseClient" or c.app_name == "daynhauhoc":
            return c.list_posts(page=max(0, page - 1))[:limit]  # type: ignore[call-arg]
        return c.list_posts(page=page)[:limit]  # type: ignore[call-arg]
    if name == "forum_get_post":
        c = _load_client(args["app"])
        return c.get_post(args["target"])  # type: ignore[attr-defined]
    if name == "forum_comment":
        c = _load_client(args["app"], args.get("cookies"))
        return c.comment(args["target"], args["message"])  # type: ignore[attr-defined]
    if name == "forum_create_post":
        c = _load_client(args["app"], args.get("cookies"))
        target = args.get("target", "")
        if c.__class__.__bases__[0].__name__ == "DiscourseClient" or c.app_name == "daynhauhoc":
            cat = int(target) if str(target).isdigit() else None
            return c.create_post(args["title"], args["message"], category=cat)  # type: ignore[attr-defined]
        return c.create_post(target, args["title"], args["message"])  # type: ignore[attr-defined]
    if name == "forum_suggest_refs":
        return ContentSuggester().suggest(args["text"], topic=args.get("topic", ""), limit=int(args.get("limit", 5)))
    if name == "forum_monitor_link":
        return LinkMonitor().check_url(args["url"], target_href=args.get("target_href") or None)
    raise ValueError(f"Unknown tool: {name}")


class handler(BaseHTTPRequestHandler):
    def _send_json(self, code: int, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        apps = sorted(_discover_apps().keys())
        self._send_json(200, {"status": "ok", "service": "redai-social-seo", "apps_count": len(apps), "apps": apps, "mcp_endpoint": "/mcp"})

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length else "{}"
        data = json.loads(raw)

        if self.path.startswith("/mcp") or ("jsonrpc" in data and "method" in data):
            rpc_id = data.get("id")
            method = data.get("method")
            params = data.get("params") or {}
            if method == "initialize":
                self._send_json(200, {"jsonrpc": "2.0", "id": rpc_id, "result": {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "redai-social-seo", "version": "1.0.0"}}})
                return
            if method and method.startswith("notifications/"):
                self.send_response(202)
                self.end_headers()
                return
            if method == "tools/list":
                self._send_json(200, {"jsonrpc": "2.0", "id": rpc_id, "result": {"tools": MCP_TOOLS}})
                return
            if method == "tools/call":
                try:
                    res = execute_tool(params["name"], params.get("arguments") or {})
                    self._send_json(200, {"jsonrpc": "2.0", "id": rpc_id, "result": {"content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False)}]}})
                except Exception as exc:
                    self._send_json(200, {"jsonrpc": "2.0", "id": rpc_id, "error": {"code": -32000, "message": str(exc)}})
                return
            self._send_json(200, {"jsonrpc": "2.0", "id": rpc_id, "error": {"code": -32601, "message": f"Method not found: {method}"}})
            return

        # Generic /api/run
        try:
            res = execute_tool(data["tool"], data.get("arguments") or {})
            self._send_json(200, {"ok": True, "result": res})
        except Exception as exc:
            self._send_json(400, {"ok": False, "error": str(exc)})
