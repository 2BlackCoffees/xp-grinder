# 🎮 StudyToStream (QuestLog-OS)

> *Transform homework grind into gaming gold — where every completed page unlocks your screen time.*

**StudyToStream** is a deterministic, rule-based academic management and gamification script written in Python. It parses student grade reports (`notes.txt`), automatically calculates customized study quotas and time-earning rates, and generates a clean, printable Markdown revision schedule (`planning_revision.md`) complete with interactive checkboxes and strict reward gates.

---

## ✨ Key Features

* **Smart Grade Parsing:** Automatically extracts subject averages and identifies assessments/controls scoring below `15/20` that require refitting.
* **Proportional Reward Calculation:** 
  * **Weekdays (Mon–Thu):** Caps YouTube time strictly at a **90-minute daily ceiling**, giving priority to weak subjects and controls.
  * **Weekends (Fri–Sun):** Manages a strict **3h30 PlayStation 5 ceiling** fueled by weekend exercises and control redos.
* **Dynamic Value Scaling:** Earning rates per page/control dynamically scale based on performance (reducing by 5 min/week or 3 min/weekend per point below a `16/20` threshold).
* **Excellence Bonus (Prerequisite-Locked):** High academic achievement (`18+/20` averages) unlocks daily free-time bonuses, strictly conditional (`LOCKED`) upon completing all assigned daily tasks first.
* **Print-Ready Output:** Generates a structured Markdown file (`planning_revision.md`) formatted for physical printing and daily task-ticking.

---

## 📋 Rules & Logic Overview

1. **Prioritization:** Mandatory refitting controls and low-scoring subjects (`< 16/20`) are scheduled first, spread evenly across the week and weekend.
2. **The Lock Mechanism:** Bonus time remains `LOCKED` on the daily sheet until every assigned control and exercise checkbox is ticked.
3. **Volume Scaling:** Daily page quotas automatically scale down based on the number of excellence grades (`18+/20`) achieved.

---

## 🚀 Getting Started

### Prerequisites
* Python 3.8 or higher.

### Input File Format (`notes.txt`)
Create a `notes.txt` file in the same directory using a standard format that lists your subjects, averages, and recent control scores:

```text
Mathématiques
14,5 / 20
Contrôle fractions
12 / 20

Physique-Chimie
17 / 20

```

### Running the Script

Execute the script from your terminal:

```bash
python calcul_pages.py notes.txt planning_revision.md

```

This will analyze your notes, print a summary report to the console, and generate your customized `planning_revision.md` file ready for printing or opening in any Markdown viewer.

---

## 🛠️ Customization

You can easily adjust core parameters directly inside `calcul_pages.py`:

* **Weekdays max screen time:** Change `PLAFOND_SEMAINE_JOUR = 90`
* **Excellence threshold:** Adjust `SEUIL_EXCELLENCE = 18.0`
* **Target control threshold:** Adjust `SEUIL_CONTROLE_A_REFAIRE = 15.0`

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.
