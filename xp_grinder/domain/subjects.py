"""Subject catalog, multilingual aliases, and display translations.

Canonical subject keys are the French Pronote names (keys of ``SUBJECT_NAMES``).
Input adapters normalize localized or differently-cased names via
``resolve_subject_alias``; presentation adapters localize display strings via
``translate_subject``.
"""

from __future__ import annotations

SUBJECT_NAMES: dict[str, dict[str, str]] = {
    "DNL HG ALL": {
        "fr": "DNL HG ALL",
        "en": "History & Geography (German CLIL)",
        "de": "Geschichte-Erdkunde (bilingual)",
        "ka": "ისტორია-გეოგრაფია (გერმანული სექცია)",
    },
    "Arts plastiques": {
        "fr": "Arts plastiques",
        "en": "Visual Arts",
        "de": "Kunst",
        "ka": "სახვითი ხელოვნება",
    },
    "Physique-Chimie": {
        "fr": "Physique-Chimie",
        "en": "Physics & Chemistry",
        "de": "Physik-Chemie",
        "ka": "ფიზიკა-ქიმია",
    },
    "Histoire-géographie": {
        "fr": "Histoire-géographie",
        "en": "History & Geography",
        "de": "Geschichte-Erdkunde",
        "ka": "ისტორია-გეოგრაფია",
    },
    "ELCE Anglais": {
        "fr": "ELCE Anglais",
        "en": "Advanced English (ELCE)",
        "de": "Englisch vertieft (ELCE)",
        "ka": "გაღრმავებული ინგლისური (ELCE)",
    },
    "Mathématiques": {
        "fr": "Mathématiques",
        "en": "Mathematics",
        "de": "Mathematik",
        "ka": "მათემატიკა",
    },
    "Technologie": {
        "fr": "Technologie",
        "en": "Technology",
        "de": "Technik",
        "ka": "ტექნოლოგია",
    },
    "Allemand": {
        "fr": "Allemand",
        "en": "German",
        "de": "Deutsch",
        "ka": "გერმანული",
    },
    "Espagnol": {
        "fr": "Espagnol",
        "en": "Spanish",
        "de": "Spanisch",
        "ka": "ესპანური",
    },
    "Français": {
        "fr": "Français",
        "en": "French",
        "de": "Französisch",
        "ka": "ფრანგული",
    },
    "Anglais": {
        "fr": "Anglais",
        "en": "English",
        "de": "Englisch",
        "ka": "ინგლისური",
    },
    "Latin": {
        "fr": "Latin",
        "en": "Latin",
        "de": "Latein",
        "ka": "ლათინური",
    },
    "SVT": {
        "fr": "SVT",
        "en": "Biology & Earth Sciences",
        "de": "Biologie & Geowissenschaften",
        "ka": "ბიოლოგია (SVT)",
    },
}

SUBJECT_ALIASES: dict[str, str] = {}
for _canonical, _names_by_lang in SUBJECT_NAMES.items():
  SUBJECT_ALIASES[_canonical.lower()] = _canonical
  for _localized in _names_by_lang.values():
    SUBJECT_ALIASES[_localized.lower()] = _canonical

PARTICIPATION_KEYWORDS: tuple[str, ...] = (
    "participation",
    "beteiligung",
    "მონაწილეობა",
)


def resolve_subject_alias(raw_name: str) -> str | None:
  """Resolve a localized or canonical subject name to its canonical key.

  Args:
      raw_name: Subject line read from a grade report (any supported language
          or casing).

  Returns:
      Canonical French subject key if recognized, otherwise ``None``.
  """
  return SUBJECT_ALIASES.get(raw_name.strip().lower())


def translate_subject(canonical_subject: str, lang: str) -> str:
  """Return the localized display name for a canonical subject.

  Falls back to ``canonical_subject`` if the subject or language is unknown.
  """
  return SUBJECT_NAMES.get(canonical_subject, {}).get(lang, canonical_subject)
