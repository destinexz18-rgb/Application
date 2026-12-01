"""CLI: python -m script_checker сценарий.txt [опции]"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import anthropic

from fact_agent.agent import DEFAULT_MODEL, AgentError

from .agent import CheckerConfig, ScriptChecker
from .report import corrected_script_text, to_markdown


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="script_checker",
        description="Fact-checker & Visual Researcher: проверяет сценарий по источникам и строит визуальный план.",
    )
    p.add_argument("script", type=Path, help="Файл сценария (.txt / .md); фрагменты разделяются пустой строкой")
    p.add_argument("--topic", default="", help="Тема фильма (по умолчанию — начало сценария)")
    p.add_argument("--effort", choices=["low", "medium", "high", "xhigh", "max"], default="high")
    p.add_argument("--lang", choices=["ru", "en"], default="ru", help="Язык отчёта")
    p.add_argument("--model", default=DEFAULT_MODEL)
    p.add_argument("--fc-searches", type=int, default=40, help="Лимит поисков на фактчек")
    p.add_argument("--fc-fetches", type=int, default=30, help="Лимит открытых страниц на фактчек")
    p.add_argument("--vis-searches", type=int, default=40, help="Лимит поисков на визуальное исследование")
    p.add_argument("--vis-fetches", type=int, default=30, help="Лимит открытых страниц на визуальное исследование")
    p.add_argument("--visuals-per-fragment", type=int, default=2)
    p.add_argument("--no-visuals", action="store_true", help="Только фактчек, без визуального плана")
    p.add_argument("--block-domain", action="append", default=[], help="Исключить домен (можно повторять)")
    p.add_argument("--instructions", default="", help="Доп. указания агенту")
    p.add_argument("--out", type=Path, help="Базовое имя файлов вывода (без расширения)")
    p.add_argument("-q", "--quiet", action="store_true")
    args = p.parse_args(argv)

    try:
        script_text = args.script.read_text(encoding="utf-8")
    except OSError as e:
        p.error(f"не удалось прочитать сценарий: {e}")

    config = CheckerConfig(
        model=args.model,
        effort=args.effort,
        out_lang=args.lang,
        fc_max_searches=args.fc_searches,
        fc_max_fetches=args.fc_fetches,
        vis_max_searches=args.vis_searches,
        vis_max_fetches=args.vis_fetches,
        visuals_per_fragment=args.visuals_per_fragment,
        skip_visuals=args.no_visuals,
        blocked_domains=args.block_domain,
        verbose=not args.quiet,
    )

    try:
        data = ScriptChecker(config).run(script_text, args.topic, args.instructions)
    except AgentError as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        return 2
    except anthropic.AuthenticationError:
        print("Ошибка: неверный или отсутствующий ключ API (ANTHROPIC_API_KEY).", file=sys.stderr)
        return 2
    except anthropic.RateLimitError:
        print("Ошибка: превышен лимит запросов, попробуйте позже.", file=sys.stderr)
        return 3
    except anthropic.APIStatusError as e:
        print(f"Ошибка API ({e.status_code}): {e.message}", file=sys.stderr)
        return 3
    except anthropic.APIConnectionError:
        print("Ошибка сети: не удалось связаться с API.", file=sys.stderr)
        return 3

    base = args.out or args.script.with_name(args.script.stem + "_checked")
    json_path = base.with_suffix(".json")
    md_path = base.with_suffix(".md")
    txt_path = base.with_name(base.name + "_script").with_suffix(".txt")
    json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    md_path.write_text(to_markdown(data), encoding="utf-8")
    txt_path.write_text(corrected_script_text(data), encoding="utf-8")
    print(f"Готово: {md_path} (отчёт), {txt_path} (исправленный сценарий), {json_path}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
