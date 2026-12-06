from datetime import datetime, timedelta
import argparse
import sys

# Dictionnaire de traduction des mois en français
MOIS_FR = {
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
}

JOURS_FR = [
    "lundi",
    "mardi",
    "mercredi",
    "jeudi",
    "vendredi",
    "samedi",
    "dimanche",
]


def formater_date(dt, no_print_date: bool):
  """Formate une date au format 'jour_semaine jour mois année'"""
  nom_jour = JOURS_FR[dt.weekday()]
  nom_mois = MOIS_FR[dt.month]
  return f"{nom_jour} {dt.day} {nom_mois} {dt.year}" if not no_print_date else f"{nom_jour}"


def analyser_fichier_notes(
    chemin_fichier, fichier_html_sortie="planning_revision.html", date_str_arg=None, no_print_date=False
):
  matieres_connues = [
      "DNL HG ALL",
      "Arts plastiques",
      "Physique-Chimie",
      "Histoire-géographie",
      "ELCE Anglais",
      "Mathématiques",
      "Technologie",
      "Allemand",
      "Espagnol",
      "Français",
      "Anglais",
      "Latin",
      "SVT",
  ]

  try:
    with open(chemin_fichier, "r", encoding="utf-8") as f:
      lignes = [ligne.strip() for ligne in f if ligne.strip()]
  except FileNotFoundError:
    print(f"Erreur : Le fichier '{chemin_fichier}' est introuvable.")
    return

  notes_matieres = {}
  controles_a_refaire = []
  SEUIL_CONTROLE_A_REFAIRE = 15.0

  matiere_actuelle = None
  i = 0
  while i < len(lignes):
    ligne = lignes[i]
    match_matiere = None
    for m in matieres_connues:
      if m.lower() == ligne.lower():
        match_matiere = m
        break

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
            lignes[i - 1] if i > 0 and "/" not in lignes[i - 1] else "Contrôle"
        )

        if denom_val > 150 or "participation" in intitule.lower():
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
  TRAVAIL_OBLIGATOIRE_BASE = 90
  OBJECTIF_MIN_TOTAL_SEMAINE = 120
  SEUIL_EXCELLENCE = 18.0
  SEUIL_ALERTE = 16.0
  PLAFOND_WE_TOTAL_MIN = 210

  date_day: dict[int, str] = {}

  nb_18_et_plus = sum(
      1 for note in notes_matieres.values() if note >= SEUIL_EXCELLENCE
  )
  temps_bonus_18_plus = round(
      TRAVAIL_OBLIGATOIRE_BASE * (nb_18_et_plus / TOTAL_MATIERES)
  )

  matieres_prioritaires = []
  matieres_sous_15 = []
  matieres_standard = []
  details_table = []
  valeurs_matieres_semaine = {}
  valeurs_matieres_we = {}

  for matiere, moyenne in sorted(notes_matieres.items(), key=lambda x: x[1]):
    if moyenne >= SEUIL_EXCELLENCE:
      v_we = 20
      v_sem = 40
      statut = "✨ EXCELLENCE (>= 18)"
    elif moyenne >= SEUIL_ALERTE:
      v_we = 20
      v_sem = 40
      statut = "✅ STANDARD (16-18)"
      matieres_standard.append((moyenne, matiere, v_sem, v_we))
    else:
      pts_manquants = SEUIL_ALERTE - moyenne
      v_we = max(10, round(20 - (pts_manquants * 3)))
      v_sem = v_we * 2
      statut = "🚨 PRIORITAIRE (< 16)"
      matieres_prioritaires.append((moyenne, matiere, v_sem, v_we))

    if moyenne < 15.0:
      matieres_sous_15.append(matiere)

    valeurs_matieres_semaine[matiere] = v_sem
    valeurs_matieres_we[matiere] = v_we
    details_table.append((moyenne, matiere, v_sem, v_we, statut))

  # Tri dynamique des matières sous 15 de la plus faible à la plus forte
  matieres_sous_15 = sorted(
      matieres_sous_15, key=lambda m: notes_matieres.get(m, 0)
  )
  if not matieres_sous_15:
    matieres_sous_15 = ["Français"]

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
  html.append('<html lang="fr">')
  html.append("<head>")
  html.append('    <meta charset="UTF-8">')
  html.append(
      "    <title>Planning de Révision & Temps d'Écran - StudyToStream</title>"
  )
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

  html.append("<h1>📊 Planning de Révision & Temps d'Écran</h1>")
  html.append(
      f"<p><strong>Semaine du :</strong> {formater_date(date_lundi, no_print_date)} |"
      f" <strong>Source :</strong> <code>{chemin_fichier}</code></p>"
  )

  html.append("<h2>📈 Résumé Global</h2>")
  html.append("<ul>")
  html.append(
      f"<li><strong>Matières détectées :</strong>"
      f" {len(notes_matieres)}/{TOTAL_MATIERES}</li>"
  )
  html.append(
      f"<li><strong>Matières à 18 ou plus :</strong>"
      f" {nb_18_et_plus}/{TOTAL_MATIERES} (Temps associé :"
      f" <strong>+{temps_bonus_18_plus} min/jour</strong>)</li>"
  )
  html.append(
      f"<li><strong>Temps gratuit de base (Semaine) :</strong>"
      f" {TEMPS_GRATUIT_SEMAINE} min/jour</li>"
  )
  html.append(
      f"<li><strong>Matières sous 15 (déduites) :</strong>"
      f" {', '.join([f'{m} ({notes_matieres[m]:.2f})' for m in matieres_sous_15])}</li>"
  )
  html.append(
      f"<li><strong>Contrôles &lt; 15 à refaire :</strong>"
      f" {len(controles_a_refaire)} contrôle(s)</li>"
  )
  html.append("</ul>")

  html.append("<h2>📚 Détail par Matière (Par ordre de priorité)</h2>")
  html.append("<table>")
  html.append(
      "<tr><th>Matière</th><th>Moyenne</th><th>1 Page Semaine</th><th>1 Page"
      " WE</th><th>Statut</th></tr>"
  )
  for moyenne, matiere, v_sem, v_we, statut in details_table:
    html.append(
        f"<tr><td><strong>{matiere}</strong></td><td>{moyenne:.2f}/20</td><td>{v_sem}"
        f" min (YouTube)</td><td>{v_we} min (PS5)</td><td>{statut}</td></tr>"
    )
  html.append("</table>")

  # 3. Répartition SEMAINE (Lundi au Jeudi)
  html.append(
      "<h2>📺 Planning Semaine (Lundi au Jeudi - Objectif &ge; 120 min YouTube /"
      " jour)</h2>"
  )

  nb_c_total = len(controles_a_refaire)
  c_sem_par_jour = nb_c_total // 4
  c_sem_reste = nb_c_total % 4

  c_sem_idx = 0
  ex_sous_15_idx = 0

  for i in range(4):  # 0=Lundi, 1=Mardi, 2=Mercredi, 3=Jeudi
    jour_dt = date_reference + timedelta(days=i + 7 - wday if i < wday else i - wday)
    jour_str = formater_date(jour_dt, no_print_date).capitalize()
    #print(f" Day wday: {wday}, i: {i}: {i + 7 - wday if i < wday else i - wday} = {jour_str}  {wday < i}")

    html.append(f"<h3>{jour_str}</h3>")
    html.append("<ul>")
    temps_travail_acquis = 0
    taches_jour = []

    nb_c_ce_jour = c_sem_par_jour + (1 if i < c_sem_reste else 0)
    for _ in range(nb_c_ce_jour):
      if c_sem_idx < nb_c_total and (
          TEMPS_GRATUIT_SEMAINE + temps_bonus_18_plus + temps_travail_acquis
          < OBJECTIF_MIN_TOTAL_SEMAINE
      ):
        c = controles_a_refaire[c_sem_idx]
        valeur_c = valeurs_matieres_semaine.get(c["matiere"], 30)
        taches_jour.append(
            f"Refaire contrôle : <strong>{c['intitule']}</strong>"
            f" ({c['matiere']} à {c['note_20']}/20) <em>(rapporte"
            f" {valeur_c} min)</em>"
        )
        temps_travail_acquis += valeur_c
        c_sem_idx += 1

    while (
        TEMPS_GRATUIT_SEMAINE + temps_bonus_18_plus + temps_travail_acquis
        < OBJECTIF_MIN_TOTAL_SEMAINE
    ):
      m_nom = matieres_sous_15[ex_sous_15_idx % len(matieres_sous_15)]
      m_val = valeurs_matieres_semaine.get(m_nom, 30)
      taches_jour.append(
          f"1 page d'exercice de <strong>{m_nom}</strong> <em>(rapporte"
          f" {m_val} min)</em>"
      )
      temps_travail_acquis += m_val
      ex_sous_15_idx += 1

    if taches_jour:
      for t in taches_jour:
        html.append(f'<li><label><input type="checkbox"> {t}</label></li>')
    else:
      html.append("<li>Aucune tâche nécessaire.</li>")

    html.append(
        f"<li>🎮 <strong>Temps gratuit de base :</strong>"
        f" +{TEMPS_GRATUIT_SEMAINE} min incluses</li>"
    )

    if temps_bonus_18_plus > 0:
      html.append(
          f"<li>🔒 <strong>Bonus moyennes &ge; 18 (+{temps_bonus_18_plus}"
          ' min) :</strong> <span class="locked">LOCKED</span> <em>(Débloqué si'
          " toutes les tâches ci-dessus sont faites)</em></li>"
      )

    matiere_secours_sem = matieres_sous_15[i % len(matieres_sous_15)]
    html.append(
        "<li>"
        '<div class="secours-box">'
        '🛡️ <strong style="color: #d68910;">[OPTIONNELLE] Option de'
        " rattrapage :</strong><br><label><input type=\"checkbox\"> 1 page"
        f" supplémentaire de <strong>{matiere_secours_sem}</strong> (+30 min"
        " YouTube pour récupérer les 30 min gratuites perdues)</label>"
        "</div>"
        "</li>"
    )

    total_exact_youtube = (
        TEMPS_GRATUIT_SEMAINE + temps_bonus_18_plus + temps_travail_acquis
    )
    html.append(
        f"<li>📺 <strong>Total YouTube max autorisé (si validé) :</strong>"
        f" <strong>{total_exact_youtube} minutes</strong></li>"
    )
    html.append("</ul>")

  # 4. Répartition WEEK-END (Vendredi=4, Samedi=5, Dimanche=6)
  html.append(
      "<h2>🎮 Planning Week-end (Vendredi, Samedi, Dimanche - Plafond total"
      " 3h30 / 210 min PS5)</h2>"
  )
  html.append(
      '<div class="badge-info">💡 <strong>Règle WE :</strong> Le total max est'
      " de <strong>3h30 (210 min)</strong>, incluant les <strong>20 minutes de"
      " base</strong> + le bonus 18+ + le temps gagné par les"
      " pages/contrôles.</div>"
  )

  c_we_par_jour = nb_c_total // 3
  c_we_reste = nb_c_total % 3

  pages_a_faire_par_jour = max(
      0,
      round(
          19
          - (
              sum(1 for n in notes_matieres.values() if n >= SEUIL_EXCELLENCE)
              / TOTAL_MATIERES
              * 19
          )
      ),
  )
  pages_we_par_jour = pages_a_faire_par_jour // 3
  reste_pages_we = pages_a_faire_par_jour % 3

  pool_source = matieres_prioritaires + matieres_standard
  exercices_we = []
  for idx in range(pages_a_faire_par_jour):
    if pool_source:
      m_tuple = pool_source[idx % len(pool_source)]
      exercices_we.append(m_tuple[1])

  idx_c_we = 0
  idx_e = 0
  bonus_we_min = nb_18_et_plus * 20

  for i in range(4, 7):  # Jours 4, 5 et 6 (Vendredi, Samedi, Dimanche)

    jour_we_dt = date_reference + timedelta(days=i + 7 - wday if i < wday else i - wday)
    jour_we_str = formater_date(jour_we_dt, no_print_date).capitalize()
    #print(f"WE Day wday: {wday}, i: {i}: {i + 7 - wday if i < wday else i - wday} = {jour_we_str}  {wday < i}")

    html.append(f"<h3>{jour_we_str}</h3>")
    html.append("<ul>")
    nb_c_ce_jour = c_we_par_jour + (1 if (i - 4) < c_we_reste else 0)
    nb_e_ce_jour = pages_we_par_jour + (1 if (i - 4) < reste_pages_we else 0)

    taches_du_jour = []
    for _ in range(nb_c_ce_jour):
      if idx_c_we < nb_c_total:
        c = controles_a_refaire[idx_c_we]
        valeur_c_we = valeurs_matieres_we.get(c["matiere"], 20)
        taches_du_jour.append(
            f"Refaire contrôle : <strong>{c['intitule']}</strong>"
            f" ({c['matiere']} à {c['note_20']}/20) <em>(rapporte {valeur_c_we}"
            " min PS5)</em>"
        )
        idx_c_we += 1

    for _ in range(nb_e_ce_jour):
      if idx_e < len(exercices_we):
        m_nom = exercices_we[idx_e]
        valeur_e_we = valeurs_matieres_we.get(m_nom, 20)
        taches_du_jour.append(
            f"1 page d'exercice de <strong>{m_nom}</strong> <em>(rapporte"
            f" {valeur_e_we} min PS5)</em>"
        )
        idx_e += 1

    if taches_du_jour:
      for t in taches_du_jour:
        html.append(f'<li><label><input type="checkbox"> {t}</label></li>')
    else:
      html.append("<li>Aucune tâche (Repos total) !</li>")

    html.append(
        "<li>🎮 <strong>Temps de base :</strong> 20 min incluses dans le"
        " total</li>"
    )
    if bonus_we_min > 0:
      html.append(
          f"<li>🔒 <strong>Bonus 18+ (+{bonus_we_min} min PS5) :</strong>"
          ' <span class="locked">LOCKED</span> <em>(Débloqué uniquement si les'
          " tâches ci-dessus sont faites)</em></li>"
      )

    matiere_secours_we = matieres_sous_15[(i - 4) % len(matieres_sous_15)]
    html.append(
        "<li>"
        '<div class="secours-box">'
        '🛡️ <strong style="color: #d68910;">[OPTIONNELLE] Option de'
        " rattrapage des 20 min gratuites perdues :</strong>"
        f"<br><label><input type=\"checkbox\"> 1 page supplémentaire de"
        f" <strong>{matiere_secours_we}</strong> (+20 min PS5)</label>"
        "</div>"
        "</li>"
    )

    html.append(
        "<li>📌 <strong>Plafond strict :</strong> Maximum"
        f" <strong>{PLAFOND_WE_TOTAL_MIN} minutes (3h30)</strong> au total"
        " (base + bonus + tâches)</li>"
    )
    html.append("</ul>")

  html.append("</body>")
  html.append("</html>")

  contenu_final = "\n".join(html)

  with open(fichier_html_sortie, "w", encoding="utf-8") as f_out:
    f_out.write(contenu_final)
  print(
      f"✅ Fichier HTML généré avec succès : {fichier_html_sortie} (Ouvrez-le"
      " dans votre navigateur)"
  )


if __name__ == "__main__":
  parser = argparse.ArgumentParser(
      description="Générateur StudyToStream - Planning de révision et temps d'écran"
  )
  parser.add_argument(
      "--input",
      required=True,
      help="Fichier de notes d'entrée (ex: moyennes-2026-12-04)",
  )
  parser.add_argument(
      "--html",
      default="planning_revision.html",
      help="Fichier HTML de sortie (ex: semaine1.html)",
  )
  parser.add_argument(
      "--from-date",
      help="Date de départ au format YYYY-MM-DD (ex: 2026-12-15)",
  )
  date_group = parser.add_mutually_exclusive_group()
  date_group.add_argument(
      "--no-print-date",
      dest="no_print_date",
      action="store_true",
      default=False,
      help="Ne pas imprimer la date avec le jour de la semaine",
  )
  date_group.add_argument(
      "--print-date",
      dest="no_print_date",
      action="store_false",
      help="Imprimer la date avec le jour de la semaine (par défaut)",
  )

  args = parser.parse_args()

  analyser_fichier_notes(args.input, args.html, args.from_date, args.no_print_date)