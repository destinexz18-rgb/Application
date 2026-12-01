"""CLI: python -m story_agent "тема" [опции]"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import anthropic

from fact_agent.__main__ import slugify
from fact_agent.agent import DEFAULT_MODEL, AgentError

from .agent import StoryArchitect, StoryConfig, load_dossier
from .report import to_markdown

EFFORTS = ["low", "medium", "high", "xhigh", "max"]


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="story_agent",
        description="Research & Story Architect: исследование темы и драматургическая архитектура документального фильма.",
    )
    p.add_argument("topic", nargs="?", help="Тема фильма")
    p.add_argument("--runtime", type=int, default=52, help="Целевой хронометраж, мин")
    p.add_argument("--format", dest="film_format", default="", help="Формат: полный метр, серия, YouTube…")
    p.add_argument("--audience", default="", help="Целевая аудитория")
    p.add_argument("--max-facts", type=int, default=40)
    p.add_argument("--sources-per-lang", type=int, default=5)
    p.add_argument("--max-searches", type=int, default=40)
    p.add_argument("--max-fetches", type=int, default=30)
    p.add_argument("--effort", choices=EFFORTS, default="high", help="Глубина на этапе исследования")
    p.add_argument("--architect-effort", choices=EFFORTS, default="high", help="Глубина на этапе драматургии")
    p.add_argument("--lang", choices=["ru", "en"], default="ru", help="Язык результата")
    p.add_argument("--model", default=DEFAULT_MODEL)
    p.add_argument("--block-domain", action="append", default=[])
    p.add_argument("--only-domain", action="append", default=[])
    p.add_argument("--instructions", default="", help="Доп. указания агенту")
    p.add_argument("--from-dossier", type=Path, help="Пересобрать драматургию по готовому JSON (без поиска)")
    p.add_argument("--out", type=Path, help="Базовое имя файлов вывода (без расширения)")
    p.add_argument("-q", "--quiet", action="store_true")
    args = p.parse_args(argv)

    if not args.topic and not args.from_dossier:
        p.error("укажите тему или --from-dossier")
    if args.block_domain and args.only_domain:
        p.error("--block-domain и --only-domain нельзя использовать вместе")

    config = StoryConfig(
        model=args.model,
        max_facts=args.max_facts,
        sources_per_lang=args.sources_per_lang,
        max_searches=args.max_searches,
        max_fetches=args.max_fetches,
        effort=args.effort,
        architect_effort=args.architect_effort,
        out_lang=args.lang,
        blocked_domains=args.block_domain,
        allowed_domains=args.only_domain,
        runtime_minutes=args.runtime,
        film_format=args.film_format,
        audience=args.audience,
        verbose=not args.quiet,
    )

    try:
        agent = StoryArchitect(config)
        if args.from_dossier:
            dossier = load_dossier(args.from_dossier)
            data = agent.run_from_dossier(dossier, args.instructions)
        else:
            data = agent.run(args.topic, args.instructions)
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

    topic = args.topic or data["dossier"]["topic"]
    base = args.out or Path("film_" + slugify(topic))
    json_path, md_path = base.with_suffix(".json"), base.with_suffix(".md")
    json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    md_path.write_text(to_markdown(data), encoding="utf-8")
    print(f"Готово: {json_path} и {md_path}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
