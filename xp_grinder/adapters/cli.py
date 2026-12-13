"""Inbound CLI driving adapter."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from xp_grinder.application import (
    GenerateScheduleRequest,
    GenerateScheduleUseCase,
    GradeReportReader,
    GradeSourceNotFoundError,
    PronoteConfigurationError,
    PronoteConnectionError,
)

from .file_writer import FileScheduleWriter
from .grade_parser import PronoteTextGradeReader
from .html_renderer import HtmlScheduleRenderer
from .i18n import TRANSLATIONS, normalize_lang
from .pronote_client import DEFAULT_PRONOTE_URL, PronoteClientGradeReader
from .system_clock import SystemClock


def _argparse_lang(value: str) -> str:
  try:
    return normalize_lang(value)
  except ValueError as exc:
    raise argparse.ArgumentTypeError(str(exc)) from exc


def build_parser(lang: str = "fr") -> argparse.ArgumentParser:
  """Build the CLI argument parser with localized help text."""
  tr = TRANSLATIONS[lang]
  parser = argparse.ArgumentParser(description=tr["cli_desc"])
  source_group = parser.add_mutually_exclusive_group(required=True)
  source_group.add_argument(
      "--input",
      help=tr["cli_input"],
  )
  source_group.add_argument(
      "--pronote",
      action="store_true",
      help=tr["cli_pronote"],
  )
  parser.add_argument(
      "--pronote-url",
      help=tr["cli_pronote_url"],
  )
  parser.add_argument(
      "--period",
      help=tr["cli_period"],
  )
  parser.add_argument(
      "--env-file",
      default=".env",
      help=tr["cli_env_file"],
  )
  parser.add_argument(
      "--save-grades",
      help=tr["cli_save_grades"],
  )
  parser.add_argument(
      "--html",
      default="planning_revision.html",
      help=tr["cli_html"],
  )
  parser.add_argument(
      "--from-date",
      help=tr["cli_from_date"],
  )
  parser.add_argument(
      "--lang",
      type=_argparse_lang,
      default="fr",
      help=tr["cli_lang"],
  )
  # Use an explicit mutually exclusive pair rather than BooleanOptionalAction
  # because BooleanOptionalAction treats any `--no-*` flag as its negative form.
  date_group = parser.add_mutually_exclusive_group()
  date_group.add_argument(
      "--no-print-date",
      dest="print_date",
      action="store_false",
      default=True,
      help=tr["cli_no_print_date"],
  )
  date_group.add_argument(
      "--print-date",
      dest="print_date",
      action="store_true",
      help=tr["cli_print_date"],
  )
  return parser


def create_use_case(
    reader: GradeReportReader | None = None,
) -> GenerateScheduleUseCase:
  """Composition root wiring concrete adapters to the application use case."""
  return GenerateScheduleUseCase(
      reader=reader or PronoteTextGradeReader(),
      renderer=HtmlScheduleRenderer(),
      writer=FileScheduleWriter(),
      clock=SystemClock(),
  )


def main(argv: Sequence[str] | None = None) -> int:
  """CLI entrypoint: pre-parses ``--lang`` for localized ``--help``, then runs the use case."""
  pre_parser = argparse.ArgumentParser(add_help=False)
  pre_parser.add_argument("--lang", default="fr")
  pre_args, _ = pre_parser.parse_known_args(argv)
  try:
    cli_lang = normalize_lang(pre_args.lang)
  except ValueError:
    cli_lang = "fr"

  parser = build_parser(cli_lang)
  args = parser.parse_args(argv)
  tr = TRANSLATIONS[args.lang]

  if args.pronote:
    reader: GradeReportReader = PronoteClientGradeReader(
        env_path=args.env_file,
        pronote_url=args.pronote_url,
        period_name=args.period,
        save_hierarchy_path=args.save_grades,
    )
    input_source = args.pronote_url or DEFAULT_PRONOTE_URL
  else:
    reader = PronoteTextGradeReader()
    input_source = args.input

  use_case = create_use_case(reader=reader)
  request = GenerateScheduleRequest(
      input_source=input_source,
      output_destination=args.html,
      from_date=args.from_date,
      print_date=args.print_date,
      lang=args.lang,
  )

  try:
    use_case.execute(request)
  except GradeSourceNotFoundError:
    print(tr["err_not_found"].format(path=input_source))
    return 0
  except (PronoteConfigurationError, PronoteConnectionError) as exc:
    print(str(exc))
    return 1

  print(tr["success_msg"].format(path=args.html))
  return 0
