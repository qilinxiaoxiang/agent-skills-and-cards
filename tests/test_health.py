import sys
from pathlib import Path

from agent_skills_and_cards.health import build_checks, run_check


def test_health_gate_covers_contracts_format_lint_tests_privacy_and_demo(tmp_path):
    root = Path("/portable/repository")
    checks = build_checks(root, tmp_path)
    assert [name for name, _command, _required_output in checks] == [
        "contracts",
        "format",
        "lint",
        "tests",
        "privacy",
        "demo",
    ]
    assert all(command[0] == sys.executable for _name, command, _marker in checks)
    assert all(marker for _name, _command, marker in checks)


def test_health_gate_rejects_silent_success(tmp_path):
    result = run_check(
        "silent",
        [sys.executable, "-c", "pass"],
        "observable success",
        tmp_path,
    )
    assert result.status == "failed"
    assert "missing required mechanism signal" in result.output
