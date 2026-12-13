"""Architecture and port-isolation tests for the Hexagonal design."""

from __future__ import annotations

import ast
from datetime import datetime
from pathlib import Path

from xp_grinder.application import GenerateScheduleRequest, GenerateScheduleUseCase
from xp_grinder.domain import GradeReport, GradeTest, StudyPlan

PACKAGE_ROOT = Path(__file__).resolve().parent.parent / "xp_grinder"


class InMemoryReader:
  def __init__(self, report: GradeReport) -> None:
    self._report = report

  def read(self, source: str) -> GradeReport:
    return self._report


class SpyRenderer:
  def __init__(self) -> None:
    self.rendered_plan: StudyPlan | None = None

  def render(self, plan: StudyPlan, *, lang: str, print_date: bool) -> str:
    self.rendered_plan = plan
    return f"plan:{lang}:{print_date}:{plan.detected_subjects_count}"


class InMemoryWriter:
  def __init__(self) -> None:
    self.written: dict[str, str] = {}

  def write(self, destination: str, content: str) -> None:
    self.written[destination] = content


class FixedClock:
  def __init__(self, fixed_now: datetime) -> None:
    self._now = fixed_now

  def now(self) -> datetime:
    return self._now


def test_use_case_runs_purely_in_memory_via_ports() -> None:
  report = GradeReport(
      subject_averages={"Latin": 14.0, "Français": 18.5},
      retake_tests=[
          GradeTest(subject="Latin", title="Test 1", score_on_20=11.0, raw="11/20")
      ],
  )
  renderer = SpyRenderer()
  writer = InMemoryWriter()
  use_case = GenerateScheduleUseCase(
      reader=InMemoryReader(report),
      renderer=renderer,
      writer=writer,
      clock=FixedClock(datetime(2026, 12, 7)),
  )

  plan = use_case.execute(
      GenerateScheduleRequest(
          input_source="mem://grades",
          output_destination="mem://out.html",
          lang="en",
          print_date=False,
      )
  )

  assert plan.week_monday == datetime(2026, 12, 7)
  assert writer.written["mem://out.html"] == "plan:en:False:2"
  assert renderer.rendered_plan is plan


def test_domain_layer_has_no_dependencies_on_adapters_or_application() -> None:
  forbidden_prefixes = (
      "xp_grinder.adapters",
      "xp_grinder.application",
      "argparse",
      "pathlib",
  )
  for py_file in (PACKAGE_ROOT / "domain").glob("*.py"):
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    for node in ast.walk(tree):
      if isinstance(node, ast.Import):
        for alias in node.names:
          assert not alias.name.startswith(forbidden_prefixes), (
              f"{py_file.name} imports forbidden module {alias.name}"
          )
      elif isinstance(node, ast.ImportFrom) and node.module:
        assert not node.module.startswith(forbidden_prefixes), (
            f"{py_file.name} imports from forbidden module {node.module}"
        )
