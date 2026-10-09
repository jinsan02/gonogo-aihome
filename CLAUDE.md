# Claude working agreement for Go/No-Go

Read `AGENTS.md` and `docs/PROJECT_BASELINE.md` v1.1 before making architectural or terminology changes. For Raspberry Pi 5 work, next read `docs/rpi5/session-handoff.md`, `docs/rpi5/internal-code-work-packages.md`, and `docs/rpi5/source-quality-boundary.md`. Check the live branch and worktree before editing; the handoff is a dated snapshot.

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

Current Pi-side R1-R8 code (branch `codex/rpi5-recorder`, pushed without a PR) is an offline implementation exercised with mocks (`python -m rpi5.app.simulate`). A configured A/B Source binding is a candidate, not authenticated CASE evidence; `automatic_pause_eligible` remains false until a separate real Source hook and P0 proof. Do not call mock test success a Matter or Pi hardware result. Keep unrelated dirty/untracked files intact and stage only the intended scope.

Do not install packages, download datasets/models, run training, create GitHub remotes, or push unless explicitly asked in a later task.

Use `C:\gonogo-aihome\.conda\python.exe` when available. Run `.\scripts\check.ps1` before presenting repository changes.
