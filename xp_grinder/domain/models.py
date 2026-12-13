"""Domain models and scheduling rule definitions.

All models in this module are pure immutable data structures representing the
grade report inputs, intermediate scoring tiers, and the resulting weekly/weekend
study schedule.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Literal


class SubjectStatus(str, Enum):
  """Academic performance tier for a subject."""

  EXCELLENCE = "excellence"
  STANDARD = "standard"
  PRIORITY = "priority"


@dataclass(frozen=True)
class ScheduleRules:
  """Rule thresholds and screen-time reward constants.

  Attributes:
      total_known_subjects: Denominator used to scale the 18+ weekday bonus.
      weekday_free_minutes: Daily base YouTube allowance (Mon-Thu).
      weekend_free_minutes: Daily base PS5 allowance (Fri-Sun).
      mandatory_base_work_minutes: Max weekday bonus pool scaled by 18+ ratio.
      weekday_target_minutes: Minimum daily YouTube total target (Mon-Thu).
      weekend_cap_minutes: Strict PS5 daily ceiling and completion target (Fri-Sun).
      weekend_bonus_per_excellence: Extra PS5 minutes per subject >= 18.0.
      excellence_threshold: Minimum average for EXCELLENCE tier.
      alert_threshold: Minimum average for STANDARD tier; below is PRIORITY.
      retake_threshold: Individual test score threshold requiring a retake.
      max_denominator: Scores with denominators above this are ignored as
          non-standard (e.g., trimestrial sums or large rubrics).
  """

  total_known_subjects: int = 13
  weekday_free_minutes: int = 30
  weekend_free_minutes: int = 20
  mandatory_base_work_minutes: int = 90
  weekday_target_minutes: int = 120
  weekend_cap_minutes: int = 210
  weekend_bonus_per_excellence: int = 20
  excellence_threshold: float = 18.0
  alert_threshold: float = 16.0
  retake_threshold: float = 16.0
  max_denominator: float = 150.0


@dataclass(frozen=True)
class GradeTest:
  """An individual assessment scoring below ``retake_threshold``.

  Attributes:
      subject: Canonical subject key (French name in ``SUBJECT_NAMES``).
      title: Optional assessment label; ``None`` triggers a localized fallback
          in presentation adapters.
      score_on_20: Normalized score on a 20-point scale rounded to 2 decimals.
      raw: Original raw fraction string from the input source.
  """

  subject: str
  title: str | None
  score_on_20: float
  raw: str


@dataclass(frozen=True)
class GradeReport:
  """Normalized parsed grade report."""

  subject_averages: dict[str, float] = field(default_factory=dict)
  retake_tests: list[GradeTest] = field(default_factory=list)


@dataclass(frozen=True)
class SubjectBreakdown:
  """Computed reward rates and status for one subject."""

  subject: str
  average: float
  weekday_minutes: int
  weekend_minutes: int
  status: SubjectStatus


@dataclass(frozen=True)
class TaskItem:
  """A single daily mandatory task (test retake or exercise page)."""

  kind: Literal["retake", "page"]
  subject: str
  minutes: int
  title: str | None = None
  score_on_20: float | None = None


@dataclass(frozen=True)
class DayPlan:
  """Planned mandatory tasks, allowances, and catch-up option for one day.

  Attributes:
      date: Calendar date assigned to this day slot.
      tasks: Ordered list of mandatory retakes followed by exercise pages.
      base_minutes: Free daily screen-time allowance.
      bonus_minutes: Daily locked bonus unlocked by completing ``tasks``.
      earned_minutes: Sum of minutes earned from ``tasks``.
      catchup_subject: Canonical subject for the optional catch-up page, or
          ``None`` when no subjects exist in the report.
      cap_minutes: Optional strict daily maximum (used on weekends).
  """

  date: datetime
  tasks: list[TaskItem]
  base_minutes: int
  bonus_minutes: int
  earned_minutes: int
  catchup_subject: str | None
  cap_minutes: int | None = None

  @property
  def total_minutes(self) -> int:
    return self.base_minutes + self.bonus_minutes + self.earned_minutes


@dataclass(frozen=True)
class StudyPlan:
  """Complete weekly and weekend study & screen-time plan."""

  week_monday: datetime
  source_name: str
  total_known_subjects: int
  detected_subjects_count: int
  excellence_count: int
  weekday_bonus_minutes: int
  weekday_base_minutes: int
  weekend_bonus_minutes: int
  weekend_base_minutes: int
  weekend_cap_minutes: int
  under_16_subjects: list[str]
  subject_averages: dict[str, float]
  retake_tests_count: int
  breakdowns: list[SubjectBreakdown]
  weekdays: list[DayPlan]
  weekend: list[DayPlan]
