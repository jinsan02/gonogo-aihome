"""Start the hub loop and the dashboard.

    python -m rpi5.app.serve --mock                 # laptop rehearsal with the mock room
    python -m rpi5.app.serve --mock --host 0.0.0.0  # reachable from another device on the LAN

Open ``http://<host>:<port>/`` for the presenter screen and the printed
``/operator#t=...`` link for the operator screen. The token stays in the URL
fragment, which browsers never send to the server.

Live mode (MQTT + chip-tool on the Pi) is wired in a later step.
"""

from __future__ import annotations

import argparse
import os
import secrets
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for path in (ROOT / "src", ROOT):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from rpi5.app import simulate  # noqa: E402
from rpi5.app.runtime import EventBus, HubLoop  # noqa: E402
from rpi5.dashboard.server import make_server  # noqa: E402


def mock_handlers(hub, room) -> dict:
    def scene(args):
        room.scene(str(args["scene"]))
        return {"scene": hub.scene}

    def release_a(_args):
        return {"released": hub.release_a()}

    def ai(args):
        return {"ai_enabled": hub.set_ai_enabled(bool(args.get("enabled")))}

    def mock_local(args):
        command = str(args.get("command", "OFF"))
        if command not in ("ON", "OFF"):
            raise ValueError("command must be ON or OFF")
        room.press_local(command)
        return {}

    def mock_lie_down(_args):
        room.lie_down()
        return {}

    def mock_stand_up(_args):
        room.stand_up()
        return {}

    return {
        "scene": scene, "release_a": release_a, "ai": ai, "mock_local": mock_local,
        "mock_lie_down": mock_lie_down, "mock_stand_up": mock_stand_up,
    }


def build_mock_loop(db_path: str, *, ai: bool = True, llm: bool = True, llm_delay_s: float = 0.8):
    clock, recorder, hub, room = simulate.build(db_path, ai=ai, llm=llm, llm_delay_s=llm_delay_s)
    bus = EventBus()
    step_s = room.step_s
    loop = HubLoop(hub, bus, handlers=mock_handlers(hub, room),
                   step=lambda _dt: room.run_for(step_s), tick_s=step_s)
    return loop, bus, recorder, room


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Go/No-Go hub dashboard")
    parser.add_argument("--mock", action="store_true", help="run the mock room (required for now)")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8081)
    parser.add_argument("--no-ai", action="store_true")
    parser.add_argument("--no-llm", action="store_true")
    parser.add_argument("--llm-delay", type=float, default=0.8)
    args = parser.parse_args(argv)
    if not args.mock:
        parser.error("live mode is not wired yet; use --mock")

    token = os.environ.get("GONOGO_OPERATOR_TOKEN") or secrets.token_urlsafe(16)
    scratch = ROOT / "tmp"
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch) as tmp:
        loop, bus, recorder, _room = build_mock_loop(
            str(Path(tmp) / "serve.sqlite3"), ai=not args.no_ai, llm=not args.no_llm,
            llm_delay_s=args.llm_delay)
        server = make_server(loop, bus, host=args.host, port=args.port,
                             operator_token=token, mock_controls=True)
        threading.Thread(target=server.serve_forever, name="dashboard", daemon=True).start()
        shown = "localhost" if args.host in ("127.0.0.1", "0.0.0.0") else args.host
        print(f"MOCK hub running. Presenter: http://{shown}:{args.port}/")
        print(f"Operator:  http://{shown}:{args.port}/operator#t={token}")
        try:
            loop.run()
        except KeyboardInterrupt:
            pass
        finally:
            loop.stop()
            server.shutdown()
            server.server_close()
            recorder.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
