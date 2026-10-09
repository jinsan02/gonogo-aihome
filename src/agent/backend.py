"""Small LLM backends for Hold. No model is downloaded or started here.

``LlamaServerBackend`` talks to an already-running local llama.cpp server
(OpenAI-compatible ``/v1/chat/completions``) with stdlib ``urllib`` and
llama.cpp's JSON-schema constrained output. Tested on a laptop against
llama.cpp b11172 with LFM2.5-1.2B (not yet on the Pi). Endpoint must be loopback.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Protocol
from urllib.parse import urlparse

from .contracts import HoldRequest
from .prompt import answer_schema, build_messages


@dataclass(frozen=True)
class RawAnswer:
    text: str
    model_id: str | None


class HoldBackend(Protocol):
    model_id: str

    def complete(self, request: HoldRequest, timeout_s: float) -> RawAnswer: ...


class BackendError(RuntimeError):
    pass


class LlamaServerBackend:
    def __init__(self, endpoint: str = "http://127.0.0.1:8080", *, model_id: str = "unconfigured",
                 max_tokens: int = 32) -> None:
        parsed = urlparse(endpoint)
        if parsed.scheme != "http" or parsed.hostname not in ("127.0.0.1", "localhost", "::1"):
            raise ValueError("Hold LLM endpoint must be a local loopback http server")
        self._url = endpoint.rstrip("/") + "/v1/chat/completions"
        self.model_id = model_id
        self._max_tokens = max_tokens

    def build_body(self, request: HoldRequest) -> dict:
        return {
            "messages": build_messages(request),
            "temperature": 0,
            "max_tokens": self._max_tokens,
            "response_format": {"type": "json_object", "schema": answer_schema(request)},
        }

    def complete(self, request: HoldRequest, timeout_s: float) -> RawAnswer:
        data = json.dumps(self.build_body(request)).encode("utf-8")
        http = urllib.request.Request(
            self._url, data=data, headers={"Content-Type": "application/json"}, method="POST"
        )
        try:
            with urllib.request.urlopen(http, timeout=max(0.05, timeout_s)) as response:
                document = json.loads(response.read(65536).decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
            raise BackendError(exc.__class__.__name__) from exc
        try:
            text = document["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise BackendError("unexpected_response_shape") from exc
        return RawAnswer(str(text), document.get("model") or self.model_id)
