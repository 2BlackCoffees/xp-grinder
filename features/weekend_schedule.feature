Feature: Weekend Schedule Generation (Friday to Sunday)
  As a student planning Friday through Sunday study time
  I want tests distributed across the weekend and pages added from lowest-average subjects until 210 PS5 minutes are reached
  So that weekend study quotas always complete the 3h30 PS5 budget

  Scenario: Generate all 3 weekend sections from Friday to Sunday
    Given the sample grade report "moyennes-2026-12-11.txt"
    When I generate the schedule with start date "2026-12-07" in language "en"
    Then generation succeeds
    And the weekend section has 3 days starting with "Friday, December 11, 2026" and ending with "Sunday, December 13, 2026"

  Scenario: Complete every weekend day to at least 210 PS5 minutes using pool_source ordered by lowest average
    Given the sample grade report "moyennes-2026-12-11.txt"
    When I generate the schedule with default options
    Then generation succeeds
    And each weekend day completes at least 210 PS5 minutes
    And the first weekend exercise page is for the lowest-average subject in pool_source "Histoire-géographie"

  Scenario: Rotate through pool_source continuously across Friday, Saturday, and Sunday
    Given a grade report containing:
      """
      Histoire-géographie
      13,81
      Latin
      15,00
      Physique-Chimie
      15,83
      Technologie
      16,00
      """
    When I generate the schedule in language "fr"
    Then generation succeeds
    And each weekend day completes at least 210 PS5 minutes
    And the weekend exercise pages cycle through "Histoire-géographie, Latin, Physique-Chimie, Technologie" in order

  Scenario: Show full rest on weekend days when 18+ bonus plus base reaches 210 minutes
    Given a grade report with 10 subjects at 18.5 and 1 priority subject at 14.0
    When I generate the schedule in language "en"
    Then generation succeeds
    And each weekend day shows "+200 min PS5" locked bonus
    And each weekend day has no mandatory tasks
    And each weekend day shows "No tasks (Full rest)!"
    And each weekend day includes the "+20 min PS5" catch-up option

  Scenario: Distribute weekend test retakes evenly across Friday, Saturday, and Sunday
    Given a grade report containing:
      """
      Latin
      14,00
      C1
      10,00/20
      C2
      11,00/20
      C3
      12,00/20
      C4
      13,00/20
      C5
      14,00/20
      """
    When I generate the schedule with default options
    Then generation succeeds
    And the 3 weekend days have test retake counts "2, 2, 1"
    And each weekend day completes at least 210 PS5 minutes
