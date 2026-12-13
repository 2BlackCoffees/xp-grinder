"""Tests for the PronoteClientGradeReader adapter and hierarchical 'Par matière' view."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
import subprocess
import sys

import pytest
from pronotepy.exceptions import ParsingError

from xp_grinder.adapters.pronote_client import (
    DEFAULT_PRONOTE_URL,
    PronoteClientGradeReader,
    build_subject_hierarchy,
    format_hierarchical_text,
    load_pronote_credentials,
)
from xp_grinder.application import (
    GenerateScheduleRequest,
    GenerateScheduleUseCase,
    PronoteConfigurationError,
    PronoteConnectionError,
)
from xp_grinder.adapters import HtmlScheduleRenderer, FileScheduleWriter
from xp_grinder.domain import GradeReport

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = PROJECT_ROOT / "xp-grinder.py"


@dataclass
class FakeSubject:
  name: str


@dataclass
class FakeAverage:
  subject: FakeSubject
  student: str
  out_of: str = "20"


@dataclass
class FakeGrade:
  subject: FakeSubject
  grade: str
  out_of: str = "20"
  comment: str = ""
  date: date | None = None


@dataclass
class FakePeriod:
  name: str
  averages: list[FakeAverage] = field(default_factory=list)
  grades: list[FakeGrade] = field(default_factory=list)


class FakeParentClient:
  def __init__(
      self,
      url: str,
      username: str = "",
      password: str = "",
      *,
      logged_in: bool = True,
      periods: list[FakePeriod] | None = None,
      current_period: FakePeriod | None = None,
      children: list[str] | None = None,
  ) -> None:
    self.url = url
    self.username = username
    self.password = password
    self.logged_in = logged_in
    self.children = children if children is not None else ["Child One"]
    self.selected_child: str | None = None
    self.periods = periods or []
    self.current_period = current_period

  def set_child(self, child: str) -> None:
    self.selected_child = child


class FixedClock:
  def now(self) -> datetime:
    return datetime(2026, 12, 14)


def _write_env(tmp_path: Path, content: str) -> Path:
  env_file = tmp_path / ".env"
  env_file.write_text(content, encoding="utf-8")
  return env_file


def test_load_pronote_credentials_valid(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  monkeypatch.delenv("PRONOTE_USERNAME", raising=False)
  monkeypatch.delenv("PRONOTE_PASSWORD", raising=False)
  monkeypatch.delenv("PRONOTE_URL", raising=False)

  env_file = _write_env(
      tmp_path,
      "PRONOTE_USERNAME=parent1\nPRONOTE_PASSWORD=secret123\n",
  )
  creds = load_pronote_credentials(env_path=env_file)
  assert creds.username == "parent1"
  assert creds.password == "secret123"
  assert creds.url == DEFAULT_PRONOTE_URL


def test_load_pronote_credentials_rejects_malformed_env(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  monkeypatch.delenv("PRONOTE_USERNAME", raising=False)
  monkeypatch.delenv("PRONOTE_PASSWORD", raising=False)

  env_file = _write_env(tmp_path, "user_without_key\nsecret_without_key\n")
  with pytest.raises(PronoteConfigurationError) as exc_info:
    load_pronote_credentials(env_path=env_file)
  assert "secret_without_key" not in str(exc_info.value)


def test_pronote_reader_builds_hierarchical_view_and_filters_edge_cases(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  monkeypatch.delenv("PRONOTE_USERNAME", raising=False)
  monkeypatch.delenv("PRONOTE_PASSWORD", raising=False)
  monkeypatch.delenv("PRONOTE_URL", raising=False)

  env_file = _write_env(
      tmp_path,
      "PRONOTE_USERNAME=parent1\nPRONOTE_PASSWORD=secret123\n",
  )
  period = FakePeriod(
      name="Trimestre 1",
      averages=[
          FakeAverage(FakeSubject("MATHEMATIQUES"), "17,50", "20"),
          FakeAverage(FakeSubject("HISTOIRE-GEOGRAPHIE"), "6,90", "10"),
          FakeAverage(FakeSubject("FRANCAIS"), "18,50", "20"),
      ],
      grades=[
          FakeGrade(
              FakeSubject("MATHEMATIQUES"),
              "1,00",
              "3",
              comment="Contruction 1",
              date=date(2026, 10, 27),
          ),
          FakeGrade(
              FakeSubject("MATHEMATIQUES"),
              "Absent",
              "20",
              comment="Absence excusée",
          ),
          FakeGrade(
              FakeSubject("HISTOIRE-GEOGRAPHIE"),
              "6,00",
              "10",
              comment="",
              date=date(2026, 11, 20),
          ),
          FakeGrade(
              FakeSubject("HISTOIRE-GEOGRAPHIE"),
              "5,00",
              "10",
              comment="Note de participation",
          ),
          FakeGrade(
              FakeSubject("FRANCAIS"),
              "10,00",
              "200",
              comment="Grand devoir",
          ),
          FakeGrade(
              FakeSubject("FRANCAIS"),
              "0,00",
              "0",
              comment="Div zero",
          ),
      ],
  )

  fake_client = FakeParentClient(
      url=DEFAULT_PRONOTE_URL,
      periods=[period],
      current_period=period,
      children=["Only Child"],
  )
  save_path = tmp_path / "hierarchy.txt"

  reader = PronoteClientGradeReader(
      env_path=env_file,
      save_hierarchy_path=save_path,
      client_factory=lambda url, username, password: fake_client,
  )

  report = reader.read("pronote")
  assert fake_client.selected_child == "Only Child"
  assert isinstance(report, GradeReport)
  assert report.subject_averages == {
      "Mathématiques": 17.5,
      "Histoire-géographie": 13.8,
      "Français": 18.5,
  }
  assert len(report.retake_tests) == 2
  assert report.retake_tests[0].subject == "Mathématiques"
  assert report.retake_tests[0].title == "Contruction 1"
  assert report.retake_tests[0].score_on_20 == 6.67
  assert report.retake_tests[1].subject == "Histoire-géographie"
  assert report.retake_tests[1].title == "20/11/2026"
  assert report.retake_tests[1].score_on_20 == 12.0

  saved_text = save_path.read_text(encoding="utf-8")
  assert "Histoire-géographie\n13,80" in saved_text
  assert "Mathématiques\n17,50" in saved_text


def test_pronote_reader_runs_through_use_case_to_html(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  monkeypatch.delenv("PRONOTE_USERNAME", raising=False)
  monkeypatch.delenv("PRONOTE_PASSWORD", raising=False)
  env_file = _write_env(
      tmp_path,
      "PRONOTE_USERNAME=parent1\nPRONOTE_PASSWORD=secret123\n",
  )

  p1 = FakePeriod(
      name="Trimestre 1",
      averages=[FakeAverage(FakeSubject("LATIN"), "14,00", "20")],
      grades=[FakeGrade(FakeSubject("LATIN"), "5,50", "10", comment="Pensum")],
  )
  p2 = FakePeriod(
      name="Trimestre 2",
      averages=[FakeAverage(FakeSubject("LATIN"), "18,00", "20")],
      grades=[],
  )
  fake_client = FakeParentClient(
      url=DEFAULT_PRONOTE_URL,
      periods=[p1, p2],
      current_period=p1,
  )

  out_html = tmp_path / "pronote_out.html"
  use_case = GenerateScheduleUseCase(
      reader=PronoteClientGradeReader(
          env_path=env_file,
          period_name="Trimestre 2",
          client_factory=lambda url, username, password: fake_client,
      ),
      renderer=HtmlScheduleRenderer(),
      writer=FileScheduleWriter(),
      clock=FixedClock(),
  )
  plan = use_case.execute(
      GenerateScheduleRequest(
          input_source=DEFAULT_PRONOTE_URL,
          output_destination=str(out_html),
          lang="en",
      )
  )
  assert plan.excellence_count == 1
  assert "Latin" in out_html.read_text(encoding="utf-8")


def test_pronote_reader_errors_on_failed_login_and_missing_period(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  monkeypatch.delenv("PRONOTE_USERNAME", raising=False)
  monkeypatch.delenv("PRONOTE_PASSWORD", raising=False)
  env_file = _write_env(
      tmp_path,
      "PRONOTE_USERNAME=parent1\nPRONOTE_PASSWORD=secret123\n",
  )

  failed_client = FakeParentClient(url=DEFAULT_PRONOTE_URL, logged_in=False)
  reader_fail = PronoteClientGradeReader(
      env_path=env_file,
      client_factory=lambda url, username, password: failed_client,
  )
  with pytest.raises(PronoteConnectionError):
    reader_fail.read("pronote")

  ok_client = FakeParentClient(
      url=DEFAULT_PRONOTE_URL,
      logged_in=True,
      periods=[FakePeriod(name="Trimestre 1")],
  )
  reader_bad_period = PronoteClientGradeReader(
      env_path=env_file,
      period_name="Trimestre 3",
      client_factory=lambda url, username, password: ok_client,
  )
  with pytest.raises(PronoteConnectionError, match="Trimestre 1"):
    reader_bad_period.read("pronote")


def test_cli_pronote_and_input_are_mutually_exclusive(tmp_path: Path) -> None:
  proc = subprocess.run(
      [
          sys.executable,
          str(SCRIPT_PATH),
          "--input",
          "tests/test_data/moyennes-2026-12-11.txt",
          "--pronote",
          "--html",
          str(tmp_path / "out.html"),
      ],
      cwd=str(PROJECT_ROOT),
      capture_output=True,
      text=True,
  )
  assert proc.returncode != 0


def test_cli_pronote_missing_credentials_exits_nonzero(tmp_path: Path) -> None:
  bad_env = _write_env(tmp_path, "missing_equals\n")
  proc = subprocess.run(
      [
          sys.executable,
          str(SCRIPT_PATH),
          "--pronote",
          "--env-file",
          str(bad_env),
          "--html",
          str(tmp_path / "out.html"),
      ],
      cwd=str(PROJECT_ROOT),
      capture_output=True,
      text=True,
  )
  assert proc.returncode == 1
  assert "PRONOTE_USERNAME" in proc.stdout


def test_pronote_reader_falls_back_when_moy_classe_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
  monkeypatch.delenv("PRONOTE_USERNAME", raising=False)
  monkeypatch.delenv("PRONOTE_PASSWORD", raising=False)
  env_file = _write_env(
      tmp_path,
      "PRONOTE_USERNAME=parent1\nPRONOTE_PASSWORD=secret123\n",
  )

  class PeriodMissingMoyClasse:
    id = "P1"
    name = "Trimestre 1"
    grades = [
        FakeGrade(
            FakeSubject("LATIN"),
            "5,50",
            "10",
            comment="Pensum",
            date=date(2026, 11, 10),
        )
    ]

    @property
    def averages(self):
      raise ParsingError("Could not follow path", KeyError("moyClasse"), ["moyClasse", "V"])

  class ClientWithRawPost(FakeParentClient):
    def post(self, function_name: str, onglet: int, data: dict) -> dict:
      assert function_name == "DernieresNotes"
      return {
          "dataSec": {
              "data": {
                  "listeServices": {
                      "V": [
                          {
                              "L": "LATIN",
                              "moyEleve": {"V": "13,50"},
                              "baremeMoyEleve": {"V": "20"},
                          },
                          {
                              "L": "MATHEMATIQUES",
                              "moyEleve": {"V": "|1"},
                              "baremeMoyEleve": {"V": "20"},
                          },
                      ]
                  }
              }
          }
      }

  period = PeriodMissingMoyClasse()
  client = ClientWithRawPost(
      url=DEFAULT_PRONOTE_URL,
      periods=[period],
      current_period=period,
  )
  reader = PronoteClientGradeReader(
      env_path=env_file,
      client_factory=lambda url, username, password: client,
  )
  report = reader.read("pronote")
  assert report.subject_averages == {"Latin": 13.5}
  assert len(report.retake_tests) == 1
  assert report.retake_tests[0].subject == "Latin"
