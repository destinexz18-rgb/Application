"""Человекочитаемый отчёт в Markdown."""

from __future__ import annotations

from .agent import AgentResult, VideoBrief

ROLE_RU = {
    "hook": "хук",
    "context": "контекст",
    "escalation": "эскалация",
    "twist": "поворот",
    "payoff": "развязка",
    "texture": "деталь",
    "cut": "вырезать",
}


def ts(sec: int) -> str:
    return f"{sec // 60}:{sec % 60:02d}"


def tension_curve(result: AgentResult) -> str:
    lines = []
    for b in sorted(result.plan.beats, key=lambda b: b.start_sec):
        bar = "█" * b.tension + "░" * (10 - b.tension)
        lines.append(f"{ts(b.start_sec):>6}  {bar}  {b.tension:>2}  {b.name}")
    return "\n".join(lines)


def to_markdown(brief: VideoBrief, result: AgentResult) -> str:
    a, p = result.analysis, result.plan
    facts = {f.id: f for f in a.facts}
    out = [f"# {p.working_title}", ""]
    out += [f"**Логлайн:** {p.logline}", "", f"**Главный вопрос:** {a.central_question}", ""]
    out += [f"**Конфликт:** {a.core_conflict}", "", f"**Ставки:** {a.stakes}", ""]
    out += [f"**Структура:** {p.story_structure}", ""]
    out += ["**Варианты заголовка:**"] + [f"- {t}" for t in p.title_options] + [""]
    out += [f"**Превью:** {p.thumbnail_idea}", ""]

    out += ["## Первые 30 секунд", "", p.first_30_seconds, ""]
    out += ["## Кривая напряжения", "", "```", tension_curve(result), "```", ""]

    out += ["## Покадровая драматургия", ""]
    for b in sorted(p.beats, key=lambda b: b.start_sec):
        out += [f"### {b.order}. {b.name} · {ts(b.start_sec)}–{ts(b.end_sec)}", ""]
        out += [f"*Задача:* {b.purpose}", ""]
        if b.fact_ids:
            out += ["*Факты:*"] + [
                f"- #{fid} {facts[fid].fact if fid in facts else brief.facts[fid - 1] if 0 < fid <= len(brief.facts) else '?'}"
                for fid in b.fact_ids
            ] + [""]
        out += ["*Приёмы удержания:*"] + [f"- `{d.type}` — {d.line}" for d in b.devices] + [""]
        out += [f"*Текст:* {b.narration_draft}", "", f"*Визуал:* {b.visual_idea}", "", f"*Мостик:* {b.exit_hook}", ""]

    if p.open_loops:
        out += ["## Открытые вопросы", "", "| Вопрос | Открыт | Закрыт |", "|---|---|---|"]
        out += [f"| {l.question} | блок {l.opened_in_beat} | блок {l.closed_in_beat} |" for l in p.open_loops]
        out += [""]

    out += ["## Финал", "", p.ending, ""]

    out += ["## Разбор фактов", "", "| # | Факт | Роль | Удивл. | Эмоц. | Ставки | Эмоция |", "|---|---|---|---|---|---|---|"]
    for f in a.facts:
        out.append(f"| {f.id} | {f.fact} | {ROLE_RU.get(f.role, f.role)} | {f.surprise} | {f.emotional_charge} | {f.stakes} | {f.emotion} |")
    out += [""]
    if p.cut_fact_ids:
        out += [f"**Вырезано:** {', '.join('#' + str(i) for i in p.cut_fact_ids)}", ""]
    if a.missing_pieces:
        out += ["**Чего не хватает:**"] + [f"- {m}" for m in a.missing_pieces] + [""]

    if result.critiques:
        c = result.critiques[-1]
        out += [f"## Оценка редактора: {c.score}/10", "", c.verdict, ""]
        if c.predicted_drop_points:
            out += ["**Где могут уйти зрители:**"] + [f"- {d}" for d in c.predicted_drop_points] + [""]
        if c.issues:
            out += ["**Оставшиеся замечания:**"] + [f"- [{i.severity}] блок {i.beat_order}: {i.problem} → {i.fix}" for i in c.issues] + [""]
    return "\n".join(out)
