"""
Tests for the Chinese content quality checker / anti-AI-slop skill.
"""

import sys
from pathlib import Path

# Add skills to path
sys.path.insert(0, str(Path(__file__).parent))

from chinese_quality import detect_chinese_slop, assess_quality, replace_slop_with_natural


def test_detect_no_slop():
    """Text with no banned phrases should pass clean."""
    clean_text = "这是一个很好的文章，内容很有深度。"
    result = detect_chinese_slop(clean_text)
    assert result["has_slop"] is False, f"Clean text should have no slop, got: {result}"
    assert result["count"] == 0
    print("✓ Clean text detected correctly")


def test_detect_banned_phrases():
    """Banned phrases should be detected."""
    text_with_slop = "总的来说，这个方案很好。可以看到很多好处。"
    result = detect_chinese_slop(text_with_slop)
    assert result["has_slop"] is True, f"Text with slop should be detected, got: {result}"
    assert result["count"] > 0, "Should detect at least one banned phrase"
    print(f"✓ Banned phrases detected: {result['detected']} (count: {result['count']})")


def test_assess_quality_no_slop():
    """Clean text should get high quality grade."""
    clean_text = "这是一个很好的文章，内容很有深度。"
    assessment = assess_quality(clean_text)
    assert assessment["grade"] in ("A", "B"), f"Clean text should get A or B grade, got: {assessment}"
    assert assessment["score"] >= 70
    assert assessment["has_slop"] is False
    print(f"✓ Clean text quality: score={assessment['score']}, grade={assessment['grade']}")


def test_assess_quality_with_slop():
    """Text with banned phrases should get lower grade."""
    sloppy_text = "总的来说，这个方案很好。可以说它很不错。"
    assessment = assess_quality(sloppy_text)
    assert assessment["grade"] in ("C", "D", "F"), f"Sloppy text should get C or lower, got: {assessment}"
    assert assessment["has_slop"] is True
    assert len(assessment["issues"]) > 0
    print(f"✓ Sloppy text quality: score={assessment['score']}, grade={assessment['grade']}, issues={assessment['issues']}")


def test_assess_empty_text():
    """Empty text should be handled gracefully."""
    assessment = assess_quality("")
    assert assessment["score"] >= 0
    assert assessment["grade"] is not None
    print(f"✓ Empty text handled: score={assessment['score']}, grade={assessment['grade']}")


def test_multiple_banned_phrases():
    """Multiple different banned phrases should all be counted."""
    text = "总的来说，需要注意的是，可以看到，总之这个方案..."
    result = detect_chinese_slop(text)
    assert result["count"] >= 2, f"Should detect multiple phrases, got count={result['count']}"
    print(f"✓ Multiple phrases detected: count={result['count']}, phrases={result['detected']}")


if __name__ == "__main__":
    print("Running Chinese quality tests...\n")

    test_detect_no_slop()
    test_detect_banned_phrases()
    test_assess_quality_no_slop()
    test_assess_quality_with_slop()
    test_assess_empty_text()
    test_multiple_banned_phrases()

    print("\n✓ All tests passed!")
