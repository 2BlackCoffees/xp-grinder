Feature: Weekday Schedule Generation (Monday to Thursday)
  As a student planning Monday through Thursday study time
  I want tests distributed evenly and exercise pages added until 120 YouTube minutes are reached
  So that every weekday reaches the target screen time

  Scenario: Generate all 4 weekday sections from Monday to Thursday
    Given the sample grade report "moyennes-2026-12-11.txt"
    When I generate the schedule with start date "2026-12-07" in language "en"
    Then generation succeeds
    And the weekday section has 4 days starting with "Monday, December 7, 2026" and ending with "Thursday, December 10, 2026"

  Scenario: Distribute retakes evenly and complete each weekday to at least 120 minutes
    Given a grade report containing:
      """
      Latin
      14,00
      Test 1
      10,00/20
      Test 2
      11,00/20
      Test 3
      12,00/20
      Test 4
      13,00/20
      Test 5
      14,00/20
      """
    When I generate the schedule with default options
    Then generation succeeds
    And the 4 weekdays have test retake counts "2, 1, 1, 1"
    And each weekday completes at least 120 YouTube minutes
    And each weekday includes the "+30 min" YouTube catch-up option

  Scenario: Stop assigning tests on a weekday once 120 minutes are already reached
    Given a grade report containing:
      """
      Mathématiques
      15,50
      T1
      10,00/20
      T2
      10,00/20
      T3
      10,00/20
      T4
      10,00/20
      T5
      10,00/20
      T6
      10,00/20
      T7
      10,00/20
      T8
      10,00/20
      T9
      10,00/20
      T10
      10,00/20
      T11
      10,00/20
      T12
      10,00/20
      """
    When I generate the schedule with default options
    Then generation succeeds
    And no weekday exceeds 3 retake tests of 38 minutes

  Scenario: Rotate subjects under 16 across weekdays for exercises and catch-up options
    Given a grade report containing:
      """
      Histoire-géographie
      13,00
      Latin
      14,00
      Physique-Chimie
      15,00
      """
    When I generate the schedule in language "fr"
    Then generation succeeds
    And each weekday completes at least 120 YouTube minutes
    And the weekday catch-up subjects rotate through "Histoire-géographie, Latin, Physique-Chimie, Histoire-géographie"
