# Source boundaries

Each package has one responsibility:

- `matter`: adapters and source metadata acquisition.
- `trace`: Interaction Trace contracts and logging.
- `gate`: deterministic decision and safety policy.
- `model`: Tiny AI inference contracts.
- `train`: offline baselines and training workflows.
- `agent`: Hold-only constrained Small LLM integration.
- `eval`: A/B/C/D/E evaluation.
- `utils`: domain-neutral helpers.

Only lightweight contracts exist in this phase. There is no Matter execution, training, dataset generation, model inference, or LLM call.

2026-10-09: each domain folder now has a README for the next RPi5 implementation session. Responsibility subfolders under `matter`, `trace`, and `model` contain documentation only, not new Python packages. Runtime assembly and display belong under `rpi5/`; see [the RPi5 development guide](../docs/rpi5/README.md). Domain behavior stays in the boundaries above.
