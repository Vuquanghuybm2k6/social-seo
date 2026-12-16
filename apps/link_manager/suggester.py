"""Content reference suggester based on topic and keyword relevance."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from apps.link_manager.registry import ContentRegistry


def _tokenize(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-zA-Z0-9_\u00C0-\u024F\u1E00-\u1EFF]{2,}", text.lower())}


def _is_valid_url(url: str) -> bool:
    if not url:
        return False
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


class ContentSuggester:
    """Suggest relevant published posts/comments for cross-referencing."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.registry = ContentRegistry(db_path=db_path)

    def suggest(
        self,
        draft_text: str,
        *,
        topic: str = "",
        platform: str | None = None,
        limit: int = 5,
    ) -> list[dict[str, Any]]:
        draft_tokens = _tokenize(f"{topic} {draft_text}")
        candidates = self.registry.list_contents(platform=platform, limit=200)

        scored: list[tuple[int, dict[str, Any]]] = []
        seen_urls: set[str] = set()
        for item in candidates:
            if item.get("existence_status") != "active":
                continue
            ref_url = item.get("permalink") or item.get("url") or ""
            if not _is_valid_url(ref_url):
                continue

            item_tokens = _tokenize(f"{item.get('title', '')} {item.get('topic', '')} {item.get('content', '')}")
            overlap = sorted(draft_tokens & item_tokens)
            if not overlap:
                continue

            is_dup = ref_url in seen_urls
            seen_urls.add(ref_url)
            scored.append(
                (
                    len(overlap),
                    {
                        "id": item["id"],
                        "content_type": item["content_type"],
                        "platform": item["platform"],
                        "title": item.get("title") or "(comment)",
                        "url": ref_url,
                        "summary": (item.get("content") or "")[:160],
                        "reason": f"Matched keywords: {', '.join(overlap[:6])}",
                        "duplicate_url": is_dup,
                    },
                )
            )

        scored.sort(key=lambda x: x[0], reverse=True)
        return [entry for _, entry in scored[:limit]]
