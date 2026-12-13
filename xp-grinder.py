"""Thin CLI entrypoint for StudyToStream (xp-grinder)."""

import sys

from xp_grinder.adapters.cli import main

if __name__ == "__main__":
  raise SystemExit(main(sys.argv[1:]))
