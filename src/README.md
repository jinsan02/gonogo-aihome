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
