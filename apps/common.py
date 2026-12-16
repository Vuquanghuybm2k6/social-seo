"""Shared HTTP session, cookie persistence, and CLI helpers for forum apps."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

DEFAULT_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)

SESSIONS_DIR = Path(__file__).resolve().parent.parent / "sessions"


class ForumClientError(RuntimeError):
    """Raised when a forum request, login, or action fails."""


class BaseForumClient:
    """Base HTTP client with cookie persistence and HTML/JSON helpers."""

    app_name: str = "base"
    base_url: str = ""

    def __init__(self, timeout: int = 15) -> None:
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": DEFAULT_UA})
        self.cookie_file = SESSIONS_DIR / f"{self.app_name}_cookies.json"

    def abs_url(self, path: str) -> str:
        return urljoin(self.base_url + "/", path)

    def save_cookies(self, path: Path | None = None) -> Path:
        target = path or self.cookie_file
        target.parent.mkdir(parents=True, exist_ok=True)
        cookies = [
            {
                "name": c.name,
                "value": c.value,
                "domain": c.domain,
                "path": c.path,
            }
            for c in self.session.cookies
        ]
        target.write_text(json.dumps(cookies, indent=2, ensure_ascii=False), encoding="utf-8")
        return target

    def load_cookies(self, path: Path | None = None) -> bool:
        target = path or self.cookie_file
        if not target.exists():
            return False
        raw = json.loads(target.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            for k, v in raw.items():
                self.session.cookies.set(k, str(v))
        elif isinstance(raw, list):
            for item in raw:
                self.session.cookies.set(
                    item["name"],
                    item["value"],
                    domain=item.get("domain", ""),
                    path=item.get("path", "/"),
                )
        return True

    def get_soup(self, url: str, **kwargs: Any) -> BeautifulSoup:
        resp = self.session.get(url, timeout=self.timeout, **kwargs)
        resp.raise_for_status()
        return BeautifulSoup(resp.text, "lxml")

    def get_json(self, url: str, **kwargs: Any) -> Any:
        resp = self.session.get(url, timeout=self.timeout, **kwargs)
        resp.raise_for_status()
        return resp.json()


def print_json(data: Any) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))
