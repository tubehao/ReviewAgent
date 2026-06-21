import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator


SCHEMA_NAMES = [
    "state.schema.json",
    "chapter-state.schema.json",
    "src-index.schema.json",
    "exams-index.schema.json",
]


@pytest.mark.parametrize("name", SCHEMA_NAMES)
def test_schema_is_valid_draft_2020_12(skill_root: Path, name: str):
    schema = json.loads((skill_root / "schemas" / name).read_text())
    Draft202012Validator.check_schema(schema)


def test_state_schema_accepts_minimal_valid(skill_root: Path):
    schema = json.loads((skill_root / "schemas" / "state.schema.json").read_text())
    sample = {
        "version": 1,
        "course_root": "/tmp/course",
        "current_phase": "prep",
        "preferences": {"easter_eggs": True, "verbosity": "normal"},
        "chapters": [],
        "exam_dates": {},
    }
    Draft202012Validator(schema).validate(sample)


def test_state_schema_rejects_unknown_phase(skill_root: Path):
    from jsonschema import ValidationError
    schema = json.loads((skill_root / "schemas" / "state.schema.json").read_text())
    bad = {
        "version": 1,
        "course_root": "/tmp/course",
        "current_phase": "bogus",
        "preferences": {"easter_eggs": True, "verbosity": "normal"},
        "chapters": [],
        "exam_dates": {},
    }
    with pytest.raises(ValidationError):
        Draft202012Validator(schema).validate(bad)


def test_chapter_state_schema_accepts_minimal(skill_root: Path):
    schema = json.loads((skill_root / "schemas" / "chapter-state.schema.json").read_text())
    sample = {
        "phase": "prep-done",
        "outline_baseline": {"hash": "abc123", "lines": ["[重点] foo"]},
        "implicit_difficulties": [],
        "wrong_questions": [],
        "completed_segments": [],
        "easter_eggs_fired": [],
        "outline_edits": [],
    }
    Draft202012Validator(schema).validate(sample)


def test_src_index_schema_accepts_minimal(skill_root: Path):
    schema = json.loads((skill_root / "schemas" / "src-index.schema.json").read_text())
    sample = {
        "files": [
            {
                "path": "src/讲义.pdf",
                "type": "课件",
                "size": 1234,
                "hash": "deadbeef",
                "status": "pending",
            }
        ],
        "moves": [],
    }
    Draft202012Validator(schema).validate(sample)


def test_exams_index_schema_accepts_minimal(skill_root: Path):
    schema = json.loads((skill_root / "schemas" / "exams-index.schema.json").read_text())
    sample = [
        {
            "exam": "2023期末.md",
            "q_num": "3(2)",
            "type": "计算",
            "concepts": ["卷积"],
            "stem": "求 x(t)*h(t) 当 ...",
            "answer": "y(t) = ...",
            "difficulty": "难",
            "stem_hash": "0123456789abcdef",
        }
    ]
    Draft202012Validator(schema).validate(sample)


def test_exams_index_schema_rejects_short_hash(skill_root: Path):
    from jsonschema import ValidationError
    schema = json.loads((skill_root / "schemas" / "exams-index.schema.json").read_text())
    bad = [
        {
            "exam": "2023期末.md",
            "q_num": "1",
            "type": "选择",
            "concepts": ["A"],
            "stem": "...",
            "stem_hash": "tooshort",
        }
    ]
    with pytest.raises(ValidationError):
        Draft202012Validator(schema).validate(bad)
