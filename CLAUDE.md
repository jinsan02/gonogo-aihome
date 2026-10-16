# Claude working agreement for Go/No-Go

## Current status — 2026-10-16

The user confirmed the 2026-10-15 finalist demonstration has ended. Read `docs/PROJECT_BASELINE.md` v1.1, `docs/rpi5/session-handoff.md`, and `docs/project-closeout-2026-10-16.md` first. Follow-up issue #28 tracks unverified work; do not restart the old rehearsal queue or assume the Pi is running. Use a new branch from current main; old `codex/rpi5-recorder` instructions and the dated status below are historical. Preserve the unmerged `codex/demo-link-stability` branch and the named pre-closeout stash. Do not apply them silently or stage local presentation outputs. The current-command, A/B/LOCAL, Source, and Hold-only LLM boundaries below remain in force.

## Standing rules and historical development notes

Read `AGENTS.md` and `docs/PROJECT_BASELINE.md` v1.1 before making architectural or terminology changes. For Raspberry Pi 5 work, next read `docs/rpi5/session-handoff.md`, `docs/rpi5/integration-schedule.md`, `docs/rpi5/pr11-part1-reply-2026-10-10.md`, and `experiments/registry.csv`. Check the live branch, worktree, and GitHub issue/PR state before editing; the handoff is a dated snapshot.

Keep these facts stable:

- Input is a Matter Interaction: Source + Command + State + Timing.
- A = occupancy/ON/linked; B = sleep/OFF/external-or-unlinked; physical OFF = LOCAL.
- MVP = Multi-Admin / Multiple Fabrics; Joint Fabric is Matter 1.6 background only.
- Source Attribution = Fabric context + authenticated CASE Peer Node ID, not internal Routine identity.
- Groupcast is not CASE-unicast.
- Tiny AI estimates repeat risk and confidence.
- Only Hold reaches the local Small LLM, and only with Safety-Gate-approved choices.
- No-Go processes the current Matter Command normally and may pause only the linked automation's next Command generation.
- Automatic adjustment is for low-risk devices only.
- Source Attribution is the first Kill Test; do not start with AI.

As of 2026-10-10, ESP #1/#2/#3 send real MQTT data to the Pi. ESP #3 retains its Matter Light Sensor endpoint, but automation A currently uses MQTT `lux`; Matter `MeasuredValue` subscription remains untested. The Pi commissioned ESP #1 to Fabric A and B. The formal CASE Source test passed A→B→A ×30 (90/90, zero misattribution/loss) plus LOCAL 10/10 (`EXP-2026-10-10-pi-p0-01`); GROUP was separate 5/5 (`EXP-2026-10-10-pi-group-01`). The broker-outage replay defect was corrected and retested: seq317/318 were stored without live Gate/LLM/lux effects (`EXP-2026-10-10-pi-reconnect-02`). After human approval, the Pi **live check config** was promoted to `p0_verified` with those ledger references; this is not an automatic code-wide or certification claim. Physical scene A and B each passed once. Scene C's Hold→LLM wait→No-Go path worked, but the doll first missed the FSR406 and the gap was 91.35 s, not the ~40 s target. In the second C timing window pressure was 1; later user-directed manual load investigation reached 1714 and triggered 16 A/B CASE commands, but No-Go could not pause A because the latest LOCAL was over 120 s old (`no_recent_local`). Later C runs 03/04 (`EXP-2026-10-10-pi-scene-c-03/04`) each completed Hold→LLM `wait` (~1.3 s)→No-Go→A pause→OFF stable with the doll registering, but the A/B gaps were 52.6 s and 19.2 s, outside the 35–45 s window. Light seq7 was lost while the hub was stopped (non-persistent MQTT session). The Pi live hub is stopped and the light was left OFF. See the scene runbook and ledger before claiming demo repeatability.

PR #11 (contract) and PR #14 (Part 1 firmware 0.2.1) are open. The practice-network Pi address `192.168.0.13` is temporary DHCP. All three ESP passwords belong outside Git; never display, copy into Git, or rotate them during routine checks. Do not collapse Controller identity into Routine identity or treat GROUP as CASE. Keep unrelated dirty/untracked files intact and stage only the intended scope.

Do not install packages, download datasets/models, run training, create GitHub remotes, or push unless explicitly asked in a later task.

Use `C:\gonogo-aihome\.conda\python.exe` when available. Run `.\scripts\check.ps1` before presenting repository changes.
