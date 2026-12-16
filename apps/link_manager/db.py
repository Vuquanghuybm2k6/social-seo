"""SQLite database initialization and connection helper for Content Registry & Link Management."""

from __future__ import annotations

from contextlib import contextmanager
import os
import sqlite3
from pathlib import Path
from typing import Iterator

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "forum_links.db"

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS contents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content_type TEXT NOT NULL CHECK (content_type IN ('Post', 'Comment')),
    platform TEXT NOT NULL,
    community TEXT DEFAULT '',
    account TEXT DEFAULT '',
    parent_id INTEGER REFERENCES contents(id) ON DELETE SET NULL,
    title TEXT DEFAULT '',
    content TEXT NOT NULL,
    topic TEXT DEFAULT '',
    url TEXT DEFAULT '',
    permalink TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    published_at TEXT DEFAULT '',
    publish_status TEXT DEFAULT 'published',
    existence_status TEXT DEFAULT 'active',
    moderation_status TEXT DEFAULT 'approved'
);

CREATE TABLE IF NOT EXISTS content_links (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_content_id INTEGER NOT NULL REFERENCES contents(id) ON DELETE CASCADE,
    target_content_id INTEGER REFERENCES contents(id) ON DELETE SET NULL,
    relation_type TEXT NOT NULL CHECK (relation_type IN (
        'POST_TO_WEBSITE',
        'COMMENT_TO_WEBSITE',
        'POST_TO_POST',
        'POST_TO_COMMENT',
        'COMMENT_TO_POST',
        'COMMENT_TO_COMMENT',
        'PUBLISHED_ON',
        'AUTHORED_BY',
        'COMMENT_ON'
    )),
    target_url TEXT NOT NULL,
    source_platform TEXT NOT NULL,
    target_platform TEXT NOT NULL,
    created_at TEXT NOT NULL,
    verify_status TEXT DEFAULT 'unverified',
    active_status TEXT DEFAULT 'active',
    link_rel TEXT DEFAULT ''
);
"""


def get_db_path(db_path: Path | str | None = None) -> Path:
    if db_path is not None:
        return Path(db_path)
    env_path = os.getenv("FORUM_DB_PATH")
    return Path(env_path) if env_path else DEFAULT_DB_PATH


@contextmanager
def get_connection(db_path: Path | str | None = None) -> Iterator[sqlite3.Connection]:
    path = get_db_path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(SCHEMA_SQL)
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()
