from datetime import datetime, timedelta
import argparse

LANG_ALIASES = {
    "fr": "fr",
    "french": "fr",
    "français": "fr",
    "francais": "fr",
    "en": "en",
    "english": "en",
    "anglais": "en",
    "de": "de",
    "german": "de",
    "deutsch": "de",
    "allemand": "de",
    "ka": "ka",
    "ge": "ka",
    "georgian": "ka",
    "ქართული": "ka",
}

SUBJECT_NAMES = {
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

SUBJECT_ALIASES = {}
for canonical, names_by_lang in SUBJECT_NAMES.items():
  SUBJECT_ALIASES[canonical.lower()] = canonical
  for localized in names_by_lang.values():
    SUBJECT_ALIASES[localized.lower()] = canonical

PARTICIPATION_KEYWORDS = ("participation", "beteiligung", "მონაწილეობა")

TRANSLATIONS = {
    "fr": {
        "months": {
            1: "janvier",
            2: "février",
            3: "mars",
            4: "avril",
            5: "mai",
            6: "juin",
            7: "juillet",
            8: "août",
            9: "septembre",
            10: "octobre",
            11: "novembre",
            12: "décembre",
        },
        "weekdays": [
            "lundi",
            "mardi",
            "mercredi",
            "jeudi",
            "vendredi",
            "samedi",
            "dimanche",
        ],
        "date_format": "{weekday} {day} {month} {year}",
        "err_not_found": "Erreur : Le fichier '{path}' est introuvable.",
        "default_test_title": "Contrôle",
        "status_excellence": "✨ EXCELLENCE (>= 18)",
        "status_standard": "✅ STANDARD (16-18)",
        "status_priority": "🚨 PRIORITAIRE (< 16)",
        "page_title": "Planning de Révision & Temps d'Écran - StudyToStream",
        "h1_title": "📊 Planning de Révision & Temps d'Écran",
        "week_of": "Semaine du :",
        "source": "Source :",
        "summary_h2": "📈 Résumé Global",
        "detected_subjects": "Matières détectées :",
        "subjects_18_plus": "Matières à 18 ou plus :",
        "associated_time": "Temps associé :",
        "min_per_day": "min/jour",
        "free_base_week": "Temps gratuit de base (Semaine) :",
        "subjects_under_16": "Matières sous 16 (déduites) :",
        "tests_to_redo": "Contrôles &lt; 16 à refaire :",
        "tests_count": "{count} contrôle(s)",
        "details_h2": "📚 Détail par Matière (Par ordre de priorité)",
        "th_subject": "Matière",
        "th_average": "Moyenne",
        "th_week_page": "1 Page Semaine",
        "th_we_page": "1 Page WE",
        "th_status": "Statut",
        "val_youtube": "{val} min (YouTube)",
        "val_ps5": "{val} min (PS5)",
        "week_h2": (
            "📺 Planning Semaine (Lundi au Jeudi - Objectif &ge; 120 min"
            " YouTube / jour)"
        ),
        "redo_test_week": (
            "Refaire contrôle : <strong>{intitule}</strong> ({matiere} à"
            " {note_20}/20) <em>(rapporte {val} min)</em>"
        ),
        "exercise_page_week": (
            "1 page d'exercice de <strong>{matiere}</strong> <em>(rapporte"
            " {val} min)</em>"
        ),
        "no_tasks_week": "Aucune tâche nécessaire.",
        "base_free_time_item": (
            "🎮 <strong>Temps gratuit de base :</strong> +{mins} min incluses"
        ),
        "bonus_18_week": (
            "🔒 <strong>Bonus moyennes &ge; 18 (+{mins} min) :</strong>"
            ' <span class="locked">LOCKED</span> <em>(Débloqué si toutes les'
            " tâches ci-dessus sont faites)</em>"
        ),
        "catchup_week": (
            '🛡️ <strong style="color: #d68910;">[OPTIONNELLE] Option de'
            " rattrapage :</strong><br><label><input type=\"checkbox\"> 1 page"
            " supplémentaire de <strong>{matiere}</strong> (+30 min YouTube"
            " pour récupérer les 30 min gratuites perdues)</label>"
        ),
        "total_youtube": (
            "📺 <strong>Total YouTube max autorisé (si validé) :</strong>"
            " <strong>{total} minutes</strong>"
        ),
        "we_h2": (
            "🎮 Planning Week-end (Vendredi, Samedi, Dimanche - Plafond total"
            " 3h30 / 210 min PS5)"
        ),
        "we_rule": (
            '💡 <strong>Règle WE :</strong> Le total max est de <strong>3h30'
            " (210 min)</strong>, incluant les <strong>20 minutes de"
            " base</strong> + le bonus 18+ + le temps gagné par les"
            " pages/contrôles."
        ),
        "redo_test_we": (
            "Refaire contrôle : <strong>{intitule}</strong> ({matiere} à"
            " {note_20}/20) <em>(rapporte {val} min PS5)</em>"
        ),
        "exercise_page_we": (
            "1 page d'exercice de <strong>{matiere}</strong> <em>(rapporte"
            " {val} min PS5)</em>"
        ),
        "no_tasks_we": "Aucune tâche (Repos total) !",
        "base_time_we_item": (
            "🎮 <strong>Temps de base :</strong> 20 min incluses dans le total"
        ),
        "bonus_18_we": (
            "🔒 <strong>Bonus 18+ (+{mins} min PS5) :</strong>"
            ' <span class="locked">LOCKED</span> <em>(Débloqué uniquement si'
            " les tâches ci-dessus sont faites)</em>"
        ),
        "catchup_we": (
            '🛡️ <strong style="color: #d68910;">[OPTIONNELLE] Option de'
            " rattrapage des 20 min gratuites perdues :</strong>"
            '<br><label><input type="checkbox"> 1 page supplémentaire de'
            " <strong>{matiere}</strong> (+20 min PS5)</label>"
        ),
        "strict_cap_we": (
            "📌 <strong>Plafond strict :</strong> Maximum <strong>{cap}"
            " minutes (3h30)</strong> au total (base + bonus + tâches)"
        ),
        "success_msg": (
            "✅ Fichier HTML généré avec succès : {path} (Ouvrez-le dans votre"
            " navigateur)"
        ),
        "cli_desc": (
            "Générateur StudyToStream - Planning de révision et temps d'écran"
        ),
        "cli_input": "Fichier de notes d'entrée (ex: moyennes-2026-12-04)",
        "cli_html": "Fichier HTML de sortie (ex: semaine1.html)",
        "cli_from_date": "Date de départ au format YYYY-MM-DD (ex: 2026-12-15)",
        "cli_no_print_date": (
            "Ne pas imprimer la date avec le jour de la semaine"
        ),
        "cli_print_date": (
            "Imprimer la date avec le jour de la semaine (par défaut)"
        ),
        "cli_lang": (
            "Langue de sortie : fr, en, de, ka (ou french, english, german,"
            " georgian ; défaut : fr)"
        ),
    },
    "en": {
        "months": {
            1: "January",
            2: "February",
            3: "March",
            4: "April",
            5: "May",
            6: "June",
            7: "July",
            8: "August",
            9: "September",
            10: "October",
            11: "November",
            12: "December",
        },
        "weekdays": [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday",
        ],
        "date_format": "{weekday}, {month} {day}, {year}",
        "err_not_found": "Error: File '{path}' was not found.",
        "default_test_title": "Test",
        "status_excellence": "✨ EXCELLENCE (>= 18)",
        "status_standard": "✅ STANDARD (16-18)",
        "status_priority": "🚨 PRIORITY (< 16)",
        "page_title": "Study Schedule & Screen Time - StudyToStream",
        "h1_title": "📊 Study Schedule & Screen Time",
        "week_of": "Week of:",
        "source": "Source:",
        "summary_h2": "📈 Overall Summary",
        "detected_subjects": "Detected subjects:",
        "subjects_18_plus": "Subjects at 18 or above:",
        "associated_time": "Associated bonus:",
        "min_per_day": "min/day",
        "free_base_week": "Base free time (Weekdays):",
        "subjects_under_16": "Subjects under 16 (priority):",
        "tests_to_redo": "Tests &lt; 16 to redo:",
        "tests_count": "{count} test(s)",
        "details_h2": "📚 Breakdown by Subject (By priority)",
        "th_subject": "Subject",
        "th_average": "Average",
        "th_week_page": "1 Page Weekday",
        "th_we_page": "1 Page Weekend",
        "th_status": "Status",
        "val_youtube": "{val} min (YouTube)",
        "val_ps5": "{val} min (PS5)",
        "week_h2": (
            "📺 Weekday Schedule (Monday to Thursday - Goal &ge; 120 min"
            " YouTube / day)"
        ),
        "redo_test_week": (
            "Redo test: <strong>{intitule}</strong> ({matiere} at"
            " {note_20}/20) <em>(earns {val} min)</em>"
        ),
        "exercise_page_week": (
            "1 exercise page of <strong>{matiere}</strong> <em>(earns {val}"
            " min)</em>"
        ),
        "no_tasks_week": "No tasks required.",
        "base_free_time_item": (
            "🎮 <strong>Base free time:</strong> +{mins} min included"
        ),
        "bonus_18_week": (
            "🔒 <strong>Average &ge; 18 bonus (+{mins} min):</strong>"
            ' <span class="locked">LOCKED</span> <em>(Unlocked once all tasks'
            " above are completed)</em>"
        ),
        "catchup_week": (
            '🛡️ <strong style="color: #d68910;">[OPTIONAL] Catch-up'
            ' option:</strong><br><label><input type="checkbox"> 1 extra'
            " page of <strong>{matiere}</strong> (+30 min YouTube to recover"
            " the lost 30 free min)</label>"
        ),
        "total_youtube": (
            "📺 <strong>Max allowed YouTube total (if validated):</strong>"
            " <strong>{total} minutes</strong>"
        ),
        "we_h2": (
            "🎮 Weekend Schedule (Friday, Saturday, Sunday - Total cap"
            " 3h30 / 210 min PS5)"
        ),
        "we_rule": (
            '💡 <strong>Weekend Rule:</strong> Total max is <strong>3h30'
            " (210 min)</strong>, including the <strong>20 base"
            " minutes</strong> + the 18+ bonus + time earned from"
            " pages/tests."
        ),
        "redo_test_we": (
            "Redo test: <strong>{intitule}</strong> ({matiere} at"
            " {note_20}/20) <em>(earns {val} min PS5)</em>"
        ),
        "exercise_page_we": (
            "1 exercise page of <strong>{matiere}</strong> <em>(earns {val}"
            " min PS5)</em>"
        ),
        "no_tasks_we": "No tasks (Full rest)!",
        "base_time_we_item": (
            "🎮 <strong>Base time:</strong> 20 min included in total"
        ),
        "bonus_18_we": (
            "🔒 <strong>18+ Bonus (+{mins} min PS5):</strong>"
            ' <span class="locked">LOCKED</span> <em>(Unlocked only if all'
            " tasks above are completed)</em>"
        ),
        "catchup_we": (
            '🛡️ <strong style="color: #d68910;">[OPTIONAL] Catch-up option'
            " for lost 20 free min:</strong>"
            '<br><label><input type="checkbox"> 1 extra page of'
            " <strong>{matiere}</strong> (+20 min PS5)</label>"
        ),
        "strict_cap_we": (
            "📌 <strong>Strict cap:</strong> Maximum <strong>{cap} minutes"
            " (3h30)</strong> in total (base + bonus + tasks)"
        ),
        "success_msg": (
            "✅ HTML file generated successfully: {path} (Open it in your"
            " browser)"
        ),
        "cli_desc": "StudyToStream Generator - Study Schedule & Screen Time",
        "cli_input": "Input grades file (e.g. moyennes-2026-12-04)",
        "cli_html": "Output HTML file (e.g. semaine1.html)",
        "cli_from_date": "Start date in YYYY-MM-DD format (e.g. 2026-12-16)",
        "cli_no_print_date": "Do not print the date with the weekday",
        "cli_print_date": "Print the date with the weekday (default)",
        "cli_lang": (
            "Output language: fr, en, de, ka (or french, english, german,"
            " georgian; default: fr)"
        ),
    },
    "de": {
        "months": {
            1: "Januar",
            2: "Februar",
            3: "März",
            4: "April",
            5: "Mai",
            6: "Juni",
            7: "Juli",
            8: "August",
            9: "September",
            10: "Oktober",
            11: "November",
            12: "Dezember",
        },
        "weekdays": [
            "Montag",
            "Dienstag",
            "Mittwoch",
            "Donnerstag",
            "Freitag",
            "Samstag",
            "Sonntag",
        ],
        "date_format": "{weekday}, {day}. {month} {year}",
        "err_not_found": "Fehler: Die Datei '{path}' wurde nicht gefunden.",
        "default_test_title": "Klassenarbeit",
        "status_excellence": "✨ EXZELLENZ (>= 18)",
        "status_standard": "✅ STANDARD (16-18)",
        "status_priority": "🚨 PRIORITÄT (< 16)",
        "page_title": "Lernplan & Bildschirmzeit - StudyToStream",
        "h1_title": "📊 Lernplan & Bildschirmzeit",
        "week_of": "Woche ab:",
        "source": "Quelle:",
        "summary_h2": "📈 Gesamtübersicht",
        "detected_subjects": "Erkannte Fächer:",
        "subjects_18_plus": "Fächer mit 18 oder mehr:",
        "associated_time": "Zugehöriger Bonus:",
        "min_per_day": "Min./Tag",
        "free_base_week": "Kostenlose Basiszeit (Woche):",
        "subjects_under_16": "Fächer unter 16 (abgeleitet):",
        "tests_to_redo": "Zu wiederholende Tests (&lt; 16):",
        "tests_count": "{count} Test(s)",
        "details_h2": "📚 Details nach Fach (nach Priorität)",
        "th_subject": "Fach",
        "th_average": "Durchschnitt",
        "th_week_page": "1 Seite Woche",
        "th_we_page": "1 Seite WE",
        "th_status": "Status",
        "val_youtube": "{val} Min. (YouTube)",
        "val_ps5": "{val} Min. (PS5)",
        "week_h2": (
            "📺 Wochenplan (Montag bis Donnerstag - Ziel &ge; 120 Min."
            " YouTube / Tag)"
        ),
        "redo_test_week": (
            "Test wiederholen: <strong>{intitule}</strong> ({matiere} mit"
            " {note_20}/20) <em>(bringt {val} Min.)</em>"
        ),
        "exercise_page_week": (
            "1 Übungsseite in <strong>{matiere}</strong> <em>(bringt {val}"
            " Min.)</em>"
        ),
        "no_tasks_week": "Keine Aufgaben erforderlich.",
        "base_free_time_item": (
            "🎮 <strong>Kostenlose Basiszeit:</strong> +{mins} Min. inklusive"
        ),
        "bonus_18_week": (
            "🔒 <strong>Bonus Durchschnitt &ge; 18 (+{mins} Min.):</strong>"
            ' <span class="locked">GESPERRT</span> <em>(Freigeschaltet, wenn'
            " alle obigen Aufgaben erledigt sind)</em>"
        ),
        "catchup_week": (
            '🛡️ <strong style="color: #d68910;">[OPTIONAL]'
            " Nachholoption:</strong><br><label><input type=\"checkbox\"> 1"
            " zusätzliche Seite <strong>{matiere}</strong> (+30 Min. YouTube,"
            " um die verlorenen 30 Gratis-Minuten zurückzugewinnen)</label>"
        ),
        "total_youtube": (
            "📺 <strong>Max. erlaubte YouTube-Zeit (bei Bestätigung):</strong>"
            " <strong>{total} Minuten</strong>"
        ),
        "we_h2": (
            "🎮 Wochenendplan (Freitag, Samstag, Sonntag - Obergrenze 3h30 /"
            " 210 Min. PS5)"
        ),
        "we_rule": (
            '💡 <strong>WE-Regel:</strong> Das Gesamtmaximum beträgt'
            " <strong>3h30 (210 Min.)</strong>, inklusive der <strong>20"
            " Basisminuten</strong> + 18+-Bonus + durch Seiten/Tests"
            " verdiente Zeit."
        ),
        "redo_test_we": (
            "Test wiederholen: <strong>{intitule}</strong> ({matiere} mit"
            " {note_20}/20) <em>(bringt {val} Min. PS5)</em>"
        ),
        "exercise_page_we": (
            "1 Übungsseite in <strong>{matiere}</strong> <em>(bringt {val}"
            " Min. PS5)</em>"
        ),
        "no_tasks_we": "Keine Aufgaben (volle Erholung)!",
        "base_time_we_item": (
            "🎮 <strong>Basiszeit:</strong> 20 Min. im Gesamtbudget enthalten"
        ),
        "bonus_18_we": (
            "🔒 <strong>18+-Bonus (+{mins} Min. PS5):</strong>"
            ' <span class="locked">GESPERRT</span> <em>(Nur freigeschaltet,'
            " wenn alle obigen Aufgaben erledigt sind)</em>"
        ),
        "catchup_we": (
            '🛡️ <strong style="color: #d68910;">[OPTIONAL] Nachholoption für'
            " die verlorenen 20 Gratis-Minuten:</strong>"
            '<br><label><input type="checkbox"> 1 zusätzliche Seite'
            " <strong>{matiere}</strong> (+20 Min. PS5)</label>"
        ),
        "strict_cap_we": (
            "📌 <strong>Strikte Obergrenze:</strong> Maximal <strong>{cap}"
            " Minuten (3h30)</strong> insgesamt (Basis + Bonus + Aufgaben)"
        ),
        "success_msg": (
            "✅ HTML-Datei erfolgreich erstellt: {path} (Im Browser öffnen)"
        ),
        "cli_desc": "StudyToStream-Generator - Lernplan und Bildschirmzeit",
        "cli_input": "Eingabe-Notendatei (z. B. moyennes-2026-12-04)",
        "cli_html": "Ausgabe-HTML-Datei (z. B. semaine1.html)",
        "cli_from_date": "Startdatum im Format YYYY-MM-DD (z. B. 2026-12-16)",
        "cli_no_print_date": "Datum nicht mit dem Wochentag ausgeben",
        "cli_print_date": "Datum mit dem Wochentag ausgeben (Standard)",
        "cli_lang": (
            "Ausgabesprache: fr, en, de, ka (oder french, english, german,"
            " georgian; Standard: fr)"
        ),
    },
    "ka": {
        "months": {
            1: "იანვარი",
            2: "თებერვალი",
            3: "მარტი",
            4: "აპრილი",
            5: "მაისი",
            6: "ივნისი",
            7: "ივლისი",
            8: "აგვისტო",
            9: "სექტემბერი",
            10: "ოქტომბერი",
            11: "ნოემბერი",
            12: "დეკემბერი",
        },
        "weekdays": [
            "ორშაბათი",
            "სამშაბათი",
            "ოთხშაბათი",
            "ხუთშაბათი",
            "პარასკევი",
            "შაბათი",
            "კვირა",
        ],
        "date_format": "{weekday}, {day} {month} {year}",
        "err_not_found": "შეცდომა: ფაილი '{path}' ვერ მოიძებნა.",
        "default_test_title": "საკონტროლო",
        "status_excellence": "✨ წარჩინებული (>= 18)",
        "status_standard": "✅ სტანდარტული (16-18)",
        "status_priority": "🚨 პრიორიტეტული (< 16)",
        "page_title": "სასწავლო გეგმა და ეკრანის დრო - StudyToStream",
        "h1_title": "📊 სასწავლო გეგმა და ეკრანის დრო",
        "week_of": "კვირა:",
        "source": "წყარო:",
        "summary_h2": "📈 ზოგადი შეჯამება",
        "detected_subjects": "აღმოჩენილი საგნები:",
        "subjects_18_plus": "საგნები 18 ან მეტი ქულით:",
        "associated_time": "დამატებითი დრო:",
        "min_per_day": "წთ/დღე",
        "free_base_week": "საბაზისო უფასო დრო (კვირა):",
        "subjects_under_16": "16-ზე დაბალი საგნები (პრიორიტეტული):",
        "tests_to_redo": "გადასაბარებელი საკონტროლოები (&lt; 16):",
        "tests_count": "{count} საკონტროლო",
        "details_h2": "📚 დეტალები საგნების მიხედვით (პრიორიტეტის მიხედვით)",
        "th_subject": "საგანი",
        "th_average": "საშუალო",
        "th_week_page": "1 გვერდი კვირაში",
        "th_we_page": "1 გვერდი შაბათ-კვირას",
        "th_status": "სტატუსი",
        "val_youtube": "{val} წთ (YouTube)",
        "val_ps5": "{val} წთ (PS5)",
        "week_h2": (
            "📺 სამუშაო კვირის გეგმა (ორშაბათიდან ხუთშაბათამდე - მიზანი &ge;"
            " 120 წთ YouTube / დღეში)"
        ),
        "redo_test_week": (
            "საკონტროლოს გადაბარება: <strong>{intitule}</strong> ({matiere} —"
            " {note_20}/20) <em>(იძლევა {val} წთ-ს)</em>"
        ),
        "exercise_page_week": (
            "1 გვერდი სავარჯიშო: <strong>{matiere}</strong> <em>(იძლევა {val}"
            " წთ-ს)</em>"
        ),
        "no_tasks_week": "დავალებები საჭირო არ არის.",
        "base_free_time_item": (
            "🎮 <strong>საბაზისო უფასო დრო:</strong> +{mins} წთ ჩართულია"
        ),
        "bonus_18_week": (
            "🔒 <strong>ბონუსი საშუალოზე &ge; 18 (+{mins} წთ):</strong>"
            ' <span class="locked">დაბლოკილია</span> <em>(განიბლოკება ზემოთ'
            " მოცემული ყველა დავალების შესრულების შემდეგ)</em>"
        ),
        "catchup_week": (
            '🛡️ <strong style="color: #d68910;">[არასავალდებულო]'
            ' ანაზღაურების ვარიანტი:</strong><br><label><input'
            ' type="checkbox"> 1 დამატებითი გვერდი:'
            " <strong>{matiere}</strong> (+30 წთ YouTube დაკარგული 30 უფასო"
            " წუთის დასაბრუნებლად)</label>"
        ),
        "total_youtube": (
            "📺 <strong>მაქსიმალური დასაშვები YouTube დრო"
            " (დადასტურებისას):</strong> <strong>{total} წუთი</strong>"
        ),
        "we_h2": (
            "🎮 შაბათ-კვირის გეგმა (პარასკევი, შაბათი, კვირა - მაქსიმალური"
            " ლიმიტი 3 სთ 30 წთ / 210 წთ PS5)"
        ),
        "we_rule": (
            '💡 <strong>შაბათ-კვირის წესი:</strong> მაქსიმალური ჯამური'
            " დროა <strong>3 სთ 30 წთ (210 წთ)</strong>, რაც მოიცავს"
            " <strong>20 საბაზისო წუთს</strong> + 18+ ბონუსს +"
            " გვერდებით/საკონტროლოებით მოპოვებულ დროს."
        ),
        "redo_test_we": (
            "საკონტროლოს გადაბარება: <strong>{intitule}</strong> ({matiere} —"
            " {note_20}/20) <em>(იძლევა {val} წთ PS5-ს)</em>"
        ),
        "exercise_page_we": (
            "1 გვერდი სავარჯიშო: <strong>{matiere}</strong> <em>(იძლევა {val}"
            " წთ PS5-ს)</em>"
        ),
        "no_tasks_we": "დავალებები არ არის (სრული დასვენება)!",
        "base_time_we_item": (
            "🎮 <strong>საბაზისო დრო:</strong> 20 წთ შედის ჯამში"
        ),
        "bonus_18_we": (
            "🔒 <strong>ბონუსი 18+ (+{mins} წთ PS5):</strong>"
            ' <span class="locked">დაბლოკილია</span> <em>(განიბლოკება'
            " მხოლოდ ზემოთ მოცემული დავალებების შესრულების შემდეგ)</em>"
        ),
        "catchup_we": (
            '🛡️ <strong style="color: #d68910;">[არასავალდებულო] დაკარგული'
            " 20 უფასო წუთის ანაზღაურების ვარიანტი:</strong>"
            '<br><label><input type="checkbox"> 1 დამატებითი გვერდი:'
            " <strong>{matiere}</strong> (+20 წთ PS5)</label>"
        ),
        "strict_cap_we": (
            "📌 <strong>მკაცრი ლიმიტი:</strong> მაქსიმუმ <strong>{cap} წუთი"
            " (3 სთ 30 წთ)</strong> ჯამში (საბაზისო + ბონუსი + დავალებები)"
        ),
        "success_msg": (
            "✅ HTML ფაილი წარმატებით შეიქმნა: {path} (გახსენით ბრაუზერში)"
        ),
        "cli_desc": (
            "StudyToStream გენერატორი - სასწავლო გეგმა და ეკრანის დრო"
        ),
        "cli_input": "ნიშნების შემავალი ფაილი (მაგ: moyennes-2026-12-04)",
        "cli_html": "გამომავალი HTML ფაილი (მაგ: semaine1.html)",
        "cli_from_date": (
            "საწყისი თარიღი YYYY-MM-DD ფორმატში (მაგ: 2026-12-16)"
        ),
        "cli_no_print_date": "კვირის დღესთან ერთად თარიღის არ გამოტანა",
        "cli_print_date": (
            "კვირის დღესთან ერთად თარიღის გამოტანა (ნაგულისხმევი)"
        ),
        "cli_lang": (
            "გამომავალი ენა: fr, en, de, ka (ან french, english, german,"
            " georgian; ნაგულისხმევი: fr)"
        ),
    },
}


def normalize_lang(value: str) -> str:
  """Normalize a language code or name to one of: fr, en, de, ka."""
  key = value.strip().lower()
  if key not in LANG_ALIASES:
    raise argparse.ArgumentTypeError(
        f"Unsupported language '{value}'. Choose from: fr, en, de, ka"
        " (french, english, german, georgian)."
    )
  return LANG_ALIASES[key]


def cap_first(text: str, lang: str = "fr") -> str:
  """Uppercase only the first character for bicameral scripts."""
  if not text or lang == "ka":
    return text
  return text[:1].upper() + text[1:]


def translate_subject(matiere: str, lang: str) -> str:
  """Return the localized display name for a subject."""
  return SUBJECT_NAMES.get(matiere, {}).get(lang, matiere)


def formater_date(dt, no_print_date: bool, lang: str = "fr") -> str:
  """Format a date in the requested language."""
  tr = TRANSLATIONS[lang]
  nom_jour = tr["weekdays"][dt.weekday()]
  if no_print_date:
    return nom_jour
  nom_mois = tr["months"][dt.month]
  return tr["date_format"].format(
      weekday=nom_jour,
      day=dt.day,
      month=nom_mois,
      year=dt.year,
  )


def analyser_fichier_notes(
    chemin_fichier,
    fichier_html_sortie="planning_revision.html",
    date_str_arg=None,
    no_print_date=False,
    lang="fr",
):
  lang = normalize_lang(lang)
  tr = TRANSLATIONS[lang]
  matieres_connues = list(SUBJECT_NAMES.keys())

  try:
    with open(chemin_fichier, "r", encoding="utf-8") as f:
      lignes = [ligne.strip() for ligne in f if ligne.strip()]
  except FileNotFoundError:
    print(tr["err_not_found"].format(path=chemin_fichier))
    return

  notes_matieres = {}
  controles_a_refaire = []
  SEUIL_CONTROLE_A_REFAIRE = 16.0

  matiere_actuelle = None
  i = 0
  while i < len(lignes):
    ligne = lignes[i]
    match_matiere = SUBJECT_ALIASES.get(ligne.lower())

    if match_matiere:
      matiere_actuelle = match_matiere
      i += 1
      if i < len(lignes) and "/" not in lignes[i]:
        valeur_str = lignes[i].replace(",", ".")
        try:
          notes_matieres[matiere_actuelle] = float(valeur_str)
        except ValueError:
          pass
      i += 1
      continue

    if "/" in ligne and matiere_actuelle:
      partie_note = ligne.split("/")[0].replace(",", ".")
      partie_denom = ligne.split("/")[1].replace(",", ".")
      try:
        note_val = float(partie_note)
        denom_val = float(partie_denom)

        intitule = (
            lignes[i - 1]
            if i > 0 and "/" not in lignes[i - 1]
            else tr["default_test_title"]
        )

        intitule_lower = intitule.lower()
        if denom_val <= 0 or denom_val > 150 or any(
            kw in intitule_lower for kw in PARTICIPATION_KEYWORDS
        ):
          i += 1
          continue

        note_sur_20 = (note_val / denom_val) * 20

        if note_sur_20 < SEUIL_CONTROLE_A_REFAIRE:
          controles_a_refaire.append({
              "matiere": matiere_actuelle,
              "intitule": intitule,
              "note_20": round(note_sur_20, 2),
              "brut": ligne,
          })
      except ValueError:
        pass
    i += 1

  # --- PARAMÈTRES DES RÈGLES ---
  TOTAL_MATIERES = len(matieres_connues)
  TEMPS_GRATUIT_SEMAINE = 30
  TEMPS_GRATUIT_WE = 20
  TRAVAIL_OBLIGATOIRE_BASE = 90
  OBJECTIF_MIN_TOTAL_SEMAINE = 120
  SEUIL_EXCELLENCE = 18.0
  SEUIL_ALERTE = 16.0
  PLAFOND_WE_TOTAL_MIN = 210

  nb_18_et_plus = sum(
      1 for note in notes_matieres.values() if note >= SEUIL_EXCELLENCE
  )
  temps_bonus_18_plus = round(
      TRAVAIL_OBLIGATOIRE_BASE * (nb_18_et_plus / TOTAL_MATIERES)
  )

  matieres_prioritaires = []
  matieres_sous_16 = []
  matieres_standard = []
  details_table = []
  valeurs_matieres_semaine = {}
  valeurs_matieres_we = {}

  for matiere, moyenne in sorted(notes_matieres.items(), key=lambda x: x[1]):
    if moyenne >= SEUIL_EXCELLENCE:
      v_we = 20
      v_sem = 40
      statut = tr["status_excellence"]
    elif moyenne >= SEUIL_ALERTE:
      v_we = 20
      v_sem = 40
      statut = tr["status_standard"]
      matieres_standard.append((moyenne, matiere, v_sem, v_we))
    else:
      pts_manquants = SEUIL_ALERTE - moyenne
      v_we = max(10, round(20 - (pts_manquants * 3)))
      v_sem = v_we * 2
      statut = tr["status_priority"]
      matieres_prioritaires.append((moyenne, matiere, v_sem, v_we))

    if moyenne < 16.0:
      matieres_sous_16.append(matiere)

    valeurs_matieres_semaine[matiere] = v_sem
    valeurs_matieres_we[matiere] = v_we
    details_table.append((moyenne, matiere, v_sem, v_we, statut))

  # Tri dynamique des matières sous 16 de la plus faible à la plus forte
  matieres_sous_16 = sorted(
      matieres_sous_16, key=lambda m: notes_matieres.get(m, 0)
  )
  matieres_fallback = matieres_sous_16 or sorted(
      notes_matieres, key=lambda m: notes_matieres[m]
  )

  # --- GESTION DE LA DATE DE DÉPART (Lundi suivant ou jour même si lundi) ---
  date_reference = datetime.now()
  if date_str_arg:
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
      try:
        date_reference = datetime.strptime(date_str_arg, fmt)
        break
      except ValueError:
        continue

  wday = date_reference.weekday()  # 0 = Lundi, 1 = Mardi, ..., 6 = Dimanche

  if wday == 0:
    date_lundi = date_reference
  else:
    jours_jusqu_au_prochain_lundi = 7 - wday
    date_lundi = date_reference + timedelta(
        days=jours_jusqu_au_prochain_lundi
    )

  # Construction du contenu HTML
  html = []
  html.append("<!DOCTYPE html>")
  html.append(f'<html lang="{lang}">')
  html.append("<head>")
  html.append('    <meta charset="UTF-8">')
  html.append(f"    <title>{tr['page_title']}</title>")
  html.append("    <style>")
  html.append(
      "        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI',"
      " Roboto, Helvetica, Arial, sans-serif; line-height: 1.6; color: #333;"
      " max-width: 900px; margin: 0 auto; padding: 20px; background: #f8f9fa; }"
  )
  html.append(
      "        h1 { color: #2c3e50; border-bottom: 2px solid #3498db;"
      " padding-bottom: 10px; }"
  )
  html.append(
      "        h2 { color: #34495e; margin-top: 30px; border-bottom: 1px solid"
      " #bdc3c7; padding-bottom: 5px; }"
  )
  html.append(
      "        h3 { color: #2980b9; margin-top: 20px; background: #ecf0f1;"
      " padding: 5px 10px; border-radius: 4px; }"
  )
  html.append(
      "        table { width: 100%; border-collapse: collapse; margin: 20px 0;"
      " background: white; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }"
  )
  html.append(
      "        th, td { padding: 12px 15px; border: 1px solid #ddd; text-align:"
      " left; }"
  )
  html.append("        th { background-color: #3498db; color: white; }")
  html.append("        tr:nth-child(even) { background-color: #f2f2f2; }")
  html.append(
      "        ul { list-style-type: none; padding-left: 0; background: white;"
      " padding: 15px; border-radius: 6px; box-shadow: 0 1px 3px"
      " rgba(0,0,0,0.1); }"
  )
  html.append("        li { margin-bottom: 10px; font-size: 1.05em; }")
  html.append(
      "        input[type='checkbox'] { transform: scale(1.3); margin-right:"
      " 10px; }"
  )
  html.append(
      "        .locked { color: #c0392b; font-weight: bold; background:"
      " #fadbd8; padding: 2px 6px; border-radius: 4px; }"
  )
  html.append(
      "        .badge-info { background: #e8f8f5; border-left: 4px solid"
      " #1abc9c; padding: 10px; margin: 15px 0; }"
  )
  html.append(
      "        .secours-box { background: #fcf3cf; border-left: 4px solid"
      " #f1c40f; padding: 10px; margin-top: 10px; border-radius: 4px;"
      " font-size: 1em; }"
  )
  html.append("        @media print {")
  html.append(
      "            body { background: white; max-width: 100%; padding: 0; }"
      "            ul, table { box-shadow: none; border: 1px solid #ccc; }"
  )
  html.append("        }")
  html.append("    </style>")
  html.append("</head>")
  html.append("<body>")

  html.append(f"<h1>{tr['h1_title']}</h1>")
  html.append(
      f"<p><strong>{tr['week_of']}</strong>"
      f" {formater_date(date_lundi, no_print_date, lang)} |"
      f" <strong>{tr['source']}</strong> <code>{chemin_fichier}</code></p>"
  )

  html.append(f"<h2>{tr['summary_h2']}</h2>")
  html.append("<ul>")
  html.append(
      f"<li><strong>{tr['detected_subjects']}</strong>"
      f" {len(notes_matieres)}/{TOTAL_MATIERES}</li>"
  )
  html.append(
      f"<li><strong>{tr['subjects_18_plus']}</strong>"
      f" {nb_18_et_plus}/{TOTAL_MATIERES} ({tr['associated_time']}"
      f" <strong>+{temps_bonus_18_plus} {tr['min_per_day']}</strong>)</li>"
  )
  html.append(
      f"<li><strong>{tr['free_base_week']}</strong>"
      f" {TEMPS_GRATUIT_SEMAINE} {tr['min_per_day']}</li>"
  )
  sous_16_display = ", ".join([
      f"{translate_subject(m, lang)} ({notes_matieres[m]:.2f})"
      if m in notes_matieres
      else translate_subject(m, lang)
      for m in matieres_sous_16
  ])
  html.append(
      f"<li><strong>{tr['subjects_under_16']}</strong> {sous_16_display}</li>"
  )
  html.append(
      f"<li><strong>{tr['tests_to_redo']}</strong>"
      f" {tr['tests_count'].format(count=len(controles_a_refaire))}</li>"
  )
  html.append("</ul>")

  html.append(f"<h2>{tr['details_h2']}</h2>")
  html.append("<table>")
  html.append(
      f"<tr><th>{tr['th_subject']}</th><th>{tr['th_average']}</th>"
      f"<th>{tr['th_week_page']}</th><th>{tr['th_we_page']}</th>"
      f"<th>{tr['th_status']}</th></tr>"
  )
  for moyenne, matiere, v_sem, v_we, statut in details_table:
    matiere_aff = translate_subject(matiere, lang)
    html.append(
        f"<tr><td><strong>{matiere_aff}</strong></td><td>{moyenne:.2f}/20</td>"
        f"<td>{tr['val_youtube'].format(val=v_sem)}</td>"
        f"<td>{tr['val_ps5'].format(val=v_we)}</td><td>{statut}</td></tr>"
    )
  html.append("</table>")

  # 3. Répartition SEMAINE (Lundi au Jeudi)
  html.append(f"<h2>{tr['week_h2']}</h2>")

  nb_control_total = len(controles_a_refaire)
  control_sem_par_jour = nb_control_total // 4
  control_we_par_jour = nb_control_total % 4

  c_sem_idx = 0
  ex_sous_16_idx = 0

  for i in range(4):  # 0=Lundi, 1=Mardi, 2=Mercredi, 3=Jeudi
    jour_dt = date_reference + timedelta(
        days=i + 7 - wday if i < wday else i - wday
    )
    jour_str = cap_first(formater_date(jour_dt, no_print_date, lang), lang)

    html.append(f"<h3>{jour_str}</h3>")
    html.append("<ul>")
    temps_travail_acquis = 0
    taches_jour = []

    nb_c_ce_jour = control_sem_par_jour + (1 if i < control_we_par_jour else 0)
    for _ in range(nb_c_ce_jour):
      if c_sem_idx < nb_control_total and (
          TEMPS_GRATUIT_SEMAINE + temps_bonus_18_plus + temps_travail_acquis
          < OBJECTIF_MIN_TOTAL_SEMAINE
      ):
        c = controles_a_refaire[c_sem_idx]
        valeur_c = valeurs_matieres_semaine.get(c["matiere"], 30)
        taches_jour.append(
            tr["redo_test_week"].format(
                intitule=c["intitule"],
                matiere=translate_subject(c["matiere"], lang),
                note_20=c["note_20"],
                val=valeur_c,
            )
        )
        temps_travail_acquis += valeur_c
        c_sem_idx += 1

    while (
        matieres_fallback
        and TEMPS_GRATUIT_SEMAINE + temps_bonus_18_plus + temps_travail_acquis
        < OBJECTIF_MIN_TOTAL_SEMAINE
    ):
      m_nom = matieres_fallback[ex_sous_16_idx % len(matieres_fallback)]
      m_val = valeurs_matieres_semaine.get(m_nom, 30)
      taches_jour.append(
          tr["exercise_page_week"].format(
              matiere=translate_subject(m_nom, lang),
              val=m_val,
          )
      )
      temps_travail_acquis += m_val
      ex_sous_16_idx += 1

    if taches_jour:
      for t in taches_jour:
        html.append(f'<li><label><input type="checkbox"> {t}</label></li>')
    else:
      html.append(f"<li>{tr['no_tasks_week']}</li>")

    html.append(
        f"<li>{tr['base_free_time_item'].format(mins=TEMPS_GRATUIT_SEMAINE)}</li>"
    )

    if temps_bonus_18_plus > 0:
      html.append(
          f"<li>{tr['bonus_18_week'].format(mins=temps_bonus_18_plus)}</li>"
      )

    if matieres_fallback:
      matiere_secours_sem = matieres_fallback[i % len(matieres_fallback)]
      html.append(
          "<li>"
          '<div class="secours-box">'
          + tr["catchup_week"].format(
              matiere=translate_subject(matiere_secours_sem, lang)
          )
          + "</div>"
          "</li>"
      )

    total_exact_youtube = (
        TEMPS_GRATUIT_SEMAINE + temps_bonus_18_plus + temps_travail_acquis
    )
    html.append(
        f"<li>{tr['total_youtube'].format(total=total_exact_youtube)}</li>"
    )
    html.append("</ul>")

  # 4. Répartition WEEK-END (Vendredi=4, Samedi=5, Dimanche=6)
  html.append(f"<h2>{tr['we_h2']}</h2>")
  html.append(f'<div class="badge-info">{tr["we_rule"]}</div>')

  control_we_par_jour = nb_control_total // 3
  control_we_reste = nb_control_total % 3

  pool_source = sorted(
      matieres_prioritaires + matieres_standard, key=lambda x: x[0]
  )

  idx_c_we = 0
  idx_e = 0
  bonus_we_min = nb_18_et_plus * 20

  for i in range(4, 7):  # Jours 4, 5 et 6 (Vendredi, Samedi, Dimanche)
    jour_we_dt = date_reference + timedelta(
        days=i + 7 - wday if i < wday else i - wday
    )
    jour_we_str = cap_first(formater_date(jour_we_dt, no_print_date, lang), lang)

    html.append(f"<h3>{jour_we_str}</h3>")
    html.append("<ul>")
    nb_c_ce_jour = control_we_par_jour + (1 if (i - 4) < control_we_reste else 0)
    temps_travail_acquis_we = 0
    taches_du_jour = []

    for _ in range(nb_c_ce_jour):
      if idx_c_we < nb_control_total and (
          TEMPS_GRATUIT_WE + bonus_we_min + temps_travail_acquis_we
          < PLAFOND_WE_TOTAL_MIN
      ):
        c = controles_a_refaire[idx_c_we]
        valeur_c_we = valeurs_matieres_we.get(c["matiere"], 20)
        taches_du_jour.append(
            tr["redo_test_we"].format(
                intitule=c["intitule"],
                matiere=translate_subject(c["matiere"], lang),
                note_20=c["note_20"],
                val=valeur_c_we,
            )
        )
        temps_travail_acquis_we += valeur_c_we
        idx_c_we += 1

    while (
        pool_source
        and TEMPS_GRATUIT_WE + bonus_we_min + temps_travail_acquis_we
        < PLAFOND_WE_TOTAL_MIN
    ):
      m_nom = pool_source[idx_e % len(pool_source)][1]
      valeur_e_we = valeurs_matieres_we.get(m_nom, 20)
      taches_du_jour.append(
          tr["exercise_page_we"].format(
              matiere=translate_subject(m_nom, lang),
              val=valeur_e_we,
          )
      )
      temps_travail_acquis_we += valeur_e_we
      idx_e += 1

    if taches_du_jour:
      for t in taches_du_jour:
        html.append(f'<li><label><input type="checkbox"> {t}</label></li>')
    else:
      html.append(f"<li>{tr['no_tasks_we']}</li>")

    html.append(f"<li>{tr['base_time_we_item']}</li>")
    if bonus_we_min > 0:
      html.append(f"<li>{tr['bonus_18_we'].format(mins=bonus_we_min)}</li>")

    if matieres_fallback:
      matiere_secours_we = matieres_fallback[(i - 4) % len(matieres_fallback)]
      html.append(
          "<li>"
          '<div class="secours-box">'
          + tr["catchup_we"].format(
              matiere=translate_subject(matiere_secours_we, lang)
          )
          + "</div>"
          "</li>"
      )

    html.append(
        f"<li>{tr['strict_cap_we'].format(cap=PLAFOND_WE_TOTAL_MIN)}</li>"
    )
    html.append("</ul>")

  html.append("</body>")
  html.append("</html>")

  contenu_final = "\n".join(html)

  with open(fichier_html_sortie, "w", encoding="utf-8") as f_out:
    f_out.write(contenu_final)
  print(tr["success_msg"].format(path=fichier_html_sortie))


def build_parser(lang: str = "fr") -> argparse.ArgumentParser:
  """Build the CLI argument parser with localized help text."""
  tr = TRANSLATIONS[lang]
  parser = argparse.ArgumentParser(description=tr["cli_desc"])
  parser.add_argument(
      "--input",
      required=True,
      help=tr["cli_input"],
  )
  parser.add_argument(
      "--html",
      default="planning_revision.html",
      help=tr["cli_html"],
  )
  parser.add_argument(
      "--from-date",
      help=tr["cli_from_date"],
  )
  parser.add_argument(
      "--lang",
      type=normalize_lang,
      default="fr",
      help=tr["cli_lang"],
  )
  date_group = parser.add_mutually_exclusive_group()
  date_group.add_argument(
      "--no-print-date",
      dest="no_print_date",
      action="store_true",
      default=False,
      help=tr["cli_no_print_date"],
  )
  date_group.add_argument(
      "--print-date",
      dest="no_print_date",
      action="store_false",
      help=tr["cli_print_date"],
  )
  return parser


if __name__ == "__main__":
  pre_parser = argparse.ArgumentParser(add_help=False)
  pre_parser.add_argument("--lang", default="fr")
  pre_args, _ = pre_parser.parse_known_args()
  try:
    cli_lang = normalize_lang(pre_args.lang)
  except argparse.ArgumentTypeError:
    cli_lang = "fr"

  parser = build_parser(cli_lang)
  args = parser.parse_args()

  analyser_fichier_notes(
      args.input,
      args.html,
      args.from_date,
      args.no_print_date,
      args.lang,
  )