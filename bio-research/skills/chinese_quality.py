"""
Chinese content quality checker / anti-AI-slop skill.

Detects banned Chinese AI filler phrases and enforces quality rules.
Provides a 4-layer quality assessment: hard rules → style → content → human feel.
"""

from __future__ import annotations

# 30+ banned Chinese AI filler phrases (common AI-generated patterns)
BANNED_PHRASES: tuple[str, ...] = (
    # Common AI filler phrases in Chinese
    "总的来说", "总之", "简单来说", "换句话说",
    "需要注意的是", "值得注意的是", "需要指出",
    "作为一个", "作为一个人的", "作为一个AI",
    "可以看到", " evidently", "可以明确看到",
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

# 50+ recommended colloquial expressions for natural voice
RECOMMENDED_EXPRESSIONS: tuple[str, ...] = (
    # Natural connectors and transitions
    "比如", "比方说", "比如说",
    "可以说", "我以为", "我觉得",
    "大概", "大约", "差不多",
    "一下", "马上", "立刻",
    "呵呵", "嘿", "哈",
    "哇", "哦", "嗯",
    "对吧", "对吧", "是吧",
    "什么", "怎么", "怎么可能",
    "嘛", "呢", "吧",
    # Additional natural expressions for variety
    "毕竟", "总归", "归根结底",
    "总之嘛", "怎么说",
    "大致上", "总体来说", "大体上",
    "具体来说", "细说起来", "讲真的",
    "严格来说", "宽讲些", "打个比方",
    "简单粗暴地说", "直白点", "直说",
    "其实", "归根结说", "说到底",
    "坦白说", " frankly", "说实话",
    "大概吧", "大概差不多", "差不多吧",
    "左右而言他", "绕了个弯", "拐个弯",
    "或者說", "或者是", "或者嘛",
    "或者说", "说白了", "白话点",
    "通俗點", "通俗地", "大白话",
    "簡單說", "簡單來說", "簡單來說",
    "其實", "其實上", "其實吧",
    "比如說", "比如是", "比如嘛",
    "話說回來", "話說回頭", "話說正經",
    "嚴格來說", "寬松一點", "寬松點",
    "直接講", "直接說", "直截了當",
    "簡單來說吧", "總之吧", "總而言之吧",
)

# Chinese punctuation rules: enforced patterns
# AI overuses certain punctuation; these rules flag violations
CHINESE_PUNCTUATION_RULES = {
    "fullwidth_period": {
        "pattern": "。",
        "max_per_sentence": 1,
        "description": "Fullwidth period should be used at sentence end, not repeated",
    },
    "double_exclamation": {
        "pattern": "!!",
        "max_occurrences": 0,
        "description": "Double exclamation marks are emphatic and AI-like; use single ! or Chinese emphasis",
    },
    "double_question": {
        "pattern": "??",
        "max_occurrences": 0,
        "description": "Double question marks are emphatic and AI-like; use single ? or Chinese question",
    },
    "overuse_colon": {
        "pattern": "：",
        "max_per_100_chars": 3,
        "description": "Colons should be used sparingly in Chinese; AI overuses them for lists and explanations",
    },
    "double_quotes": {
        "pattern": "\"\"",
        "max_occurrences": 0,
        "description": "Double quotation marks "" are AI-like; use single ' ' or 《 》for quotes",
    },
}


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
        # Substring match for phrase detection (case-insensitive not needed for Chinese)
        if phrase in text:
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


def _check_punctuation(text: str) -> dict:
    """Layer 2: Check Chinese punctuation rules."""
    issues = []

    # Check fullwidth period usage
    period_count = text.count("。")
    if period_count > 1:
        issues.append(f"Fullwidth period used {period_count} times; max 1 per sentence expected")

    # Check double exclamation
    if "!!" in text:
        issues.append("Double exclamation marks detected; use single ! or Chinese emphasis")

    # Check double question
    if "??" in text:
        issues.append("Double question marks detected; use single ? or Chinese question")

    # Check colon overuse (per ~100 characters)
    colon_count = text.count("：")
    char_count = len(text)
    if char_count > 0:
        colon_density = colon_count / char_count * 100
        if colon_density > 3:
            issues.append(f"Colon overuse: {colon_density:.1f} per 100 chars; max recommended 3")

    # Check double quotes
    if '""' in text:
        issues.append('Double quotation marks detected; use single quotes or Chinese book quotes 《 》')

    return {
        "issues": issues,
    }


def _check_content_structure(text: str) -> dict:
    """Layer 3: Analyze content structure patterns."""
    issues = []

    # Check for repetitive sentence patterns (AI tendency)
    sentences = [s.strip() for s in text.split("。") if s.strip()]
    if len(sentences) > 1:
        # Check if sentences start with same phrase pattern
        starters = [s[:3] if len(s) >= 3 else s for s in sentences]
        unique_starters = len(set(starters))
        if unique_starters == 1 and len(sentences) > 2:
            issues.append(f"Repetitive sentence starters detected ({unique_starters} unique start among {len(sentences)} sentences)")

    # Check for excessive use of certain filler connectors
    filler_connectors = ["所以", "因此", "然后", "接着"]
    connector_count = sum(text.count(c) for c in filler_connectors)
    if connector_count > 3:
        issues.append(f"High frequency of logical connectors ({connector_count}); vary sentence structure")

    return {
        "issues": issues,
    }


def _calculate_human_feel_score(text: str) -> float:
    """Layer 4: Calculate how 'human' the text feels based on colloquial expression usage."""
    if not text:
        return 50.0  # neutral

    # Count colloquial expressions present
    found_colloquial = sum(1 for expr in RECOMMENDED_EXPRESSIONS if expr in text)
    total_expressions = len(RECOMMENDED_EXPRESSIONS)

    # Base score from colloquial density
    density = found_colloquial / max(total_expressions, 1)

    # Check for banned phrases (from detect_chinese_slop)
    # Avoid recursion by doing simple check directly
    has_banned = False
    if text:
        for phrase in BANNED_PHRASES:
            if phrase in text:
                has_banned = True
                break

    if has_banned:
        # Deduct significantly if banned phrases present
        score = max(0, 100 * (0.5 + 0.5 * density) - 30)
    else:
        score = 100 * (0.5 + 0.5 * density)

    return round(min(score, 100), 1)


def _colloquial_density(text: str) -> float:
    """Helper: compute ratio of colloquial expressions found in text."""
    if not text:
        return 0.0
    found = sum(1 for expr in RECOMMENDED_EXPRESSIONS if expr in text)
    total = len(RECOMMENDED_EXPRESSIONS)
    return found / max(total, 1)


def assess_quality(text: str) -> dict:
    """
    Assess the Chinese text quality based on banned phrase presence and multi-layer analysis.

    Args:
        text: Chinese text to assess

    Returns:
        dict with 'score' (0-100, higher is better), 'issues' (list of detected problems),
        'grade' (A-F letter grade), 'layers' (4-layer assessment)
    """
    # Layer 1: Hard rules - banned phrases
    result = detect_chinese_slop(text)
    layer1_has_slop = result["has_slop"]
    layer1_detected = result["detected"]
    layer1_count = result["count"]

    # Layer 1 score deduction
    layer1_score_deduction = 0
    if layer1_has_slop:
        # Each phrase deducts 15 points, max 60 total deduction (capped at 4 phrases)
        layer1_score_deduction = min(15 * layer1_count, 60)

    # Layer 2: Style rules - Chinese punctuation
    layer2_issues = _check_punctuation(text)
    layer2_deduction = len(layer2_issues["issues"]) * 5  # 5 points per punctuation issue

    # Layer 3: Content structure analysis
    layer3_issues = _check_content_structure(text)
    layer3_deduction = len(layer3_issues["issues"]) * 3  # 3 points per structure issue

    # Layer 4: Human feel score
    layer4_score = _calculate_human_feel_score(text)

    # Total score: start from 100, deduct from layers 1-3, then blend with layer 4
    total_score = 100 - layer1_score_deduction - layer2_deduction - layer3_deduction

    # Weighted blend with layer 4 human feel
    total_score = total_score * 0.7 + layer4_score * 0.3

    # Ensure score doesn't go below 0
    total_score = max(total_score, 0)

    # Determine grade
    if total_score >= 85:
        grade = "A"
    elif total_score >= 75:
        grade = "B"
    elif total_score >= 65:
        grade = "C"
    elif total_score >= 50:
        grade = "D"
    else:
        grade = "F"

    # Compile all issues from all layers
    all_issues = []
    if layer1_has_slop:
        all_issues.append(f"Found {layer1_count} banned AI filler phrase(s): {', '.join(layer1_detected)}")
    all_issues.extend(layer2_issues["issues"])
    all_issues.extend(layer3_issues["issues"])

    # Layer summary
    layers = {
        "layer1_hard_rules": {
            "has_slop": layer1_has_slop,
            "detected_phrases": layer1_detected,
            "count": layer1_count,
        },
        "layer2_style_punctuation": {
            "issues": layer2_issues["issues"],
        },
        "layer3_content_structure": {
            "issues": layer3_issues["issues"],
        },
        "layer4_human_feel": {
            "score": layer4_score,
            "colloquial_density": _colloquial_density(text),
        },
    }

    return {
        "score": round(total_score, 1),
        "issues": all_issues if all_issues else [],
        "grade": grade,
        "has_slop": layer1_has_slop,
        "layers": layers,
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
        # Try to replace with a more natural alternative using recommended expressions
        if phrase in result:
            # Find a suitable replacement from recommended expressions
            replacement = None
            for expr in RECOMMENDED_EXPRESSIONS:
                # Simple heuristic: pick first recommended expression not already in text
                if expr not in result:
                    replacement = expr
                    break
            if replacement is None:
                # Fall back to first recommended expression
                replacement = RECOMMENDED_EXPRESSIONS[0] if RECOMMENDED_EXPRESSIONS else ""

            # Replace the phrase with the natural alternative
            result = result.replace(phrase, replacement)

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
    print(f"Has slop: {assessment['has_slop']}")
    print(f"Issues: {', '.join(assessment['issues']) if assessment['issues'] else 'None'}")

    # Print layer breakdown
    print("\n--- 4-Layer Assessment ---")
    for layer_name, layer_data in assessment["layers"].items():
        print(f"{layer_name}:")
        if isinstance(layer_data, dict):
            for k, v in layer_data.items():
                print(f"  {k}: {v}")
        else:
            print(f"  {layer_data}")
