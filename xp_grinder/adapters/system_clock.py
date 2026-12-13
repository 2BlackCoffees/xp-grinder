"""Outbound adapter for system clock access."""

from __future__ import annotations

from datetime import datetime


class SystemClock:
  """Provides the current local wall-clock timestamp."""

  def now(self) -> datetime:
    return datetime.now()
