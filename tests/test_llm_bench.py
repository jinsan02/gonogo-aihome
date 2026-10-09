"""LLM bench + llama.cpp backend over real loopback HTTP with a fake server.

The fake server imitates llama-server's OpenAI-compatible response shape.
No model runs; the numbers are not measurements.
"""

from __future__ import annotations

import json
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "rpi5"))

import llm_bench  # noqa: E402
from agent import BackendError, LlamaServerBackend  # noqa: E402


def fake_server(answer: str, status: int = 200):
    seen: list[dict] = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            return

        def do_POST(self):  # noqa: N802
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.append(body)
            payload = json.dumps({"model": "fake-model",
                                  "choices": [{"message": {"content": answer}}]}).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, seen


class LlmBenchTests(unittest.TestCase):
    def test_bench_over_http_reports_valid_answers(self) -> None:
        server, seen = fake_server('{"action": "wait", "reason": "반복을 더 지켜봅니다."}')
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        backend = LlamaServerBackend(f"http://127.0.0.1:{server.server_address[1]}", model_id="fake")
        result = llm_bench.run_bench(backend, runs=4)
        self.assertEqual(result["statuses"], {"accepted": 4})
        self.assertEqual(result["actions"], {"wait": 4})
        self.assertEqual(result["within_hold_deadline"], "4/4")
        body = seen[0]
        self.assertEqual(body["response_format"]["schema"]["properties"]["action"]["enum"],
                         ["ignore", "notify", "wait"])
        self.assertTrue(body["cache_prompt"])
        self.assertEqual(body["messages"][0]["content"], seen[1]["messages"][0]["content"])

    def test_disallowed_answer_is_counted_invalid(self) -> None:
        server, _ = fake_server('{"action": "pause", "reason": "정지"}')
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        backend = LlamaServerBackend(f"http://127.0.0.1:{server.server_address[1]}", model_id="fake")
        result = llm_bench.run_bench(backend, runs=2)
        self.assertEqual(result["statuses"], {"invalid": 2})

    def test_server_errors_become_backend_errors(self) -> None:
        server, _ = fake_server("x", status=500)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        backend = LlamaServerBackend(f"http://127.0.0.1:{server.server_address[1]}")
        with self.assertRaises(BackendError):
            backend.complete(llm_bench.make_request(llm_bench.CASES["long_gap_no_local"], 0.0), 1.0)
        unreachable = LlamaServerBackend("http://127.0.0.1:9")
        with self.assertRaises(BackendError):
            unreachable.complete(llm_bench.make_request(llm_bench.CASES["long_gap_no_local"], 0.0), 0.5)


if __name__ == "__main__":
    unittest.main()
