"""Outbound adapter for rendering a StudyPlan as localized HTML."""

from __future__ import annotations

from xp_grinder.domain import (
    DayPlan,
    StudyPlan,
    SubjectStatus,
    TaskItem,
    translate_subject,
)

from .i18n import TRANSLATIONS, cap_first, format_date

HTML_CSS = """        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; line-height: 1.6; color: #333; max-width: 900px; margin: 0 auto; padding: 20px; background: #f8f9fa; }
        h1 { color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }
        h2 { color: #34495e; margin-top: 30px; border-bottom: 1px solid #bdc3c7; padding-bottom: 5px; }
        h3 { color: #2980b9; margin-top: 20px; background: #ecf0f1; padding: 5px 10px; border-radius: 4px; }
        table { width: 100%; border-collapse: collapse; margin: 20px 0; background: white; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
        th, td { padding: 12px 15px; border: 1px solid #ddd; text-align: left; }
        th { background-color: #3498db; color: white; }
        tr:nth-child(even) { background-color: #f2f2f2; }
        ul { list-style-type: none; padding-left: 0; background: white; padding: 15px; border-radius: 6px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
        li { margin-bottom: 10px; font-size: 1.05em; }
        input[type='checkbox'] { transform: scale(1.3); margin-right: 10px; }
        .locked { color: #c0392b; font-weight: bold; background: #fadbd8; padding: 2px 6px; border-radius: 4px; }
        .badge-info { background: #e8f8f5; border-left: 4px solid #1abc9c; padding: 10px; margin: 15px 0; }
        .secours-box { background: #fcf3cf; border-left: 4px solid #f1c40f; padding: 10px; margin-top: 10px; border-radius: 4px; font-size: 1em; }
        @media print {
            body { background: white; max-width: 100%; padding: 0; }            ul, table { box-shadow: none; border: 1px solid #ccc; }
        }"""


class HtmlScheduleRenderer:
  """Renders a ``StudyPlan`` domain model into a standalone printable HTML document."""

  def render(self, plan: StudyPlan, *, lang: str, print_date: bool) -> str:
    """Render ``plan`` to UTF-8 HTML using translations for ``lang``."""
    tr = TRANSLATIONS[lang]
    status_labels = {
        SubjectStatus.EXCELLENCE: tr["status_excellence"],
        SubjectStatus.STANDARD: tr["status_standard"],
        SubjectStatus.PRIORITY: tr["status_priority"],
    }

    html: list[str] = [
        "<!DOCTYPE html>",
        f'<html lang="{lang}">',
        "<head>",
        '    <meta charset="UTF-8">',
        f"    <title>{tr['page_title']}</title>",
        "    <style>",
        HTML_CSS,
        "    </style>",
        "</head>",
        "<body>",
        f"<h1>{tr['h1_title']}</h1>",
        (
            f"<p><strong>{tr['week_of']}</strong>"
            f" {format_date(plan.week_monday, print_date=print_date, lang=lang)} |"
            f" <strong>{tr['source']}</strong>"
            f" <code>{plan.source_name}</code></p>"
        ),
    ]

    self._append_summary(html, plan, tr, lang)
    self._append_breakdown_table(html, plan, tr, status_labels, lang)
    self._append_weekdays(html, plan, tr, lang, print_date)
    self._append_weekend(html, plan, tr, lang, print_date)

    html.extend(["</body>", "</html>"])
    return "\n".join(html)

  def _append_summary(
      self,
      html: list[str],
      plan: StudyPlan,
      tr: dict,
      lang: str,
  ) -> None:
    sous_16_display = ", ".join(
        f"{translate_subject(m, lang)} ({plan.subject_averages[m]:.2f})"
        if m in plan.subject_averages
        else translate_subject(m, lang)
        for m in plan.under_16_subjects
    )
    html.extend([
        f"<h2>{tr['summary_h2']}</h2>",
        "<ul>",
        (
            f"<li><strong>{tr['detected_subjects']}</strong>"
            f" {plan.detected_subjects_count}/{plan.total_known_subjects}</li>"
        ),
        (
            f"<li><strong>{tr['subjects_18_plus']}</strong>"
            f" {plan.excellence_count}/{plan.total_known_subjects}"
            f" ({tr['associated_time']}"
            f" <strong>+{plan.weekday_bonus_minutes}"
            f" {tr['min_per_day']}</strong>)</li>"
        ),
        (
            f"<li><strong>{tr['free_base_week']}</strong>"
            f" {plan.weekday_base_minutes} {tr['min_per_day']}</li>"
        ),
        f"<li><strong>{tr['subjects_under_16']}</strong> {sous_16_display}</li>",
        (
            f"<li><strong>{tr['tests_to_redo']}</strong>"
            f" {tr['tests_count'].format(count=plan.retake_tests_count)}</li>"
        ),
        "</ul>",
    ])

  def _append_breakdown_table(
      self,
      html: list[str],
      plan: StudyPlan,
      tr: dict,
      status_labels: dict[SubjectStatus, str],
      lang: str,
  ) -> None:
    html.extend([
        f"<h2>{tr['details_h2']}</h2>",
        "<table>",
        (
            f"<tr><th>{tr['th_subject']}</th><th>{tr['th_average']}</th>"
            f"<th>{tr['th_week_page']}</th><th>{tr['th_we_page']}</th>"
            f"<th>{tr['th_status']}</th></tr>"
        ),
    ])
    for b in plan.breakdowns:
      html.append(
          f"<tr><td><strong>{translate_subject(b.subject, lang)}</strong></td>"
          f"<td>{b.average:.2f}/20</td>"
          f"<td>{tr['val_youtube'].format(val=b.weekday_minutes)}</td>"
          f"<td>{tr['val_ps5'].format(val=b.weekend_minutes)}</td>"
          f"<td>{status_labels[b.status]}</td></tr>"
      )
    html.append("</table>")

  def _render_task(
      self,
      task: TaskItem,
      tr: dict,
      lang: str,
      *,
      is_weekend: bool,
  ) -> str:
    subject_label = translate_subject(task.subject, lang)
    if task.kind == "retake":
      key = "redo_test_we" if is_weekend else "redo_test_week"
      return tr[key].format(
          intitule=task.title or tr["default_test_title"],
          matiere=subject_label,
          note_20=task.score_on_20,
          val=task.minutes,
      )
    key = "exercise_page_we" if is_weekend else "exercise_page_week"
    return tr[key].format(matiere=subject_label, val=task.minutes)

  def _append_day_block(
      self,
      html: list[str],
      day: DayPlan,
      tr: dict,
      lang: str,
      print_date: bool,
      *,
      is_weekend: bool,
  ) -> None:
    heading = cap_first(
        format_date(day.date, print_date=print_date, lang=lang), lang
    )
    html.extend([f"<h3>{heading}</h3>", "<ul>"])

    if day.tasks:
      for task in day.tasks:
        rendered_task = self._render_task(
            task, tr, lang, is_weekend=is_weekend
        )
        html.append(
            f'<li><label><input type="checkbox"> {rendered_task}</label></li>'
        )
    else:
      empty_key = "no_tasks_we" if is_weekend else "no_tasks_week"
      html.append(f"<li>{tr[empty_key]}</li>")

    base_key = "base_time_we_item" if is_weekend else "base_free_time_item"
    html.append(f"<li>{tr[base_key].format(mins=day.base_minutes)}</li>")

    if day.bonus_minutes > 0:
      bonus_key = "bonus_18_we" if is_weekend else "bonus_18_week"
      html.append(f"<li>{tr[bonus_key].format(mins=day.bonus_minutes)}</li>")

    if day.catchup_subject is not None:
      catchup_key = "catchup_we" if is_weekend else "catchup_week"
      html.append(
          "<li>"
          '<div class="secours-box">'
          + tr[catchup_key].format(
              matiere=translate_subject(day.catchup_subject, lang)
          )
          + "</div>"
          "</li>"
      )

    if is_weekend:
      html.append(
          f"<li>{tr['strict_cap_we'].format(cap=day.cap_minutes)}</li>"
      )
    else:
      html.append(
          f"<li>{tr['total_youtube'].format(total=day.total_minutes)}</li>"
      )

    html.append("</ul>")

  def _append_weekdays(
      self,
      html: list[str],
      plan: StudyPlan,
      tr: dict,
      lang: str,
      print_date: bool,
  ) -> None:
    html.append(f"<h2>{tr['week_h2']}</h2>")
    for day in plan.weekdays:
      self._append_day_block(
          html, day, tr, lang, print_date, is_weekend=False
      )

  def _append_weekend(
      self,
      html: list[str],
      plan: StudyPlan,
      tr: dict,
      lang: str,
      print_date: bool,
  ) -> None:
    html.append(f"<h2>{tr['we_h2']}</h2>")
    html.append(f'<div class="badge-info">{tr["we_rule"]}</div>')
    for day in plan.weekend:
      self._append_day_block(
          html, day, tr, lang, print_date, is_weekend=True
      )
