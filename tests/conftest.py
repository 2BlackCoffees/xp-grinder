from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import re
import subprocess
import sys

from bs4 import BeautifulSoup, Tag
import pytest
from pytest_bdd import given, parsers, then, when

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = PROJECT_ROOT / "xp-grinder.py"

ALL_13_SUBJECTS = [
    "DNL HG ALL",
    "Arts plastiques",
    "Physique-Chimie",
    "Histoire-géographie",
    "ELCE Anglais",
    "Mathématiques",
    "Technologie",
    "Allemand",
    "Espagnol",
    "Français",
    "Anglais",
    "Latin",
    "SVT",
]

EARNED_MIN_RE = re.compile(r"(?:rapporte|earns|bringt|იძლევა)\s+(\d+)")
RETAKE_PREFIX_RE = re.compile(
    r"^(?:Refaire contrôle|Redo test|Test wiederholen|საკონტროლოს გადაბარება)"
)
PAGE_PREFIX_RE = re.compile(
    r"^(?:1 page d'exercice de|1 exercise page of|1 Übungsseite in|1 გვერდი სავარჯიშო:)"
)
MTAVRULI_RE = re.compile(r"[\u1C90-\u1CBF]")


@dataclass
class RunContext:
  input_path: Path | None = None
  output_path: Path | None = None
  returncode: int | None = None
  stdout: str = ""
  stderr: str = ""
  html_text: str = ""
  soup: BeautifulSoup | None = None
  lang: str = "fr"
  extra_args: list[str] = field(default_factory=list)


@pytest.fixture
def ctx(tmp_path: Path) -> RunContext:
  return RunContext(output_path=tmp_path / "output.html")


def run_cli(
    ctx: RunContext,
    args: list[str],
    expect_html: bool = True,
) -> None:
  cmd = [sys.executable, str(SCRIPT_PATH), *args]
  proc = subprocess.run(
      cmd,
      cwd=str(PROJECT_ROOT),
      capture_output=True,
      text=True,
      encoding="utf-8",
  )
  ctx.returncode = proc.returncode
  ctx.stdout = proc.stdout
  ctx.stderr = proc.stderr
  if expect_html and ctx.output_path and ctx.output_path.exists():
    ctx.html_text = ctx.output_path.read_text(encoding="utf-8")
    ctx.soup = BeautifulSoup(ctx.html_text, "lxml")
  else:
    ctx.html_text = ""
    ctx.soup = None


def parse_sections(soup: BeautifulSoup) -> tuple[list[tuple[str, Tag]], list[tuple[str, Tag]]]:
  """Split daily <h3> + <ul> blocks into weekday (4) and weekend (3) lists."""
  h2_tags = soup.find_all("h2")
  assert len(h2_tags) >= 4, f"Expected at least 4 <h2> sections, got {len(h2_tags)}"
  weekday_h2 = h2_tags[2]
  weekend_h2 = h2_tags[3]

  weekdays: list[tuple[str, Tag]] = []
  weekend: list[tuple[str, Tag]] = []

  current_bucket: list[tuple[str, Tag]] | None = None
  for el in soup.body.children:
    if not isinstance(el, Tag):
      continue
    if el == weekday_h2:
      current_bucket = weekdays
    elif el == weekend_h2:
      current_bucket = weekend
    elif el.name == "h3" and current_bucket is not None:
      ul = el.find_next_sibling("ul")
      assert ul is not None, f"Missing <ul> after <h3>{el.get_text()}</h3>"
      current_bucket.append((el.get_text(strip=True), ul))

  return weekdays, weekend


def get_summary_items(soup: BeautifulSoup) -> list[str]:
  h2_summary = soup.find_all("h2")[0]
  ul = h2_summary.find_next_sibling("ul")
  assert ul is not None
  return [li.get_text(" ", strip=True) for li in ul.find_all("li", recursive=False)]


def get_breakdown_rows(soup: BeautifulSoup) -> list[list[str]]:
  table = soup.find("table")
  assert table is not None
  rows = []
  for tr in table.find_all("tr")[1:]:
    cells = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
    rows.append(cells)
  return rows


def get_checkbox_task_texts(ul: Tag) -> list[str]:
  """Return mandatory task texts (checkbox items outside .secours-box)."""
  tasks = []
  for li in ul.find_all("li", recursive=False):
    if li.find(class_="secours-box"):
      continue
    if li.find("input", {"type": "checkbox"}):
      tasks.append(li.get_text(" ", strip=True))
  return tasks


def get_retake_tasks(ul: Tag) -> list[str]:
  return [t for t in get_checkbox_task_texts(ul) if RETAKE_PREFIX_RE.search(t)]


def get_page_tasks(ul: Tag) -> list[str]:
  return [t for t in get_checkbox_task_texts(ul) if PAGE_PREFIX_RE.search(t)]


def get_day_earned_minutes(ul: Tag) -> int:
  total = 0
  for text in get_checkbox_task_texts(ul):
    match = EARNED_MIN_RE.search(text)
    if match:
      total += int(match.group(1))
  return total


def get_day_bonus_minutes(ul: Tag) -> int:
  for li in ul.find_all("li", recursive=False):
    if li.find(class_="locked"):
      m = re.search(r"\+(\d+)", li.get_text(" ", strip=True))
      if m:
        return int(m.group(1))
  return 0


def get_catchup_text(ul: Tag) -> str:
  box = ul.find(class_="secours-box")
  assert box is not None, "Expected .secours-box in day <ul>"
  return box.get_text(" ", strip=True)


# --- GIVEN STEPS ---


@given("a grade report containing:")
def given_grade_report_docstring(
    ctx: RunContext, tmp_path: Path, docstring: str
) -> None:
  path = tmp_path / "grades.txt"
  path.write_text(docstring, encoding="utf-8")
  ctx.input_path = path


@given(parsers.parse('the sample grade report "{filename}"'))
def given_sample_grade_report(ctx: RunContext, filename: str) -> None:
  path = PROJECT_ROOT / "tests" / "test_data" / filename
  assert path.exists(), f"Sample file not found: {path}"
  ctx.input_path = path


@given(
    parsers.parse(
        "a grade report with {count_18:d} subjects at {avg_18:g} and"
        " {count_prio:d} priority subject at {avg_prio:g}"
    )
)
def given_custom_18_and_prio_report(
    ctx: RunContext,
    tmp_path: Path,
    count_18: int,
    avg_18: float,
    count_prio: int,
    avg_prio: float,
) -> None:
  lines = []
  idx = 0
  for _ in range(count_18):
    lines.append(ALL_13_SUBJECTS[idx])
    lines.append(f"{avg_18:.2f}".replace(".", ","))
    idx += 1
  for _ in range(count_prio):
    lines.append(ALL_13_SUBJECTS[idx])
    lines.append(f"{avg_prio:.2f}".replace(".", ","))
    idx += 1
  path = tmp_path / "custom_grades.txt"
  path.write_text("\n".join(lines), encoding="utf-8")
  ctx.input_path = path


@given("a grade report with 1 priority subject at 14.0 and no 18+ subjects")
def given_no_18_plus_report(ctx: RunContext, tmp_path: Path) -> None:
  path = tmp_path / "no_18_plus.txt"
  path.write_text("Latin\n14,00\n", encoding="utf-8")
  ctx.input_path = path


@given(
    parsers.parse(
        'a grade report where all 13 known subjects have average "{avg}"'
    )
)
def given_all_13_subjects_same_avg(
    ctx: RunContext, tmp_path: Path, avg: str
) -> None:
  lines = []
  for subj in ALL_13_SUBJECTS:
    lines.extend([subj, avg])
  path = tmp_path / "all_13.txt"
  path.write_text("\n".join(lines), encoding="utf-8")
  ctx.input_path = path


# --- WHEN STEPS ---


@when("I generate the schedule with default options")
def when_generate_default(ctx: RunContext) -> None:
  assert ctx.input_path is not None
  assert ctx.output_path is not None
  run_cli(
      ctx,
      ["--input", str(ctx.input_path), "--html", str(ctx.output_path)],
  )


@when(parsers.parse('I generate the schedule in language "{lang}"'))
def when_generate_in_lang(ctx: RunContext, lang: str) -> None:
  assert ctx.input_path is not None
  assert ctx.output_path is not None
  ctx.lang = lang
  run_cli(
      ctx,
      [
          "--input",
          str(ctx.input_path),
          "--html",
          str(ctx.output_path),
          "--lang",
          lang,
      ],
  )


@when(
    parsers.parse(
        'I generate the schedule with start date "{from_date}" in language'
        ' "{lang}"'
    )
)
def when_generate_with_date_and_lang(
    ctx: RunContext, from_date: str, lang: str
) -> None:
  assert ctx.input_path is not None
  assert ctx.output_path is not None
  ctx.lang = lang
  run_cli(
      ctx,
      [
          "--input",
          str(ctx.input_path),
          "--html",
          str(ctx.output_path),
          "--from-date",
          from_date,
          "--lang",
          lang,
      ],
  )


@when(
    parsers.parse(
        'I run the CLI with nonexistent input file in language "{lang}"'
    )
)
def when_run_missing_file(ctx: RunContext, tmp_path: Path, lang: str) -> None:
  missing = tmp_path / "does_not_exist.txt"
  assert ctx.output_path is not None
  run_cli(
      ctx,
      [
          "--input",
          str(missing),
          "--html",
          str(ctx.output_path),
          "--lang",
          lang,
      ],
      expect_html=False,
  )


@when(
    parsers.parse(
        'I run the CLI with start date "{from_date}" and no date flag'
    )
)
def when_run_with_date_no_flag(ctx: RunContext, from_date: str) -> None:
  assert ctx.input_path is not None
  assert ctx.output_path is not None
  run_cli(
      ctx,
      [
          "--input",
          str(ctx.input_path),
          "--html",
          str(ctx.output_path),
          "--from-date",
          from_date,
      ],
  )


@when(
    parsers.parse(
        'I run the CLI with start date "{from_date}" and flag "{flag}"'
    )
)
def when_run_with_date_and_flag(
    ctx: RunContext, from_date: str, flag: str
) -> None:
  assert ctx.input_path is not None
  assert ctx.output_path is not None
  run_cli(
      ctx,
      [
          "--input",
          str(ctx.input_path),
          "--html",
          str(ctx.output_path),
          "--from-date",
          from_date,
          flag,
      ],
  )


@when(parsers.parse('I run the CLI with both "{flag1}" and "{flag2}"'))
def when_run_with_conflicting_flags(
    ctx: RunContext, flag1: str, flag2: str
) -> None:
  assert ctx.input_path is not None
  assert ctx.output_path is not None
  run_cli(
      ctx,
      [
          "--input",
          str(ctx.input_path),
          "--html",
          str(ctx.output_path),
          flag1,
          flag2,
      ],
      expect_html=False,
  )


@when(parsers.parse('I run the CLI "--help" in language "{lang}"'))
def when_run_help_in_lang(ctx: RunContext, lang: str) -> None:
  run_cli(ctx, ["--lang", lang, "--help"], expect_html=False)


@when(parsers.parse('I run the CLI with unsupported language "{lang}"'))
def when_run_unsupported_lang(ctx: RunContext, lang: str) -> None:
  assert ctx.input_path is not None
  assert ctx.output_path is not None
  run_cli(
      ctx,
      [
          "--input",
          str(ctx.input_path),
          "--html",
          str(ctx.output_path),
          "--lang",
          lang,
      ],
      expect_html=False,
  )


# --- THEN STEPS ---


@then("generation succeeds")
def then_generation_succeeds(ctx: RunContext) -> None:
  assert ctx.returncode == 0, (
      f"CLI failed (rc={ctx.returncode})\nstdout:\n{ctx.stdout}\nstderr:\n{ctx.stderr}"
  )
  assert ctx.output_path is not None and ctx.output_path.exists()
  assert ctx.soup is not None


@then("generation fails to produce an HTML file")
def then_no_html_produced(ctx: RunContext) -> None:
  assert ctx.output_path is not None and not ctx.output_path.exists()


@then(parsers.parse('the CLI exits with status code {code:d}'))
def then_cli_exit_code(ctx: RunContext, code: int) -> None:
  assert ctx.returncode == code, (
      f"Expected exit code {code}, got {ctx.returncode}\n"
      f"stdout:\n{ctx.stdout}\nstderr:\n{ctx.stderr}"
  )


@then("the CLI exits with a non-zero status code")
def then_cli_nonzero(ctx: RunContext) -> None:
  assert ctx.returncode is not None and ctx.returncode != 0


@then(parsers.parse('the console output contains "{snippet}"'))
def then_console_contains(ctx: RunContext, snippet: str) -> None:
  combined = f"{ctx.stdout}\n{ctx.stderr}"
  assert snippet in combined, f"'{snippet}' not found in:\n{combined}"


@then(parsers.parse('the summary reports "{fraction}" detected subjects'))
def then_summary_detected_subjects(ctx: RunContext, fraction: str) -> None:
  assert ctx.soup is not None
  items = get_summary_items(ctx.soup)
  assert fraction in items[0], f"Expected '{fraction}' in '{items[0]}'"


@then(
    parsers.re(
        r'^the summary reports "(?P<count>\d+)" tests? to redo$'
    )
)
def then_summary_tests_to_redo(ctx: RunContext, count: str) -> None:
  assert ctx.soup is not None
  items = get_summary_items(ctx.soup)
  assert re.search(rf"\b{count}\b", items[4]), (
      f"Expected count {count} in '{items[4]}'"
  )


@then(
    parsers.parse(
        '"{raw}" is listed as a test to redo with score "{score}"'
    )
)
def then_raw_test_listed_with_score(
    ctx: RunContext, raw: str, score: str
) -> None:
  assert ctx.soup is not None
  weekdays, weekend = parse_sections(ctx.soup)
  all_tasks = [
      task
      for _, ul in (weekdays + weekend)
      for task in get_retake_tasks(ul)
  ]
  assert any(score in t for t in all_tasks), (
      f"Expected score '{score}' (from {raw}) in retake tasks: {all_tasks}"
  )


@then("the breakdown table includes subjects:")
def then_breakdown_includes_subjects(
    ctx: RunContext, datatable: list[list[str]]
) -> None:
  assert ctx.soup is not None
  rows = get_breakdown_rows(ctx.soup)
  present = {row[0] for row in rows}
  for row in datatable:
    expected = row[0]
    assert expected in present, (
        f"Expected subject '{expected}' in breakdown table, got {present}"
    )


@then("the breakdown table lists subjects in order:")
def then_breakdown_order(ctx: RunContext, datatable: list[list[str]]) -> None:
  assert ctx.soup is not None
  rows = get_breakdown_rows(ctx.soup)
  actual = [row[0] for row in rows]
  expected = [row[0] for row in datatable]
  assert actual == expected, f"Expected order {expected}, got {actual}"


@then(
    parsers.parse(
        'the breakdown table row for "{subject}" has status "{status}" and'
        ' "{yt}" and "{ps5}"'
    )
)
def then_breakdown_row_details(
    ctx: RunContext, subject: str, status: str, yt: str, ps5: str
) -> None:
  assert ctx.soup is not None
  rows = get_breakdown_rows(ctx.soup)
  matching = [r for r in rows if r[0] == subject]
  assert matching, f"Subject '{subject}' not found in rows: {rows}"
  row = matching[0]
  assert row[2] == yt, f"Expected YouTube '{yt}', got '{row[2]}'"
  assert row[3] == ps5, f"Expected PS5 '{ps5}', got '{row[3]}'"
  assert status in row[4], f"Expected status '{status}' in '{row[4]}'"


@then(parsers.parse('the generated HTML includes test title "{title}"'))
def then_html_includes_title(ctx: RunContext, title: str) -> None:
  assert title in ctx.html_text, f"Expected test title '{title}' in HTML"


@then(parsers.parse('the generated HTML does not include test title "{title}"'))
def then_html_excludes_title(ctx: RunContext, title: str) -> None:
  assert title not in ctx.html_text, f"Unexpected test title '{title}' in HTML"


@then(
    parsers.parse(
        'the summary reports "{fraction}" subjects at 18 or above with'
        ' "{bonus}"'
    )
)
def then_summary_18_plus(
    ctx: RunContext, fraction: str, bonus: str
) -> None:
  assert ctx.soup is not None
  items = get_summary_items(ctx.soup)
  assert fraction in items[1], f"Expected '{fraction}' in '{items[1]}'"
  assert bonus in items[1], f"Expected '{bonus}' in '{items[1]}'"


@then(parsers.re(r'^each weekday shows "(?P<bonus>[^"]+)" locked bonus$'))
def then_each_weekday_bonus(ctx: RunContext, bonus: str) -> None:
  assert ctx.soup is not None
  weekdays, _ = parse_sections(ctx.soup)
  for heading, ul in weekdays:
    locked_lis = [li.get_text(" ", strip=True) for li in ul.find_all("li") if li.find(class_="locked")]
    assert locked_lis and bonus in locked_lis[0], (
        f"Weekday '{heading}' missing locked bonus '{bonus}': {locked_lis}"
    )


@then(parsers.re(r'^each weekend day shows "(?P<bonus>[^"]+)" locked bonus$'))
def then_each_weekend_bonus(ctx: RunContext, bonus: str) -> None:
  assert ctx.soup is not None
  _, weekend = parse_sections(ctx.soup)
  for heading, ul in weekend:
    locked_lis = [li.get_text(" ", strip=True) for li in ul.find_all("li") if li.find(class_="locked")]
    assert locked_lis and bonus in locked_lis[0], (
        f"Weekend '{heading}' missing locked bonus '{bonus}': {locked_lis}"
    )


@then("no weekday shows a locked 18+ bonus")
def then_no_weekday_bonus(ctx: RunContext) -> None:
  assert ctx.soup is not None
  weekdays, _ = parse_sections(ctx.soup)
  for heading, ul in weekdays:
    assert ul.find(class_="locked") is None, f"Unexpected locked bonus on {heading}"


@then("no weekend day shows a locked 18+ bonus")
def then_no_weekend_bonus(ctx: RunContext) -> None:
  assert ctx.soup is not None
  _, weekend = parse_sections(ctx.soup)
  for heading, ul in weekend:
    assert ul.find(class_="locked") is None, f"Unexpected locked bonus on {heading}"


@then("each weekday has no mandatory tasks")
def then_weekdays_no_tasks(ctx: RunContext) -> None:
  assert ctx.soup is not None
  weekdays, _ = parse_sections(ctx.soup)
  for heading, ul in weekdays:
    tasks = get_checkbox_task_texts(ul)
    assert not tasks, f"Expected no tasks on {heading}, got {tasks}"


@then("each weekend day has no mandatory tasks")
def then_weekend_no_tasks(ctx: RunContext) -> None:
  assert ctx.soup is not None
  _, weekend = parse_sections(ctx.soup)
  for heading, ul in weekend:
    tasks = get_checkbox_task_texts(ul)
    assert not tasks, f"Expected no tasks on {heading}, got {tasks}"


@then(parsers.parse("each weekday completes at least {minutes:d} YouTube minutes"))
def then_weekday_min_youtube(ctx: RunContext, minutes: int) -> None:
  assert ctx.soup is not None
  weekdays, _ = parse_sections(ctx.soup)
  for heading, ul in weekdays:
    total = 30 + get_day_bonus_minutes(ul) + get_day_earned_minutes(ul)
    assert total >= minutes, (
        f"Weekday '{heading}' total {total} < {minutes}"
    )


@then(parsers.parse("each weekend day completes at least {minutes:d} PS5 minutes"))
def then_weekend_min_ps5(ctx: RunContext, minutes: int) -> None:
  assert ctx.soup is not None
  _, weekend = parse_sections(ctx.soup)
  for heading, ul in weekend:
    total = 20 + get_day_bonus_minutes(ul) + get_day_earned_minutes(ul)
    assert total >= minutes, (
        f"Weekend '{heading}' total {total} < {minutes}"
    )


@then(
    parsers.parse(
        'the weekday section has {count:d} days starting with "{first}" and'
        ' ending with "{last}"'
    )
)
def then_weekday_section_range(
    ctx: RunContext, count: int, first: str, last: str
) -> None:
  assert ctx.soup is not None
  weekdays, _ = parse_sections(ctx.soup)
  assert len(weekdays) == count
  assert weekdays[0][0] == first, f"Got {weekdays[0][0]}"
  assert weekdays[-1][0] == last, f"Got {weekdays[-1][0]}"


@then(
    parsers.parse(
        'the weekend section has {count:d} days starting with "{first}" and'
        ' ending with "{last}"'
    )
)
def then_weekend_section_range(
    ctx: RunContext, count: int, first: str, last: str
) -> None:
  assert ctx.soup is not None
  _, weekend = parse_sections(ctx.soup)
  assert len(weekend) == count
  assert weekend[0][0] == first, f"Got {weekend[0][0]}"
  assert weekend[-1][0] == last, f"Got {weekend[-1][0]}"


@then(parsers.parse('the 4 weekdays have test retake counts "{counts}"'))
def then_weekday_retake_counts(ctx: RunContext, counts: str) -> None:
  assert ctx.soup is not None
  weekdays, _ = parse_sections(ctx.soup)
  expected = [int(x.strip()) for x in counts.split(",")]
  actual = [len(get_retake_tasks(ul)) for _, ul in weekdays]
  assert actual == expected, f"Expected retake counts {expected}, got {actual}"


@then(parsers.parse('the 3 weekend days have test retake counts "{counts}"'))
def then_weekend_retake_counts(ctx: RunContext, counts: str) -> None:
  assert ctx.soup is not None
  _, weekend = parse_sections(ctx.soup)
  expected = [int(x.strip()) for x in counts.split(",")]
  actual = [len(get_retake_tasks(ul)) for _, ul in weekend]
  assert actual == expected, f"Expected retake counts {expected}, got {actual}"


@then(
    parsers.parse(
        'each weekday includes the "{snippet}" YouTube catch-up option'
    )
)
def then_weekday_catchup(ctx: RunContext, snippet: str) -> None:
  assert ctx.soup is not None
  weekdays, _ = parse_sections(ctx.soup)
  for heading, ul in weekdays:
    text = get_catchup_text(ul)
    assert snippet in text, f"Missing '{snippet}' in {heading}: {text}"


@then(
    parsers.parse('each weekend day includes the "{snippet}" catch-up option')
)
def then_weekend_catchup(ctx: RunContext, snippet: str) -> None:
  assert ctx.soup is not None
  _, weekend = parse_sections(ctx.soup)
  for heading, ul in weekend:
    text = get_catchup_text(ul)
    assert snippet in text, f"Missing '{snippet}' in {heading}: {text}"


@then(
    parsers.parse(
        "no weekday exceeds {max_count:d} retake tests of {mins:d} minutes"
    )
)
def then_weekday_retake_cap(
    ctx: RunContext, max_count: int, mins: int
) -> None:
  assert ctx.soup is not None
  weekdays, _ = parse_sections(ctx.soup)
  for heading, ul in weekdays:
    retakes = get_retake_tasks(ul)
    assert len(retakes) <= max_count, (
        f"{heading} exceeded {max_count} retakes ({mins} min): {retakes}"
    )


@then(
    parsers.parse('the weekday catch-up subjects rotate through "{subjects}"')
)
def then_weekday_catchup_rotation(ctx: RunContext, subjects: str) -> None:
  assert ctx.soup is not None
  weekdays, _ = parse_sections(ctx.soup)
  expected = [s.strip() for s in subjects.split(",")]
  for (heading, ul), exp_subj in zip(weekdays, expected):
    text = get_catchup_text(ul)
    assert exp_subj in text, (
        f"Expected catch-up subject '{exp_subj}' on {heading}, got '{text}'"
    )


@then(
    parsers.parse(
        'the first weekend exercise page is for the lowest-average subject in'
        ' pool_source "{subject}"'
    )
)
def then_first_weekend_page(ctx: RunContext, subject: str) -> None:
  assert ctx.soup is not None
  _, weekend = parse_sections(ctx.soup)
  pages = get_page_tasks(weekend[0][1])
  assert pages and subject in pages[0], (
      f"Expected first WE page for '{subject}', got {pages}"
  )


@then(
    parsers.parse(
        'the weekend exercise pages cycle through "{subjects}" in order'
    )
)
def then_weekend_pages_cycle(ctx: RunContext, subjects: str) -> None:
  assert ctx.soup is not None
  _, weekend = parse_sections(ctx.soup)
  cycle = [s.strip() for s in subjects.split(",")]
  all_pages = [p for _, ul in weekend for p in get_page_tasks(ul)]
  assert len(all_pages) > len(cycle), f"Expected wrapping cycle, got {all_pages}"
  for idx, page_text in enumerate(all_pages):
    expected = cycle[idx % len(cycle)]
    assert expected in page_text, (
        f"At page #{idx}: expected '{expected}' in '{page_text}'"
    )


@then(parsers.re(r'^each weekend day shows "(?P<text>[^"]+)"$'))
def then_weekend_shows_text(ctx: RunContext, text: str) -> None:
  assert ctx.soup is not None
  _, weekend = parse_sections(ctx.soup)
  for heading, ul in weekend:
    content = ul.get_text(" ", strip=True)
    assert text in content, f"Expected '{text}' on {heading}, got '{content}'"


@then(parsers.parse('the week header date is "{expected}"'))
def then_week_header_date(ctx: RunContext, expected: str) -> None:
  assert ctx.soup is not None
  p = ctx.soup.find("p")
  assert p is not None
  text = p.get_text(" ", strip=True)
  assert expected in text, f"Expected '{expected}' in week header '{text}'"


@then(
    parsers.parse(
        'the weekday headings include full dates starting with "{first}"'
    )
)
def then_weekday_headings_start(ctx: RunContext, first: str) -> None:
  assert ctx.soup is not None
  weekdays, _ = parse_sections(ctx.soup)
  assert weekdays[0][0] == first, f"Expected '{first}', got '{weekdays[0][0]}'"


@then("the day headings are exactly:")
def then_day_headings_exact(
    ctx: RunContext, datatable: list[list[str]]
) -> None:
  assert ctx.soup is not None
  weekdays, weekend = parse_sections(ctx.soup)
  actual = [h for h, _ in (weekdays + weekend)]
  expected = [row[0] for row in datatable]
  assert actual == expected, f"Expected headings {expected}, got {actual}"


@then("the 7 daily headings are in strictly increasing chronological order:")
def then_7_headings_chronological(
    ctx: RunContext, datatable: list[list[str]]
) -> None:
  assert ctx.soup is not None
  weekdays, weekend = parse_sections(ctx.soup)
  actual = [h for h, _ in (weekdays + weekend)]
  expected = [row[0] for row in datatable]
  assert actual == expected, f"Expected chronological {expected}, got {actual}"


@then(parsers.parse('the HTML root lang attribute is "{html_lang}"'))
def then_html_lang(ctx: RunContext, html_lang: str) -> None:
  assert ctx.soup is not None
  html_tag = ctx.soup.find("html")
  assert html_tag is not None
  assert html_tag.get("lang") == html_lang


@then(parsers.parse('the page title is "{expected_title}"'))
def then_page_title(ctx: RunContext, expected_title: str) -> None:
  assert ctx.soup is not None
  assert ctx.soup.title is not None
  assert ctx.soup.title.get_text(strip=True) == expected_title


@then(parsers.parse('the first weekday heading is "{expected}"'))
def then_first_weekday_heading(ctx: RunContext, expected: str) -> None:
  assert ctx.soup is not None
  weekdays, _ = parse_sections(ctx.soup)
  assert weekdays[0][0] == expected, f"Got '{weekdays[0][0]}'"


@then(parsers.parse('the first weekend heading is "{expected}"'))
def then_first_weekend_heading(ctx: RunContext, expected: str) -> None:
  assert ctx.soup is not None
  _, weekend = parse_sections(ctx.soup)
  assert weekend[0][0] == expected, f"Got '{weekend[0][0]}'"


@then("the generated HTML does not contain Georgian Mtavruli characters")
def then_no_mtavruli(ctx: RunContext) -> None:
  matches = MTAVRULI_RE.findall(ctx.html_text)
  assert not matches, f"Found Mtavruli characters: {matches}"
