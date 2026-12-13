"""Pure domain services for scoring, date resolution, and schedule generation."""

from __future__ import annotations

from datetime import datetime, timedelta

from .models import (
    DayPlan,
    GradeReport,
    GradeTest,
    ScheduleRules,
    StudyPlan,
    SubjectBreakdown,
    SubjectStatus,
    TaskItem,
)
from .subjects import SUBJECT_NAMES

DATE_INPUT_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y")


def parse_reference_date(
    date_str: str | None, fallback_now: datetime
) -> datetime:
  """Parse ``date_str`` using supported formats or return ``fallback_now``.

  Supports ``%Y-%m-%d``, ``%d/%m/%Y``, and ``%d-%m-%Y``. Unparseable strings
  fall back silently to ``fallback_now`` to preserve CLI resilience.
  """
  if date_str:
    for fmt in DATE_INPUT_FORMATS:
      try:
        return datetime.strptime(date_str, fmt)
      except ValueError:
        continue
  return fallback_now


def compute_week_dates(
    reference_date: datetime,
) -> tuple[datetime, list[datetime]]:
  """Return the week header Monday and the 7 mapped dates (Mon..Sun).

  ``week_monday`` is ``reference_date`` when it is already Monday, otherwise the
  next Monday. Each weekday slot ``i`` (0=Mon .. 6=Sun) maps to the next
  occurrence of that weekday on or after ``reference_date`` (wrapping into next
  week only for weekdays strictly before ``reference_date.weekday()``).
  """
  wday = reference_date.weekday()
  week_monday = (
      reference_date
      if wday == 0
      else reference_date + timedelta(days=7 - wday)
  )
  day_dates = [
      reference_date + timedelta(days=i + 7 - wday if i < wday else i - wday)
      for i in range(7)
  ]
  return week_monday, day_dates


def compute_subject_breakdowns(
    subject_averages: dict[str, float],
    rules: ScheduleRules,
) -> list[SubjectBreakdown]:
  """Classify subjects and compute weekday/weekend minute values sorted ascending.

  Priority subjects (< 16.0) lose 3 PS5 min per point missing below 16.0,
  clamped at a 10 min floor; weekday YouTube minutes are ``2 * weekend_minutes``.
  """
  breakdowns: list[SubjectBreakdown] = []
  for subject, avg in sorted(subject_averages.items(), key=lambda item: item[1]):
    if avg >= rules.excellence_threshold:
      we_min = 20
      sem_min = 40
      status = SubjectStatus.EXCELLENCE
    elif avg >= rules.alert_threshold:
      we_min = 20
      sem_min = 40
      status = SubjectStatus.STANDARD
    else:
      pts_missing = rules.alert_threshold - avg
      we_min = max(10, round(20 - (pts_missing * 3)))
      sem_min = we_min * 2
      status = SubjectStatus.PRIORITY

    breakdowns.append(
        SubjectBreakdown(
            subject=subject,
            average=avg,
            weekday_minutes=sem_min,
            weekend_minutes=we_min,
            status=status,
        )
    )
  return breakdowns


def _build_period_plans(
    dates: list[datetime],
    retake_tests: list[GradeTest],
    page_subjects: list[str],
    catchup_subjects: list[str],
    retake_values: dict[str, int],
    page_values: dict[str, int],
    default_retake_minutes: int,
    default_page_minutes: int,
    base_minutes: int,
    bonus_minutes: int,
    target_minutes: int,
    cap_minutes: int | None,
) -> list[DayPlan]:
  """Allocate retakes and exercise pages across a multi-day period until target_minutes."""
  num_days = len(dates)
  total_retakes = len(retake_tests)
  per_day, remainder = divmod(total_retakes, num_days)

  retake_idx = 0
  page_idx = 0
  plans: list[DayPlan] = []

  for day_offset, day_dt in enumerate(dates):
    earned = 0
    tasks: list[TaskItem] = []

    retakes_today = per_day + (1 if day_offset < remainder else 0)
    for _ in range(retakes_today):
      if (
          retake_idx < total_retakes
          and base_minutes + bonus_minutes + earned < target_minutes
      ):
        test = retake_tests[retake_idx]
        mins = retake_values.get(test.subject, default_retake_minutes)
        tasks.append(
            TaskItem(
                kind="retake",
                subject=test.subject,
                minutes=mins,
                title=test.title,
                score_on_20=test.score_on_20,
            )
        )
        earned += mins
        retake_idx += 1

    while (
        page_subjects
        and base_minutes + bonus_minutes + earned < target_minutes
    ):
      subject = page_subjects[page_idx % len(page_subjects)]
      mins = page_values.get(subject, default_page_minutes)
      tasks.append(TaskItem(kind="page", subject=subject, minutes=mins))
      earned += mins
      page_idx += 1

    catchup_subject = (
        catchup_subjects[day_offset % len(catchup_subjects)]
        if catchup_subjects
        else None
    )

    plans.append(
        DayPlan(
            date=day_dt,
            tasks=tasks,
            base_minutes=base_minutes,
            bonus_minutes=bonus_minutes,
            earned_minutes=earned,
            catchup_subject=catchup_subject,
            cap_minutes=cap_minutes,
        )
    )
  return plans


def generate_study_plan(
    report: GradeReport,
    source_name: str,
    reference_date: datetime,
    rules: ScheduleRules | None = None,
) -> StudyPlan:
  """Generate a complete weekly and weekend study plan from a parsed report."""
  rules = rules or ScheduleRules(total_known_subjects=len(SUBJECT_NAMES))
  breakdowns = compute_subject_breakdowns(report.subject_averages, rules)

  weekday_values = {b.subject: b.weekday_minutes for b in breakdowns}
  weekend_values = {b.subject: b.weekend_minutes for b in breakdowns}

  excellence_count = sum(
      1 for b in breakdowns if b.status == SubjectStatus.EXCELLENCE
  )
  weekday_bonus = round(
      rules.mandatory_base_work_minutes
      * (excellence_count / rules.total_known_subjects)
  )
  weekend_bonus = excellence_count * rules.weekend_bonus_per_excellence

  # Fall back to all detected subjects (lowest average first) when none are
  # under 16.0 so weekday scheduling and catch-up options never divide by zero.
  under_16_subjects = [
      b.subject for b in breakdowns if b.average < rules.alert_threshold
  ]
  fallback_subjects = under_16_subjects or [b.subject for b in breakdowns]

  # Weekend page rotation covers Priority + Standard subjects (< 18.0),
  # already ordered by ascending average via `breakdowns`.
  weekend_pool = [
      b.subject
      for b in breakdowns
      if b.status in (SubjectStatus.PRIORITY, SubjectStatus.STANDARD)
  ]

  week_monday, day_dates = compute_week_dates(reference_date)

  weekdays = _build_period_plans(
      dates=day_dates[:4],
      retake_tests=report.retake_tests,
      page_subjects=fallback_subjects,
      catchup_subjects=fallback_subjects,
      retake_values=weekday_values,
      page_values=weekday_values,
      default_retake_minutes=30,
      default_page_minutes=30,
      base_minutes=rules.weekday_free_minutes,
      bonus_minutes=weekday_bonus,
      target_minutes=rules.weekday_target_minutes,
      cap_minutes=None,
  )

  weekend = _build_period_plans(
      dates=day_dates[4:7],
      retake_tests=report.retake_tests,
      page_subjects=weekend_pool,
      catchup_subjects=fallback_subjects,
      retake_values=weekend_values,
      page_values=weekend_values,
      default_retake_minutes=20,
      default_page_minutes=20,
      base_minutes=rules.weekend_free_minutes,
      bonus_minutes=weekend_bonus,
      target_minutes=rules.weekend_cap_minutes,
      cap_minutes=rules.weekend_cap_minutes,
  )

  return StudyPlan(
      week_monday=week_monday,
      source_name=source_name,
      total_known_subjects=rules.total_known_subjects,
      detected_subjects_count=len(report.subject_averages),
      excellence_count=excellence_count,
      weekday_bonus_minutes=weekday_bonus,
      weekday_base_minutes=rules.weekday_free_minutes,
      weekend_bonus_minutes=weekend_bonus,
      weekend_base_minutes=rules.weekend_free_minutes,
      weekend_cap_minutes=rules.weekend_cap_minutes,
      under_16_subjects=under_16_subjects,
      subject_averages=dict(report.subject_averages),
      retake_tests_count=len(report.retake_tests),
      breakdowns=breakdowns,
      weekdays=weekdays,
      weekend=weekend,
  )
