"""Hexagonal outbound ports (driven interfaces) and domain-boundary errors."""

from __future__ import annotations

from datetime import datetime
from typing import Protocol

from xp_grinder.domain import GradeReport, StudyPlan


class GradeSourceNotFoundError(FileNotFoundError):
  """Raised when the configured grade report source cannot be found."""


class PronoteConfigurationError(RuntimeError):
  """Raised when Pronote credentials or URL configuration are missing/invalid."""


class PronoteConnectionError(RuntimeError):
  """Raised when logging into Pronote or fetching periods fails."""


class GradeReportReader(Protocol):
  """Driven port for loading and parsing a grade report from ``source``."""

  def read(self, source: str) -> GradeReport:
    """Parse ``source`` into a normalized ``GradeReport``.

    Raises:
        GradeSourceNotFoundError: If ``source`` does not exist.
    """
    ...


class ScheduleRenderer(Protocol):
  """Driven port for formatting a ``StudyPlan`` into an output representation."""

  def render(self, plan: StudyPlan, *, lang: str, print_date: bool) -> str:
    """Render ``plan`` in canonical language ``lang`` (fr, en, de, ka)."""
    ...


class ScheduleWriter(Protocol):
  """Driven port for persisting a rendered schedule to ``destination``."""

  def write(self, destination: str, content: str) -> None:
    """Persist ``content`` to ``destination``."""
    ...


class ClockPort(Protocol):
  """Driven port providing the current timestamp (injectable for tests)."""

  def now(self) -> datetime:
    """Return the current local ``datetime``."""
    ...
