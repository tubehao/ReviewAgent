from pathlib import Path


def test_outline_template_exists_and_declares_tiers(skill_root: Path):
    text = (skill_root / "assets" / "outline-template.md").read_text()
    assert "[重点]" in text
    assert "[重要]" in text
    assert "[了解]" in text


def test_outline_template_explains_user_editing_convention(skill_root: Path):
    text = (skill_root / "assets" / "outline-template.md").read_text()
    assert "删除" in text
    assert "~~" in text  # strikethrough convention
    assert "来源" in text  # source citation requirement


def test_outline_template_shows_format_example(skill_root: Path):
    text = (skill_root / "assets" / "outline-template.md").read_text()
    # Must contain at least one fully-formed example line
    assert "—" in text  # the em-dash used in the line format
