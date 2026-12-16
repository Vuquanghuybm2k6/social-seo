"""Link health, existence, and rel-attribute monitor."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import requests
from bs4 import BeautifulSoup

from apps.common import DEFAULT_UA
from apps.link_manager.db import get_connection


class LinkMonitor:
    """Verify whether published URLs and backlinks remain active and inspect rel attributes."""

    def __init__(self, db_path: Path | str | None = None, timeout: int = 10) -> None:
        self.db_path = db_path
        self.timeout = timeout

    def check_url(self, url: str, target_href: str | None = None) -> dict[str, Any]:
        try:
            resp = requests.get(
                url,
                headers={"User-Agent": DEFAULT_UA},
                timeout=self.timeout,
                allow_redirects=True,
            )
            exists = resp.status_code < 400
            rel_attrs: list[str] = []
            if exists and target_href:
                soup = BeautifulSoup(resp.text, "lxml")
                for a in soup.find_all("a", href=True):
                    if target_href in a["href"]:
                        rel = a.get("rel") or []
                        if isinstance(rel, str):
                            rel = rel.split()
                        rel_attrs.extend(rel)
            return {
                "url": url,
                "status_code": resp.status_code,
                "final_url": resp.url,
                "exists": exists,
                "redirected": resp.url.rstrip("/") != url.rstrip("/"),
                "link_rel": ",".join(sorted(set(rel_attrs))),
            }
        except requests.RequestException as exc:
            return {
                "url": url,
                "status_code": None,
                "final_url": None,
                "exists": False,
                "redirected": False,
                "link_rel": "",
                "error": str(exc),
            }

    def verify_link(self, link_id: int) -> dict[str, Any]:
        with get_connection(self.db_path) as conn:
            row = conn.execute(
                """
                SELECT l.*, c.url AS source_url, c.permalink AS source_permalink
                FROM content_links l
                JOIN contents c ON c.id = l.source_content_id
                WHERE l.id = ?
                """,
                (link_id,),
            ).fetchone()
            if not row:
                raise ValueError(f"Link id {link_id} not found")
            link = dict(row)
            source_url = link.get("source_permalink") or link.get("source_url") or ""
            check = self.check_url(source_url, target_href=link["target_url"]) if source_url else {"exists": False, "link_rel": ""}
            verify_status = "verified" if check["exists"] else "broken"
            active_status = "active" if check["exists"] else "deleted"
            conn.execute(
                "UPDATE content_links SET verify_status = ?, active_status = ?, link_rel = ? WHERE id = ?",
                (verify_status, active_status, check.get("link_rel", ""), link_id),
            )
        return {"link_id": link_id, "verify_status": verify_status, "active_status": active_status, "check": check}
