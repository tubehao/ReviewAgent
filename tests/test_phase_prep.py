from pathlib import Path


REQUIRED_SECTIONS = [
    "Step 1",
    "Step 2",
    "Step 3",
    "Step 4",
]

REQUIRED_KEYWORDS = [
    "src-index.json",
    "src-snapshot",
    "manifest.md",
    "outline.md",
    "unclassified",
    "exams/raw",
    "subagent",  # parallel dispatch
    "manifest",
    "确认",  # explicit user confirmation gate
]


def test_phase_prep_has_all_steps(skill_root: Path):
    text = (skill_root / "references" / "phase-prep.md").read_text()
    for s in REQUIRED_SECTIONS:
        assert s in text, f"missing {s}"


def test_phase_prep_documents_classification_rules(skill_root: Path):
    text = (skill_root / "references" / "phase-prep.md").read_text()
    # Spec section 4 Step 1: keyword rules
    for kw in ["slide", "课件", "真题", "syllabus", "讲稿", "transcript"]:
        assert kw in text, f"missing classification keyword {kw}"


def test_phase_prep_mentions_confirmation_gate(skill_root: Path):
    text = (skill_root / "references" / "phase-prep.md").read_text()
    assert "确认" in text
    assert "快照" in text or "snapshot" in text.lower()


def test_phase_prep_dispatches_parallel_subagents(skill_root: Path):
    text = (skill_root / "references" / "phase-prep.md").read_text()
    assert "并行" in text or "parallel" in text.lower()
    assert "subagent" in text.lower() or "子 agent" in text or "子agent" in text


def test_phase_prep_required_keywords(skill_root: Path):
    text = (skill_root / "references" / "phase-prep.md").read_text()
    for kw in REQUIRED_KEYWORDS:
        assert kw in text, f"missing keyword {kw}"
