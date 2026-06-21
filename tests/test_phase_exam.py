# tests/test_phase_exam.py
from pathlib import Path


def test_phase_exam_has_three_steps(skill_root: Path):
    text = (skill_root / "references" / "phase-exam.md").read_text()
    # Three top-level steps: aggregate / mock / grade
    assert "Step 1" in text
    assert "Step 2" in text
    assert "Step 3" in text
    # Each step has a Chinese-named purpose
    assert "聚合" in text
    assert "模拟卷" in text
    assert "打分" in text or "评分" in text


def test_phase_exam_documents_aggregation(skill_root: Path):
    text = (skill_root / "references" / "phase-exam.md").read_text()
    # Aggregation must scan exams/raw and produce by-topic output
    assert "exams/raw" in text
    assert "by-topic" in text
    # Per-paper subagents tag each question with concepts
    assert "subagent" in text.lower() or "子代理" in text
    # Tagged metadata persisted for downstream consumption
    assert "exams-index.json" in text or "exams/index.md" in text


def test_phase_exam_documents_mock_generation(skill_root: Path):
    text = (skill_root / "references" / "phase-exam.md").read_text()
    # Mock papers land at mock-<...>.md
    assert "mock-" in text
    # Weak-spot signals drive question selection
    assert "implicit_difficulties" in text
    assert "wrong_questions" in text
    # Weighting formula must be specified
    assert "weight" in text.lower() or "权重" in text


def test_phase_exam_blocks_verbatim_copy(skill_root: Path):
    text = (skill_root / "references" / "phase-exam.md").read_text()
    # Must explicitly forbid copying past exam questions verbatim
    # and document a hash-based collision check
    assert "hash" in text.lower() or "哈希" in text
    assert "不得" in text or "禁止" in text or "do NOT copy" in text or "不抄" in text


def test_phase_exam_documents_grading_feedback_loop(skill_root: Path):
    text = (skill_root / "references" / "phase-exam.md").read_text()
    # Grading writes mistakes back into wrong_questions for the chapter
    assert "wrong_questions" in text
    assert "chapter-state.json" in text
    # Graded artifact path is documented
    assert "graded" in text or "批改" in text


def test_phase_exam_writes_state(skill_root: Path):
    text = (skill_root / "references" / "phase-exam.md").read_text()
    # Phase transitions update state.json fields the schema knows
    assert "current_phase" in text
    assert "last_action" in text
    assert '"exam"' in text or "= \"exam\"" in text or "phase = \"exam\"" in text
