import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator


def _extract_json_blocks(text: str) -> list[dict]:
    return [json.loads(m) for m in re.findall(r"```json\n(.*?)```", text, re.DOTALL)]


def test_state_schema_doc_links_all_three_schemas(skill_root: Path):
    text = (skill_root / "references" / "state-schema.md").read_text()
    assert "state.schema.json" in text
    assert "chapter-state.schema.json" in text
    assert "src-index.schema.json" in text


def test_state_schema_doc_examples_validate(skill_root: Path):
    text = (skill_root / "references" / "state-schema.md").read_text()
    blocks = _extract_json_blocks(text)
    # Expect at least 3 examples (one per file)
    assert len(blocks) >= 3
    schemas = {
        name: json.loads((skill_root / "schemas" / name).read_text())
        for name in ["state.schema.json", "chapter-state.schema.json", "src-index.schema.json"]
    }
    # Match each example against the schema whose top-level required keys it satisfies
    matched = {name: False for name in schemas}
    for block in blocks:
        for name, schema in schemas.items():
            try:
                Draft202012Validator(schema).validate(block)
                matched[name] = True
                break
            except Exception:
                continue
    assert all(matched.values()), f"unmatched schemas: {matched}"
