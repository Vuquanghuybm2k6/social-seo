"""Shared CLI builder for all forum app packages."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Type

from apps.common import BaseForumClient, ForumClientError, print_json
from apps.link_manager import ContentLinkManager, ContentRegistry


def _append_references(message: str, ref_ids_raw: str, registry: ContentRegistry) -> tuple[str, list[dict]]:
    refs: list[dict] = []
    if not ref_ids_raw:
        return message, refs
    lines: list[str] = []
    for part in ref_ids_raw.split(","):
        part = part.strip()
        if not part.isdigit():
            continue
        item = registry.get_content(int(part))
        if not item:
            raise ForumClientError(f"Reference content id {part} not found in registry.")
        ref_url = item.get("permalink") or item.get("url")
        if not ref_url:
            raise ForumClientError(f"Reference content id {part} has no valid URL/permalink.")
        refs.append(item)
        label = item.get("title") or f"{item['content_type']} on {item['platform']}"
        lines.append(f"- {label}: {ref_url}")
    if lines:
        message = f"{message}\n\nTham khảo thêm:\n" + "\n".join(lines)
    return message, refs


def run_app_cli(client_cls: Type[BaseForumClient], argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=f"{client_cls.app_name} forum automation CLI")
    parser.add_argument("--cookies", type=Path, help="Path to cookie JSON file (defaults to sessions/<app>_cookies.json)")
    sub = parser.add_subparsers(dest="action", required=True)

    p_login = sub.add_parser("login", help="Login and save session cookies")
    p_login.add_argument("--username", default=os.getenv("FORUM_USERNAME", ""))
    p_login.add_argument("--password", default=os.getenv("FORUM_PASSWORD", ""))

    p_list = sub.add_parser("list", help="List recent posts/threads")
    p_list.add_argument("--page", type=int, default=1)
    p_list.add_argument("--limit", type=int, default=10)

    p_get = sub.add_parser("get", help="Get post/thread details and comments")
    p_get.add_argument("target", help="Thread/post ID, slug, or URL")

    p_comment = sub.add_parser("comment", help="Post a comment/reply")
    p_comment.add_argument("target", help="Thread/post ID, slug, or URL")
    p_comment.add_argument("message", help="Comment text")
    p_comment.add_argument("--ref-ids", default="", help="Comma-separated Content Registry IDs to reference")
    p_comment.add_argument("--website", default="", help="Target website URL (Tier 1)")
    p_comment.add_argument("--topic", default="", help="Topic tag for registry")
    p_comment.add_argument("--preview", action="store_true", help="Preview final content without publishing")
    p_comment.add_argument("--save-registry", action="store_true", help="Save published comment & links to SQLite")

    p_post = sub.add_parser("post", help="Create a new post/thread")
    p_post.add_argument("title", help="Post/thread title")
    p_post.add_argument("message", help="Post/thread content")
    p_post.add_argument("--target", default="", help="Forum node/path/ID (for voz/vnzoom/tinhte/daynhauhoc)")
    p_post.add_argument("--tags", default="AI", help="Comma-separated tags (for viblo/devto)")
    p_post.add_argument("--ref-ids", default="", help="Comma-separated Content Registry IDs to reference")
    p_post.add_argument("--website", default="", help="Target website URL (Tier 1)")
    p_post.add_argument("--topic", default="", help="Topic tag for registry")
    p_post.add_argument("--preview", action="store_true", help="Preview final content without publishing")
    p_post.add_argument("--save-registry", action="store_true", help="Save published post & links to SQLite")

    args = parser.parse_args(argv)
    client = client_cls()
    client.load_cookies(args.cookies)

    try:
        if args.action == "login":
            if not args.username or not args.password:
                raise ForumClientError("Provide --username and --password (or FORUM_USERNAME / FORUM_PASSWORD).")
            print_json(client.login(args.username, args.password))
        elif args.action == "list":
            # Different clients accept page, or page+limit
            if client_cls.app_name in ("tinhte", "viblo", "devto", "hackernews"):
                items = client.list_posts(page=args.page, limit=args.limit)  # type: ignore[call-arg]
            elif client_cls.app_name in ("daynhauhoc", "huggingface", "openai_community", "n8n", "langchain", "shopify", "cartalk", "patientinfo", "hungryonion"):
                items = client.list_posts(page=max(0, args.page - 1))[: args.limit]
            else:
                items = client.list_posts(page=args.page)[: args.limit]
            print_json(items)
        elif args.action == "get":
            print_json(client.get_post(args.target))  # type: ignore[attr-defined]
        elif args.action in ("comment", "post"):
            registry = ContentRegistry()
            link_mgr = ContentLinkManager()
            final_msg, refs = _append_references(args.message, args.ref_ids, registry)
            if args.preview:
                print_json({"preview": True, "app": client_cls.app_name, "action": args.action, "message": final_msg, "references": [r["id"] for r in refs]})
                return 0

            if args.action == "comment":
                res = client.comment(args.target, final_msg)  # type: ignore[attr-defined]
                print_json(res)
                if args.save_registry:
                    saved = registry.add_content("Comment", client_cls.app_name, final_msg, topic=args.topic, url=str(args.target), permalink=str(res.get("response", {}).get("redirect", "")))
                    if args.website:
                        link_mgr.add_link(saved["id"], "COMMENT_TO_WEBSITE", args.website, client_cls.app_name, "website")
                    for r in refs:
                        rel = "COMMENT_TO_COMMENT" if r["content_type"] == "Comment" else "COMMENT_TO_POST"
                        link_mgr.add_link(saved["id"], rel, r.get("permalink") or r.get("url"), client_cls.app_name, r["platform"], target_content_id=r["id"])
            else:
                if client_cls.app_name in ("viblo", "devto"):
                    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
                    res = client.create_post(args.title, final_msg, tags=tags)  # type: ignore[attr-defined]
                elif client_cls.app_name == "hackernews":
                    res = client.create_post(args.title, final_msg)  # type: ignore[attr-defined]
                elif client_cls.app_name in ("daynhauhoc", "huggingface", "openai_community", "n8n", "langchain", "shopify", "cartalk", "patientinfo", "hungryonion"):
                    cat = int(args.target) if args.target.isdigit() else None
                    res = client.create_post(args.title, final_msg, category=cat)  # type: ignore[attr-defined]
                else:
                    if not args.target:
                        raise ForumClientError(f"{client_cls.app_name}: --target (forum path or forum_id) is required.")
                    res = client.create_post(args.target, args.title, final_msg)  # type: ignore[attr-defined]
                print_json(res)
                if args.save_registry:
                    post_url = str(res.get("url") or res.get("response", {}).get("redirect", ""))
                    saved = registry.add_content("Post", client_cls.app_name, final_msg, title=args.title, topic=args.topic, url=post_url, permalink=post_url)
                    if args.website:
                        link_mgr.add_link(saved["id"], "POST_TO_WEBSITE", args.website, client_cls.app_name, "website")
                    for r in refs:
                        rel = "POST_TO_COMMENT" if r["content_type"] == "Comment" else "POST_TO_POST"
                        link_mgr.add_link(saved["id"], rel, r.get("permalink") or r.get("url"), client_cls.app_name, r["platform"], target_content_id=r["id"])
    except ForumClientError as exc:
        print_json({"error": str(exc)})
        return 1
    return 0


def main_guard(client_cls: Type[BaseForumClient]) -> None:
    sys.exit(run_app_cli(client_cls))
