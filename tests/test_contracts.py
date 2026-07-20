from pathlib import Path

from agent_skills_and_cards.contracts import validate_repository, validate_skill


ROOT = Path(__file__).resolve().parents[1]


def test_repository_skill_and_card_contracts_are_valid():
    assert validate_repository(ROOT) == []


def test_skill_directory_must_match_declared_name(tmp_path):
    skill = tmp_path / "skills" / "wrong-folder" / "SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text(
        "---\n"
        "name: actual-name\n"
        "description: Use this skill when a portable contract needs a concrete validation.\n"
        "---\n\n"
        "# Actual name\n",
        encoding="utf-8",
    )
    assert any("must match directory" in finding for finding in validate_skill(skill))
