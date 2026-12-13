Feature: Subject Scoring, Priority Ordering, and Excellence Bonuses
  As a student earning screen time from grades
  I want subject classifications, point values, and bonuses calculated accurately
  So that lower-scoring subjects are prioritized and excellence is rewarded

  Scenario: Classify subjects at exact threshold boundaries (16.0 and 18.0)
    Given a grade report containing:
      """
      Latin
      15,99
      Technologie
      16,00
      Français
      18,00
      """
    When I generate the schedule in language "en"
    Then generation succeeds
    And the breakdown table row for "Latin" has status "PRIORITY" and "40 min (YouTube)" and "20 min (PS5)"
    And the breakdown table row for "Technology" has status "STANDARD" and "40 min (YouTube)" and "20 min (PS5)"
    And the breakdown table row for "French" has status "EXCELLENCE" and "40 min (YouTube)" and "20 min (PS5)"

  Scenario: Scale priority subject rewards and clamp weekend reward at 10 minutes minimum
    Given a grade report containing:
      """
      Latin
      13,50
      Histoire-géographie
      10,00
      Physique-Chimie
      0,00
      """
    When I generate the schedule in language "fr"
    Then generation succeeds
    And the breakdown table row for "Physique-Chimie" has status "PRIORITAIRE" and "20 min (YouTube)" and "10 min (PS5)"
    And the breakdown table row for "Histoire-géographie" has status "PRIORITAIRE" and "20 min (YouTube)" and "10 min (PS5)"
    And the breakdown table row for "Latin" has status "PRIORITAIRE" and "24 min (YouTube)" and "12 min (PS5)"

  Scenario: Order breakdown table by ascending subject average
    Given a grade report containing:
      """
      Français
      19,00
      Latin
      12,00
      Anglais
      17,00
      """
    When I generate the schedule in language "fr"
    Then generation succeeds
    And the breakdown table lists subjects in order:
      | Latin    |
      | Anglais  |
      | Français |

  Scenario: Compute weekday and weekend 18+ bonuses proportionally
    Given a grade report with 5 subjects at 18.5 and 1 priority subject at 14.0
    When I generate the schedule with default options
    Then generation succeeds
    And the summary reports "5/13" subjects at 18 or above with "+35 min"
    And each weekday shows "+35 min" locked bonus
    And each weekend day shows "+100 min PS5" locked bonus

  Scenario: Omit bonus line when zero subjects are at 18 or above
    Given a grade report with 1 priority subject at 14.0 and no 18+ subjects
    When I generate the schedule with default options
    Then generation succeeds
    And the summary reports "0/13" subjects at 18 or above with "+0 min"
    And no weekday shows a locked 18+ bonus
    And no weekend day shows a locked 18+ bonus

  Scenario: Corner case when all 13 subjects are 18.0 or above
    Given a grade report where all 13 known subjects have average "19,00"
    When I generate the schedule with default options
    Then generation succeeds
    And the summary reports "13/13" detected subjects
    And the summary reports "13/13" subjects at 18 or above with "+90 min"
    And each weekday has no mandatory tasks
    And each weekend day has no mandatory tasks

  Scenario: Corner case when all subjects are between 16.0 and 17.99 (none under 16)
    Given a grade report containing:
      """
      Mathématiques
      16,50
      Anglais
      17,50
      """
    When I generate the schedule with default options
    Then generation succeeds
    And the summary reports "2/13" detected subjects
    And each weekday completes at least 120 YouTube minutes
    And each weekend day completes at least 210 PS5 minutes
