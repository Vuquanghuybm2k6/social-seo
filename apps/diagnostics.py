"""Safe failure reporting shared by HTTP and stdio. Never log request bodies."""

import json
import logging
from contextvars import ContextVar
from urllib.parse import urlsplit
from uuid import uuid4

import requests

from apps.common import ForumClientError

stage = ContextVar("forum_stage", default="validate")
logger = logging.getLogger("forum.mcp")


class ToolFailure(ForumClientError):
    """Only use fixed, non-sensitive codes here."""


SAFE_CODES = frozenset({
    "AUTH_REQUIRED", "FORM_MISSING", "FORM_TOKEN_MISSING", "INVALID_TARGET",
    "INVALID_ARGUMENTS", "INVALID_APP", "UNCONFIRMED_RESPONSE", "UPSTREAM_REJECTED",
    "CAPTCHA_REQUIRED",
})


class CaptchaRequired(ToolFailure):
    def __init__(self, status):
        super().__init__("CAPTCHA_REQUIRED")
        self.status = status


def _check_verification(response):
    if response.headers.get("cf-mitigated", "").lower() == "challenge":
        raise CaptchaRequired(response.status_code)
    if not response.headers.get("Content-Type", "").lower().startswith("application/json"):
        return
    try:
        data = response.json()
    except ValueError:
        return
    if not isinstance(data, dict):
        return
    error = data.get("error")
    if isinstance(error, dict):
        error = error.get("code")
    if (data.get("captcha_required") is True or data.get("captchaRequired") is True
            or any(isinstance(code, str) and code.lower() in ("captcha_required", "captcha_failed")
                   for code in (data.get("code"), error))):
        raise CaptchaRequired(response.status_code)


def _check_destination(url):
    if isinstance(url, str):
        parts = urlsplit(url).path.lower().split("/")
        if any(p in {"login", "signin", "sign-in"} for p in parts):
            raise ToolFailure("AUTH_REQUIRED")


def check_login_redirect(response, **kwargs):
    _check_verification(response)
    _check_destination(response.url)
    _check_destination(response.headers.get("Location"))
    return response


def write_json(response):
    check_login_redirect(response)
    response.raise_for_status()
    try:
        data = response.json()
    except ValueError:
        raise ToolFailure("UNCONFIRMED_RESPONSE") from None
    if not isinstance(data, dict) or not data:
        raise ToolFailure("UNCONFIRMED_RESPONSE")
    for key in ("_redirectTarget", "redirect", "redirect_url", "url"):
        _check_destination(data.get(key))
    if (data.get("error") or data.get("errors") or data.get("success") is False
            or data.get("ok") is False or data.get("status") in ("error", "failed", "fail")
            or data.get("_redirectStatus") == "error"):
        raise ToolFailure("UPSTREAM_REJECTED")
    return data


def failure_report(exc, tool, app):
    # Inputs tool/app must already be selected from the server registry.
    status = None
    if isinstance(exc, CaptchaRequired):
        code = "CAPTCHA_REQUIRED"
        status = exc.status
    elif isinstance(exc, ToolFailure) and str(exc) in SAFE_CODES:
        code = str(exc)
    elif isinstance(exc, requests.HTTPError) and exc.response is not None:
        status = exc.response.status_code
        code = {401: "AUTH_REQUIRED", 403: "ACCESS_DENIED", 404: "NOT_FOUND",
                419: "SESSION_EXPIRED", 422: "UPSTREAM_VALIDATION",
                429: "RATE_LIMITED"}.get(status, "UPSTREAM_HTTP_ERROR")
    elif isinstance(exc, requests.Timeout):
        code = "TIMEOUT"
    elif isinstance(exc, requests.exceptions.JSONDecodeError):
        code = "UNCONFIRMED_RESPONSE"
    elif isinstance(exc, requests.RequestException):
        code = "NETWORK_ERROR"
    elif stage.get() == "validate" and isinstance(exc, (KeyError, TypeError, ValueError)):
        code = "INVALID_ARGUMENTS"
    else:
        code = "EXECUTION_FAILED"

    report = {"trace_id": uuid4().hex, "tool": tool, "app": app, "stage": stage.get(),
              "code": code, "http_status": status}
    if tool in ("forum_comment", "forum_create_post"):
        report["effect"] = "not_sent" if stage.get() in ("validate", "prepare") else "unknown"
        report["automaticRetry"] = False
        if stage.get() == "publish":
            report["created"] = True
            report["hint"] = "Check drafts and published posts before any retry."
        elif report["effect"] == "unknown":
            report["hint"] = "Check the forum before any retry."
    if code == "CAPTCHA_REQUIRED":
        report["hint"] = ("Complete verification on the forum directly. "
                          + report.get("hint", "Do not retry automatically."))
    logger.warning("mcp_failure %s", json.dumps(report))
    return report
