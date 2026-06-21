from pathlib import Path


def test_phase_summary_has_four_steps(skill_root: Path):
    text = (skill_root / "references" / "phase-summary.md").read_text()
    for s in ["Step 1", "Step 2", "Step 3", "Step 4"]:
        assert s in text


def test_phase_summary_uses_three_evidence_sources(skill_root: Path):
    text = (skill_root / "references" / "phase-summary.md").read_text()
    assert "outline_baseline" in text
    assert "implicit_difficulties" in text
    assert "wrong_questions" in text


def test_phase_summary_weight_buckets(skill_root: Path):
    text = (skill_root / "references" / "phase-summary.md").read_text()
    for w in ["高权重", "中权重", "跳过"]:
        assert w in text


def test_phase_summary_high_weight_must_cite_user_difficulty(skill_root: Path):
    text = (skill_root / "references" / "phase-summary.md").read_text()
    assert "踩过的坑" in text


def test_phase_summary_exam_handoff_present(skill_root: Path):
    text = (skill_root / "references" / "phase-summary.md").read_text()
    assert "试题" in text
    assert "phase-exam" in text or "进入试题阶段" in text


def test_phase_summary_high_weight_has_concept_introduction_principle(skill_root: Path):
    text = (skill_root / "references" / "phase-summary.md").read_text()
    assert "是什么" in text
    assert "为什么引入" in text
