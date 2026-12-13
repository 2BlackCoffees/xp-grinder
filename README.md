# StudyToStream (`xp-grinder`)

> Turn Pronote-style grade reports into a structured weekly and weekend study checklist that unlocks YouTube (weekdays) and PS5 (weekends) screen time.

`xp-grinder` parses student grade reports, classifies subjects by priority, distributes test retakes (`< 16/20`), and fills daily exercise pages until weekday (`>= 120 min` YouTube) and weekend (`>= 210 min` / `3h30` PS5) time goals are completed. It outputs a standalone, printable HTML schedule in **French (`fr`)**, **English (`en`)**, **German (`de`)**, or **Georgian (`ka`)**.

---

## Table of Contents

- [How to Run It](#how-to-run-it)
- [How to Use It](#how-to-use-it)
- [Architecture & Main Classes](#architecture--main-classes)
- [Class Diagram](#class-diagram)
- [Sequence Diagram](#sequence-diagram)
- [How to Test](#how-to-test)

---

## How to Run It

### Prerequisites

- **Python 3.10+** (text-file mode needs no extra runtime packages; `--pronote` uses `pronotepy` and `python-dotenv`, installed via `uv sync`).
- **[uv](https://docs.astral.sh/uv/)** (manages `.venv`, `pronotepy`, `python-dotenv`, and the BDD test suite).

### Quick Start

**From a saved text file:**

```bash
python3 xp-grinder.py --input moyennes-2026-12-11.txt --html semaine.html
```

**Directly from Pronote (`--pronote`):**

1. Create `.env` from [.env.example](.env.example):

```env
PRONOTE_USERNAME=your_parent_username
PRONOTE_PASSWORD=your_parent_password
PRONOTE_URL=https://1090012w.index-education.net/pronote/parent.html
```

2. Run with `uv run`:

```bash
uv run python xp-grinder.py --pronote --html semaine.html
```

Then open `semaine.html` in any web browser (supports interactive checkboxes and print layout via `@media print`).

### Input File Format

Plain-text export listing each subject, its current average (optional), and individual test scores (`score/denominator`, comma or dot decimals):

```text
Mathématiques
17,56
Contruction °1
1,00/3

Histoire-géographie
13,81
DST traite
12,50
20 nov.
6,00/10
```

Subject names are matched case-insensitively across French, English, German, and Georgian aliases (`xp_grinder/domain/subjects.py`). Tests containing participation keywords (`participation`, `beteiligung`, `მონაწილეობა`) or denominators `<= 0` or `> 150` are automatically ignored.

---

## How to Use It

### CLI Options

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--input PATH` | — | Input grade report file (mutually exclusive with `--pronote`) |
| `--pronote` | — | Fetch grades directly from Pronote via `pronotepy` using `.env` |
| `--pronote-url URL` | `PRONOTE_URL` or `1090012w` parent URL | Override Pronote parent URL |
| `--period NAME` | `current_period` | Select a specific Pronote period (e.g. `Trimestre 1`) |
| `--env-file PATH` | `.env` | Path to `.env` credentials file |
| `--save-grades PATH` | — | Save the hierarchical (`Par matière`) Pronote export to a text file |
| `--html PATH` | `planning_revision.html` | Output HTML file path |
| `--from-date DATE` | current date | Reference date in `YYYY-MM-DD`, `DD/MM/YYYY`, or `DD-MM-YYYY` |
| `--lang LANG` | `fr` | Output language: `fr`, `en`, `de`, `ka` (or `french`, `english`, `german`, `georgian`) |
| `--print-date` | default | Print calendar dates alongside weekday names |
| `--no-print-date` | — | Print weekday names only (mutually exclusive with `--print-date`) |
| `-h`, `--help` | — | Show localized CLI help (combine with `--lang`) |

### Common Examples

```bash
# French schedule (default) starting from a specific date
python3 xp-grinder.py --input moyennes-2026-12-11.txt --html semaine.html --from-date 2026-12-14

# English schedule
python3 xp-grinder.py --input moyennes-2026-12-11.txt --html week_en.html --lang en

# German schedule without calendar dates
python3 xp-grinder.py --input moyennes-2026-12-11.txt --html woche_de.html --lang de --no-print-date

# Georgian schedule and Georgian CLI help
python3 xp-grinder.py --input moyennes-2026-12-11.txt --html week_ka.html --lang georgian
python3 xp-grinder.py --lang ka --help
```

### Scheduling & Scoring Rules

- **Subject Tiers (`ScheduleRules`)**:
  - **Excellence (`>= 18.0`)**: `40 min` YouTube (weekday) / `20 min` PS5 (weekend) per page. Contributes to the locked `18+` bonus (`round(90 * excellence_count / 13)` min/day on weekdays; `excellence_count * 20` min/day on weekends).
  - **Standard (`16.0 – 17.99`)**: `40 min` YouTube / `20 min` PS5 per page.
  - **Priority (`< 16.0`)**: `max(10, round(20 - (16.0 - avg) * 3))` PS5 min (`2 * weekend_minutes` on weekdays).
- **Retakes**: Individual scores `< 16.0/20` are distributed evenly across Mon–Thu (4 days) and Fri–Sun (3 days).
- **Weekdays (Mon–Thu)**: `30 min` base + `18+` bonus + retakes + exercise pages rotating `< 16` subjects until **at least `120 min`** YouTube is reached.
- **Weekends (Fri–Sun)**: `20 min` base + `18+` bonus + retakes + exercise pages rotating `< 18` subjects (`Priority` + `Standard`, ordered lowest average first) until **at least `210 min` (`3h30`)** PS5 cap is reached.

---

## Architecture & Main Classes

`xp-grinder` uses a **Hexagonal Architecture (Ports & Adapters)** so pure scheduling rules are completely decoupled from file I/O, HTML formatting, system clock, and CLI parsing.

```text
xp-grinder.py                        # Thin CLI entrypoint
xp_grinder/
├── domain/                          # Pure domain models, subject catalog & scheduling rules
│   ├── models.py
│   ├── subjects.py
│   └── services.py
├── application/                     # Driven ports & use case orchestration
│   ├── ports.py
│   └── use_cases.py
└── adapters/                        # Inbound (CLI) & outbound (I/O, HTML, clock, i18n) adapters
    ├── cli.py
    ├── grade_parser.py
    ├── pronote_client.py
    ├── html_renderer.py
    ├── file_writer.py
    ├── system_clock.py
    └── i18n.py
```

### Main Classes & Responsibilities

| Layer | Symbol | File | Responsibility |
| :--- | :--- | :--- | :--- |
| **Domain** | `ScheduleRules` | `xp_grinder/domain/models.py` | Immutable rule thresholds and reward constants |
| **Domain** | `GradeReport`, `GradeTest` | `xp_grinder/domain/models.py` | Normalized subject averages and `< 16/20` retake assessments |
| **Domain** | `SubjectBreakdown`, `SubjectStatus` | `xp_grinder/domain/models.py` | Per-subject tier (`EXCELLENCE`, `STANDARD`, `PRIORITY`) and minute values |
| **Domain** | `StudyPlan`, `DayPlan`, `TaskItem` | `xp_grinder/domain/models.py` | Complete 7-day plan, daily tasks, bonuses, and catch-up subjects |
| **Domain** | `generate_study_plan` | `xp_grinder/domain/services.py` | Pure scheduling engine producing `StudyPlan` from `GradeReport` |
| **Application** | `GradeReportReader`, `ScheduleRenderer`, `ScheduleWriter`, `ClockPort` | `xp_grinder/application/ports.py` | `Protocol` interfaces defining outbound boundaries |
| **Application** | `GenerateScheduleUseCase`, `GenerateScheduleRequest` | `xp_grinder/application/use_cases.py` | Orchestrates read → date resolution → domain plan → render → write |
| **Adapter (In)** | `cli.main`, `create_use_case` | `xp_grinder/adapters/cli.py` | Parses CLI flags, wires concrete adapters, prints localized status |
| **Adapter (Out)** | `PronoteTextGradeReader` | `xp_grinder/adapters/grade_parser.py` | Reads and parses Pronote plain-text grade reports |
| **Adapter (Out)** | `PronoteClientGradeReader` | `xp_grinder/adapters/pronote_client.py` | Logs into Pronote via `pronotepy`, builds hierarchical view, maps to `GradeReport` |
| **Adapter (Out)** | `HtmlScheduleRenderer` | `xp_grinder/adapters/html_renderer.py` | Renders `StudyPlan` to localized HTML (`fr`, `en`, `de`, `ka`) |
| **Adapter (Out)** | `FileScheduleWriter` | `xp_grinder/adapters/file_writer.py` | Writes rendered HTML output to disk |
| **Adapter (Out)** | `SystemClock` | `xp_grinder/adapters/system_clock.py` | Provides `datetime.now()` for default start-date resolution |

---

## Class Diagram

```mermaid
classDiagram
    direction TB

    class GenerateScheduleRequest {
        +str input_source
        +str output_destination
        +str|None from_date
        +bool print_date
        +str lang
    }

    class GenerateScheduleUseCase {
        -GradeReportReader _reader
        -ScheduleRenderer _renderer
        -ScheduleWriter _writer
        -ClockPort _clock
        -ScheduleRules _rules
        +execute(request: GenerateScheduleRequest) StudyPlan
    }

    class GradeReportReader {
        <<interface>>
        +read(source: str) GradeReport
    }

    class ScheduleRenderer {
        <<interface>>
        +render(plan: StudyPlan, lang: str, print_date: bool) str
    }

    class ScheduleWriter {
        <<interface>>
        +write(destination: str, content: str) None
    }

    class ClockPort {
        <<interface>>
        +now() datetime
    }

    class PronoteTextGradeReader {
        +read(source: str) GradeReport
        +parse_lines(lines: list~str~) GradeReport
    }

    class HtmlScheduleRenderer {
        +render(plan: StudyPlan, lang: str, print_date: bool) str
    }

    class FileScheduleWriter {
        +write(destination: str, content: str) None
    }

    class SystemClock {
        +now() datetime
    }

    class GradeReport {
        +dict~str, float~ subject_averages
        +list~GradeTest~ retake_tests
    }

    class StudyPlan {
        +datetime week_monday
        +str source_name
        +int detected_subjects_count
        +int excellence_count
        +int weekday_bonus_minutes
        +int weekend_bonus_minutes
        +list~SubjectBreakdown~ breakdowns
        +list~DayPlan~ weekdays
        +list~DayPlan~ weekend
    }

    class DayPlan {
        +datetime date
        +list~TaskItem~ tasks
        +int base_minutes
        +int bonus_minutes
        +int earned_minutes
        +str|None catchup_subject
        +total_minutes() int
    }

    class SubjectBreakdown {
        +str subject
        +float average
        +int weekday_minutes
        +int weekend_minutes
        +SubjectStatus status
    }

    class TaskItem {
        +str kind
        +str subject
        +int minutes
        +str|None title
        +float|None score_on_20
    }

    GenerateScheduleUseCase --> GenerateScheduleRequest : consumes
    GenerateScheduleUseCase --> GradeReportReader : reads via
    GenerateScheduleUseCase --> ClockPort : gets time via
    GenerateScheduleUseCase --> ScheduleRenderer : renders via
    GenerateScheduleUseCase --> ScheduleWriter : writes via
    GenerateScheduleUseCase ..> GradeReport : passes to domain
    GenerateScheduleUseCase ..> StudyPlan : produces

    GradeReportReader <|.. PronoteTextGradeReader : implements
    ScheduleRenderer <|.. HtmlScheduleRenderer : implements
    ScheduleWriter <|.. FileScheduleWriter : implements
    ClockPort <|.. SystemClock : implements

    StudyPlan *-- SubjectBreakdown : contains
    StudyPlan *-- DayPlan : weekdays and weekend
    DayPlan *-- TaskItem : contains
```

---

## Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant CLI as "cli.main (Inbound Adapter)"
    participant UC as "GenerateScheduleUseCase"
    participant Reader as "PronoteTextGradeReader"
    participant Clock as "SystemClock"
    participant Domain as "domain.services"
    participant Renderer as "HtmlScheduleRenderer"
    participant Writer as "FileScheduleWriter"

    User->>CLI: python3 xp-grinder.py --input grades.txt --lang en
    CLI->>CLI: pre-parse --lang and build localized ArgumentParser
    CLI->>UC: execute(GenerateScheduleRequest)
    UC->>Reader: read("grades.txt")
    alt File not found
        Reader-->>UC: raise GradeSourceNotFoundError
        UC-->>CLI: propagate GradeSourceNotFoundError
        CLI-->>User: print localized error message
    else File parsed
        Reader-->>UC: GradeReport
        UC->>Clock: now()
        Clock-->>UC: fallback_now (datetime)
        UC->>Domain: parse_reference_date(from_date, fallback_now)
        Domain-->>UC: reference_date
        UC->>Domain: generate_study_plan(report, source, reference_date, rules)
        Domain-->>UC: StudyPlan
        UC->>Renderer: render(plan, lang="en", print_date=True)
        Renderer-->>UC: html_content
        UC->>Writer: write("planning_revision.html", html_content)
        Writer-->>UC: ok
        UC-->>CLI: StudyPlan
        CLI-->>User: print localized success message
    end
```

---

## How to Test

The test suite uses **uv + pytest + pytest-bdd + BeautifulSoup4 + lxml** (`pyproject.toml`):

- **Gherkin BDD Specifications (`features/`)**:
  - `features/grade_parsing.feature` — Pronote parsing, denominator/participation filtering, `0/0` and empty-file corner cases.
  - `features/scoring_and_bonuses.feature` — `16.0` / `18.0` boundaries, `10 min` clamp, `18+` bonuses, all-`>=18` and no-`<16` corner cases.
  - `features/weekday_schedule.feature` — Mon–Thu retake distribution, `120 min` completion, and catch-up rotation.
  - `features/weekend_schedule.feature` — Fri–Sun retake distribution, `pool_source` lowest-average ordering, `210 min` completion, and full-rest behavior.
  - `features/dates_and_cli.feature` — `--print-date` default vs `--no-print-date`, `--from-date` formats, leap year, year boundary, and Sunday wrap.
  - `features/localization.feature` — `fr`, `en`, `de`, `ka`, language aliases, localized `--help`, and Georgian Mtavruli check.
- **Hexagonal Architecture Tests (`tests/test_hexagonal_architecture.py`)**:
  - Verifies in-memory execution of `GenerateScheduleUseCase` using fake ports.
  - Verifies via AST inspection that `xp_grinder/domain/` has zero imports from `adapters`, `application`, `argparse`, or `pathlib`.

### Running Tests

```bash
# Install test dependencies into .venv
uv sync

# Run all 60 BDD + architecture tests
uv run pytest -v

# Run a single feature test module
uv run pytest tests/test_weekend_schedule.py -v

# Filter scenarios by keyword
uv run pytest -k "georgian or sunday" -v
```
