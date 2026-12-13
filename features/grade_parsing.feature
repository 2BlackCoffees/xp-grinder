Feature: Grade Report Parsing and Input Corner Cases
  As a student or parent using xp-grinder
  I want grade files to be parsed accurately and resiliently
  So that averages, retakes, and malformed inputs are handled safely

  Scenario: Parse a standard French grade report with comma decimals and fractions
    Given a grade report containing:
      """
      Allemand
      18,30
      17 nov.
      18,00
      Histoire-géographie
      13,81
      26 nov.
      9,00/10
      20 nov.
      6,00/10
      """
    When I generate the schedule with default options
    Then generation succeeds
    And the summary reports "2/13" detected subjects
    And the summary reports "1" test to redo
    And "6,00/10" is listed as a test to redo with score "12.0/20"

  Scenario: Recognize subject names case-insensitively and in localized languages
    Given a grade report containing:
      """
      mathématiques
      17,50
      German
      18,50
      ფიზიკა-ქიმია
      14,00
      """
    When I generate the schedule in language "en"
    Then generation succeeds
    And the summary reports "3/13" detected subjects
    And the breakdown table includes subjects:
      | Physics & Chemistry |
      | Mathematics         |
      | German              |

  Scenario: Exclude tests with denominator strictly greater than 150 but keep denominator equal to 150
    Given a grade report containing:
      """
      Mathématiques
      14,00
      Grand Oral
      50,00/200
      Devoir Limite
      75,00/150
      """
    When I generate the schedule with default options
    Then generation succeeds
    And the summary reports "1" test to redo
    And the generated HTML includes test title "Devoir Limite"
    And the generated HTML does not include test title "Grand Oral"

  Scenario Outline: Exclude participation assessments regardless of language or casing
    Given a grade report containing:
      """
      Anglais
      15,00
      <title>
      5,00/10
      """
    When I generate the schedule with default options
    Then generation succeeds
    And the summary reports "0" tests to redo

    Examples:
      | title                  |
      | Note de participation  |
      | PARTICIPATION orale    |
      | Mündliche Beteiligung  |
      | მონაწილეობა გაკვეთილზე |

  Scenario: Identify tests strictly below 16 out of 20 for retakes
    Given a grade report containing:
      """
      Français
      15,00
      Juste en dessous
      15,99/20
      Juste au seuil
      16,00/20
      """
    When I generate the schedule with default options
    Then generation succeeds
    And the summary reports "1" test to redo
    And the generated HTML includes test title "Juste en dessous"
    And the generated HTML does not include test title "Juste au seuil"

  Scenario: Use localized fallback title when a fraction line directly follows another fraction line
    Given a grade report containing:
      """
      Latin
      14,00
      Devoir 1
      10,00/20
      5,00/10
      """
    When I generate the schedule in language "en"
    Then generation succeeds
    And the summary reports "2" tests to redo
    And the generated HTML includes test title "Test"

  Scenario: Handle zero denominator in a test score without crashing
    Given a grade report containing:
      """
      Latin
      14,00
      Score nul
      0,00/0
      Valide
      5,00/10
      """
    When I generate the schedule with default options
    Then generation succeeds
    And the summary reports "1" test to redo
    And the generated HTML includes test title "Valide"

  Scenario: Handle non-numeric average or subject at end of file without average
    Given a grade report containing:
      """
      Latin
      Absent
      Mathématiques
      14,50
      Espagnol
      """
    When I generate the schedule with default options
    Then generation succeeds
    And the summary reports "1/13" detected subjects

  Scenario: Handle an empty grade file gracefully
    Given a grade report containing:
      """
      """
    When I generate the schedule with default options
    Then generation succeeds
    And the summary reports "0/13" detected subjects
    And the summary reports "0" tests to redo

  Scenario: Report localized error when input file does not exist
    When I run the CLI with nonexistent input file in language "en"
    Then generation fails to produce an HTML file
    And the console output contains "Error: File"
