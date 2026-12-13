"""StudyToStream (xp-grinder) package structured with Hexagonal Architecture.

Layer layout:
- ``xp_grinder.domain``: Pure business rules, models, and scheduling algorithms
  (must remain free of I/O, CLI, and framework imports).
- ``xp_grinder.application``: Driven port protocols and ``GenerateScheduleUseCase``.
- ``xp_grinder.adapters``: Concrete inbound (CLI) and outbound (Pronote text
  reader, HTML renderer, i18n, filesystem writer, system clock) adapters.
"""
