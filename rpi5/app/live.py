"""Live hub assembly from ``hub.toml``: MQTT in, chip-tool out, optional nRF/LLM.

Not yet run on the Pi. Every external process or device is created through
an injectable factory so the whole assembly is testable on a laptop.

Light view: with ``matter.light_view = "subscription"`` each automation sees
the light only through its own Controller's OnOff subscription (one
``chip-tool interactive`` session per Controller). ``"trace"`` is the interim
fallback (latest Trace ``post_state``) and is disclosed in the event log.
"""

from __future__ import annotations

import queue
import subprocess
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from agent import HoldService, LlamaServerBackend
from matter.automations import CommandIntent, OccupancyLightAutomation, SleepOffAutomation
from matter.controllers import (
    ChipToolCommandSink,
    ChipToolSession,
    CommandOutcome,
    ControllerIdentity,
)
from matter.sensors import DarknessDetector, FixedOccupancy, SleepDetector
from model.clients import NrfInferenceClient
from trace.recorder import SQLiteTraceRecorder, TraceTransport

from .config import HubSettings
from .hub import Hub, HubConfig
from .journal import EventJournal
from .mqtt_input import MosquittoSubscriber, MqttRouter

SCHEMA = Path(__file__).resolve().parents[2] / "configs" / "rpi5" / "internal-schema-v0.1.sql"


class AsyncCommandSender:
    """One worker thread per Controller; the hub loop never waits on chip-tool."""

    def __init__(self, sink: ChipToolCommandSink | ChipToolSession, clock: Callable[[], float]) -> None:
        self._sink = sink
        self._clock = clock
        self._jobs: queue.Queue[CommandIntent | None] = queue.Queue()
        self.outcomes: queue.Queue[CommandOutcome] = queue.Queue()
        self._thread = threading.Thread(target=self._run, name=f"cmd-{sink.identity.alias}", daemon=True)
        self._thread.start()

    def submit(self, intent: CommandIntent) -> None:
        self._jobs.put(intent)

    def stop(self) -> None:
        self._jobs.put(None)
        self._thread.join(timeout=3)

    def _run(self) -> None:
        while True:
            intent = self._jobs.get()
            if intent is None:
                return
            self.outcomes.put(self._sink.send(intent, self._clock()))


@dataclass
class LiveFactories:
    popen: Callable[..., subprocess.Popen] = subprocess.Popen
    chip_tool_runner: Callable | None = None
    chip_popen: Callable[..., subprocess.Popen] = subprocess.Popen
    serial: Callable[[str, int], Any] | None = None
    llm_backend: Callable[[HubSettings], Any] | None = None


@dataclass
class LiveHub:
    hub: Hub
    recorder: SQLiteTraceRecorder
    automation_a: OccupancyLightAutomation
    automation_b: SleepOffAutomation
    senders: dict[str, AsyncCommandSender]
    subscriber: MosquittoSubscriber
    router: MqttRouter
    nrf: NrfInferenceClient | None
    clock: Callable[[], float]
    _status: queue.Queue
    sessions: dict[str, ChipToolSession]
    journal: EventJournal | None = None
    light_view: str = "subscription"
    subscribe_max_s: int = 10
    _next_ping: float = 0.0
    _next_session_check: float = 0.0

    def _light_for(self, controller_name: str) -> bool | None:
        if self.light_view == "subscription":
            session = self.sessions.get(controller_name)
            return session.light_on if session is not None else None
        return self.hub.light_on

    def _check_sessions(self, now: float) -> None:
        if now < self._next_session_check:
            return
        self._next_session_check = now + 5.0
        for name, session in self.sessions.items():
            if not session.alive:
                self.hub.note("input_status", source=f"chip-tool:{name}", state="restarting",
                              detail="session not alive")
                try:
                    session.start()
                    session.subscribe_onoff(0, self.subscribe_max_s)
                except OSError as exc:
                    self.hub.note("input_status", source=f"chip-tool:{name}", state="failed",
                                  detail=exc.__class__.__name__)

    def step(self, _dt: float) -> None:
        now = self.clock()
        while True:
            try:
                state, detail = self._status.get_nowait()
            except queue.Empty:
                break
            self.hub.note("input_status", source="mqtt", state=state, detail=detail)
        for message in self.subscriber.drain():
            self.router.route(message)
        self._check_sessions(now)
        for automation in (self.automation_a, self.automation_b):
            automation.observe_light(self._light_for(automation.routine.controller_alias))
            intent = automation.step(now)
            if intent is not None:
                self.hub.note("command_intent", routine=intent.routine_key,
                              controller=intent.controller_alias, command=intent.command)
                self.senders[intent.controller_alias].submit(intent)
        for sender in self.senders.values():
            while True:
                try:
                    outcome = sender.outcomes.get_nowait()
                except queue.Empty:
                    break
                self.hub.note("command_outcome", controller=outcome.controller_alias,
                              command=outcome.command, accepted=outcome.accepted,
                              latency_s=round(outcome.latency_s, 3), error=outcome.error)
        if self.nrf is not None and now >= self._next_ping:
            self._next_ping = now + 5.0
            if self.nrf.ready:
                self.nrf.ping()
            else:
                self.nrf.handshake()
        self.hub.tick()

    def close(self) -> None:
        self.subscriber.stop()
        for sender in self.senders.values():
            sender.stop()
        for session in self.sessions.values():
            session.stop()
        if self.journal is not None:
            self.journal.close()
        self.recorder.close()


def _register_bindings(recorder: SQLiteTraceRecorder, settings: HubSettings) -> list[str]:
    existing = {(b.fabric_context, b.case_peer_node_id)
                for b in recorder.list_bindings(settings.runtime.registry_version)}
    registered = []
    for controller in settings.controllers:
        if not controller.fabric_context:
            continue
        key = (controller.fabric_context.upper(), controller.peer_node_hex)
        if key not in existing:
            recorder.register_pending_binding(
                registry_version=settings.runtime.registry_version,
                fabric_context=key[0], case_peer_node_id=key[1],
                controller_alias=controller.alias,
            )
        registered.append(controller.alias)
    return registered


def build_live(settings: HubSettings, factories: LiveFactories | None = None,
               clock: Callable[[], float] = time.monotonic) -> LiveHub:
    f = factories or LiveFactories()
    state_dir = Path(settings.runtime.state_dir)
    state_dir.mkdir(parents=True, exist_ok=True)
    recorder = SQLiteTraceRecorder(state_dir / "gonogo.sqlite3", SCHEMA)
    bound = _register_bindings(recorder, settings)

    auto = settings.automation
    a_ctl, b_ctl = settings.controller("A"), settings.controller("B")
    automation_a = OccupancyLightAutomation(
        DarknessDetector(dark_at_or_below_lux=auto.dark_at_or_below_lux,
                         bright_at_or_above_lux=auto.bright_at_or_above_lux,
                         stale_after_s=auto.sensor_stale_after_s),
        occupancy=FixedOccupancy(auto.occupancy_fixed), controller_alias=a_ctl.name,
        delay_s=auto.delay_s,
    )
    automation_b = SleepOffAutomation(
        SleepDetector(lying_at_or_above=auto.lying_at_or_above, up_at_or_below=auto.up_at_or_below,
                      settle_s=auto.settle_s, stale_after_s=auto.sensor_stale_after_s),
        controller_alias=b_ctl.name, delay_s=auto.delay_s,
    )

    senders: dict[str, AsyncCommandSender] = {}
    sessions: dict[str, ChipToolSession] = {}
    for controller in (a_ctl, b_ctl):
        identity = ControllerIdentity(
            controller.name, controller.controller_node_id, controller.light_node_id,
            controller.endpoint,
            str(state_dir / controller.storage_dir) if controller.storage_dir else None,
        )
        if settings.matter.session == "interactive":
            session = ChipToolSession(identity, binary=settings.matter.chip_tool,
                                      popen=f.chip_popen, clock=clock,
                                      command_timeout_s=settings.matter.command_timeout_s)
            try:
                session.start()
                session.subscribe_onoff(0, settings.matter.subscribe_max_interval_s)
            except OSError:
                pass  # reported and retried by LiveHub._check_sessions
            sessions[controller.name] = session
            senders[controller.name] = AsyncCommandSender(session, clock)
        else:
            kwargs = {"binary": settings.matter.chip_tool,
                      "timeout_s": settings.matter.command_timeout_s}
            if f.chip_tool_runner is not None:
                kwargs["runner"] = f.chip_tool_runner
            senders[controller.name] = AsyncCommandSender(ChipToolCommandSink(identity, **kwargs), clock)

    nrf = None
    if settings.runtime.ai_enabled:
        try:
            if f.serial is not None:
                transport = f.serial(settings.nrf.device, settings.nrf.baud)
            else:
                from model.clients.serial_posix import PosixSerialTransport

                transport = PosixSerialTransport(settings.nrf.device, baud=settings.nrf.baud)
            nrf = NrfInferenceClient(transport, clock=clock, timeout_s=settings.nrf.timeout_ms / 1000)
            nrf.handshake()
        except (OSError, RuntimeError):
            nrf = None

    backend = None
    if settings.runtime.llm_enabled:
        backend = (f.llm_backend(settings) if f.llm_backend
                   else LlamaServerBackend(settings.llm.endpoint, model_id=settings.llm.model_id))
    hold = HoldService(backend, clock=clock)

    config = HubConfig(
        run_mode=settings.run_mode, source_attribution=settings.source_attribution,
        device_class=settings.safety.device_class, registry_version=settings.runtime.registry_version,
        rule=settings.rule_policy(), safety=settings.safety_policy(),
        hold_timeout_s=settings.llm.timeout_ms / 1000,
    )
    hub = Hub(config, recorder, clock=clock, automation_a=automation_a, nrf=nrf, hold=hold)
    journal = EventJournal(state_dir / "journal")
    hub.subscribe(journal.write)
    hub.note("startup", mode=settings.runtime.mode, bindings=bound,
             ai=bool(nrf and nrf.ready), ai_requested=settings.runtime.ai_enabled,
             llm=backend is not None, light_view=settings.matter.light_view,
             matter_session=settings.matter.session,
             p0_evidence=settings.runtime.p0_evidence or None)

    status: queue.Queue = queue.Queue()
    mqtt = settings.mqtt
    subscriber = MosquittoSubscriber(
        mqtt, [mqtt.trace_topic, mqtt.pressure_topic, mqtt.lux_topic], popen=f.popen,
        on_status=lambda state, detail: status.put((state, detail)),
    )
    router = MqttRouter(
        mqtt,
        on_trace=lambda payload: hub.on_trace(payload, TraceTransport.MQTT),
        on_pressure=lambda value: automation_b.on_pressure(value, clock()),
        on_lux=lambda value: automation_a.on_lux(value, clock()),
    )
    subscriber.start()
    return LiveHub(hub, recorder, automation_a, automation_b, senders, subscriber, router,
                   nrf, clock, status, sessions, journal, settings.matter.light_view,
                   settings.matter.subscribe_max_interval_s)
