# Changelog

## 1.13.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.12.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.11.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.10.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.9.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.9.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

### Added
- **stability-discovery**: `discover_skills()` and `filter_by_stability()` in
  `bio-research/skills/stability.py` let an agent scan a plugin pool and select
  skills by lifecycle (`experimental` | `stable` | `deprecated`). CLI now scans
  directories recursively. Tests: `bio-research/skills/tests/test_stability_module.py`.

## 1.8.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.7.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.6.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.5.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.4.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.3.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.2.0 — 2026-11-08

### Fixed
- **Sarek FASTQ validation** (Issue #1297): FASTQ input rows no longer incorrectly require BAM/BAI columns. Validation now respects `input_type` conditional requirements from `sarek.yaml` config.
  - `bio-research/skills/nextflow-development/scripts/utils/validators.py` - Fixed conditional validation logic
  - `bio-research/skills/nextflow-development/scripts/config/pipelines/sarek.yaml` - Pipeline configuration with conditional column requirements
  - `bio-research/skills/nextflow-development/scripts/generate_samplesheet.py` - Samplesheet generation script
  - `bio-research/skills/nextflow-development/tests/test_validators.py` - Comprehensive tests (7 tests passing)

### Verified
- FASTQ input rows pass validation without BAM/BAI columns
- BAM/CRAM input rows still require BAM/BAI columns
- All 7 unit tests pass
- End-to-end integration tests pass

## 1.1.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.0.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.
