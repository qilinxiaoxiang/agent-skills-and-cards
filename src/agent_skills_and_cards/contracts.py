from __future__ import annotations

import argparse
import re
from pathlib import Path


NAME_PATTERN = re.compile(r"^[a-z0-9-]{1,64}$")


def _frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    parts = text.split("---\n", 2)
    if len(parts) != 3:
        return {}
    values: dict[str, str] = {}
    for line in parts[1].splitlines():
        key, separator, value = line.partition(":")
        if separator:
            values[key.strip()] = value.strip()
    return values


def validate_skill(path: Path) -> list[str]:
    findings: list[str] = []
    text = path.read_text(encoding="utf-8")
    metadata = _frontmatter(text)
    name = metadata.get("name", "")
    description = metadata.get("description", "")
    relative = path.parent.name

    if not NAME_PATTERN.fullmatch(name):
        findings.append(f"{path}: invalid or missing skill name")
    if name and name != relative:
        findings.append(f"{path}: skill name must match directory {relative!r}")
    if len(description) < 40:
        findings.append(f"{path}: description must explain capability and trigger")
    if "TODO" in text:
        findings.append(f"{path}: unresolved TODO")
    if not re.search(r"^# [^#]", text, flags=re.MULTILINE):
        findings.append(f"{path}: missing H1 title")
    return findings


def validate_card(path: Path) -> list[str]:
    findings: list[str] = []
    text = path.read_text(encoding="utf-8")
    if not re.search(r"^# .+ card$", text, flags=re.MULTILINE | re.IGNORECASE):
        findings.append(f"{path}: title must identify an agent card")
    if not re.search(r"^Goal: .+", text, flags=re.MULTILINE):
        findings.append(f"{path}: missing Goal contract")
    if len(re.findall(r"^- ", text, flags=re.MULTILINE)) < 3:
        findings.append(f"{path}: card needs at least three responsibility or boundary clauses")
    return findings


def validate_repository(root: Path) -> list[str]:
    findings: list[str] = []
    skill_files = sorted((root / "skills").glob("*/SKILL.md"))
    card_files = sorted((root / "cards").glob("*.md"))
    if not skill_files:
        findings.append("skills/: no SKILL.md files found")
    if not card_files:
        findings.append("cards/: no agent cards found")
    for path in skill_files:
        findings.extend(validate_skill(path))
    for path in card_files:
        findings.extend(validate_card(path))
    return findings


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate portable skill and agent-card contracts")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    findings = validate_repository(args.root.resolve())
    if findings:
        for finding in findings:
            print(f"FAIL {finding}")
        raise SystemExit(1)
    print("contracts passed")


if __name__ == "__main__":
    main()
