# Claude working agreement for Go/No-Go

Read `AGENTS.md` and `docs/PROJECT_BASELINE.md` v1.1 before making architectural or terminology changes. For Raspberry Pi 5 work, next read `docs/rpi5/session-handoff.md`, `docs/rpi5/pr11-part1-reply-2026-10-10.md`, `docs/rpi5/internal-code-work-packages.md`, and `docs/rpi5/source-quality-boundary.md`. Check the live branch and worktree before editing; the handoff is a dated snapshot.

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

As of 2026-10-10, branch `codex/rpi5-recorder` contains R1-R8 code. Mock scenes run locally; separate Pi↔nRF binary-frame and Pi Hold-LLM checks have partial real-hardware evidence in `experiments/registry.csv`. Neither is an ESP/Matter integration result. Pi Mosquitto has distinct ESP #1/#2 accounts, and all three logins (including `gonogo-hub`) authenticated locally. The two ESP passwords are stored only in `/home/csi/gonogo/config/esp-mqtt-credentials.txt` (0600); the user reports private delivery to Part 1. Never display, copy into Git, or rotate these credentials as part of a routine check. Real ESP #1/#2 logins over Wi-Fi `SEDB` (Pi 192.168.0.13, temporary DHCP) and their status/pressure messages were observed on 2026-10-10 (`EXP-2026-10-10-pi-esp-01`); a real Trace, CASE Source, two-Fabric subscriptions, and the 30-cycle P0 Kill Test remain unverified.

Part 1's PR #11 reply makes ESP #3 a Matter Light Sensor. Pi live code still expects MQTT lux, so automation A is not yet integrated end to end. A configured A/B Source binding is a candidate, not authenticated CASE evidence; `automatic_pause_eligible` remains false until the real Source hook and P0 proof. Do not call mock test success a Matter or Pi hardware result. Keep unrelated dirty/untracked files intact and stage only the intended scope.

Do not install packages, download datasets/models, run training, create GitHub remotes, or push unless explicitly asked in a later task.

Use `C:\gonogo-aihome\.conda\python.exe` when available. Run `.\scripts\check.ps1` before presenting repository changes.
