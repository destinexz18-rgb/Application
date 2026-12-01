"""Отрисовка результата Research & Story Architect в Markdown."""

from __future__ import annotations

CONF = {"high": "высокая", "medium": "средняя", "low": "низкая"}
SRC = {
    "scientific_paper": "научная публикация",
    "archive_document": "архивный документ",
    "official_document": "официальный документ",
    "testimony": "свидетельство",
    "interview": "интервью",
    "book": "книга",
    "news": "СМИ",
    "reference": "справочник",
    "other": "другое",
}
CONFLICT = {
    "person_vs_person": "человек против человека",
    "person_vs_institution": "человек против системы",
    "person_vs_nature": "человек против природы",
    "person_vs_self": "человек против себя",
    "idea_vs_idea": "идея против идеи",
    "version_vs_version": "версия против версии",
}
STAKE = {
    "personal": "личные",
    "community": "сообщество",
    "societal": "общество",
    "global": "мир",
    "historical_truth": "историческая правда",
}
TECH = {
    "setup_payoff": "подготовка → выплата",
    "twist": "поворот",
    "dramatic_irony": "драматическая ирония",
    "delayed_reveal": "отложенное раскрытие",
    "gradual_disclosure": "постепенное раскрытие",
    "red_herring_correction": "ложный след → опровержение",
    "direct_exposition": "прямая экспозиция",
}


def _ids(ids) -> str:
    return f" `[{', '.join(ids)}]`" if ids else ""


def to_markdown(data: dict) -> str:
    d, a, st = data["dossier"], data["architecture"], data["stats"]
    L = [f"# {a['working_title']}", "", f"*Тема: {d['topic']}*", "", f"**Логлайн.** {a['logline']}", ""]

    # --- драматургия ---
    L += [
        "## Драматургия", "",
        f"**Центральный драматургический вопрос:** {a['central_dramatic_question']}", "",
        f"**Ответ в финале:** {a['answer_in_finale']}", "",
        f"**Тема (о чём фильм на самом деле):** {a['theme']}", "",
        f"**Выбранная история:** {a['chosen_story_id']} — {a['why_this_story']}", "",
        "### Герои", "",
    ]
    for c in a["characters"]:
        L.append(f"- **{c['name']}** ({c['function']}). Хочет: {c['want']}. Решается: {c['need']}.{_ids(c['fact_ids'])}")
    L += ["", "### Конфликты", ""]
    for c in a["conflicts"]:
        L.append(f"- *{CONFLICT.get(c['kind'], c['kind'])}* — {' vs '.join(c['sides'])}: {c['description']}{_ids(c['fact_ids'])}")
    L += ["", "### Противоречия", ""]
    for c in a["contradictions"]:
        L.append(f"- {c['description']} → {c['dramatic_use']}{_ids(c['fact_ids'])}")
    L += ["", "### Повороты", ""]
    for i, t in enumerate(a["turning_points"], 1):
        L.append(f"{i}. {t['description']} — *{t['what_changes']}*{_ids(t['fact_ids'])}")
    L += ["", "### Ставки", ""]
    for s in a["stakes"]:
        L.append(f"- **{STAKE.get(s['level'], s['level'])}:** {s['description']}")

    # --- архитектура ---
    L += [
        "", "## Архитектура фильма", "",
        f"**Модель структуры:** {a['structure_model']}. {a['structure_rationale']}", "",
        f"**Открытие:** {a['opening_hook']}", "",
        f"*Плановый хронометраж: {st['planned_minutes']} мин*", "",
    ]
    for b in a["blocks"]:
        L += [
            f"### {b['number']}. {b['title']} · {b['act']} · ~{b['est_minutes']} мин", "",
            f"- **Задача:** {b['purpose']}",
            f"- **Содержание:** {b['content']}{_ids(b['fact_ids'])}",
            f"- **Вопрос зрителю:** {b['question_raised']}",
        ]
        if b.get("question_answered"):
            L.append(f"- **Отвечает на:** {b['question_answered']}")
        L += [
            f"- **Эмоция:** {b['emotional_beat']}",
            f"- **Материалы:** {', '.join(b['materials'])}",
            f"- **Переход:** {b['transition']}",
            "",
        ]
    L += [f"**Финал:** {a['ending']}", ""]

    L += ["## Карта раскрытия информации", "", "| Блок | Что узнаёт зритель | Подготовка | Приём | Почему здесь |", "|---|---|---|---|---|"]
    for r in a["reveal_map"]:
        planted = str(r["planted_in_block"]) if r.get("planted_in_block") is not None else "—"
        L.append(
            f"| {r['revealed_in_block']} | {r['information']}{_ids(r['fact_ids'])} | {planted} | "
            f"{TECH.get(r['technique'], r['technique'])} | {r['why_here']} |"
        )
    L += ["", "## Почему именно такой порядок", "", a["order_rationale"], ""]
    if a["alternative_orders"]:
        L += ["**Рассмотренные альтернативы:**", ""]
        L += [f"- {x['description']} — отклонено: {x['why_rejected']}" for x in a["alternative_orders"]]
        L.append("")
    if a["factual_risks"]:
        L += ["## Риски и что перепроверить", ""] + [f"- {x}" for x in a["factual_risks"]] + [""]

    checks = st["checks"]
    warn = []
    if checks["unknown_fact_ids"]:
        warn.append("ссылки на несуществующие факты: " + ", ".join(checks["unknown_fact_ids"]))
    if checks["reveals_with_bad_block"]:
        warn.append("раскрытия с неверным номером блока: " + "; ".join(checks["reveals_with_bad_block"]))
    if not checks["chosen_story_in_dossier"]:
        warn.append("выбранная история не найдена среди кандидатов досье")
    if warn:
        L += ["> ⚠ Автопроверка: " + " · ".join(warn), ""]

    # --- исследование ---
    L += ["---", "", "# Исследование", "", d["summary"], ""]
    stat = f"*Фактов: {st['facts_total']}, использовано в фильме: {st['facts_used_in_film']}"
    if "sources_seen" in st:
        stat += f" · источников просмотрено: {st['sources_seen']} · страниц открыто: {st['pages_fetched']}"
    L += [stat + "*", ""]

    L += ["## Истории внутри темы", ""]
    for s in d["story_candidates"]:
        L += [
            f"### {s['id']}. {s['title']}", "",
            f"{s['logline']}", "",
            f"- Герои: {', '.join(s['protagonists'])}",
            f"- Почему цепляет: {s['why_compelling']}",
            f"- Конфликт: {s['built_in_conflict']}",
            f"- Доказательность: {CONF.get(s['evidence_strength'])} · драматический потенциал: {CONF.get(s['dramatic_potential'])}",
            f"- Слабые места: {s['weaknesses']}{_ids(s['fact_ids'])}",
            "",
        ]

    L += ["## Фактическая база", ""]
    for f in d["facts"]:
        warn = ""
        if f.get("url_seen_in_research") is False:
            warn = " ⚠ URL не встречался при поиске — проверьте вручную"
        dates = " · ".join(x for x in (f.get("published"), f.get("event_date") and f"событие: {f['event_date']}") if x)
        L += [
            f"- **{f['id']}.** {f['statement']}",
            f"  > {f['quote']}",
            f"  [{f['source_title'] or f['source_url']}]({f['source_url']}) · {SRC.get(f['source_type'], f['source_type'])}"
            f"{' · ' + dates if dates else ''} · достоверность: {CONF.get(f['confidence'], f['confidence'])}{warn}",
        ]
        if f["corroborating_urls"]:
            L.append("  Подтверждают: " + ", ".join(f"<{u}>" for u in f["corroborating_urls"]))
    L.append("")

    if d["people"]:
        L += ["## Люди", ""] + [f"- **{p['name']}** — {p['role']}{_ids(p['fact_ids'])}" for p in d["people"]] + [""]
    if d["disputes"]:
        L += ["## Расхождения источников", ""]
        L += [f"- {x['description']}{_ids(x['fact_ids'])} — " + ", ".join(f"<{u}>" for u in x["source_urls"]) for x in d["disputes"]]
        L.append("")
    if d["gaps"]:
        L += ["## Пробелы и где искать дальше", ""] + [f"- {g}" for g in d["gaps"]] + [""]
    return "\n".join(L)
