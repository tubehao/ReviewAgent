import re
from pathlib import Path


def test_skill_md_exists_and_under_100_lines(skill_root: Path):
    text = (skill_root / "SKILL.md").read_text()
    lines = text.splitlines()
    assert 1 <= len(lines) <= 100, f"SKILL.md should be 1-100 lines, got {len(lines)}"


def test_skill_md_has_frontmatter(skill_root: Path):
    text = (skill_root / "SKILL.md").read_text()
    assert text.startswith("---\n")
    fm_end = text.index("\n---\n", 4)
    fm = text[4:fm_end]
    assert "name:" in fm
    assert "description:" in fm


def test_skill_md_references_all_phase_docs(skill_root: Path):
    text = (skill_root / "SKILL.md").read_text()
    for ref in ["references/phase-prep.md",
                "references/phase-learn.md",
                "references/phase-summary.md",
                "references/phase-exam.md",
                "references/easter-eggs.md",
                "references/state-schema.md"]:
        assert ref in text, f"SKILL.md must reference {ref}"


def test_skill_md_contains_onboarding_text(skill_root: Path):
    text = (skill_root / "SKILL.md").read_text()
    # Onboarding fingerprints from spec section 3.3
    assert "我是你的复习助手" in text
    assert "src/" in text
    assert "少废话" in text


def test_skill_md_documents_subcommands(skill_root: Path):
    text = (skill_root / "SKILL.md").read_text()
    for cmd in ["prep", "learn", "summary", "exam"]:
        assert cmd in text, f"SKILL.md must document subcommand `{cmd}`"
