"""Отрисовка результата: отчёт фактчека, исправленный сценарий, монтажный визуальный план."""

from __future__ import annotations

VERDICT = {
    "confirmed": "✅ подтверждено",
    "partly_true": "🟡 частично верно",
    "inaccurate": "🟠 неточно",
    "false": "❌ ложно",
    "unverified": "❔ не подтверждено",
    "outdated": "🕰 устарело",
    "needs_context": "⚖ нужен контекст",
}
SEVERITY = {"critical": "критично", "major": "серьёзно", "minor": "мелко", "none": "—"}
CATEGORY = {
    "medical": "медицина", "historical": "история", "statistical": "статистика",
    "scientific": "наука", "quote": "цитата", "biographical": "биография", "other": "другое",
}
KIND = {
    "archival_photo": "📷 архивное фото", "newsreel": "🎞 кинохроника", "document": "📜 документ",
    "interview": "🎙 интервью", "map": "🗺 карта", "diagram": "📐 схема", "animation": "✨ анимация",
    "infographic": "📊 инфографика", "b_roll": "🎥 b-roll", "reconstruction": "🎭 реконструкция",
}
PRIORITY = {"must": "обязательно", "nice": "желательно", "alternative": "запасной вариант"}
SEV_ORDER = {"critical": 0, "major": 1, "minor": 2, "none": 3}


def _cell(text) -> str:
    return str(text or "").replace("|", "\\|").replace("\n", " ")


def _link(url, label=None) -> str:
    if not url:
        return label or "—"
    return f"[{_cell(label) or url}]({url})"


def to_markdown(data: dict) -> str:
    st = data["stats"]
    fc = data["fact_check"]
    out = [
        f"# Фактчек и визуальный план: {data['topic']}",
        "",
        f"*Фрагментов: {st['fragments']} · утверждений проверено: {st['claims_checked']} · "
        f"проблемных: {st['problems']} (критичных: {st['critical']}) · правок внесено: {st['fixes_applied']} · "
        f"визуальных единиц: {st['visual_items']}*",
        "",
    ]
    if st["links_not_seen_in_research"]:
        out += [f"> ⚠ Ссылок, которых агент не видел при поиске: {st['links_not_seen_in_research']} — проверьте их вручную.", ""]

    # ---- 1. фактчек ----
    out += ["## 1. Фактчек", "", fc["summary"], ""]
    problems = [c for c in fc["checks"] if c["verdict"] != "confirmed"]
    problems.sort(key=lambda c: SEV_ORDER.get(c["severity"], 9))
    if problems:
        out += ["### Ошибки и недоказанные утверждения", ""]
        for c in problems:
            out += [
                f"**[{c['fragment_id']}] {VERDICT.get(c['verdict'], c['verdict'])} · "
                f"{CATEGORY.get(c['category'], c['category'])} · {SEVERITY.get(c['severity'], c['severity'])}**",
                "",
                f"> {c['claim']}",
                "",
                c["explanation"],
                "",
            ]
            if c.get("original_text") and c.get("suggested_text") is not None:
                status = "внесено в сценарий" if c["fix_applied"] else "⚠ не внесено: фраза не найдена дословно, правьте вручную"
                out += [f"Правка ({status}): ~~{c['original_text']}~~ → **{c['suggested_text']}**", ""]
            out += _sources(c["sources"])
    confirmed = [c for c in fc["checks"] if c["verdict"] == "confirmed"]
    if confirmed:
        out += ["### Подтверждено", ""]
        for c in confirmed:
            src = ", ".join(_link(s["url"], s["title"]) for s in c["sources"]) or "—"
            out.append(f"- [{c['fragment_id']}] {c['claim']} — {src}")
        out.append("")
    if fc["gaps"]:
        out += ["### Не удалось проверить / нужен эксперт", ""] + [f"- {g}" for g in fc["gaps"]] + [""]

    # ---- 2. исправленный сценарий ----
    out += ["## 2. Проверенный сценарий", ""]
    orig = {f["id"]: f["text"] for f in data["script"]["original"]}
    for f in data["script"]["corrected"]:
        changed = " ✏️" if orig.get(f["id"]) != f["text"] else ""
        out += [f"**[{f['id']}]{changed}** {f['text']}", ""]

    # ---- 3. визуальный план ----
    vp = data.get("visual_plan")
    if vp:
        out += ["## 3. Монтажный визуальный план", "", vp["concept"], ""]
        by_frag: dict = {}
        for v in vp["items"]:
            by_frag.setdefault(v["fragment_id"], []).append(v)
        corrected = {f["id"]: f["text"] for f in data["script"]["corrected"]}
        for fid in [f["id"] for f in data["script"]["corrected"]]:
            items = by_frag.get(fid)
            if not items:
                continue
            text = corrected[fid]
            short = text if len(text) <= 220 else text[:217] + "…"
            out += [f"### [{fid}]", "", f"> {short}", "",
                    "| Тип | Что в кадре | Источник | Дата | Права | Приоритет |",
                    "|---|---|---|---|---|---|"]
            for v in items:
                warn = " ⚠" if v["url_seen_in_research"] is False else ""
                src = _link(v.get("url"), v.get("source_name")) + warn
                if v.get("archive_reference"):
                    src += f" · {_cell(v['archive_reference'])}"
                out.append(
                    f"| {KIND.get(v['kind'], v['kind'])} | {_cell(v['description'])} | {src} | "
                    f"{_cell(v.get('material_date')) or '—'} | {_cell(v['rights'])} | {PRIORITY.get(v['priority'], v['priority'])} |"
                )
            out.append("")
            for v in items:
                if v.get("on_screen_text"):
                    out.append(f"- Титр: «{v['on_screen_text']}»")
                if v.get("production_brief"):
                    out.append(f"- ТЗ ({KIND.get(v['kind'], v['kind'])}): {v['production_brief']}")
            out.append("")
        if vp["archives_to_contact"]:
            out += ["### Запросы в архивы", ""] + [f"- {a}" for a in vp["archives_to_contact"]] + [""]
        if vp["risks"]:
            out += ["### Риски", ""] + [f"- {r}" for r in vp["risks"]] + [""]
    return "\n".join(out)


def _sources(sources) -> list:
    lines = []
    for s in sources:
        warn = "" if s.get("url_seen_in_research", True) else " ⚠ URL не встречался при поиске"
        quote = f" — «{s['quote']}»" if s.get("quote") else ""
        lines.append(f"- {_link(s['url'], s['title'])}{quote}{warn}")
    return lines + [""] if lines else []


def corrected_script_text(data: dict) -> str:
    return "\n\n".join(f["text"] for f in data["script"]["corrected"]) + "\n"
