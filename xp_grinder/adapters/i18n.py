"""Multilingual localization catalog and date formatting helpers."""

from __future__ import annotations

from datetime import datetime
from typing import Any

LANG_ALIASES: dict[str, str] = {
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

TRANSLATIONS: dict[str, dict[str, Any]] = {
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
            "🎮 <strong>Temps de base :</strong> {mins} min incluses dans le"
            " total"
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
        "cli_pronote": (
            "Télécharger les notes directement depuis Pronote (identifiants"
            " dans .env)"
        ),
        "cli_pronote_url": "URL Pronote parent (défaut : PRONOTE_URL dans .env)",
        "cli_period": "Nom de la période Pronote (ex: Trimestre 1)",
        "cli_env_file": "Chemin vers le fichier .env (défaut : .env)",
        "cli_save_grades": (
            "Enregistrer la vue hiérarchique Pronote dans un fichier texte"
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
            "🎮 <strong>Base time:</strong> {mins} min included in total"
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
        "cli_from_date": "Start date in YYYY-MM-DD format (e.g. 2026-12-15)",
        "cli_no_print_date": "Do not print the date with the weekday",
        "cli_print_date": "Print the date with the weekday (default)",
        "cli_lang": (
            "Output language: fr, en, de, ka (or french, english, german,"
            " georgian; default: fr)"
        ),
        "cli_pronote": (
            "Download grades directly from Pronote using .env credentials"
        ),
        "cli_pronote_url": (
            "Pronote parent URL (default: PRONOTE_URL from .env)"
        ),
        "cli_period": "Pronote grading period name (e.g. Trimestre 1)",
        "cli_env_file": "Path to .env file (default: .env)",
        "cli_save_grades": (
            "Save the hierarchical Pronote export to a text file"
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
            "🎮 <strong>Basiszeit:</strong> {mins} Min. im Gesamtbudget"
            " enthalten"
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
        "cli_from_date": "Startdatum im Format YYYY-MM-DD (z. B. 2026-12-15)",
        "cli_no_print_date": "Datum nicht mit dem Wochentag ausgeben",
        "cli_print_date": "Datum mit dem Wochentag ausgeben (Standard)",
        "cli_lang": (
            "Ausgabesprache: fr, en, de, ka (oder french, english, german,"
            " georgian; Standard: fr)"
        ),
        "cli_pronote": (
            "Noten direkt von Pronote über .env-Zugangsdaten herunterladen"
        ),
        "cli_pronote_url": (
            "Pronote-Eltern-URL (Standard: PRONOTE_URL aus .env)"
        ),
        "cli_period": "Name des Pronote-Zeitraums (z. B. Trimestre 1)",
        "cli_env_file": "Pfad zur .env-Datei (Standard: .env)",
        "cli_save_grades": (
            "Hierarchischen Pronote-Export in einer Textdatei speichern"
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
            "🎮 <strong>საბაზისო დრო:</strong> {mins} წთ შედის ჯამში"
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
            "საწყისი თარიღი YYYY-MM-DD ფორმატში (მაგ: 2026-12-15)"
        ),
        "cli_no_print_date": "კვირის დღესთან ერთად თარიღის არ გამოტანა",
        "cli_print_date": (
            "კვირის დღესთან ერთად თარიღის გამოტანა (ნაგულისხმევი)"
        ),
        "cli_lang": (
            "გამომავალი ენა: fr, en, de, ka (ან french, english, german,"
            " georgian; ნაგულისხმევი: fr)"
        ),
        "cli_pronote": (
            "ნიშნების პირდაპირ Pronote-დან ჩამოტვირთვა .env მონაცემებით"
        ),
        "cli_pronote_url": (
            "Pronote მშობლის URL (ნაგულისხმევი: PRONOTE_URL .env-დან)"
        ),
        "cli_period": "Pronote პერიოდის სახელი (მაგ: Trimestre 1)",
        "cli_env_file": ".env ფაილის გზა (ნაგულისხმევი: .env)",
        "cli_save_grades": (
            "Pronote იერარქიული ექსპორტის ტექსტურ ფაილში შენახვა"
        ),
    },
}


def normalize_lang(value: str) -> str:
  """Normalize a language code or name to one of: fr, en, de, ka."""
  key = value.strip().lower()
  if key not in LANG_ALIASES:
    raise ValueError(
        f"Unsupported language '{value}'. Choose from: fr, en, de, ka"
        " (french, english, german, georgian)."
    )
  return LANG_ALIASES[key]


def cap_first(text: str, lang: str = "fr") -> str:
  """Uppercase only the first character for bicameral scripts.

  Preserves internal capitalization in English/German (e.g. month names) and
  leaves Georgian (``ka``) untouched because Python's ``.upper()`` converts
  Mkhedruli into Mtavruli all-caps glyphs.
  """
  if not text or lang == "ka":
    return text
  return text[:1].upper() + text[1:]


def format_date(dt: datetime, *, print_date: bool, lang: str = "fr") -> str:
  """Format a date according to the requested language."""
  tr = TRANSLATIONS[lang]
  weekday = tr["weekdays"][dt.weekday()]
  if not print_date:
    return weekday
  month = tr["months"][dt.month]
  return tr["date_format"].format(
      weekday=weekday,
      day=dt.day,
      month=month,
      year=dt.year,
  )
