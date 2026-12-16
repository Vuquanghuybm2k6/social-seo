"""Content Link Management for Tier 1 and Tier 2 cross-linking."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from apps.link_manager.db import get_connection


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class ContentLinkManager:
    """Manage directed relationships between websites, posts, and comments."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.db_path = db_path

    def detect_duplicate_links(self, source_content_id: int, target_url: str) -> list[dict[str, Any]]:
        with get_connection(self.db_path) as conn:
            rows = conn.execute(
                "SELECT * FROM content_links WHERE source_content_id = ? AND target_url = ?",
                (source_content_id, target_url),
            ).fetchall()
        return [dict(r) for r in rows]

    def add_link(
        self,
        source_content_id: int,
        relation_type: str,
        target_url: str,
        source_platform: str,
        target_platform: str,
        *,
        target_content_id: int | None = None,
        verify_status: str = "unverified",
        active_status: str = "active",
        link_rel: str = "",
    ) -> dict[str, Any]:
        now = _now_iso()
        with get_connection(self.db_path) as conn:
            cur = conn.execute(
                """
                INSERT INTO content_links (
                    source_content_id, target_content_id, relation_type,
                    target_url, source_platform, target_platform,
                    created_at, verify_status, active_status, link_rel
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    source_content_id,
                    target_content_id,
                    relation_type,
                    target_url,
                    source_platform,
                    target_platform,
                    now,
                    verify_status,
                    active_status,
                    link_rel,
                ),
            )
            row = conn.execute("SELECT * FROM content_links WHERE id = ?", (cur.lastrowid,)).fetchone()
        return dict(row)

    def query_links(
        self,
        *,
        source_content_id: int | None = None,
        target_content_id: int | None = None,
        relation_type: str | None = None,
    ) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if source_content_id is not None:
            clauses.append("source_content_id = ?")
            params.append(source_content_id)
        if target_content_id is not None:
            clauses.append("target_content_id = ?")
            params.append(target_content_id)
        if relation_type:
            clauses.append("relation_type = ?")
            params.append(relation_type)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with get_connection(self.db_path) as conn:
            rows = conn.execute(f"SELECT * FROM content_links {where} ORDER BY id DESC", params).fetchall()
        return [dict(r) for r in rows]

    def get_tier_paths(self, target_website: str) -> dict[str, list[dict[str, Any]]]:
        """Return Tier 1 (direct -> website) and Tier 2 (tier2 -> tier1 -> website) paths."""
        with get_connection(self.db_path) as conn:
            tier1_rows = conn.execute(
                """
                SELECT l.*, c.content_type, c.title, c.url AS source_url, c.permalink AS source_permalink
                FROM content_links l
                JOIN contents c ON c.id = l.source_content_id
                WHERE l.relation_type IN ('POST_TO_WEBSITE', 'COMMENT_TO_WEBSITE')
                  AND l.target_url LIKE ?
                """,
                (f"%{target_website}%",),
            ).fetchall()
            tier1 = [dict(r) for r in tier1_rows]
            tier1_ids = [r["source_content_id"] for r in tier1]

            tier2: list[dict[str, Any]] = []
            if tier1_ids:
                placeholders = ",".join("?" for _ in tier1_ids)
                tier2_rows = conn.execute(
                    f"""
                    SELECT l.*, c.content_type AS source_type, c.title AS source_title,
                           c.url AS source_url, c.permalink AS source_permalink
                    FROM content_links l
                    JOIN contents c ON c.id = l.source_content_id
                    WHERE l.target_content_id IN ({placeholders})
                      AND l.relation_type IN ('POST_TO_POST', 'POST_TO_COMMENT', 'COMMENT_TO_POST', 'COMMENT_TO_COMMENT')
                    """,
                    tier1_ids,
                ).fetchall()
                tier2 = [dict(r) for r in tier2_rows]

        return {"target_website": target_website, "tier1": tier1, "tier2": tier2}
