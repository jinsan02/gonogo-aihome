"""Mock Hold LLM backends. Their answers are scripted, never a live model.

With a synchronous spawn and a VirtualClock, ``delay_s`` moves virtual time
forward so the 2.5 s deadline can be tested deterministically.
"""

from __future__ import annotations

from collections.abc import Callable

from agent.backend import BackendError, RawAnswer
from agent.contracts import HoldRequest

from .clock import VirtualClock


class ScriptedLlmBackend:
    model_id = "mock-scripted"

    def __init__(
        self,
        clock: VirtualClock,
        answer: str | Callable[[HoldRequest], str] = '{"action": "wait", "reason": "반복 여부를 더 지켜봅니다."}',
        *,
        delay_s: float = 0.8,
        fail: bool = False,
    ) -> None:
        self._clock = clock
        self.answer = answer
        self.delay_s = delay_s
        self.fail = fail
        self.requests: list[HoldRequest] = []

    def complete(self, request: HoldRequest, timeout_s: float) -> RawAnswer:
        self.requests.append(request)
        self._clock.advance(self.delay_s)
        if self.fail:
            raise BackendError("mock_failure")
        text = self.answer(request) if callable(self.answer) else self.answer
        return RawAnswer(text, self.model_id)


class DeferredSpawn:
    """Collect jobs and run them when the test says so (simulates slow LLM)."""

    def __init__(self) -> None:
        self.jobs: list[Callable[[], None]] = []

    def __call__(self, job: Callable[[], None]) -> None:
        self.jobs.append(job)

    def run_all(self) -> None:
        jobs, self.jobs = self.jobs, []
        for job in jobs:
            job()


def run_now(job: Callable[[], None]) -> None:
    job()
