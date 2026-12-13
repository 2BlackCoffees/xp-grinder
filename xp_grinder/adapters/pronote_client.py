"""Outbound adapter for fetching hierarchical subject/grade data via pronotepy."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
import os
from pathlib import Path
from typing import Any

from dotenv import dotenv_values
import pronotepy
from pronotepy.dataClasses import Util
from pronotepy.exceptions import ParsingError, UnsupportedOperation

from xp_grinder.application import (
    PronoteConfigurationError,
    PronoteConnectionError,
)
from xp_grinder.domain import (
    PARTICIPATION_KEYWORDS,
    GradeReport,
    GradeTest,
    ScheduleRules,
    resolve_subject_alias,
)

DEFAULT_PRONOTE_URL = (
    "https://1090012w.index-education.net/pronote/parent.html"
)


@dataclass(frozen=True)
class PronoteCredentials:
  """Connection settings loaded from ``.env`` / environment variables."""

  username: str
  password: str
  url: str = DEFAULT_PRONOTE_URL


@dataclass
class SubjectHierarchyNode:
  """Hierarchical 'Par matière' view grouping a subject's average and grades."""

  subject: str
  average: float | None = None
  grades: list[Any] = field(default_factory=list)


def load_pronote_credentials(
    env_path: str | Path = ".env",
    url_override: str | None = None,
) -> PronoteCredentials:
  """Load Pronote credentials from ``env_path`` and process environment.

  Expects standard ``KEY=VALUE`` entries:
  ``PRONOTE_USERNAME``, ``PRONOTE_PASSWORD``, and optional ``PRONOTE_URL``.
  """
  env_values: dict[str, str] = {}
  path = Path(env_path)
  if path.exists():
    for key, val in dotenv_values(path).items():
      if val is not None:
        env_values[key] = val

  username = (
      os.environ.get("PRONOTE_USERNAME")
      or env_values.get("PRONOTE_USERNAME")
      or ""
  ).strip()
  password = (
      os.environ.get("PRONOTE_PASSWORD")
      or env_values.get("PRONOTE_PASSWORD")
      or ""
  ).strip()
  url = (
      url_override
      or os.environ.get("PRONOTE_URL")
      or env_values.get("PRONOTE_URL")
      or DEFAULT_PRONOTE_URL
  ).strip()

  if not username or not password:
    raise PronoteConfigurationError(
        "Missing Pronote credentials. Set PRONOTE_USERNAME and"
        f" PRONOTE_PASSWORD in '{env_path}' (or environment variables)."
    )

  return PronoteCredentials(username=username, password=password, url=url)


def _parse_float(raw: str | None) -> float | None:
  """Parse a Pronote numeric string (comma or dot decimal) or return None."""
  if raw is None:
    return None
  cleaned = str(raw).strip().replace(",", ".")
  if not cleaned:
    return None
  try:
    return float(cleaned)
  except ValueError:
    return None


def _select_period(client: Any, period_name: str | None) -> Any:
  """Select the target Pronote period (named, current_period, or first available)."""
  periods = getattr(client, "periods", []) or []
  if period_name:
    target = period_name.strip().lower()
    for period in periods:
      if getattr(period, "name", "").strip().lower() == target:
        return period
    available = ", ".join(getattr(p, "name", "?") for p in periods)
    raise PronoteConnectionError(
        f"Period '{period_name}' not found. Available periods: {available}"
    )

  current = getattr(client, "current_period", None)
  if current is not None:
    return current
  if periods:
    return periods[0]
  raise PronoteConnectionError("No grading periods found for this account.")


@dataclass(frozen=True)
class _RawAverage:
  """Minimal average record extracted directly from Pronote ``DernieresNotes`` JSON."""

  subject: Any
  student: str
  out_of: str = "20"


@dataclass(frozen=True)
class _RawSubject:
  name: str


def _fetch_averages(client: Any, period: Any) -> list[Any]:
  """Fetch period averages, falling back to raw ``DernieresNotes`` if ``moyClasse`` is hidden."""
  try:
    return list(period.averages or [])
  except (ParsingError, UnsupportedOperation):
    json_data = {"Periode": {"N": period.id, "L": period.name}}
    response = client.post("DernieresNotes", 198, json_data)
    services = (
        response.get("dataSec", {})
        .get("data", {})
        .get("listeServices", {})
        .get("V", [])
    )
    fallback: list[_RawAverage] = []
    for svc in services:
      subject_name = svc.get("L")
      moy_eleve = svc.get("moyEleve")
      if not subject_name or not isinstance(moy_eleve, dict) or "V" not in moy_eleve:
        continue
      student_str = Util.grade_parse(moy_eleve["V"])
      bareme = svc.get("baremeMoyEleve")
      out_of_str = (
          Util.grade_parse(bareme["V"])
          if isinstance(bareme, dict) and "V" in bareme
          else "20"
      )
      fallback.append(
          _RawAverage(
              subject=_RawSubject(name=subject_name),
              student=student_str,
              out_of=out_of_str,
          )
      )
    return fallback


def build_subject_hierarchy(
    period: Any,
    averages: list[Any] | None = None,
) -> dict[str, SubjectHierarchyNode]:
  """Group ``period.averages`` and ``period.grades`` into a 'Par matière' hierarchy."""
  hierarchy: dict[str, SubjectHierarchyNode] = {}
  avg_items = averages if averages is not None else (getattr(period, "averages", []) or [])

  for avg in avg_items:
    raw_name = getattr(getattr(avg, "subject", None), "name", "")
    canonical = resolve_subject_alias(raw_name)
    if not canonical:
      continue

    student_val = _parse_float(getattr(avg, "student", None))
    out_of_val = _parse_float(getattr(avg, "out_of", None)) or 20.0
    if student_val is None or out_of_val <= 0:
      continue

    normalized_avg = round((student_val / out_of_val) * 20, 2)
    node = hierarchy.setdefault(
        canonical, SubjectHierarchyNode(subject=canonical)
    )
    node.average = normalized_avg

  for grade in getattr(period, "grades", []) or []:
    raw_name = getattr(getattr(grade, "subject", None), "name", "")
    canonical = resolve_subject_alias(raw_name)
    if not canonical:
      continue

    node = hierarchy.setdefault(
        canonical, SubjectHierarchyNode(subject=canonical)
    )
    node.grades.append(grade)

  return hierarchy


def format_hierarchical_text(hierarchy: dict[str, SubjectHierarchyNode]) -> str:
  """Format a hierarchical 'Par matière' view into Pronote-style plain text."""
  lines: list[str] = []
  for subject, node in sorted(hierarchy.items()):
    lines.append(subject)
    if node.average is not None:
      lines.append(f"{node.average:.2f}".replace(".", ","))
    for grade in node.grades:
      comment = (getattr(grade, "comment", None) or "").strip()
      grade_date = getattr(grade, "date", None)
      if grade_date is not None:
        lines.append(grade_date.strftime("%d/%m/%Y"))
      if comment:
        lines.append(comment)
      raw_grade = str(getattr(grade, "grade", "")).strip()
      raw_out_of = str(getattr(grade, "out_of", "20")).strip() or "20"
      lines.append(f"{raw_grade}/{raw_out_of}")
  return "\n".join(lines)


class PronoteClientGradeReader:
  """Driven adapter fetching grades from Pronote via ``pronotepy.ParentClient``.

  Considers only the first linked child (single-child mode) and groups grades
  hierarchically by subject ('Par matière') before building ``GradeReport``.
  """

  def __init__(
      self,
      *,
      env_path: str | Path = ".env",
      pronote_url: str | None = None,
      period_name: str | None = None,
      save_hierarchy_path: str | Path | None = None,
      rules: ScheduleRules | None = None,
      client_factory: Callable[..., Any] | None = None,
  ) -> None:
    self._env_path = env_path
    self._pronote_url = pronote_url
    self._period_name = period_name
    self._save_hierarchy_path = save_hierarchy_path
    self._rules = rules or ScheduleRules()
    self._client_factory = client_factory or pronotepy.ParentClient

  def read(self, source: str) -> GradeReport:
    """Connect to Pronote, select the single child and period, and build ``GradeReport``.

    Args:
        source: Optional URL override if starting with ``http``; otherwise
            ignored in favor of ``pronote_url`` / ``.env`` configuration.
    """
    url_override = (
        source if source.startswith(("http://", "https://")) else self._pronote_url
    )
    creds = load_pronote_credentials(
        env_path=self._env_path, url_override=url_override
    )

    try:
      client = self._client_factory(
          creds.url, username=creds.username, password=creds.password
      )
    except Exception as exc:
      raise PronoteConnectionError(
          f"Failed to connect to Pronote ({creds.url}): {exc}"
      ) from exc

    if not getattr(client, "logged_in", False):
      raise PronoteConnectionError(
          f"Pronote login failed for '{creds.username}' at '{creds.url}'."
      )

    children = getattr(client, "children", None)
    if children:
      client.set_child(children[0])

    period = _select_period(client, self._period_name)
    averages = _fetch_averages(client, period)
    hierarchy = build_subject_hierarchy(period, averages=averages)

    if self._save_hierarchy_path is not None:
      Path(self._save_hierarchy_path).write_text(
          format_hierarchical_text(hierarchy), encoding="utf-8"
      )

    return self.hierarchy_to_report(hierarchy)

  def hierarchy_to_report(
      self, hierarchy: dict[str, SubjectHierarchyNode]
  ) -> GradeReport:
    """Convert a hierarchical subject map into a normalized ``GradeReport``."""
    subject_averages: dict[str, float] = {}
    retake_tests: list[GradeTest] = []

    for subject, node in hierarchy.items():
      if node.average is not None:
        subject_averages[subject] = node.average

      for grade in node.grades:
        score_val = _parse_float(getattr(grade, "grade", None))
        denom_val = _parse_float(getattr(grade, "out_of", None))
        if score_val is None or denom_val is None:
          continue
        if denom_val <= 0 or denom_val > self._rules.max_denominator:
          continue

        comment = (getattr(grade, "comment", None) or "").strip()
        if any(kw in comment.lower() for kw in PARTICIPATION_KEYWORDS):
          continue

        grade_date = getattr(grade, "date", None)
        title = comment or (
            grade_date.strftime("%d/%m/%Y") if grade_date is not None else None
        )

        score_on_20 = (score_val / denom_val) * 20
        if score_on_20 < self._rules.retake_threshold:
          raw_grade = str(getattr(grade, "grade", "")).strip()
          raw_out_of = str(getattr(grade, "out_of", "20")).strip()
          retake_tests.append(
              GradeTest(
                  subject=subject,
                  title=title,
                  score_on_20=round(score_on_20, 2),
                  raw=f"{raw_grade}/{raw_out_of}",
              )
          )

    return GradeReport(
        subject_averages=subject_averages,
        retake_tests=retake_tests,
    )
