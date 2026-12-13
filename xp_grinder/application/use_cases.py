"""Application use cases orchestrating domain logic through ports."""

from __future__ import annotations

from dataclasses import dataclass

from xp_grinder.domain import (
    ScheduleRules,
    StudyPlan,
    generate_study_plan,
    parse_reference_date,
)

from .ports import (
    ClockPort,
    GradeReportReader,
    ScheduleRenderer,
    ScheduleWriter,
)


@dataclass(frozen=True)
class GenerateScheduleRequest:
  """Command DTO for generating a study & screen-time schedule."""

  input_source: str
  output_destination: str = "planning_revision.html"
  from_date: str | None = None
  print_date: bool = True
  lang: str = "fr"


class GenerateScheduleUseCase:
  """Application service that coordinates grade reading, planning, rendering, and saving."""

  def __init__(
      self,
      reader: GradeReportReader,
      renderer: ScheduleRenderer,
      writer: ScheduleWriter,
      clock: ClockPort,
      rules: ScheduleRules | None = None,
  ) -> None:
    self._reader = reader
    self._renderer = renderer
    self._writer = writer
    self._clock = clock
    self._rules = rules or ScheduleRules()

  def execute(self, request: GenerateScheduleRequest) -> StudyPlan:
    """Run the end-to-end schedule generation flow for ``request``."""
    report = self._reader.read(request.input_source)
    reference_date = parse_reference_date(request.from_date, self._clock.now())
    plan = generate_study_plan(
        report=report,
        source_name=request.input_source,
        reference_date=reference_date,
        rules=self._rules,
    )
    rendered = self._renderer.render(
        plan,
        lang=request.lang,
        print_date=request.print_date,
    )
    self._writer.write(request.output_destination, rendered)
    return plan
