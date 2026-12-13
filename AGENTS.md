# AGENTS.md — StudyToStream (`xp-grinder`)

Guidance for coding agents and LLMs working in this repository.

## 1. Architecture & Dependency Rules

This project follows **Hexagonal Architecture (Ports & Adapters)**:

- **`xp_grinder/domain/`** — Pure business logic only.
  - **Strict constraint** (enforced by `tests/test_hexagonal_architecture.py`): must **never** import `xp_grinder.application`, `xp_grinder.adapters`, `argparse`, `pathlib`, or perform file/clock I/O.
  - Canonical subject keys are the French Pronote names in `xp_grinder/domain/subjects.py` (`SUBJECT_NAMES`). Input adapters normalize aliases with `resolve_subject_alias()`; output adapters translate with `translate_subject()`.
- **`xp_grinder/application/`** — Use cases and `Protocol` ports.
  - `ports.py` defines `GradeReportReader`, `ScheduleRenderer`, `ScheduleWriter`, and `ClockPort`.
  - `use_cases.py` defines `GenerateScheduleUseCase.execute(GenerateScheduleRequest) -> StudyPlan`.
- **`xp_grinder/adapters/`** — Concrete I/O, formatting, and CLI adapters.
  - `cli.py` is the composition root (`create_use_case()`), supporting `--input` (`PronoteTextGradeReader`) and `--pronote` (`PronoteClientGradeReader`).
  - `pronote_client.py` loads `PRONOTE_USERNAME`, `PRONOTE_PASSWORD`, and optional `PRONOTE_URL` from `.env`, selects the first child (single-child mode), builds a hierarchical `SubjectHierarchyNode` view (`Par matière`), and maps it to `GradeReport`.
  - `i18n.py` holds all UI/CLI translations (`fr`, `en`, `de`, `ka`) and `format_date` / `cap_first`.
- **`xp-grinder.py`** — Thin executable wrapper calling `xp_grinder.adapters.cli.main()`.

## 2. Key Invariants & Non-Obvious Edge Cases

1. **Weekday & Weekend Time Completion (`domain/services.py`)**:
   - `_build_period_plans()` shares allocation logic for both weekdays (Mon–Thu, base `30`, target `120`) and weekends (Fri–Sun, base `20`, target `210`).
   - Weekend pages pull from `weekend_pool` (`Priority` + `Standard`, i.e. `< 18.0`, ordered by ascending average).
   - If `under_16_subjects` is empty (e.g. all subjects `>= 16.0` or empty input), `fallback_subjects` falls back to all detected subjects (or `[]` on empty files) to prevent `ZeroDivisionError` in modulo indexing.
2. **Georgian (`ka`) Capitalization (`adapters/i18n.py`)**:
   - Never apply `.capitalize()` or `.upper()` to Georgian headings: Python converts Mkhedruli into all-caps Mtavruli (`U+1C90..U+1CBF`). Use `cap_first(text, lang)`, which skips `ka` and preserves internal casing for `en`/`de`.
3. **Date Wrapping (`domain/services.py:compute_week_dates`)**:
   - `week_monday` is `reference_date` if Monday, otherwise next Monday.
   - Daily slots `0..6` (Mon..Sun) use `i + 7 - wday if i < wday else i - wday`, mapping each day to the next occurrence on or after `reference_date`.
4. **CLI Date Flags (`adapters/cli.py`)**:
   - `--print-date` is the default (`print_date=True`); `--no-print-date` sets `print_date=False`.
   - Uses a mutually exclusive group with `store_true` / `store_false` instead of `argparse.BooleanOptionalAction` because `BooleanOptionalAction` treats `--no-print-date` as a negation.
5. **Parser Guards (`adapters/grade_parser.py`)**:
   - Skips denominators `<= 0` (avoids `ZeroDivisionError`) and `> 150`.
   - Skips titles containing any keyword in `PARTICIPATION_KEYWORDS`.
   - Leaves `GradeTest.title = None` when a fraction immediately follows another fraction; `HtmlScheduleRenderer` fills `tr["default_test_title"]`.

## 3. Commands & Workflow

- **Run CLI**: `python3 xp-grinder.py --input moyennes-2026-12-11.txt --html semaine.html`
- **Install dev/test deps**: `uv sync`
- **Run full BDD + architecture suite**: `uv run pytest -v`
- **BDD convention**: Write or update Gherkin scenarios in `features/*.feature` first, then update `tests/conftest.py` / `tests/test_*.py` and code.
