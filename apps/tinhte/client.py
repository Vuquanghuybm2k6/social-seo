"""Tinh tế (tinhte.vn) client using XenForo login + appforo JSON API."""

from __future__ import annotations

import json
import re
from typing import Any

from bs4 import BeautifulSoup

from apps.common import BaseForumClient, ForumClientError


class TinhteClient(BaseForumClient):
    """Client for https://tinhte.vn."""

    app_name = "tinhte"
    base_url = "https://tinhte.vn"

    def _get_ott(self) -> str:
        soup = self.get_soup(self.base_url + "/")
        nd = soup.find("script", id="__NEXT_DATA__")
        if not nd or not nd.string:
            raise ForumClientError("tinhte: __NEXT_DATA__ not found")
        data = json.loads(nd.string)
        ott = data.get("props", {}).get("pageProps", {}).get("apiConfig", {}).get("ott")
        if not ott:
            raise ForumClientError("tinhte: apiConfig.ott not found")
        return ott

    def login(self, username: str, password: str) -> dict[str, Any]:
        login_url = self.abs_url("/login/")
        soup = self.get_soup(login_url)
        token_el = soup.find("input", {"name": "_xfToken"})
        if not token_el:
            raise ForumClientError("tinhte: _xfToken not found on /login/")

        resp = self.session.post(
            self.abs_url("/login/login"),
            data={
                "_xfToken": token_el["value"],
                "login": username,
                "password": password,
                "remember": "1",
                "cookie_check": "1",
                "redirect": self.abs_url("/"),
            },
            headers={"Referer": login_url, "Origin": self.base_url},
            timeout=self.timeout,
            allow_redirects=True,
        )
        resp.raise_for_status()
        if "tt_user" not in self.session.cookies.get_dict():
            raise ForumClientError("tinhte: Login failed (tt_user cookie not set)")
        self.save_cookies()
        return {"app": self.app_name, "logged_in": True, "url": resp.url}

    def list_posts(self, page: int = 1, limit: int = 20) -> list[dict[str, Any]]:
        ott = self._get_ott()
        data = self.get_json(
            self.abs_url("/appforo/index.php?threads/recent"),
            params={"limit": limit, "page": page, "oauth_token": ott},
        )
        items: list[dict[str, Any]] = []
        for row in data.get("data", []):
            tid = row.get("thread_id")
            items.append(
                {
                    "thread_id": tid,
                    "title": row.get("thread_title"),
                    "author": row.get("creator_username"),
                    "view_count": row.get("thread_view_count"),
                    "post_count": row.get("thread_post_count"),
                    "url": self.abs_url(f"/threads/{tid}/"),
                }
            )
        return items

    @staticmethod
    def _extract_thread_id(target: str | int) -> int:
        if isinstance(target, int):
            return target
        s = str(target).strip()
        if s.isdigit():
            return int(s)
        m = re.search(r"\.(\d+)/?$", s) or re.search(r"/threads/(?:[^/]+\.)?(\d+)", s)
        if not m:
            raise ForumClientError(f"tinhte: Cannot parse thread_id from {target!r}")
        return int(m.group(1))

    def get_post(self, target: str | int, page: int = 1, limit: int = 20) -> dict[str, Any]:
        thread_id = self._extract_thread_id(target)
        ott = self._get_ott()
        data = self.get_json(
            self.abs_url("/appforo/index.php?posts"),
            params={"thread_id": thread_id, "page": page, "limit": limit, "oauth_token": ott},
        )
        thread = data.get("thread", {})
        posts = [
            {
                "post_id": p.get("post_id"),
                "author": p.get("poster_username"),
                "created_at": p.get("post_create_date"),
                "content": p.get("post_body_plain_text") or p.get("post_body"),
            }
            for p in data.get("posts", [])
        ]
        return {
            "app": self.app_name,
            "thread_id": thread_id,
            "title": thread.get("thread_title"),
            "url": self.abs_url(f"/threads/{thread_id}/"),
            "posts": posts,
        }

    def comment(self, target: str | int, message: str) -> dict[str, Any]:
        thread_id = self._extract_thread_id(target)
        thread_url = self.abs_url(f"/threads/{thread_id}/")
        soup = self.get_soup(thread_url)
        token_el = soup.find("input", {"name": "_xfToken"})
        if not token_el:
            raise ForumClientError("tinhte: _xfToken not found (are you logged in?)")

        resp = self.session.post(
            self.abs_url(f"/threads/{thread_id}/add-reply"),
            data={
                "_xfToken": token_el["value"],
                "message_html": f"<p>{message}</p>",
                "message": message,
                "_xfResponseType": "json",
            },
            headers={
                "Referer": thread_url,
                "Origin": self.base_url,
                "X-Requested-With": "XMLHttpRequest",
            },
            timeout=self.timeout,
        )
        resp.raise_for_status()
        try:
            payload = resp.json()
        except ValueError:
            payload = {"status": "ok", "url": resp.url}
        return {"app": self.app_name, "action": "comment", "thread_id": thread_id, "response": payload}

    def create_post(self, forum_id: str | int, title: str, message: str) -> dict[str, Any]:
        fid = str(forum_id).strip()
        create_url = self.abs_url(f"/forums/{fid}/create-thread")
        resp_get = self.session.get(create_url, timeout=self.timeout)
        if resp_get.status_code == 403:
            raise ForumClientError(
                f"tinhte: No permission to create thread in forum {fid} (HTTP 403). "
                "Account may need verification at https://tinhte.vn/xacthuc."
            )
        resp_get.raise_for_status()
        soup = BeautifulSoup(resp_get.text, "lxml")
        form = soup.find("form", action=lambda x: x and "add-thread" in x)
        if not form:
            raise ForumClientError(f"tinhte: add-thread form not found at {create_url}")
        token_el = form.find("input", {"name": "_xfToken"}) or soup.find("input", {"name": "_xfToken"})
        if not token_el:
            raise ForumClientError("tinhte: _xfToken not found for create_post")

        action_url = self.abs_url(form.get("action", ""))
        resp = self.session.post(
            action_url,
            data={
                "_xfToken": token_el["value"],
                "title": title,
                "message_html": f"<p>{message}</p>",
                "message": message,
                "_xfResponseType": "json",
            },
            headers={
                "Referer": create_url,
                "Origin": self.base_url,
                "X-Requested-With": "XMLHttpRequest",
            },
            timeout=self.timeout,
        )
        resp.raise_for_status()
        try:
            payload = resp.json()
        except ValueError:
            payload = {"status": "ok", "url": resp.url}
        return {"app": self.app_name, "action": "create_post", "forum_id": fid, "response": payload}
