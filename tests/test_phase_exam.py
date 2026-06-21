# tests/test_phase_exam.py
from pathlib import Path


def test_phase_exam_is_stub_with_placeholder_message(skill_root: Path):
    text = (skill_root / "references" / "phase-exam.md").read_text()
    assert "试题阶段正在开发中" in text
    assert "exams/raw" in text


def test_phase_exam_documents_full_future_design(skill_root: Path):
    text = (skill_root / "references" / "phase-exam.md").read_text()
    # Future design must be retained as a reference, even if not executed
    assert "by-topic" in text
    assert "mock-" in text
    assert "模拟卷" in text


def test_phase_exam_explicitly_blocks_execution(skill_root: Path):
    text = (skill_root / "references" / "phase-exam.md").read_text()
    # Must call out: do not actually generate anything in MVP
    assert "MVP" in text or "当前版本不执行" in text
