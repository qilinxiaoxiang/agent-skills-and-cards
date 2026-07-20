from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class CheckResult:
    name: str
    status: str
    seconds: float
    command: list[str]
    output: str


def build_checks(root: Path, demo_workdir: Path) -> list[tuple[str, list[str], str]]:
    python = sys.executable
    return [
        (
            "contracts",
            [python, "-m", "agent_skills_and_cards.contracts", "--root", str(root)],
            "contracts passed",
        ),
        ("format", [python, "-m", "ruff", "format", "--check", "."], "already formatted"),
        ("lint", [python, "-m", "ruff", "check", "."], "All checks passed!"),
        ("tests", [python, "-m", "pytest", "-q"], "passed"),
        ("privacy", [python, "scripts/privacy_check.py"], "privacy check passed"),
        (
            "demo",
            [python, "-m", "agent_skills_and_cards.demo", "--workdir", str(demo_workdir)],
            "RECOVERED",
        ),
    ]


def run_check(name: str, command: list[str], required_output: str, root: Path) -> CheckResult:
    started = time.monotonic()
    completed = subprocess.run(
        command,
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    elapsed = round(time.monotonic() - started, 3)
    output = "\n".join(
        part.strip() for part in (completed.stdout, completed.stderr) if part.strip()
    )
    passed = completed.returncode == 0 and required_output in output
    if completed.returncode == 0 and required_output not in output:
        diagnostic = f"missing required mechanism signal: {required_output!r}"
        output = f"{output}\n{diagnostic}".strip()
    return CheckResult(
        name=name,
        status="passed" if passed else "failed",
        seconds=elapsed,
        command=command,
        output=output,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the AI-maintainer repository health gate")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()
    root = args.root.resolve()

    with tempfile.TemporaryDirectory(prefix="agent-skills-check-") as directory:
        results = [
            run_check(name, command, required_output, root)
            for name, command, required_output in build_checks(root, Path(directory))
        ]

    payload = {
        "status": "passed" if all(result.status == "passed" for result in results) else "failed",
        "checks": [asdict(result) for result in results],
    }
    if args.as_json:
        print(json.dumps(payload, indent=2))
    else:
        for result in results:
            print(f"{result.status.upper():6} {result.name:10} {result.seconds:.3f}s")
            if result.status == "failed" and result.output:
                print(result.output)
        print(f"repository health {payload['status']}")
    raise SystemExit(0 if payload["status"] == "passed" else 1)


if __name__ == "__main__":
    main()
