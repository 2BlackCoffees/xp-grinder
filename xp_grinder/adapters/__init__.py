"""Inbound and outbound adapters for xp-grinder."""

from .cli import build_parser, main
from .file_writer import FileScheduleWriter
from .grade_parser import PronoteTextGradeReader
from .html_renderer import HtmlScheduleRenderer
from .i18n import TRANSLATIONS, format_date, normalize_lang
from .system_clock import SystemClock

__all__ = [
    "FileScheduleWriter",
    "HtmlScheduleRenderer",
    "PronoteTextGradeReader",
    "SystemClock",
    "TRANSLATIONS",
    "build_parser",
    "format_date",
    "main",
    "normalize_lang",
]
