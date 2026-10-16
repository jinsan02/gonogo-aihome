# Go/No-Go repository rules

These rules apply to the entire repository.

## Source of truth

Follow this priority order:

1. The submitted Go/No-Go proposal.
2. Official finalist guidance.
3. The 2026-09-29 Matter and Matter 1.6 training material.
4. Measurements made during finalist development.
5. Older ShadowFabric material.

The current Source of Truth is `docs/PROJECT_BASELINE.md` v1.1. The preserved v1.0 document under `docs/baseline/` is an archive and does not override v1.1.

The 2026-10-15 finalist demonstration has ended. Read `docs/project-closeout-2026-10-16.md` and `docs/rpi5/session-handoff.md` for current completion evidence and follow-up work. Dated rehearsal and branch instructions are historical; do not treat them as current authorization to run hardware or publish.

## Non-negotiable language and behavior

- Prefer **Matter Interaction** over loosely calling every occurrence a Matter Event.
- A is occupancy automation, ON direction, linked and pausable.
- B is sleep automation, OFF direction, external or unlinked.
- A physical-button OFF is `LOCAL`.
- The MVP is Multi-Admin / Multiple Fabrics. Joint Fabric is background context, not an MVP implementation target.
- Source Attribution means Fabric context plus authenticated CASE Peer Node ID.
- Never claim that a Controller identity reveals its internal Routine identity.
- Treat Groupcast separately from CASE-unicast.
- Tiny AI outputs repeat risk and confidence.
- The Small LLM handles only Hold, using a Safety-Gate-filtered subset of `ignore`, `wait`, `pause`, and `notify`.
- A No-Go decision never blocks the current Matter Command. It may pause only the linked automation's next Command generation.
- Automatic adjustment is limited to low-risk devices such as lights, plugs, switches, and fans.
- Do not automatically adjust locks, gas valves, fire-safety devices, critical heating, or other life-safety devices.
- Source Attribution is the first Kill Test. Do not prioritize AI work before it passes.

## Repository boundaries

- `src/matter`: Matter adapters and Controller/Fabric integration. No policy decisions.
- `src/trace`: Interaction Trace records and logging. No model training.
- `src/gate`: deterministic safety and Go/No-Go/Hold policy. No free-form LLM actions.
- `src/model`: Tiny AI inference contract. No training workflow.
- `src/train`: offline feature, baseline, and training workflow only.
- `src/agent`: Hold-only structured local Small LLM integration.
- `src/eval`: repeatable evaluation and A/B/C/D/E comparison.
- `src/utils`: domain-neutral helpers only.
- `firmware`: target-specific firmware. Keep host-side policy in `src`.

Avoid cross-boundary imports that collapse Matter transport, trace capture, safety policy, and models into one layer.

## Development constraints

- Do not download data or models unless a later task explicitly authorizes it.
- Do not train or run Matter hardware unless a later task explicitly authorizes it.
- Do not install or upgrade packages as a side effect of checks.
- Do not create or connect a remote, push, or publish without explicit authorization.
- Never fabricate Source labels for a demonstration.
- Never commit secrets, credentials, generated datasets, model weights, or local environments.
- Use `C:\gonogo-aihome\.conda\python.exe` as the canonical local interpreter when it exists.

## Required checks

Run before committing:

```powershell
.\scripts\check.ps1
```

The Git hook calls the same repository contract checker and standard-library tests. Keep checks dependency-free until the project explicitly adopts dependencies.

## Change discipline

Classify substantial changes as:

- A: refinement of the submitted proposal;
- B: addition required for finalist experiments;
- C: product pivot.

Do not implement category C without explicit team agreement and a recorded decision.
