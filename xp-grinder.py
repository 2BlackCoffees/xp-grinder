import sys


def analyser_fichier_notes(
    chemin_fichier, fichier_html_sortie="planning_revision.html"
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
  QUOTA_MAX_PAGES_JOUR = 19
  SEUIL_EXCELLENCE = 18.0
  SEUIL_ALERTE = 16.0
  PLAFOND_SEMAINE_JOUR = 90
  PLAFOND_WE_TOTAL_MIN = 210

  nb_18_et_plus = sum(
      1 for note in notes_matieres.values() if note >= SEUIL_EXCELLENCE
  )

  if nb_18_et_plus == TOTAL_MATIERES:
    pages_a_faire_par_jour = 0
  else:
    reduction = (nb_18_et_plus / TOTAL_MATIERES) * QUOTA_MAX_PAGES_JOUR
    pages_a_faire_par_jour = max(0, round(QUOTA_MAX_PAGES_JOUR - reduction))

  temps_gratuit_semaine_min = round(
      PLAFOND_SEMAINE_JOUR * (nb_18_et_plus / TOTAL_MATIERES)
  )

  matieres_prioritaires = []
  matieres_sous_15 = []
  matieres_standard = []
  details_table = []
  valeurs_matieres_we = {}

  for matiere, moyenne in sorted(notes_matieres.items(), key=lambda x: x[1]):
    if moyenne >= SEUIL_EXCELLENCE:
      v_we = 20
      statut = "✨ EXCELLENCE (>= 18)"
    elif moyenne >= SEUIL_ALERTE:
      v_we = 20
      statut = "✅ STANDARD (16-18)"
      matieres_standard.append((moyenne, matiere, v_we))
    else:
      pts_manquants = SEUIL_ALERTE - moyenne
      v_we = max(10, round(20 - (pts_manquants * 3)))
      statut = "🚨 PRIORITAIRE (< 16)"
      matieres_prioritaires.append((moyenne, matiere, v_we))

    if moyenne < 15.0:
      matieres_sous_15.append(matiere)

    valeurs_matieres_we[matiere] = v_we
    details_table.append((moyenne, matiere, v_we, statut))

  matieres_sous_15 = sorted(
      matieres_sous_15, key=lambda m: notes_matieres.get(m, 0)
  )
  if not matieres_sous_15:
    matieres_sous_15 = ["Latin", "Histoire-géographie"]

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
  html.append(f"<p><strong>Source :</strong> <code>{chemin_fichier}</code></p>")

  html.append("<h2>📈 Résumé Global</h2>")
  html.append("<ul>")
  html.append(
      f"<li><strong>Matières détectées :</strong>"
      f" {len(notes_matieres)}/{TOTAL_MATIERES}</li>"
  )
  html.append(
      f"<li><strong>Matières à 18 ou plus :</strong>"
      f" {nb_18_et_plus}/{TOTAL_MATIERES}</li>"
  )
  html.append(
      f"<li><strong>Temps YouTube gratuit (Semaine) :</strong>"
      f" {temps_gratuit_semaine_min} min/jour *(Prorata 90 ×"
      f" {nb_18_et_plus} / {TOTAL_MATIERES})*</li>"
  )
  html.append(
      f"<li><strong>Quota de pages (Base WE) :</strong>"
      f" {pages_a_faire_par_jour} pages/jour *(Prorata sur"
      f" {QUOTA_MAX_PAGES_JOUR} max)*</li>"
  )
  html.append(
      f"<li><strong>Contrôles < 15 à refaire :</strong>"
      f" {len(controles_a_refaire)} contrôle(s) *(dénominateurs <= 150, hors"
      " participation)*</li>"
  )
  html.append("</ul>")

  html.append("<h2>📚 Détail par Matière (Par ordre de priorité)</h2>")
  html.append("<table>")
  html.append(
      "<tr><th>Matière</th><th>Moyenne</th><th>1 Page Semaine</th><th>1 Page"
      " WE</th><th>Statut</th></tr>"
  )
  for moyenne, matiere, v_we, statut in details_table:
    v_sem_aff = 30 if moyenne < 15.0 else 40
    html.append(
        f"<tr><td><strong>{matiere}</strong></td><td>{moyenne:.2f}/20</td><td>{v_sem_aff}"
        f" min (YouTube)</td><td>{v_we} min (PS5)</td><td>{statut}</td></tr>"
    )
  html.append("</table>")

  # 3. Répartition SEMAINE (Lundi au Jeudi)
  html.append(
      "<h2>📺 Planning Semaine (Lundi au Jeudi - Plafond 90 min YouTube /"
      " jour)</h2>"
  )
  jours_semaine = ["Lundi", "Mardi", "Mercredi", "Jeudi"]

  nb_c_total = len(controles_a_refaire)
  c_sem_par_jour = nb_c_total // 4
  c_sem_reste = nb_c_total % 4

  c_sem_idx = 0
  ex_sous_15_idx = 0

  for i, jour in enumerate(jours_semaine):
    html.append(f"<h3>{jour}</h3>")
    html.append("<ul>")
    temps_acquis_taches = 0
    taches_jour = []

    nb_c_ce_jour = c_sem_par_jour + (1 if i < c_sem_reste else 0)
    for _ in range(nb_c_ce_jour):
      if c_sem_idx < nb_c_total and temps_acquis_taches < PLAFOND_SEMAINE_JOUR:
        c = controles_a_refaire[c_sem_idx]
        valeur_c = 30
        taches_jour.append(
            f"Refaire contrôle : <strong>{c['intitule']}</strong>"
            f" ({c['matiere']} à {c['note_20']}/20) <em>(rapporte"
            f" {valeur_c} min)</em>"
        )
        temps_acquis_taches += valeur_c
        c_sem_idx += 1

    while temps_acquis_taches < PLAFOND_SEMAINE_JOUR:
      m_nom = matieres_sous_15[ex_sous_15_idx % len(matieres_sous_15)]
      m_val = 30
      taches_jour.append(
          f"1 page d'exercice de <strong>{m_nom}</strong> <em>(rapporte"
          f" {m_val} min)</em>"
      )
      temps_acquis_taches += m_val
      ex_sous_15_idx += 1

    if taches_jour:
      for t in taches_jour:
        html.append(f'<li><label><input type="checkbox"> {t}</label></li>')
    else:
      html.append("<li>Aucune tâche nécessaire.</li>")

    if temps_gratuit_semaine_min > 0:
      html.append(
          f"<li>🔒 <strong>Temps gratuit prorata 18+"
          f" (+{temps_gratuit_semaine_min} min) :</strong> <span"
          ' class="locked">LOCKED</span> <em>(Débloqué uniquement si tous les'
          " contrôles et pages ci-dessus sont faits)</em></li>"
      )

    # Option de secours pour chaque jour de la semaine (30 min YouTube en alternance)
    matiere_secours_sem = matieres_sous_15[i % len(matieres_sous_15)]
    html.append(
        "<li>"
        '<div class="secours-box">'
        '🛡️ <strong style="color: #d68910;">[OPTIONNELLE] Option de'
        " rattrapage des temps de base perdus :</strong>"
        f"<br><label><input type=\"checkbox\"> 1 page supplémentaire de"
        f" <strong>{matiere_secours_sem}</strong> (+30 min YouTube)</label>"
        "</div>"
        "</li>"
    )

    total_potentiel = min(
        PLAFOND_SEMAINE_JOUR, temps_acquis_taches + temps_gratuit_semaine_min
    )
    html.append(
        f"<li>📺 <strong>Total YouTube autorisé (si validé) :</strong>"
        f" <strong>{total_potentiel} minutes</strong> <em>(Plafond strict de"
        f" {PLAFOND_SEMAINE_JOUR} min)</em></li>"
    )
    html.append("</ul>")

  # 4. Répartition WEEK-END
  html.append(
      "<h2>🎮 Planning Week-end (Vendredi, Samedi, Dimanche - Plafond total"
      " 3h30 / 210 min PS5)</h2>"
  )
  html.append(
      '<div class="badge-info">💡 <strong>Règle WE :</strong> Le total max est'
      " de <strong>3h30 (210 min)</strong>, incluant les <strong>20 minutes de"
      " base</strong> + le bonus 18+ + le temps gagné par les"
      " pages/contrôles (chaque page rapporte 20 min).</div>"
  )

  jours_we = ["Vendredi", "Samedi", "Dimanche"]
  c_we_par_jour = nb_c_total // 3
  c_we_reste = nb_c_total % 3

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

  for i, jour in enumerate(jours_we):
    html.append(f"<h3>{jour}</h3>")
    html.append("<ul>")
    nb_c_ce_jour = c_we_par_jour + (1 if i < c_we_reste else 0)
    nb_e_ce_jour = pages_we_par_jour + (1 if i < reste_pages_we else 0)

    taches_du_jour = []
    for _ in range(nb_c_ce_jour):
      if idx_c_we < nb_c_total:
        c = controles_a_refaire[idx_c_we]
        taches_du_jour.append(
            f"Refaire contrôle : <strong>{c['intitule']}</strong>"
            f" ({c['matiere']} à {c['note_20']}/20) <em>(rapporte 20 min"
            " PS5)</em>"
        )
        idx_c_we += 1

    for _ in range(nb_e_ce_jour):
      if idx_e < len(exercices_we):
        m_nom = exercices_we[idx_e]
        taches_du_jour.append(
            f"1 page d'exercice de <strong>{m_nom}</strong> <em>(rapporte 20 min"
            " PS5)</em>"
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

    # Option de secours alternant entre les matières sous 15 pour chaque jour du week-end
    matiere_secours_we = matieres_sous_15[i % len(matieres_sous_15)]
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
  nom_fichier_entree = sys.argv[1] if len(sys.argv) > 1 else "notes.txt"
  nom_fichier_sortie = (
      sys.argv[2] if len(sys.argv) > 2 else "planning_revision.html"
  )
  analyser_fichier_notes(nom_fichier_entree, nom_fichier_sortie)