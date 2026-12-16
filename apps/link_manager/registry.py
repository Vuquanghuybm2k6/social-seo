"""Centralized Content Registry for published posts and comments."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from apps.link_manager.db import get_connection


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class ContentRegistry:
    """Manage published posts and comments across all forum platforms."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.db_path = db_path

    def add_content(
        self,
        content_type: str,
        platform: str,
        content: str,
        *,
        community: str = "",
        account: str = "",
        parent_id: int | None = None,
        title: str = "",
        topic: str = "",
        url: str = "",
        permalink: str = "",
        published_at: str = "",
        publish_status: str = "published",
        existence_status: str = "active",
        moderation_status: str = "approved",
    ) -> dict[str, Any]:
        if content_type not in ("Post", "Comment"):
            raise ValueError("content_type must be 'Post' or 'Comment'")
        now = _now_iso()
        with get_connection(self.db_path) as conn:
            cur = conn.execute(
                """
                INSERT INTO contents (
                    content_type, platform, community, account, parent_id,
                    title, content, topic, url, permalink,
                    created_at, published_at, publish_status,
                    existence_status, moderation_status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    content_type,
                    platform,
                    community,
                    account,
                    parent_id,
                    title,
                    content,
                    topic,
                    url,
                    permalink,
                    now,
                    published_at or now,
                    publish_status,
                    existence_status,
                    moderation_status,
                ),
            )
            row_id = cur.lastrowid
        record = self.get_content(row_id)  # type: ignore[arg-type]
        if content_type == "Comment" and not permalink:
            record["permalink_warning"] = (
                "Platform did not return a dedicated comment permalink; "
                "use parent post URL when referencing."
            )
        return record

    def get_content(self, content_id: int) -> dict[str, Any] | None:
        with get_connection(self.db_path) as conn:
            row = conn.execute("SELECT * FROM contents WHERE id = ?", (content_id,)).fetchone()
        return dict(row) if row else None

    def list_contents(
        self,
        *,
        platform: str | None = None,
        content_type: str | None = None,
        topic: str | None = None,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if platform:
            clauses.append("platform = ?")
            params.append(platform)
        if content_type:
            clauses.append("content_type = ?")
            params.append(content_type)
        if topic:
            clauses.append("topic LIKE ?")
            params.append(f"%{topic}%")
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        params.append(limit)
        with get_connection(self.db_path) as conn:
            rows = conn.execute(
                f"SELECT * FROM contents {where} ORDER BY id DESC LIMIT ?",
                params,
            ).fetchall()
        return [dict(r) for r in rows]

    def update_status(
        self,
        content_id: int,
        *,
        existence_status: str | None = None,
        moderation_status: str | None = None,
        url: str | None = None,
        permalink: str | None = None,
    ) -> dict[str, Any] | None:
        updates: list[str] = []
        params: list[Any] = []
        for col, val in (
            ("existence_status", existence_status),
            ("moderation_status", moderation_status),
            ("url", url),
            ("permalink", permalink),
        ):
            if val is not None:
                updates.append(f"{col} = ?")
                params.append(val)
        if not updates:
            return self.get_content(content_id)
        params.append(content_id)
        with get_connection(self.db_path) as conn:
            conn.execute(f"UPDATE contents SET {', '.join(updates)} WHERE id = ?", params)
        return self.get_content(content_id)
