"""Shared XenForo 2 client base for VOZ and VN-Zoom."""

from __future__ import annotations

from typing import Any
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from apps.common import BaseForumClient, ForumClientError


class XenForoClient(BaseForumClient):
    """Reusable XenForo 2.x client supporting login, listing, reading, and replying."""

    def login(self, username: str, password: str) -> dict[str, Any]:
        login_url = self.abs_url("/login/")
        soup = self.get_soup(login_url)
        token_el = soup.find("input", {"name": "_xfToken"})
        if not token_el:
            raise ForumClientError(f"{self.app_name}: _xfToken not found on {login_url}")

        resp = self.session.post(
            self.abs_url("/login/login"),
            data={
                "_xfToken": token_el["value"],
                "login": username,
                "password": password,
                "remember": "1",
                "_xfRedirect": self.abs_url("/"),
            },
            headers={
                "Referer": login_url,
                "Origin": self.base_url,
            },
            timeout=self.timeout,
            allow_redirects=True,
        )
        if resp.status_code == 403:
            raise ForumClientError(
                f"{self.app_name}: Login POST returned HTTP 403 (anti-bot/WAF). "
                f"Export browser cookies to {self.cookie_file} and use --cookies."
            )
        resp.raise_for_status()

        soup_after = BeautifulSoup(resp.text, "lxml")
        if not self.is_logged_in(soup_after):
            err = soup_after.find(class_="blockMessage--error")
            msg = err.get_text(" ", strip=True) if err else "Unknown login error"
            raise ForumClientError(f"{self.app_name}: Login failed: {msg}")

        self.save_cookies()
        return {"app": self.app_name, "logged_in": True, "url": resp.url}

    @staticmethod
    def is_logged_in(soup: BeautifulSoup) -> bool:
        html_el = soup.find("html")
        return bool(html_el and html_el.get("data-logged-in") == "true")

    def list_posts(self, page: int = 1, forum_path: str = "whats-new/posts/") -> list[dict[str, Any]]:
        url = self.abs_url(forum_path)
        if page > 1:
            sep = "&" if "?" in url else "?"
            url = f"{url}{sep}page={page}"
        soup = self.get_soup(url)
        items: list[dict[str, Any]] = []
        for row in soup.select(".structItem--thread"):
            title_el = row.select_one(".structItem-title a[href*='/t/'], .structItem-title a[href*='/threads/']")
            if not title_el:
                # Fallback to last link in title container
                links = row.select(".structItem-title a")
                title_el = links[-1] if links else None
            if not title_el:
                continue
            author_el = row.select_one(".structItem-minor .username")
            time_el = row.select_one("time.u-dt")
            items.append(
                {
                    "title": title_el.get_text(strip=True),
                    "url": self.abs_url(title_el.get("href", "")),
                    "author": author_el.get_text(strip=True) if author_el else None,
                    "created_at": time_el.get("datetime") if time_el else None,
                }
            )
        return items

    def get_post(self, thread_url: str, page: int = 1) -> dict[str, Any]:
        full_url = thread_url if thread_url.startswith("http") else self.abs_url(thread_url)
        if page > 1:
            full_url = urljoin(full_url.rstrip("/") + "/", f"page-{page}")
        soup = self.get_soup(full_url)

        title_el = soup.select_one("h1.p-title-value, h1.header-title, h1")
        xf_token_el = soup.find("input", {"name": "_xfToken"})
        posts: list[dict[str, Any]] = []
        for article in soup.select("article.message--post"):
            author = article.get("data-author")
            post_id = article.get("data-content")
            body_el = article.select_one(".message-body .bbWrapper")
            time_el = article.select_one("time.u-dt")
            posts.append(
                {
                    "post_id": post_id,
                    "author": author,
                    "created_at": time_el.get("datetime") if time_el else None,
                    "content": body_el.get_text("\n", strip=True) if body_el else "",
                }
            )
        if not posts:
            # Fallback for XenForo/VN-Z article/portal pages
            article_body = soup.select_one(".bbWrapper, .article-content, .message-content")
            if article_body:
                posts.append(
                    {
                        "post_id": None,
                        "author": None,
                        "created_at": None,
                        "content": article_body.get_text("\n", strip=True),
                    }
                )

        return {
            "app": self.app_name,
            "url": full_url,
            "title": title_el.get_text(" ", strip=True) if title_el else None,
            "logged_in": self.is_logged_in(soup),
            "can_reply": bool(soup.select_one("form[action*='add-reply']")),
            "_xfToken": xf_token_el["value"] if xf_token_el else None,
            "posts": posts,
        }

    def comment(self, thread_url: str, message: str) -> dict[str, Any]:
        full_url = thread_url if thread_url.startswith("http") else self.abs_url(thread_url)
        soup = self.get_soup(full_url)
        if not self.is_logged_in(soup):
            raise ForumClientError(f"{self.app_name}: Not logged in. Run login or load cookies first.")

        form = soup.select_one("form[action*='add-reply']")
        if not form:
            raise ForumClientError(f"{self.app_name}: Reply form not found on {full_url}")

        token_el = form.find("input", {"name": "_xfToken"}) or soup.find("input", {"name": "_xfToken"})
        if not token_el:
            raise ForumClientError(f"{self.app_name}: _xfToken not found for reply")

        action_url = self.abs_url(form.get("action", ""))
        resp = self.session.post(
            action_url,
            data={
                "_xfToken": token_el["value"],
                "message_html": f"<p>{message}</p>",
                "message": message,
                "_xfResponseType": "json",
            },
            headers={
                "Referer": full_url,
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
        return {"app": self.app_name, "action": "comment", "thread_url": full_url, "response": payload}

    def create_post(self, forum_path: str, title: str, message: str) -> dict[str, Any]:
        post_thread_url = self.abs_url(forum_path.rstrip("/") + "/post-thread")
        resp_get = self.session.get(post_thread_url, timeout=self.timeout)
        if resp_get.status_code == 403:
            raise ForumClientError(
                f"{self.app_name}: No permission to create thread at {post_thread_url} (HTTP 403). "
                "Account may need verification or a different forum node."
            )
        resp_get.raise_for_status()
        soup = BeautifulSoup(resp_get.text, "lxml")
        if not self.is_logged_in(soup):
            raise ForumClientError(f"{self.app_name}: Not logged in. Run login or load cookies first.")

        form = soup.select_one("form[action*='post-thread']")
        if not form:
            raise ForumClientError(f"{self.app_name}: post-thread form not found at {post_thread_url}")
        token_el = form.find("input", {"name": "_xfToken"}) or soup.find("input", {"name": "_xfToken"})
        if not token_el:
            raise ForumClientError(f"{self.app_name}: _xfToken not found for create_post")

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
                "Referer": post_thread_url,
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
        return {"app": self.app_name, "action": "create_post", "forum": forum_path, "response": payload}
