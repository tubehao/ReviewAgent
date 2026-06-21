# tests/test_phase_learn.py
from pathlib import Path


def test_phase_learn_has_five_steps(skill_root: Path):
    text = (skill_root / "references" / "phase-learn.md").read_text()
    for s in ["Step 1", "Step 2", "Step 3", "Step 4", "Step 5"]:
        assert s in text


def test_phase_learn_requires_motivation_sections(skill_root: Path):
    text = (skill_root / "references" / "phase-learn.md").read_text()
    # 章 plan.md must contain "本章在讲什么" + "为什么要学这章"
    assert "本章在讲什么" in text
    assert "为什么要学这章" in text
    # Per-segment notes must contain "这一段在讲什么" + "为什么引入这些概念"
    assert "这一段在讲什么" in text
    assert "为什么引入这些概念" in text


def test_phase_learn_notes_template_lists_required_lines(skill_root: Path):
    text = (skill_root / "references" / "phase-learn.md").read_text()
    # Per concept: "为什么需要它" + "直觉" required
    assert "为什么需要它" in text
    assert "直觉" in text


def test_phase_learn_documents_term_routing(skill_root: Path):
    text = (skill_root / "references" / "phase-learn.md").read_text()
    # If concept appeared before → link, do not restate
    assert "之前" in text and ("不重述" in text or "不重复" in text)
    # Cross-chapter big concepts go into concepts/
    assert "concepts/" in text


def test_phase_learn_implicit_difficulty_signals(skill_root: Path):
    text = (skill_root / "references" / "phase-learn.md").read_text()
    assert "implicit_difficulties" in text
    # At least three signal examples
    for sig in ["追问", "没懂", "答错"]:
        assert sig in text


def test_phase_learn_quiz_constraints(skill_root: Path):
    text = (skill_root / "references" / "phase-learn.md").read_text()
    assert "quizzes/" in text
    assert "<details>" in text  # answer folding
    assert "wrong_questions" in text


def test_phase_learn_easter_egg_hook_at_end(skill_root: Path):
    text = (skill_root / "references" / "phase-learn.md").read_text()
    assert "easter-eggs.md" in text
    assert "末尾" in text


def test_phase_learn_400_line_constraint(skill_root: Path):
    text = (skill_root / "references" / "phase-learn.md").read_text()
    assert "400" in text  # the cap is mentioned
