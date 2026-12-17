import json
import unittest
from unittest.mock import patch

import requests
from bs4 import BeautifulSoup

from api.index import APPS, handle_rpc


def response(body, status=200, url="https://example.org/"):
    res = requests.Response()
    res.status_code = status
    res.url = url
    res._content = body.encode()
    return res


class DiagnosticTests(unittest.TestCase):
    def setUp(self):
        self.post = self.enterContext(patch("requests.Session.post"))
        self.enterContext(patch("requests.Session.get", side_effect=AssertionError("Unexpected GET")))
        self.enterContext(patch("apps.common.BaseForumClient.load_cookies", return_value=False))
        self.args = dict(message="PRIVATE_MESSAGE", cookies=[dict(name="test", value="PRIVATE_COOKIE")])

    def rpc(self, tool, **arguments):
        params = dict(name=tool, arguments={**self.args, **arguments})
        return handle_rpc(dict(jsonrpc="2.0", id=1, method="tools/call", params=params))["result"]

    def failure(self, tool, **arguments):
        with self.assertLogs("forum.mcp", "WARNING") as logs:
            result = self.rpc(tool, **arguments)
        self.assertTrue(result["isError"])
        detail = json.loads(result["content"][0]["text"])
        self.assertIn(detail["trace_id"], logs.output[0])
        self.assertNotIn("PRIVATE", str(logs.output) + str(result))
        self.assertFalse(detail["automaticRetry"])
        return detail

    def test_no_session_for_all_apps(self):
        for name in APPS:
            with self.subTest(app=name):
                err = self.failure("forum_comment", app=name, target="123", cookies=[])
                self.assertEqual((err["code"], err["effect"]), ("AUTH_REQUIRED", "not_sent"))
        self.post.assert_not_called()

    def test_validation(self):
        err = self.failure("forum_comment", app="tinhte")
        self.assertEqual(err["code"], "INVALID_ARGUMENTS")
        err = self.failure("forum_create_post", app="tinhte", title="test", target="not-an-id")
        self.assertEqual(err["code"], "INVALID_TARGET")
        self.post.assert_not_called()

    def test_tinhte_preparation(self):
        with patch.object(APPS["tinhte"], "get_soup", return_value=BeautifulSoup("", "html.parser")):
            err = self.failure("forum_comment", app="tinhte", target="123")
        self.assertEqual((err["stage"], err["code"]), ("prepare", "FORM_TOKEN_MISSING"))
        self.post.assert_not_called()

    def test_tinhte_post_results(self):
        form = BeautifulSoup('<input name="_xfToken" value="PRIVATE_FORM">', "html.parser")
        with patch.object(APPS["tinhte"], "get_soup", return_value=form):
            for res, code in [
                (response("PRIVATE", url="https://tinhte.vn/login/"), "AUTH_REQUIRED"),
                (response('{"_redirectTarget":"/login/"}'), "AUTH_REQUIRED"),
                (response("<html>PRIVATE</html>"), "UNCONFIRMED_RESPONSE"),
                (response('{"errors":["PRIVATE"]}'), "UPSTREAM_REJECTED"),
                (response("PRIVATE", 401), "AUTH_REQUIRED"),
                (response("PRIVATE", 403), "ACCESS_DENIED"),
                (requests.Timeout("PRIVATE"), "TIMEOUT"),
            ]:
                self.post.side_effect = [res]
                err = self.failure("forum_comment", app="tinhte", target="123")
                self.assertEqual((err["stage"], err["code"], err["effect"]), ("comment", code, "unknown"))
            self.post.side_effect = [response('{"status":"ok"}')]
            self.assertFalse(self.rpc("forum_comment", app="tinhte", target="123").get("isError"))

    def test_viblo_partial_success(self):
        self.post.side_effect = [response('{"data":{"slug":"demo"}}'), response("PRIVATE", 403)]
        err = self.failure("forum_create_post", app="viblo", title="PRIVATE_TITLE")
        self.assertTrue(err["created"])
        self.assertEqual((err["stage"], err["http_status"]), ("publish", 403))
        self.assertEqual(self.post.call_count, 2)

    def test_verification_stops_without_retry(self):
        challenge = response("PRIVATE", 403)
        challenge.headers["cf-mitigated"] = "challenge"
        rejection = response('{"error":{"code":"CAPTCHA_REQUIRED","details":"PRIVATE"}}', 422)
        rejection.headers["Content-Type"] = "application/json; charset=utf-8"
        for res in (challenge, rejection):
            with self.subTest(status=res.status_code):
                self.post.reset_mock()
                self.post.side_effect = [res]
                err = self.failure("forum_create_post", app="viblo", title="PRIVATE_TITLE")
                self.assertEqual(err["code"], "CAPTCHA_REQUIRED")
                self.assertEqual(err["http_status"], res.status_code)
                self.assertEqual(err["effect"], "unknown")
                self.post.assert_called_once()

    def test_viblo_create_without_confirmation(self):
        self.post.side_effect = [response('{"message":"PRIVATE"}')]
        err = self.failure("forum_create_post", app="viblo", title="PRIVATE_TITLE")
        self.assertEqual((err["stage"], err["code"]), ("create", "UNCONFIRMED_RESPONSE"))
        self.post.assert_called_once()
