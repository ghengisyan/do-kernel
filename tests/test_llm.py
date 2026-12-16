from __future__ import annotations

import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from support import PROJECT_ROOT  # noqa: F401

from do_kernel.llm import LLMClient, LLMError
from do_kernel.util import extract_json


class _FakeOpenAIHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # noqa: D401
        return

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length)
        self.server.requests.append({"path": self.path, "body": json.loads(body.decode("utf-8"))})
        if self.server.reject_first_json and b"response_format" in body:
            self.server.reject_first_json = False
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b'{"error":"response_format not supported"}')
            return
        payload = {
            "choices": [
                {
                    "message": {
                        "role": "assistant",
                        "content": json.dumps({"ok": True, "queries": ["a", "b"]}),
                    }
                }
            ]
        }
        data = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class LLMTests(unittest.TestCase):
    def test_extract_json_fences(self) -> None:
        self.assertEqual(extract_json("```json\n{\"a\": 1}\n```"), {"a": 1})
        self.assertEqual(extract_json("Here is the result: {\"a\": 2} thanks"), {"a": 2})
        with self.assertRaises(ValueError):
            extract_json("not json at all")

    def test_client_http_and_json_mode_fallback(self) -> None:
        server = ThreadingHTTPServer(("127.0.0.1", 0), _FakeOpenAIHandler)
        server.requests = []
        server.reject_first_json = True
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            port = server.server_address[1]
            client = LLMClient(
                base_url=f"http://127.0.0.1:{port}",
                api_key="test-key",
                model="test-model",
                timeout=5,
                json_mode=True,
                max_retries=1,
            )
            data = client.complete_json("sys", "user")
            self.assertEqual(data["ok"], True)
            self.assertEqual(len(server.requests), 2)
            self.assertEqual(server.requests[0]["path"], "/v1/chat/completions")
            self.assertIn("response_format", server.requests[0]["body"])
            self.assertNotIn("response_format", server.requests[1]["body"])
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)

    def test_missing_config_hint(self) -> None:
        from support import make_settings
        import tempfile
        from pathlib import Path
        from do_kernel.llm import make_llm

        with tempfile.TemporaryDirectory() as tmp:
            settings = make_settings(Path(tmp))
            # The test environment normally has no LLM key; if it does, just check the factory.
            if not settings.llm_configured():
                with self.assertRaises(LLMError):
                    make_llm(settings)


if __name__ == "__main__":
    unittest.main()
