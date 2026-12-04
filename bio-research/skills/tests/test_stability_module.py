#!/usr/bin/env python3
"""Targeted tests for the skill stability frontmatter helper."""

import sys
from pathlib import Path

SKILLS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILLS_DIR))

from stability import (  # noqa: E402
    VALID_STABILITY,
    parse_frontmatter,
    read_stability,
    validate_skill_dir,
    validate_stability,
)


def test_valid_enum_values():
    assert VALID_STABILITY == ("experimental", "stable", "deprecated")


def test_parse_frontmatter_strips_quotes_and_ignores_comments():
    text = '---\nname: "x"\nstability: "stable"\n# comment\n---\n# Heading\n'
    fields = parse_frontmatter(text)
    assert fields == {"name": "x", "stability": "stable"}


def test_parse_frontmatter_without_fences_is_empty():
    assert parse_frontmatter("# Heading\nstability: stable\n") == {}


def test_demo_skills_declare_valid_stability():
    expected = {
        "stability-demo": "stable",
        "experimental-demo": "experimental",
        "deprecated-demo": "deprecated",
    }
    for name, value in expected.items():
        assert read_stability(SKILLS_DIR / name / "SKILL.md") == value
        assert validate_skill_dir(SKILLS_DIR / name) == []


def test_missing_stability_field_is_reported(tmp_path):
    skill = tmp_path / "SKILL.md"
    skill.write_text("---\nname: \"x\"\n---\n# Heading\n", encoding="utf-8")
    errors = validate_stability(skill)
    assert len(errors) == 1
    assert "missing required 'stability'" in errors[0]


def test_invalid_stability_value_is_reported(tmp_path):
    skill = tmp_path / "SKILL.md"
    skill.write_text("---\nstability: \"beta\"\n---\n", encoding="utf-8")
    errors = validate_stability(skill)
    assert len(errors) == 1
    assert "invalid stability 'beta'" in errors[0]


def test_missing_file_is_reported(tmp_path):
    errors = validate_stability(tmp_path / "nope.md")
    assert len(errors) == 1
    assert "file not found" in errors[0]


if __name__ == "__main__":
    import pytest

    raise SystemExit(pytest.main([__file__, "-v"]))


def test_discover_skills_is_recursive_and_sorted(tmp_path):
    from stability import discover_skills

    (tmp_path / "plugin-a" / "skills" / "s1").mkdir(parents=True)
    (tmp_path / "plugin-a" / "skills" / "s1" / "SKILL.md").write_text(
        '---\nstability: "stable"\n---\n', encoding="utf-8"
    )
    (tmp_path / "s2").mkdir()
    (tmp_path / "s2" / "SKILL.md").write_text(
        '---\nstability: "experimental"\n---\n', encoding="utf-8"
    )
    found = discover_skills(tmp_path)
    assert [p.name for p in found] == ["SKILL.md", "SKILL.md"]
    assert found == sorted(found)
    assert discover_skills(tmp_path / "missing") == []


def test_filter_by_stability_selects_matching_skills(tmp_path):
    from stability import filter_by_stability

    for name, value in [
        ("stable-one", "stable"),
        ("stable-two", "stable"),
        ("exp-one", "experimental"),
        ("dep-one", "deprecated"),
    ]:
        d = tmp_path / name
        d.mkdir()
        (d / "SKILL.md").write_text(
            f'---\nstability: "{value}"\n---\n', encoding="utf-8"
        )
    # A malformed skill must be skipped, not raise.
    bad = tmp_path / "broken"
    bad.mkdir()
    (bad / "SKILL.md").write_text("---\nname: x\n---\n", encoding="utf-8")

    stable = filter_by_stability(tmp_path, "stable")
    assert [p.parent.name for p in stable] == ["stable-one", "stable-two"]
    assert filter_by_stability(tmp_path, "deprecated")[0].parent.name == "dep-one"


def test_filter_by_stability_rejects_unknown_value(tmp_path):
    import pytest
    from stability import filter_by_stability

    with pytest.raises(ValueError):
        filter_by_stability(tmp_path, "beta")
