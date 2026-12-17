"""Shared WordPress REST API + wp-comments-post.php client base."""

from __future__ import annotations

import re
from typing import Any

from bs4 import BeautifulSoup

from apps.common import BaseForumClient, ForumClientError


class WordPressClient(BaseForumClient):
    """Reusable WordPress client for reading posts and posting comments."""

    def login(self, username: str, password: str = "") -> dict[str, Any]:
        self.save_cookies()
        return {"app": self.app_name, "logged_in": True, "note": "WordPress comments use author/email or cookies."}

    def list_posts(self, page: int = 1, limit: int = 10) -> list[dict[str, Any]]:
        try:
            data = self.get_json(
                self.abs_url("/wp-json/wp/v2/posts"),
                params={"page": page, "per_page": limit},
            )
            if isinstance(data, list):
                return [
                    {
                        "id": p.get("id"),
                        "title": BeautifulSoup((p.get("title") or {}).get("rendered", ""), "lxml").get_text(strip=True),
                        "url": p.get("link"),
                        "date": p.get("date"),
                    }
                    for p in data
                ]
        except Exception:
            pass

        # Fallback: parse homepage links
        soup = self.get_soup(self.base_url + "/")
        items: list[dict[str, Any]] = []
        seen: set[str] = set()
        for a in soup.select("h2 a, h3 a, .entry-title a"):
            href = self.abs_url(a.get("href", ""))
            title = a.get_text(" ", strip=True)
            if len(title) > 15 and href not in seen:
                seen.add(href)
                items.append({"id": None, "title": title, "url": href, "date": None})
                if len(items) >= limit:
                    break
        return items

    def get_post(self, target: str | int) -> dict[str, Any]:
        if str(target).isdigit():
            p = self.get_json(self.abs_url(f"/wp-json/wp/v2/posts/{target}"))
            comments = self.get_json(self.abs_url("/wp-json/wp/v2/comments"), params={"post": target})
            return {
                "app": self.app_name,
                "id": p.get("id"),
                "title": BeautifulSoup((p.get("title") or {}).get("rendered", ""), "lxml").get_text(strip=True),
                "url": p.get("link"),
                "content": BeautifulSoup((p.get("content") or {}).get("rendered", ""), "lxml").get_text("\n", strip=True),
                "comments": [
                    {"id": c.get("id"), "author": c.get("author_name"), "content": BeautifulSoup((c.get("content") or {}).get("rendered", ""), "lxml").get_text(" ", strip=True)}
                    for c in (comments if isinstance(comments, list) else [])
                ],
            }
        url = target if str(target).startswith("http") else self.abs_url(str(target))
        soup = self.get_soup(url)
        h1 = soup.find("h1")
        pid_el = soup.find("input", {"name": "comment_post_ID"})
        return {
            "app": self.app_name,
            "id": pid_el["value"] if pid_el else None,
            "url": url,
            "title": h1.get_text(" ", strip=True) if h1 else "",
            "content": "\n".join(p.get_text(" ", strip=True) for p in soup.select("article p, .entry-content p")[:25]),
        }

    def comment(self, target: str | int, message: str, author: str = "Quang Huy", email: str = "vuquanghuynick4bm@gmail.com") -> dict[str, Any]:
        url = target if str(target).startswith("http") else self.abs_url(f"/?p={target}")
        soup = self.get_soup(url)
        pid_el = soup.find("input", {"name": "comment_post_ID"})
        if not pid_el and str(target).isdigit():
            post_id = str(target)
        elif pid_el:
            post_id = pid_el["value"]
        else:
            raise ForumClientError(f"{self.app_name}: comment_post_ID form not found on {url}")

        resp = self.session.post(
            self.abs_url("/wp-comments-post.php"),
            data={
                "comment_post_ID": post_id,
                "comment_parent": "0",
                "comment": message,
                "author": author,
                "email": email,
                "url": "",
            },
            headers={"Referer": url, "Origin": self.base_url},
            timeout=self.timeout,
            allow_redirects=True,
        )
        if resp.status_code >= 400:
            raise ForumClientError(f"{self.app_name}: Comment failed ({resp.status_code})")
        return {"app": self.app_name, "action": "comment", "post_id": post_id, "url": resp.url}

    def create_post(self, title: str, message: str, **kwargs: Any) -> dict[str, Any]:
        raise ForumClientError(f"{self.app_name}: WordPress blog only supports commenting via wp-comments-post.php.")
