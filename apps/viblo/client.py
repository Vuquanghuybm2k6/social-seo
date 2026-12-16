"""Viblo (viblo.asia) client using accounts.viblo.asia + api.viblo.asia."""

from __future__ import annotations

from typing import Any
from urllib.parse import unquote

from bs4 import BeautifulSoup

from apps.common import BaseForumClient, ForumClientError


class VibloClient(BaseForumClient):
    """Client for https://viblo.asia."""

    app_name = "viblo"
    base_url = "https://viblo.asia"
    api_url = "https://api.viblo.asia"
    accounts_url = "https://accounts.viblo.asia"

    def login(self, username: str, password: str) -> dict[str, Any]:
        rv = self.session.get(f"{self.accounts_url}/login", timeout=self.timeout)
        rv.raise_for_status()
        csrf_meta = BeautifulSoup(rv.text, "lxml").find("meta", {"name": "csrf-token"})
        if not csrf_meta or not csrf_meta.get("content"):
            raise ForumClientError("viblo: csrf-token meta not found on accounts.viblo.asia/login")

        resp = self.session.post(
            f"{self.accounts_url}/login",
            json={"username": username, "password": password},
            headers={
                "X-CSRF-TOKEN": csrf_meta["content"],
                "X-Requested-With": "XMLHttpRequest",
                "Accept": "application/json",
            },
            timeout=self.timeout,
            allow_redirects=True,
        )
        if resp.status_code >= 400:
            raise ForumClientError(f"viblo: Login failed ({resp.status_code}): {resp.text[:200]}")

        # Trigger OAuth cookie handoff on viblo.asia before calling /api/me
        self.session.get(f"{self.base_url}/login", timeout=self.timeout, allow_redirects=True)
        me = self.me()
        self.save_cookies()
        return {"app": self.app_name, "logged_in": True, "user": me}

    def me(self) -> dict[str, Any]:
        resp = self.session.get(f"{self.base_url}/api/me", timeout=self.timeout)
        resp.raise_for_status()
        return resp.json().get("data", {})

    def list_posts(self, page: int = 1, limit: int = 20) -> list[dict[str, Any]]:
        data = self.get_json(f"{self.api_url}/posts", params={"page": page, "limit": limit})
        items: list[dict[str, Any]] = []
        for row in data.get("data", []):
            user = (row.get("user") or {}).get("data") or {}
            items.append(
                {
                    "id": row.get("id"),
                    "slug": row.get("slug"),
                    "title": row.get("title"),
                    "url": row.get("url"),
                    "author": user.get("username") or user.get("name"),
                    "published_at": row.get("published_at"),
                    "views_count": row.get("views_count"),
                    "comments_count": row.get("comments_count"),
                }
            )
        return items

    @staticmethod
    def _extract_slug(target: str) -> str:
        s = target.strip().rstrip("/")
        if "/" in s:
            last = s.split("/")[-1]
            # Viblo post URLs end with <title-slug>-<shortSlug>
            if "-" in last:
                return last.split("-")[-1]
            return last
        return s

    def get_post(self, target: str) -> dict[str, Any]:
        slug = self._extract_slug(target)
        raw = self.get_json(f"{self.api_url}/posts/{slug}")
        post_data = (raw.get("post") or {}).get("data") or raw.get("data") or {}
        comments_data = self.get_json(f"{self.api_url}/posts/{slug}/comments")
        comments = [
            {
                "id": c.get("id"),
                "author": ((c.get("user") or {}).get("data") or {}).get("username"),
                "created_at": c.get("created_at"),
                "contents": c.get("contents"),
            }
            for c in (comments_data.get("comments") or {}).get("data", [])
        ]
        return {
            "app": self.app_name,
            "slug": slug,
            "title": post_data.get("title"),
            "url": post_data.get("url"),
            "contents": post_data.get("contents"),
            "comments": comments,
        }

    def _xsrf_headers(self, referer: str) -> dict[str, str]:
        xsrf = next(
            (unquote(c.value) for c in self.session.cookies if c.name == "XSRF-TOKEN" and c.domain == "viblo.asia"),
            "",
        )
        headers = {
            "Accept": "application/json",
            "X-Requested-With": "XMLHttpRequest",
            "Referer": referer,
        }
        if xsrf:
            headers["X-XSRF-TOKEN"] = xsrf
        return headers

    def comment(self, target: str, message: str) -> dict[str, Any]:
        slug = self._extract_slug(target)
        headers = self._xsrf_headers(f"{self.base_url}/p/{slug}")

        resp = self.session.post(
            f"{self.base_url}/api/posts/{slug}/comments",
            json={"comment_contents": message},
            headers=headers,
            timeout=self.timeout,
        )
        if resp.status_code >= 400:
            raise ForumClientError(f"viblo: Comment failed ({resp.status_code}): {resp.text[:250]}")
        return {"app": self.app_name, "action": "comment", "slug": slug, "response": resp.json()}

    def create_post(
        self,
        title: str,
        contents: str,
        tags: list[str] | None = None,
        category_id: int = 2,
        locale: str = "vi",
        publish: bool = True,
    ) -> dict[str, Any]:
        headers = self._xsrf_headers(f"{self.base_url}/publish/post")
        payload: dict[str, Any] = {
            "title": title,
            "contents": contents,
            "tags": tags or ["AI"],
            "category_id": category_id,
            "locale": locale,
            "licence": "all",
        }
        resp = self.session.post(
            f"{self.base_url}/api/new-post",
            json=payload,
            headers=headers,
            timeout=self.timeout,
        )
        if resp.status_code >= 400:
            raise ForumClientError(f"viblo: Create post failed ({resp.status_code}): {resp.text[:300]}")
        created = resp.json()
        post_obj = created.get("post") or created.get("data") or created
        slug = post_obj.get("slug") or post_obj.get("hash_id")

        pub_res: Any = None
        if publish and slug:
            rp = self.session.post(
                f"{self.base_url}/api/posts/{slug}/publish",
                json=payload,
                headers=headers,
                timeout=self.timeout,
            )
            if rp.status_code >= 400:
                raise ForumClientError(f"viblo: Publish failed ({rp.status_code}): {rp.text[:300]}")
            pub_res = rp.json()

        return {
            "app": self.app_name,
            "action": "create_post",
            "slug": slug,
            "url": f"{self.base_url}/p/{slug}" if slug else None,
            "created": created,
            "published": pub_res,
        }
