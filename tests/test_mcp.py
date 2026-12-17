import os
import threading
import unittest
from http.server import HTTPServer
from unittest.mock import patch

import requests

from api.index import APPS, MCP_TOOLS, VERSIONS, execute_tool, handle_rpc, handler


class TestMCP(unittest.TestCase):
    def test_discovery(self):
        self.assertEqual(len(MCP_TOOLS), 6)
        apps = execute_tool("forum_list_posts", {"mode": "list_apps"})
        self.assertEqual(apps["apps_count"], 56)
        for tool in MCP_TOOLS[:4]:
            self.assertEqual(tool["inputSchema"]["properties"]["app"]["enum"], apps["apps"])

    @patch("apps.common.BaseForumClient.load_cookies", return_value=False)
    def test_all_signatures(self, _load):
        for app, cls in APPS.items():
            with self.subTest(app=app):
                info = execute_tool("forum_list_posts", dict(app=app, mode="capabilities"))
                self.assertEqual(set(info["tools"]), {t["name"] for t in MCP_TOOLS[:4]})
                args = dict(app=app, cookies=[dict(name="test", value="mock")], target="42", title="Title", message="Body")
                for method in ("list_posts", "get_post", "comment", "create_post"):
                    with patch.object(cls, method, autospec=True, return_value=[]) as call:
                        execute_tool("forum_" + method, args)
                        call.assert_called_once()
                        if method == "create_post":
                            positional = call.call_args.args[1:]
                            if app in ("hackernews", "viblo"):
                                self.assertEqual(positional, ("Title", "Body"))
                            elif "category" in call.call_args.kwargs:
                                self.assertEqual(call.call_args.kwargs["category"], 42)
                            else:
                                self.assertEqual(positional, ("42", "Title", "Body"))

    def test_viblo_draft(self):
        with (
            patch.object(APPS["viblo"], "create_post", autospec=True) as call,
            patch.object(APPS["viblo"], "load_cookies"),
        ):
            execute_tool("forum_create_post", dict(app="viblo", cookies=[dict(name="test", value="mock")], title="Title", message="Body",
                                                   publish=False, tags=["python"], category_id=3))
            self.assertEqual(call.call_args.kwargs, dict(publish=False, tags=["python"], category_id=3))

    def test_protocol(self):
        for version in (*VERSIONS, "unknown"):
            r = handle_rpc(dict(id=1, method="initialize", params=dict(protocolVersion=version)))
            self.assertEqual(r["result"]["protocolVersion"], version if version in VERSIONS else VERSIONS[0])
        self.assertEqual(handle_rpc(dict(id=0, method="ping"))["result"], {})
        self.assertIsNone(handle_rpc(dict(method="notifications/initialized")))

    @patch.dict(os.environ, MCP_ALLOWED_ORIGINS="https://client.example")
    def test_http(self):
        with HTTPServer(("127.0.0.1", 0), handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                url = f"http://127.0.0.1:{server.server_port}/mcp"
                for origin in ("https://redai.vn", "https://app.redai.vn", "https://a.b.redai.vn"):
                    with self.subTest(origin=origin):
                        preflight = {"Origin": origin, "Access-Control-Request-Method": "POST",
                                     "Access-Control-Request-Headers": "content-type,mcp-protocol-version"}
                        r = requests.options(url, headers=preflight, timeout=3)
                        self.assertEqual(r.status_code, 204)
                        self.assertEqual(r.headers["Access-Control-Allow-Origin"], origin)
                        r = requests.post(url, headers={"Origin": origin},
                                          json=dict(jsonrpc="2.0", method="tools/list", id=1), timeout=3)
                        self.assertEqual(r.headers["Access-Control-Allow-Origin"], origin)
                        self.assertEqual(r.json()["result"]["tools"], MCP_TOOLS)
                for origin in ("http://redai.vn", "https://notredai.vn", "https://redai.vn.example",
                               "https://redai.vn@other.example", "https://redai.vn:8080"):
                    with self.subTest(origin=origin):
                        r = requests.options(url, headers={"Origin": origin}, timeout=3)
                        self.assertEqual(r.status_code, 403)
                        self.assertNotIn("Access-Control-Allow-Origin", r.headers)
                headers = {"Origin": "https://client.example"}
                r = requests.options(url, headers=headers, timeout=3)
                self.assertEqual(r.status_code, 204)
                self.assertEqual(r.headers["Access-Control-Allow-Origin"], headers["Origin"])
                self.assertEqual(requests.options(url, headers={"Origin": "https://other.example"}, timeout=3).status_code, 403)
                self.assertEqual(requests.get(url, headers={"Accept": "text/event-stream"}, timeout=3).status_code, 405)
                r = requests.post(url, json=dict(jsonrpc="2.0", method="tools/list", id=1), headers=headers, timeout=3)
                self.assertEqual(r.json()["result"]["tools"], MCP_TOOLS)
                self.assertEqual(r.headers["Access-Control-Allow-Origin"], headers["Origin"])
            finally:
                server.shutdown()
                thread.join()
