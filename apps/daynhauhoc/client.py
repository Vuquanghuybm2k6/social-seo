"""Dạy Nhau Học (daynhauhoc.com) Discourse JSON API client."""

from __future__ import annotations

import re
from typing import Any

from apps.common import BaseForumClient, ForumClientError


class DayNhauHocClient(BaseForumClient):
    """Client for https://daynhauhoc.com (Discourse)."""

    app_name = "daynhauhoc"
    base_url = "https://daynhauhoc.com"

    def _get_csrf(self) -> str:
        data = self.get_json(self.abs_url("/session/csrf.json"))
        csrf = data.get("csrf")
        if not csrf:
            raise ForumClientError("daynhauhoc: csrf token missing from /session/csrf.json")
        return csrf

    def login(self, username: str, password: str) -> dict[str, Any]:
        csrf = self._get_csrf()
        resp = self.session.post(
            self.abs_url("/session"),
            data={
                "login": username,
                "password": password,
                "second_factor_method": "1",
            },
            headers={
                "X-CSRF-Token": csrf,
                "X-Requested-With": "XMLHttpRequest",
                "Referer": self.base_url + "/",
            },
            timeout=self.timeout,
        )
        resp.raise_for_status()
        payload = resp.json()
        if "error" in payload:
            raise ForumClientError(f"daynhauhoc: Login failed: {payload['error']}")
        self.save_cookies()
        return {"app": self.app_name, "logged_in": True, "user": payload.get("user", {})}

    def list_posts(self, page: int = 0) -> list[dict[str, Any]]:
        data = self.get_json(self.abs_url("/latest.json"), params={"page": page})
        users_by_id = {u["id"]: u["username"] for u in data.get("users", [])}
        items: list[dict[str, Any]] = []
        for topic in data.get("topic_list", {}).get("topics", []):
            tid = topic.get("id")
            slug = topic.get("slug")
            posters = topic.get("posters") or []
            author_id = posters[0].get("user_id") if posters else None
            items.append(
                {
                    "topic_id": tid,
                    "title": topic.get("title"),
                    "author": users_by_id.get(author_id),
                    "posts_count": topic.get("posts_count"),
                    "views": topic.get("views"),
                    "created_at": topic.get("created_at"),
                    "url": self.abs_url(f"/t/{slug}/{tid}"),
                }
            )
        return items

    @staticmethod
    def _extract_topic_id(target: str | int) -> int:
        if isinstance(target, int):
            return target
        s = str(target).strip()
        if s.isdigit():
            return int(s)
        m = re.search(r"/t/(?:[^/]+/)?(\d+)", s)
        if not m:
            raise ForumClientError(f"daynhauhoc: Cannot parse topic_id from {target!r}")
        return int(m.group(1))

    def get_post(self, target: str | int) -> dict[str, Any]:
        topic_id = self._extract_topic_id(target)
        data = self.get_json(self.abs_url(f"/t/{topic_id}.json"))
        posts = [
            {
                "post_id": p.get("id"),
                "post_number": p.get("post_number"),
                "author": p.get("username"),
                "created_at": p.get("created_at"),
                "cooked": p.get("cooked"),
            }
            for p in data.get("post_stream", {}).get("posts", [])
        ]
        return {
            "app": self.app_name,
            "topic_id": topic_id,
            "title": data.get("title"),
            "url": self.abs_url(f"/t/{data.get('slug', 'topic')}/{topic_id}"),
            "posts": posts,
        }

    def comment(self, target: str | int, message: str) -> dict[str, Any]:
        topic_id = self._extract_topic_id(target)
        csrf = self._get_csrf()
        resp = self.session.post(
            self.abs_url("/posts.json"),
            data={
                "topic_id": topic_id,
                "raw": message,
            },
            headers={
                "X-CSRF-Token": csrf,
                "X-Requested-With": "XMLHttpRequest",
                "Referer": self.abs_url(f"/t/{topic_id}"),
            },
            timeout=self.timeout,
        )
        if resp.status_code >= 400:
            raise ForumClientError(f"daynhauhoc: Comment failed ({resp.status_code}): {resp.text[:250]}")
        return {"app": self.app_name, "action": "comment", "topic_id": topic_id, "response": resp.json()}

    def create_post(self, title: str, raw: str, category: int | None = None) -> dict[str, Any]:
        csrf = self._get_csrf()
        data: dict[str, Any] = {"title": title, "raw": raw}
        if category is not None:
            data["category"] = category
        resp = self.session.post(
            self.abs_url("/posts.json"),
            data=data,
            headers={
                "X-CSRF-Token": csrf,
                "X-Requested-With": "XMLHttpRequest",
                "Referer": self.base_url + "/",
            },
            timeout=self.timeout,
        )
        if resp.status_code >= 400:
            raise ForumClientError(f"daynhauhoc: Create post failed ({resp.status_code}): {resp.text[:250]}")
        return {"app": self.app_name, "action": "create_post", "response": resp.json()}
