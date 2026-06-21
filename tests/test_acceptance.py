import re
from pathlib import Path

import pytest


def test_fixture_sample_course_has_minimum_materials(repo_root: Path):
    src = repo_root / "tests" / "fixtures" / "sample-course" / "src"
    assert (src / "syllabus.md").exists()
    assert (src / "第1讲-信号.md").exists()
    assert (src / "第2讲-Z变换.md").exists()
    assert (src / "2023期末.md").exists()


def test_fixture_syllabus_lists_two_chapters(repo_root: Path):
    text = (repo_root / "tests" / "fixtures" / "sample-course" / "src" / "syllabus.md").read_text()
    assert "第 1 章" in text or "第1章" in text
    assert "第 2 章" in text or "第2章" in text


def test_skill_internal_links_resolve(skill_root: Path):
    """Every relative path mentioned inside SKILL.md and references/*.md
    that points into the skill package must exist."""
    candidates = [skill_root / "SKILL.md"] + list((skill_root / "references").glob("*.md"))
    pattern = re.compile(r"(references/[\w\-.]+\.md|schemas/[\w\-.]+\.json|assets/[\w\-.]+\.md)")
    missing = []
    for f in candidates:
        text = f.read_text()
        for ref in pattern.findall(text):
            target = skill_root / ref
            if not target.exists():
                missing.append((f.name, ref))
    assert not missing, f"broken internal references: {missing}"


def test_phase_docs_all_load(skill_root: Path):
    for name in ["phase-prep.md", "phase-learn.md", "phase-summary.md", "phase-exam.md",
                 "easter-eggs.md", "state-schema.md"]:
        path = skill_root / "references" / name
        assert path.exists()
        assert path.stat().st_size > 200, f"{name} looks too small to be real content"


def test_skill_md_under_line_cap(skill_root: Path):
    assert len((skill_root / "SKILL.md").read_text().splitlines()) <= 100
