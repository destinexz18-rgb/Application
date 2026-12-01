"""Отрисовка результата в Markdown."""

from __future__ import annotations

CONF = {"high": "высокая", "medium": "средняя", "low": "низкая"}
FLAG = {"ru": "🇷🇺", "en": "🇬🇧"}


def to_markdown(data: dict) -> str:
    lines = [f"# Факты: {data['topic']}", "", data["summary"], ""]
    st = data["stats"]
    lines += [
        f"*Фактов: {st['facts_total']} (ru: {st['facts_by_language'].get('ru', 0)}, "
        f"en: {st['facts_by_language'].get('en', 0)}) · источников просмотрено: {st['sources_seen']} · "
        f"страниц открыто: {st['pages_fetched']}*",
        "",
        "## Факты",
        "",
    ]
    for i, f in enumerate(data["facts"], 1):
        warn = "" if f["url_seen_in_research"] else " ⚠ URL не встречался при поиске — проверьте вручную"
        date = f" · {f['published']}" if f.get("published") else ""
        lines += [
            f"{i}. **{f['statement']}**",
            f"   > {f['quote']}",
            f"   {FLAG.get(f['source_language'], '')} [{f['source_title'] or f['source_url']}]({f['source_url']})"
            f"{date} · достоверность: {CONF.get(f['confidence'], f['confidence'])}{warn}",
        ]
        if f["corroborating_urls"]:
            lines.append("   Подтверждают: " + ", ".join(f"<{u}>" for u in f["corroborating_urls"]))
        lines.append("")
    if data["contradictions"]:
        lines += ["## Противоречия", ""]
        for c in data["contradictions"]:
            lines.append(f"- {c['description']} — " + ", ".join(f"<{u}>" for u in c["source_urls"]))
        lines.append("")
    if data["gaps"]:
        lines += ["## Пробелы", ""] + [f"- {g}" for g in data["gaps"]] + [""]
    return "\n".join(lines)
