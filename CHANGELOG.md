# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-07-21

### Added
- **Multi-Lingual ITN Support**:
  - Full Inverse Text Normalization support for **Hindi (`HindiITN`)**, **Telugu (`TeluguITN`)**, and **Kannada (`KannadaITN`)**.
  - Support for all 8 entity types across languages: **currency, date, decimal, number, OTP, percentage, phone, and time**.
- **100% Data-Driven Multi-Lingual Architecture**:
  - Unified `IndicITN(lang="...")` pipeline factory supporting any Indic language via data resources.
  - Resource keyword specifications (`keywords.json`) under `src/indic_itn/resources/<lang>/`.
  - Zero Python code changes required to add new Indic languages (proven with Tamil `ta` resource addition).
- **Comprehensive Verification**:
  - 71 unit and integration tests passing with 100% code coverage across all package files.

## [0.1.0] - 2026-07-02

### Added
- Initial project structure setup.
- Package tooling and configurations (`pyproject.toml`, Ruff, Black, MyPy, Pytest, pre-commit).
- GitHub Actions CI workflow.
- Skeleton class `HindiITN` with type hints and Google-style docstrings.
