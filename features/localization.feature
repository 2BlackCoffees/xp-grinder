Feature: Multilingual Localization (Georgian, French, German, English)
  As an international user
  I want the CLI and generated HTML schedule in Georgian, French, German, and English
  So that students and parents can read the schedule in their preferred language

  Scenario Outline: Generate localized HTML document and dates for each supported language
    Given the sample grade report "moyennes-2026-12-04"
    When I generate the schedule with start date "2026-12-07" in language "<lang_arg>"
    Then generation succeeds
    And the HTML root lang attribute is "<html_lang>"
    And the page title is "<expected_title>"
    And the first weekday heading is "<expected_monday>"
    And the first weekend heading is "<expected_friday>"

    Examples:
      | lang_arg | html_lang | expected_title                                      | expected_monday             | expected_friday              |
      | fr       | fr        | Planning de Révision & Temps d'Écran - StudyToStream | Lundi 7 décembre 2026       | Vendredi 11 décembre 2026    |
      | french   | fr        | Planning de Révision & Temps d'Écran - StudyToStream | Lundi 7 décembre 2026       | Vendredi 11 décembre 2026    |
      | en       | en        | Study Schedule & Screen Time - StudyToStream        | Monday, December 7, 2026    | Friday, December 11, 2026    |
      | English  | en        | Study Schedule & Screen Time - StudyToStream        | Monday, December 7, 2026    | Friday, December 11, 2026    |
      | de       | de        | Lernplan & Bildschirmzeit - StudyToStream           | Montag, 7. Dezember 2026    | Freitag, 11. Dezember 2026   |
      | german   | de        | Lernplan & Bildschirmzeit - StudyToStream           | Montag, 7. Dezember 2026    | Freitag, 11. Dezember 2026   |
      | ka       | ka        | სასწავლო გეგმა და ეკრანის დრო - StudyToStream      | ორშაბათი, 7 დეკემბერი 2026 | პარასკევი, 11 დეკემბერი 2026 |
      | georgian | ka        | სასწავლო გეგმა და ეკრანის დრო - StudyToStream      | ორშაბათი, 7 დეკემბერი 2026 | პარასკევი, 11 დეკემბერი 2026 |

  Scenario: Georgian headings do not convert first characters into Mtavruli uppercase
    Given the sample grade report "moyennes-2026-12-04"
    When I generate the schedule with start date "2026-12-07" in language "ka"
    Then generation succeeds
    And the weekday section has 4 days starting with "ორშაბათი, 7 დეკემბერი 2026" and ending with "ხუთშაბათი, 10 დეკემბერი 2026"
    And the generated HTML does not contain Georgian Mtavruli characters

  Scenario Outline: Translate subject names in the breakdown table across all languages
    Given a grade report containing:
      """
      Mathématiques
      15,00
      Physique-Chimie
      17,00
      """
    When I generate the schedule in language "<lang>"
    Then generation succeeds
    And the breakdown table includes subjects:
      | <math_name>    |
      | <physics_name> |

    Examples:
      | lang | math_name   | physics_name        |
      | fr   | Mathématiques | Physique-Chimie     |
      | en   | Mathematics | Physics & Chemistry |
      | de   | Mathematik  | Physik-Chemie       |
      | ka   | მათემატიკა  | ფიზიკა-ქიმია        |

  Scenario Outline: CLI --help output is localized when --lang is specified
    When I run the CLI "--help" in language "<lang>"
    Then the CLI exits with status code 0
    And the console output contains "<expected_help_snippet>"

    Examples:
      | lang | expected_help_snippet                              |
      | fr   | Générateur StudyToStream                           |
      | en   | StudyToStream Generator                            |
      | de   | StudyToStream-Generator                            |
      | ka   | StudyToStream გენერატორი                           |

  Scenario: Reject unsupported language code cleanly
    Given the sample grade report "moyennes-2026-12-04"
    When I run the CLI with unsupported language "es"
    Then the CLI exits with a non-zero status code
    And the console output contains "Unsupported language"
