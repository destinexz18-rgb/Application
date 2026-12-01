"""Редакторский отчёт в Markdown."""

from __future__ import annotations

SEV = {"high": "🔴 высокая", "medium": "🟠 средняя", "low": "⚪ низкая"}
ARC = {"opening": "начало", "development": "развитие", "climax": "кульминация", "ending": "финал"}
TYPES = {
    "weak_hook": "слабый крючок", "repetition": "повтор", "plateau": "информационное плато",
    "pacing": "темп", "weak_transition": "переход", "premature_reveal": "раннее раскрытие",
    "logic_gap": "разрыв логики", "weak_climax": "кульминация", "weak_ending": "финал",
    "clarity": "ясность", "other": "другое",
}


def _issue(i: dict) -> list:
    return [
        f"- **{i['id']} · {TYPES.get(i['type'], i['type'])} · {SEV.get(i['severity'], i['severity'])}** — {i['location']}",
        f"  > {i['excerpt']}",
        f"  {i['problem']}",
        f"  *Предложение:* {i['fix']}",
    ]


def to_markdown(data: dict) -> str:
    r = data["final_review"]
    st = data["stats"]
    lines = [
        "# Редакторский отчёт",
        "",
        f"**Логлайн:** {r['logline']}",
        "",
        f"*Удержание по раундам: {' → '.join(str(x) for x in st['retention_by_round'])} из 10 · "
        f"правок: {st['revisions']} · закадровый текст: {st['narration_words']} слов "
        f"(≈ {st['estimated_minutes']} мин при цели {st['target_minutes']} мин) · "
        f"пометок на проверку фактов: {st['unverified_marks']}*",
        "",
        "## Повествование целиком",
        "",
        r["narrative_verdict"],
        "",
        "## Арка",
        "",
        f"- **Начало:** {r['arc']['opening']}",
        f"- **Середина:** {r['arc']['middle']}",
        f"- **Кульминация:** {r['arc']['climax']}",
        f"- **Финал:** {r['arc']['ending']}",
        "",
        "## Карта удержания",
        "",
        "| Блок | Часть арки | Удержание | Комментарий |",
        "|---|---|---|---|",
    ]
    for s in r["sections"]:
        bar = "█" * max(0, min(10, s["retention"])) + "░" * (10 - max(0, min(10, s["retention"])))
        lines.append(f"| {s['section']} | {ARC.get(s['arc_part'], s['arc_part'])} | {bar} {s['retention']} | {s['note']} |")
    lines.append("")

    if data["proposals_for_discussion"]:
        lines += [
            "## Требует обсуждения: изменения архитектуры",
            "",
            "Эти правки меняют утверждённую структуру, поэтому в сценарий не внесены.",
            "",
        ]
        for i in data["proposals_for_discussion"]:
            lines += _issue(i)
        lines.append("")

    if r["architecture_deviations"]:
        lines += ["## ⚠ Отклонения от утверждённой структуры", ""]
        lines += [f"- {d}" for d in r["architecture_deviations"]] + [""]

    remaining = [i for i in r["issues"] if not i["changes_architecture"]]
    if remaining:
        lines += ["## Оставшиеся замечания", ""]
        for i in remaining:
            lines += _issue(i)
        lines.append("")

    changed = [v for v in data["versions"] if v["changes"]]
    if changed:
        lines += ["## Что изменено при редактуре", ""]
        for v in changed:
            lines.append(f"**{v['stage']}**")
            lines += [f"- {c}" for c in v["changes"]] + [""]
    return "\n".join(lines)
