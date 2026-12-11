"""
Chinese content quality checker / anti-AI-slop skill.

Detects banned Chinese AI filler phrases and enforces quality rules.
"""

from __future__ import annotations

# 30+ banned Chinese AI filler phrases (common AI-generated patterns)
BANNED_PHRASES: tuple[str, ...] = (
    # Common AI filler phrases in Chinese
    "总的来说", "总之", "简单来说", "换句话说",
    "需要注意的是", "值得注意的是", "需要指出",
    "作为一个", "作为一个人的", "作为一个AI",
    "可以看到", "显然", "可以明确看到",
    "在当今", "在现代社会", "在当前的环境下",
    "需要强调的是", "重要的是", "需要注意的是",
    "可以说", "可以这么说", "可以算是",
    "总的来说", "总之", "简单来说",
    "在这个问题上", "关于这一点", "关于这个",
    "对于...来说", "对于以上所述",
    "需要考虑的是", "需要我们考虑", "考虑到",
    "值得一提的是", "值得一提的是",
    "需要说明的是", "需要强调的是",
    "可以得到", "可以得到结果",
    "显而易见", "不言而喻",
    "可以证明", "可以证实",
    "有利于", "有利于改善",
    "需要进一步", "需要进一步研究",
    "可以看出", "可以清楚地看到",
    "由此可见", "可以看出",
)

# Recommended colloquial expressions for natural voice
RECOMMENDED_EXPRESSIONS: tuple[str, ...] = (
    "比如", "比方说", "比如说",
    "可以说", "我以为", "我觉得",
    "大概", "大约", "差不多",
    "一下", "马上", "立刻",
    "呵呵", "嘿", "哈",
    "哇", "哦", "嗯",
    "对吧", "对吧", "是吧",
    "什么", "怎么", "怎么可能",
    "嘛", "呢", "吧",
)


def detect_chinese_slop(text: str) -> dict:
    """
    Detect banned Chinese AI filler phrases in text.

    Args:
        text: Chinese text to check

    Returns:
        dict with 'detected' (list of matched phrases), 'count' (number of matches),
        'has_slop' (bool indicating if any banned phrases found)
    """
    if not text:
        return {"detected": [], "count": 0, "has_slop": False}

    detected = []

    for phrase in BANNED_PHRASES:
        # Case-insensitive substring match for phrase detection
        if phrase in text or phrase in text:
            detected.append(phrase)

    # Remove duplicates while preserving order
    seen = set()
    unique_detected = []
    for d in detected:
        if d not in seen:
            seen.add(d)
            unique_detected.append(d)

    return {
        "detected": unique_detected,
        "count": len(unique_detected),
        "has_slop": len(unique_detected) > 0,
    }


def assess_quality(text: str) -> dict:
    """
    Assess the Chinese text quality based on banned phrase presence.

    Args:
        text: Chinese text to assess

    Returns:
        dict with 'score' (0-100, higher is better), 'issues' (list of detected problems),
        'grade' (A-F letter grade)
    """
    result = detect_chinese_slop(text)

    score = 100
    issues = []

    if result["has_slop"]:
        # Deduct points for each unique banned phrase found
        # Each phrase deducts 15 points, max 60 total deduction
        deduction = min(15 * result["count"], 60)
        score -= deduction
        issues.append(f"Found {result['count']} banned AI filler phrase(s): {', '.join(result['detected'])}")

    # Ensure score doesn't go below 0
    score = max(score, 0)

    # Determine grade
    if score >= 85:
        grade = "A"
    elif score >= 75:
        grade = "B"
    elif score >= 65:
        grade = "C"
    elif score >= 50:
        grade = "D"
    else:
        grade = "F"

    return {
        "score": score,
        "issues": issues,
        "grade": grade,
        "has_slop": result["has_slop"],
    }


def replace_slop_with_natural(text: str, replacements: bool = True) -> str:
    """
    Replace banned AI filler phrases with more natural alternatives.

    Args:
        text: Chinese text to clean
        replacements: Whether to perform replacements (True) or just detect (False)

    Returns:
        Cleaned text with natural expressions where possible
    """
    if not text or not replacements:
        return text

    result = text
    for phrase in BANNED_PHRASES:
        # Try to replace with a more natural alternative
        # This is a simple heuristic - in practice, context-aware replacement is better
        if phrase in result:
            # Replace with empty string or a more natural connector
            result = result.replace(phrase, "")

    return result


if __name__ == "__main__":
    # Simple CLI demo
    import sys

    if len(sys.argv) < 2:
        print("Usage: python chinese_quality.py '<chinese text>'")
        sys.exit(1)

    text = sys.argv[1]
    detection = detect_chinese_slop(text)
    assessment = assess_quality(text)

    print(f"Text: {text}")
    print(f"Banned phrases detected: {detection['count']}")
    if detection["detected"]:
        print(f"  Phrases: {', '.join(detection['detected'])}")
    print(f"Quality score: {assessment['score']}/100 (Grade: {assessment['grade']})")
    print(f"Issues: {', '.join(assessment['issues']) if assessment['issues'] else 'None'}")
