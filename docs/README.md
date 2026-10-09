# Documentation map

- `PROJECT_BASELINE.md`: current Source of Truth, v1.1.
- `baseline/`: immutable v1.0 archive copied from the 2026-09-29 source document.
- `architecture/`: system boundaries, Source Attribution, and the demo system diagram (`system-architecture.drawio` / `.png`).
- `data/`: Interaction Trace contract.
- `safety/`: Safety Gate policy.
- `experiments/`: future evaluation design; no experiment has been run yet.
- `decisions/`: architectural decisions.
- `handoff/`: cross-part contracts and example messages. Pi 5 ↔ ESP32-S3 is a v0.1 proposal; Pi 5 ↔ nRF54LM20B is a v1.0 agreement draft awaiting Part 3 approval. See each document for unresolved proposals and hardware checks.
- `team/`: team-facing material, including the Notion sharing document and the three-part split (`parts.md`).
- [`team/demo-sync-v1.1.md`](team/demo-sync-v1.1.md): 2026-10-08 demo scenario alignment, Part 2 V1-V10 checks, shared D1-D8 decisions, and unresolved contract differences. This does not upgrade the Matter SDK or override the project baseline.
- [`rpi5/README.md`](rpi5/README.md): Part 2 folder responsibilities, R1~R3 offline code, internal work breakdown, current [session handoff](rpi5/session-handoff.md), integration contracts, and release preparation. No Pi hardware runtime or deployment yet.
- `glossary.md`: fixed project vocabulary.
- `roadmap.md`: P0-P12 delivery order.
- `demo-roadmap-2026-10-15.html`: interactive schedule through the finalist demonstration.

When a document conflicts with the baseline, follow the source-of-truth priority in `AGENTS.md` and record the resolution before changing implementation behavior.
