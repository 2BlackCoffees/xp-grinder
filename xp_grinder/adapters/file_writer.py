"""Outbound adapter for persisting rendered schedules to the filesystem."""

from __future__ import annotations

from pathlib import Path


class FileScheduleWriter:
  """Writes rendered schedule text to a local file path."""

  def write(self, destination: str, content: str) -> None:
    Path(destination).write_text(content, encoding="utf-8")
