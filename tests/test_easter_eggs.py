import re
from pathlib import Path

import yaml


def _extract_yaml_block(text: str) -> dict:
    m = re.search(r"```yaml\n(.*?)```", text, re.DOTALL)
    assert m, "no fenced yaml block found in easter-eggs.md"
    return yaml.safe_load(m.group(1))


def test_easter_eggs_has_pool_with_short_and_long(skill_root: Path):
    text = (skill_root / "references" / "easter-eggs.md").read_text()
    data = _extract_yaml_block(text)
    assert "pool" in data
    assert "short" in data["pool"]
    assert "long" in data["pool"]


def test_short_pool_entries_are_short(skill_root: Path):
    text = (skill_root / "references" / "easter-eggs.md").read_text()
    data = _extract_yaml_block(text)
    for entry in data["pool"]["short"]:
        assert "\n" not in entry, f"short entry should be single line: {entry!r}"
        assert len(entry) <= 60, f"short entry too long: {entry!r}"


def test_required_built_in_short_entries_present(skill_root: Path):
    text = (skill_root / "references" / "easter-eggs.md").read_text()
    data = _extract_yaml_block(text)
    required = ["一章没看。", "热带风味。"]
    for r in required:
        assert r in data["pool"]["short"], f"missing required entry: {r}"


def test_long_pool_contains_ball_meme(skill_root: Path):
    text = (skill_root / "references" / "easter-eggs.md").read_text()
    data = _extract_yaml_block(text)
    joined = "\n".join(data["pool"]["long"])
    assert "一边看球" in joined
    assert "良性循环" in joined


def test_rules_document_render_position_and_caps(skill_root: Path):
    text = (skill_root / "references" / "easter-eggs.md").read_text()
    # Must call out: end-of-response, 2/session cap, ~30% trigger, user pool merge
    assert "响应末尾" in text or "末尾" in text
    assert "session" in text.lower() or "会话" in text
    assert "easter-eggs.user.md" in text
    assert "少废话" in text  # implicit off-signal
