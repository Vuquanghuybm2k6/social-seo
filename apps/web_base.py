"""Shared web listing/article reader client for news, real-estate, and portal sites."""

from __future__ import annotations

from typing import Any
from urllib.parse import urlparse

from apps.common import BaseForumClient, ForumClientError


class WebListingClient(BaseForumClient):
    """Generic HTML reader for portals that return HTTP 200 without forum APIs."""

    def login(self, username: str, password: str = "") -> dict[str, Any]:
        raise ForumClientError(f"{self.app_name}: Public portal reader does not support generic CLI login.")

    def list_posts(self, page: int = 1, limit: int = 10) -> list[dict[str, Any]]:
        soup = self.get_soup(self.base_url + "/")
        base_host = urlparse(self.base_url).netloc.lstrip("www.")
        items: list[dict[str, Any]] = []
        seen: set[str] = set()
        for a in soup.find_all("a", href=True):
            title = " ".join(a.get_text(" ", strip=True).split())
            if len(title) < 20:
                continue
            href = self.abs_url(a["href"])
            parsed = urlparse(href)
            if parsed.scheme not in ("http", "https") or base_host not in parsed.netloc:
                continue
            if href in seen:
                continue
            seen.add(href)
            items.append({"title": title, "url": href})
            if len(items) >= limit:
                break
        return items

    def get_post(self, target: str) -> dict[str, Any]:
        url = target if target.startswith("http") else self.abs_url(target)
        soup = self.get_soup(url)
        h1 = soup.find("h1")
        title = h1.get_text(" ", strip=True) if h1 else (soup.title.get_text(strip=True) if soup.title else "")
        paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all("p") if len(p.get_text(strip=True)) > 20]
        return {
            "app": self.app_name,
            "url": url,
            "title": title,
            "content": "\n".join(paragraphs[:30]),
        }

    def comment(self, target: str, message: str) -> dict[str, Any]:
        raise ForumClientError(f"{self.app_name}: Commenting is not supported on this portal.")

    def create_post(self, title: str, message: str, **kwargs: Any) -> dict[str, Any]:
        raise ForumClientError(f"{self.app_name}: Creating posts is not supported on this portal.")
