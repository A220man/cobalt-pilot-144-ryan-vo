# Product development plan

Each round completes one feature or repair. Future items are planned, not implemented claims.

## Current round

stability-frontmatter

## Roadmap

### sarek-fastq-validation-fix — Fix Sarek FASTQ samplesheet validation - BAM/BAI not required for FASTQ input

Status: done

Acceptance:
- FASTQ input rows pass validation without BAM/BAI columns
- BAM/CRAM input rows still require BAM/BAI columns
- Validation logic respects input_type conditional requirements from sarek.yaml config

Implementation: `bio-research/skills/nextflow-development/scripts/utils/validators.py`, `bio-research/skills/nextflow-development/scripts/config/pipelines/sarek.yaml`, `bio-research/skills/nextflow-development/scripts/generate_samplesheet.py`

Tests: `bio-research/skills/nextflow-development/tests/test_validators.py`

### stability-frontmatter — Add stability lifecycle frontmatter to skills (experimental/stable/deprecated)

Status: done

Acceptance:
- SKILL.md schema includes stability field with enum: experimental|stable|deprecated
- Existing skills updated with appropriate stability values
- Plugin README documents the stability field

Implementation: `bio-research/skills/deprecated-demo/SKILL.md (stability: deprecated)`, `bio-research/skills/experimental-demo/SKILL.md (stability: experimental)`, `bio-research/skills/stability-demo/SKILL.md (stability: stable)`, `bio-research/skills/stability.py (parse/read/validate stability frontmatter + CLI)`

Tests: `bio-research/skills/tests/test_skill_stability.py`, `bio-research/skills/tests/test_stability_module.py`

### chinese-content-quality-skill — Add Chinese content quality / anti-AI-slop skill for marketing plugin

Status: done

Acceptance:
- Skill detects 30+ banned Chinese AI filler phrases
- Skill enforces Chinese punctuation rules
- Skill provides 50+ recommended colloquial expressions
- 4-layer quality check system implemented

Implementation: `bio-research/skills/chinese_quality.py`

Tests: `bio-research/skills/tests/test_chinese_quality.py`

### stability-discovery — Agent-facing skill discovery/filter by stability lifecycle

Status: done

Acceptance:
- discover_skills(root) recursively finds every SKILL.md under a plugin pool
- filter_by_stability(root, value) returns only skills declaring that stability
- Unknown stability value raises ValueError; malformed skills are skipped
- CLI scans directories recursively and reports missing/invalid fields

Implementation: `bio-research/skills/stability.py (discover_skills, filter_by_stability, recursive CLI)`

Tests: `bio-research/skills/tests/test_stability_module.py`

