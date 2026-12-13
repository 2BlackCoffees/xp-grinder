"""Outbound adapter for reading Pronote-style grade text files."""

from __future__ import annotations

from pathlib import Path

from xp_grinder.application import GradeSourceNotFoundError
from xp_grinder.domain import (
    PARTICIPATION_KEYWORDS,
    GradeReport,
    GradeTest,
    ScheduleRules,
    resolve_subject_alias,
)


class PronoteTextGradeReader:
  """Reads and parses Pronote-style plain-text grade exports.

  Expected format per subject block:
      Subject Name
      14,50            (optional subject average; comma or dot decimal)
      Assessment Title
      12,00/20         (individual score fraction)
  """

  def __init__(self, rules: ScheduleRules | None = None) -> None:
    self._rules = rules or ScheduleRules()

  def read(self, source: str) -> GradeReport:
    """Read ``source`` from disk and parse it into a ``GradeReport``.

    Raises:
        GradeSourceNotFoundError: If ``source`` does not exist.
    """
    path = Path(source)
    try:
      raw_lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError as exc:
      raise GradeSourceNotFoundError(source) from exc

    lines = [line.strip() for line in raw_lines if line.strip()]
    return self.parse_lines(lines)

  def parse_lines(self, lines: list[str]) -> GradeReport:
    """Parse non-empty stripped lines into a normalized GradeReport."""
    subject_averages: dict[str, float] = {}
    retake_tests: list[GradeTest] = []
    current_subject: str | None = None

    idx = 0
    while idx < len(lines):
      line = lines[idx]
      matched_subject = resolve_subject_alias(line)
      if matched_subject:
        current_subject = matched_subject
        idx += 1
        if idx < len(lines) and "/" not in lines[idx]:
          try:
            subject_averages[current_subject] = float(
                lines[idx].replace(",", ".")
            )
          except ValueError:
            pass
        idx += 1
        continue

      if "/" in line and current_subject:
        self._try_parse_test_line(
            lines=lines,
            idx=idx,
            current_subject=current_subject,
            retake_tests=retake_tests,
        )
      idx += 1

    return GradeReport(
        subject_averages=subject_averages,
        retake_tests=retake_tests,
    )

  def _try_parse_test_line(
      self,
      lines: list[str],
      idx: int,
      current_subject: str,
      retake_tests: list[GradeTest],
  ) -> None:
    line = lines[idx]
    parts = line.split("/")
    try:
      score_val = float(parts[0].replace(",", "."))
      denom_val = float(parts[1].replace(",", "."))
    except ValueError:
      return

    title = (
        lines[idx - 1]
        if idx > 0 and "/" not in lines[idx - 1]
        else None
    )
    title_lower = (title or "").lower()
    # Skip non-positive denominators (avoid division by zero) and oversized
    # rubrics (> 150) as well as participation scores in any supported language.
    if denom_val <= 0 or denom_val > self._rules.max_denominator:
      return
    if any(kw in title_lower for kw in PARTICIPATION_KEYWORDS):
      return

    score_on_20 = (score_val / denom_val) * 20
    if score_on_20 < self._rules.retake_threshold:
      retake_tests.append(
          GradeTest(
              subject=current_subject,
              title=title,
              score_on_20=round(score_on_20, 2),
              raw=line,
          )
      )
