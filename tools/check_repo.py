from __future__ import annotations

import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_PATHS = (
    ".githooks/pre-commit",
    ".github/workflows/ci.yml",
    ".gitattributes",
    ".gitignore",
    "AGENTS.md",
    "CLAUDE.md",
    "CONTRIBUTING.md",
    "README.md",
    "pyproject.toml",
    "configs/interaction_trace.schema.json",
    "configs/safety_policy.example.json",
    "docs/architecture/source-attribution.md",
    "docs/baseline/GoNoGo_본선_프로젝트_기준선_v1.0_2026-09-29.md",
    "docs/data/interaction-trace.md",
    "docs/demo-roadmap-2026-10-15.html",
    "docs/handoff/pi5-esp32-contract.md",
    "docs/handoff/pi5-nrf54-contract.md",
    "docs/safety/gate-policy.md",
    "docs/team/notion-share.md",
    "experiments/registry.csv",
    "experiments/templates/experiment.md",
    "firmware/esp32_s3/README.md",
    "firmware/nrf54lm20_dk/README.md",
    "scripts/check.ps1",
    "src/matter/__init__.py",
    "src/trace/__init__.py",
    "src/gate/__init__.py",
    "src/model/__init__.py",
    "src/train/__init__.py",
    "src/agent/__init__.py",
    "src/eval/__init__.py",
    "src/utils/__init__.py",
    "tests/test_repository_contracts.py",
    ".github/pull_request_template.md",
)


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def require_paths() -> None:
    missing = [relative for relative in REQUIRED_PATHS if not (ROOT / relative).exists()]
    if missing:
        fail("missing required paths: " + ", ".join(missing))


def check_pyproject() -> None:
    with (ROOT / "pyproject.toml").open("rb") as stream:
        project = tomllib.load(stream)["project"]
    if project["name"] != "gonogo-aihome":
        fail("pyproject project.name must remain gonogo-aihome")
    if project.get("dependencies") != []:
        fail("skeleton phase requires an empty dependency list")


def check_json_contracts() -> None:
    trace = json.loads(
        (ROOT / "configs" / "interaction_trace.schema.json").read_text(encoding="utf-8")
    )
    required = set(trace["required"])
    expected = {
        "timestamp",
        "source_class",
        "source_token",
        "fabric_context",
        "auth_mode",
        "command_kind",
        "resolved_target",
        "pre_state",
        "post_state",
        "result",
        "delta_t",
    }
    if required != expected:
        fail("Interaction Trace required fields changed without updating the baseline contract")

    policy = json.loads(
        (ROOT / "configs" / "safety_policy.example.json").read_text(encoding="utf-8")
    )
    automatic_pause = policy["automatic_pause"]
    if automatic_pause["current_matter_command_is_always_processed"] is not True:
        fail("the current Matter Command must always be processed")
    if automatic_pause["pause_scope"] != "linked_automation_next_command_generation":
        fail("pause scope must remain the linked automation's next Command generation")
    if set(policy["decision_labels"]) != {"Go", "No-Go", "Hold"}:
        fail("decision labels must remain Go, No-Go, and Hold")


def check_core_language() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    required_phrases = (
        "Matter Interaction",
        "Source + Command + State + Timing",
        "Multi-Admin / Multiple Fabrics",
        "Joint Fabric",
        "Source Attribution",
    )
    absent = [phrase for phrase in required_phrases if phrase not in readme]
    if absent:
        fail("README is missing baseline phrases: " + ", ".join(absent))


def main() -> None:
    require_paths()
    check_pyproject()
    check_json_contracts()
    check_core_language()
    print("Repository contracts: OK")


if __name__ == "__main__":
    main()
