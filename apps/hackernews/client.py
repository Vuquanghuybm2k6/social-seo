"""Hacker News (news.ycombinator.com) Firebase API + web form client."""

from __future__ import annotations

import re
from typing import Any

from bs4 import BeautifulSoup

from apps.diagnostics import ToolFailure, check_login_redirect, stage
from apps.common import BaseForumClient, ForumClientError


class HackerNewsClient(BaseForumClient):
    """Client for https://news.ycombinator.com."""

    app_name = "hackernews"
    base_url = "https://news.ycombinator.com"
    api_url = "https://hacker-news.firebaseio.com/v0"

    def login(self, username: str, password: str) -> dict[str, Any]:
        resp = self.session.post(
            f"{self.base_url}/login",
            data={"acct": username, "pw": password, "goto": "news"},
            headers={"Referer": f"{self.base_url}/login"},
            timeout=self.timeout,
            allow_redirects=True,
        )
        resp.raise_for_status()
        if "user" not in self.session.cookies.get_dict():
            raise ForumClientError("hackernews: Login failed (user cookie not set).")
        self.save_cookies()
        return {"app": self.app_name, "logged_in": True, "username": username}

    def list_posts(self, page: int = 1, limit: int = 10) -> list[dict[str, Any]]:
        ids = self.get_json(f"{self.api_url}/newstories.json")
        start = max(0, (page - 1) * limit)
        items: list[dict[str, Any]] = []
        for item_id in ids[start : start + limit]:
            item = self.get_json(f"{self.api_url}/item/{item_id}.json")
            if not item:
                continue
            items.append(
                {
                    "id": item.get("id"),
                    "title": item.get("title"),
                    "author": item.get("by"),
                    "score": item.get("score"),
                    "descendants": item.get("descendants"),
                    "url": item.get("url") or f"{self.base_url}/item?id={item.get('id')}",
                    "hn_url": f"{self.base_url}/item?id={item.get('id')}",
                }
            )
        return items

    @staticmethod
    def _extract_id(target: str | int) -> int:
        if isinstance(target, int):
            return target
        s = str(target).strip()
        if s.isdigit():
            return int(s)
        m = re.search(r"id=(\d+)", s)
        if not m:
            raise ToolFailure("INVALID_TARGET")
        return int(m.group(1))

    def get_post(self, target: str | int, max_comments: int = 10) -> dict[str, Any]:
        item_id = self._extract_id(target)
        item = self.get_json(f"{self.api_url}/item/{item_id}.json") or {}
        comments: list[dict[str, Any]] = []
        for cid in (item.get("kids") or [])[:max_comments]:
            c = self.get_json(f"{self.api_url}/item/{cid}.json")
            if c and not c.get("deleted"):
                comments.append(
                    {
                        "id": c.get("id"),
                        "author": c.get("by"),
                        "text": c.get("text"),
                    }
                )
        return {
            "app": self.app_name,
            "id": item.get("id"),
            "title": item.get("title"),
            "author": item.get("by"),
            "url": item.get("url") or f"{self.base_url}/item?id={item_id}",
            "text": item.get("text"),
            "comments": comments,
        }

    def create_post(self, title: str, text: str) -> dict[str, Any]:
        soup = self.get_soup(f"{self.base_url}/submit")
        fnid_el = soup.find("input", {"name": "fnid"})
        if not fnid_el:
            raise ToolFailure("FORM_TOKEN_MISSING")
        stage.set("create")
        resp = self.session.post(
            f"{self.base_url}/r",
            data={
                "fnid": fnid_el["value"],
                "fnop": "submit-page",
                "title": title,
                "url": "",
                "text": text,
            },
            headers={"Referer": f"{self.base_url}/submit"},
            timeout=self.timeout,
            allow_redirects=True,
        )
        check_login_redirect(resp)
        resp.raise_for_status()
        return {"app": self.app_name, "action": "create_post", "url": resp.url}

    def comment(self, target: str | int, message: str) -> dict[str, Any]:
        item_id = self._extract_id(target)
        item_url = f"{self.base_url}/item?id={item_id}"
        soup = self.get_soup(item_url)
        hmac_el = soup.find("input", {"name": "hmac"})
        if not hmac_el:
            raise ToolFailure("FORM_TOKEN_MISSING")
        stage.set("comment")
        resp = self.session.post(
            f"{self.base_url}/comment",
            data={
                "parent": str(item_id),
                "goto": f"item?id={item_id}",
                "hmac": hmac_el["value"],
                "text": message,
            },
            headers={"Referer": item_url},
            timeout=self.timeout,
            allow_redirects=True,
        )
        check_login_redirect(resp)
        resp.raise_for_status()
        return {"app": self.app_name, "action": "comment", "item_id": item_id, "url": resp.url}
