Feature: Date Formatting, Start Date Calculation, and CLI Flags
  As a user invoking xp-grinder from the command line
  I want flexible date formatting, start date parsing, and flag behavior
  So that schedules match the intended week and display preferences

  Scenario: Printing full dates is enabled by default
    Given the sample grade report "moyennes-2026-12-04"
    When I run the CLI with start date "2026-12-07" and no date flag
    Then generation succeeds
    And the week header date is "lundi 7 décembre 2026"
    And the weekday headings include full dates starting with "Lundi 7 décembre 2026"

  Scenario: Explicit --print-date behaves identically to the default
    Given the sample grade report "moyennes-2026-12-04"
    When I run the CLI with start date "2026-12-07" and flag "--print-date"
    Then generation succeeds
    And the weekday headings include full dates starting with "Lundi 7 décembre 2026"

  Scenario: --no-print-date omits calendar dates and keeps weekday names
    Given the sample grade report "moyennes-2026-12-04"
    When I run the CLI with start date "2026-12-07" and flag "--no-print-date"
    Then generation succeeds
    And the week header date is "lundi"
    And the day headings are exactly:
      | Lundi    |
      | Mardi    |
      | Mercredi |
      | Jeudi    |
      | Vendredi |
      | Samedi   |
      | Dimanche |

  Scenario: --no-print-date and --print-date are mutually exclusive
    Given the sample grade report "moyennes-2026-12-04"
    When I run the CLI with both "--no-print-date" and "--print-date"
    Then the CLI exits with a non-zero status code

  Scenario Outline: Support multiple input date formats for --from-date
    Given the sample grade report "moyennes-2026-12-04"
    When I run the CLI with start date "<input_date>" and no date flag
    Then generation succeeds
    And the week header date is "<expected_monday>"

    Examples:
      | input_date | expected_monday       |
      | 2026-12-07 | lundi 7 décembre 2026 |
      | 07/12/2026 | lundi 7 décembre 2026 |
      | 07-12-2026 | lundi 7 décembre 2026 |
      | 2026-12-09 | lundi 14 décembre 2026 |

  Scenario: Weekend dates stay chronologically after Thursday across year boundary
    Given the sample grade report "moyennes-2026-12-04"
    When I run the CLI with start date "2026-12-28" and no date flag
    Then generation succeeds
    And the 7 daily headings are in strictly increasing chronological order:
      | Lundi 28 décembre 2026   |
      | Mardi 29 décembre 2026   |
      | Mercredi 30 décembre 2026|
      | Jeudi 31 décembre 2026   |
      | Vendredi 1 janvier 2027  |
      | Samedi 2 janvier 2027    |
      | Dimanche 3 janvier 2027  |

  Scenario: Starting on a Sunday maps Monday through Saturday to the upcoming week and Sunday to today
    Given the sample grade report "moyennes-2026-12-04"
    When I run the CLI with start date "2026-12-06" and no date flag
    Then generation succeeds
    And the week header date is "lundi 7 décembre 2026"
    And the day headings are exactly:
      | Lundi 7 décembre 2026    |
      | Mardi 8 décembre 2026    |
      | Mercredi 9 décembre 2026 |
      | Jeudi 10 décembre 2026   |
      | Vendredi 11 décembre 2026|
      | Samedi 12 décembre 2026  |
      | Dimanche 6 décembre 2026 |

  Scenario: Leap year February 28 transitions correctly to March
    Given the sample grade report "moyennes-2026-12-04"
    When I run the CLI with start date "2024-02-26" and no date flag
    Then generation succeeds
    And the 7 daily headings are in strictly increasing chronological order:
      | Lundi 26 février 2024    |
      | Mardi 27 février 2024    |
      | Mercredi 28 février 2024 |
      | Jeudi 29 février 2024    |
      | Vendredi 1 mars 2024     |
      | Samedi 2 mars 2024       |
      | Dimanche 3 mars 2024     |
