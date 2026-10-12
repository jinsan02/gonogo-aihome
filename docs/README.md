# Documentation map

- `PROJECT_BASELINE.md`: current Source of Truth, v1.1.
- `baseline/`: immutable v1.0 archive copied from the 2026-09-29 source document.
- `architecture/`: system boundaries, Source Attribution, and the demo system diagram (`system-architecture.drawio` / `.png`).
- `data/`: Interaction Trace contract.
- `safety/`: Safety Gate policy.
- `experiments/`: evaluation plans and the synthetic handoff68 model training/PC-to-Nordic score-agreement record ([model card](experiments/nrf54-handoff68-n5-draft-v2-model-card.md)); no real-home or Raspberry Pi validation is claimed.
- `decisions/`: architectural decisions.
- `handoff/`: cross-part contracts (Pi 5 ↔ ESP32-S3, Pi 5 ↔ nRF54LM20B) and example messages; v0.1 proposals until the team agrees.
- `team/`: team-facing material, including the Notion sharing document and the three-part split (`parts.md`).
- `glossary.md`: fixed project vocabulary.
- `roadmap.md`: P0-P12 delivery order.
- `demo-roadmap-2026-10-15.html`: interactive schedule through the finalist demonstration.

When a document conflicts with the baseline, follow the source-of-truth priority in `AGENTS.md` and record the resolution before changing implementation behavior.
