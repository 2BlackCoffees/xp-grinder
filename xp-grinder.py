import sys


def analyser_fichier_notes(
    chemin_fichier, fichier_md_sortie="planning_revision.md"
):
  matieres_connues = [
      "DNL HG ALL",
      "Arts plastiques",
      "Physique-Chimie",
      "Histoire-géographie",
      "ELCE Anglais",  # Placé avant "Anglais" pour éviter les conflits de sous-chaîne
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
      try:
        note_val = float(partie_note)
        denom_val = float(ligne.split("/")[1])
        note_sur_20 = (note_val / denom_val) * 20

        if note_sur_20 < SEUIL_CONTROLE_A_REFAIRE:
          intitule = (
              lignes[i - 1]
              if i > 0 and "/" not in lignes[i - 1]
              else "Contrôle"
          )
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

  # 1. Calcul du prorata des matières à 18+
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

  # 2. Classification des matières par catégorie (triées par note croissante)
  matieres_prioritaires = []
  matieres_standard = []
  details_table = []
  valeurs_matieres_semaine = {}
  valeurs_matieres_we = {}

  for matiere, moyenne in sorted(notes_matieres.items(), key=lambda x: x[1]):
    if moyenne >= SEUIL_EXCELLENCE:
      v_sem = 40
      v_we = 20
      statut = "✨ EXCELLENCE (>= 18)"
    elif moyenne >= SEUIL_ALERTE:
      v_sem = 40
      v_we = 20
      statut = "✅ STANDARD (16-18)"
      matieres_standard.append((moyenne, matiere, v_sem, v_we))
    else:
      pts_manquants = SEUIL_ALERTE - moyenne
      v_sem = max(15, round(40 - (pts_manquants * 5)))
      v_we = max(10, round(20 - (pts_manquants * 3)))
      statut = "🚨 PRIORITAIRE (< 16)"
      matieres_prioritaires.append((moyenne, matiere, v_sem, v_we))

    valeurs_matieres_semaine[matiere] = v_sem
    valeurs_matieres_we[matiere] = v_we
    details_table.append((moyenne, matiere, v_sem, v_we, statut))

  # Construction du contenu Markdown
  md = []
  md.append("# 📊 Planning de Révision & Temps d'Écran")
  md.append(f"**Source :** `{chemin_fichier}`\n")
  md.append("## 📈 Résumé Global")
  md.append(
      f"- **Matières détectées :** {len(notes_matieres)}/{TOTAL_MATIERES}"
  )
  md.append(f"- **Matières à 18 ou plus :** {nb_18_et_plus}/{TOTAL_MATIERES}")
  md.append(
      f"- **Temps YouTube gratuit (Semaine) :** {temps_gratuit_semaine_min}"
      f" min/jour *(Prorata 90 × {nb_18_et_plus} / {TOTAL_MATIERES})*"
  )
  md.append(
      f"- **Quota de pages (Base WE) :** {pages_a_faire_par_jour} pages/jour"
      f" *(Prorata sur {QUOTA_MAX_PAGES_JOUR} max)*"
  )
  md.append(
      f"- **Contrôles < 15 à refaire :** {len(controles_a_refaire)} contrôle(s)"
      " *(prioritaires en semaine)*\n"
  )

  md.append("## 📚 Détail par Matière (Par ordre de priorité)")
  md.append("| Matière | Moyenne | 1 Page Semaine | 1 Page WE | Statut |")
  md.append("| :--- | :---: | :---: | :---: | :--- |")
  for moyenne, matiere, v_sem, v_we, statut in details_table:
    md.append(
        f"| **{matiere}** | {moyenne:.2f}/20 | {v_sem} min (YouTube) | {v_we}"
        f" min (PS5) | {statut} |"
    )
  md.append("")

  # 3. Répartition SEMAINE (Lundi au Jeudi - Plafond max 90 min YouTube)
  md.append(
      "## 📺 Planning Semaine (Lundi au Jeudi - Plafond 90 min YouTube / jour)"
  )
  jours_semaine = ["Lundi", "Mardi", "Mercredi", "Jeudi"]

  nb_c_total = len(controles_a_refaire)
  c_sem_par_jour = nb_c_total // 4
  c_sem_reste = nb_c_total % 4

  # Pool d'exercices centré sur les matières prioritaires (Latin et Histoire-Géo en tête)
  exercices_semaine = []
  pool_source = matieres_prioritaires + matieres_standard
  total_pages_semaine = pages_a_faire_par_jour * 4
  for idx in range(total_pages_semaine):
    if pool_source:
      m_tuple = pool_source[idx % len(pool_source)]
      exercices_semaine.append((m_tuple[1], m_tuple[2]))

  c_sem_idx = 0
  ex_idx = 0

  for i, jour in enumerate(jours_semaine):
    md.append(f"### {jour}")
    temps_acquis_taches = 0
    taches_jour = []

    # A. Ajout des contrôles prioritaires du jour
    nb_c_ce_jour = c_sem_par_jour + (1 if i < c_sem_reste else 0)
    for _ in range(nb_c_ce_jour):
      if c_sem_idx < nb_c_total and temps_acquis_taches < PLAFOND_SEMAINE_JOUR:
        c = controles_a_refaire[c_sem_idx]
        valeur_c = valeurs_matieres_semaine.get(c["matiere"], 40)
        taches_jour.append(
            f"Refaire contrôle : **{c['intitule']}** ({c['matiere']} à"
            f" {c['note_20']}/20) *(rapporte {valeur_c} min)*"
        )
        temps_acquis_taches += valeur_c
        c_sem_idx += 1

    # B. Remplissage avec les exercices prioritaires
    while (
        ex_idx < len(exercices_semaine)
        and temps_acquis_taches < PLAFOND_SEMAINE_JOUR
    ):
      m_nom, m_val = exercices_semaine[ex_idx]
      taches_jour.append(
          f"1 page d'exercice de **{m_nom}** *(rapporte {m_val} min)*"
      )
      temps_acquis_taches += m_val
      ex_idx += 1

    if taches_jour:
      for t in taches_jour:
        md.append(f"- [ ] {t}")
    else:
      md.append("- Aucune tâche nécessaire.")

    if temps_gratuit_semaine_min > 0:
      md.append(
          f"- 🔒 **Temps gratuit prorata 18+ (+{temps_gratuit_semaine_min}"
          " min) :** `LOCKED` *(Débloqué uniquement si **tous** les contrôles"
          " et pages ci-dessus sont faits)*"
      )

    total_potentiel = min(
        PLAFOND_SEMAINE_JOUR, temps_acquis_taches + temps_gratuit_semaine_min
    )
    md.append(
        f"- 📺 **Total YouTube autorisé (si validé) :** **{total_potentiel}"
        f" minutes** *(Plafond strict de {PLAFOND_SEMAINE_JOUR} min)*\n"
    )

  # 4. Répartition WEEK-END (Vendredi, Samedi, Dimanche - Plafond 3h30 PS5)
  md.append(
      "## 🎮 Planning Week-end (Vendredi, Samedi, Dimanche - Plafond 3h30 PS5)"
  )
  jours_we = ["Vendredi", "Samedi", "Dimanche"]

  c_we_par_jour = nb_c_total // 3
  c_we_reste = nb_c_total % 3

  pages_we_par_jour = pages_a_faire_par_jour // 3
  reste_pages_we = pages_a_faire_par_jour % 3

  exercices_we = []
  for idx in range(pages_a_faire_par_jour):
    if pool_source:
      m_tuple = pool_source[idx % len(pool_source)]
      exercices_we.append(m_tuple[1])

  idx_c_we = 0
  idx_e = 0

  for i, jour in enumerate(jours_we):
    md.append(f"### {jour}")
    nb_c_ce_jour = c_we_par_jour + (1 if i < c_we_reste else 0)
    nb_e_ce_jour = pages_we_par_jour + (1 if i < reste_pages_we else 0)

    taches_du_jour = []
    for _ in range(nb_c_ce_jour):
      if idx_c_we < nb_c_total:
        c = controles_a_refaire[idx_c_we]
        valeur_c_we = valeurs_matieres_we.get(c["matiere"], 20)
        taches_du_jour.append(
            f"Refaire contrôle : **{c['intitule']}** ({c['matiere']} à"
            f" {c['note_20']}/20) *(rapporte {valeur_c_we} min PS5)*"
        )
        idx_c_we += 1

    for _ in range(nb_e_ce_jour):
      if idx_e < len(exercices_we):
        m_nom = exercices_we[idx_e]
        valeur_e_we = valeurs_matieres_we.get(m_nom, 20)
        taches_du_jour.append(
            f"1 page d'exercice de **{m_nom}** *(rapporte {valeur_e_we} min"
            " PS5)*"
        )
        idx_e += 1

    if taches_du_jour:
      for t in taches_du_jour:
        md.append(f"- [ ] {t}")
    else:
      md.append("- Aucune tâche (Repos total) !")

    bonus_we_min = nb_18_et_plus * 20
    md.append(
        f"- 🔒 **Bonus 18+ (+{bonus_we_min} min PS5) :** `LOCKED` *(Débloqué"
        " uniquement si les tâches ci-dessus sont faites)*"
    )
    md.append(
        "- 🎮 **Temps PS5 max :** 20 min de base + temps gagné par"
        " page/contrôle *(Plafond strict 3h30)*\n"
    )

  contenu_final = "\n".join(md)

  with open(fichier_md_sortie, "w", encoding="utf-8") as f_out:
    f_out.write(contenu_final)
  print(f"✅ Fichier Markdown généré avec succès : {fichier_md_sortie}")


if __name__ == "__main__":
  nom_fichier_entree = sys.argv[1] if len(sys.argv) > 1 else "notes.txt"
  nom_fichier_sortie = (
      sys.argv[2] if len(sys.argv) > 2 else "planning_revision.md"
  )
  analyser_fichier_notes(nom_fichier_entree, nom_fichier_sortie)
  