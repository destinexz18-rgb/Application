"""CLI: python -m fact_agent "тема" [опции]"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import anthropic

from .agent import DEFAULT_MODEL, AgentConfig, AgentError, FactAgent
from .report import to_markdown


def slugify(text: str) -> str:
    slug = re.sub(r"[^\w]+", "_", text.lower(), flags=re.UNICODE).strip("_")
    return slug[:60] or "facts"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="fact_agent",
        description="Собирает факты по теме из русско- и англоязычных источников.",
    )
    p.add_argument("topic", help="Тема исследования")
    p.add_argument("--max-facts", type=int, default=30)
    p.add_argument("--sources-per-lang", type=int, default=5, help="Минимум источников на каждом языке")
    p.add_argument("--max-searches", type=int, default=30)
    p.add_argument("--max-fetches", type=int, default=25)
    p.add_argument("--effort", choices=["low", "medium", "high", "xhigh", "max"], default="high")
    p.add_argument("--lang", choices=["ru", "en"], default="ru", help="Язык формулировок фактов")
    p.add_argument("--model", default=DEFAULT_MODEL)
    p.add_argument("--block-domain", action="append", default=[], help="Исключить домен (можно повторять)")
    p.add_argument("--only-domain", action="append", default=[], help="Искать только на домене (можно повторять)")
    p.add_argument("--instructions", default="", help="Доп. указания агенту")
    p.add_argument("--out", type=Path, help="Базовое имя файлов вывода (без расширения)")
    p.add_argument("-q", "--quiet", action="store_true")
    args = p.parse_args(argv)

    if args.block_domain and args.only_domain:
        p.error("--block-domain и --only-domain нельзя использовать вместе")

    config = AgentConfig(
        model=args.model,
        max_facts=args.max_facts,
        sources_per_lang=args.sources_per_lang,
        max_searches=args.max_searches,
        max_fetches=args.max_fetches,
        effort=args.effort,
        out_lang=args.lang,
        blocked_domains=args.block_domain,
        allowed_domains=args.only_domain,
        verbose=not args.quiet,
    )

    try:
        data = FactAgent(config).run(args.topic, args.instructions)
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

    base = args.out or Path(slugify(args.topic))
    json_path = base.with_suffix(".json")
    md_path = base.with_suffix(".md")
    json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    md_path.write_text(to_markdown(data), encoding="utf-8")
    print(f"Готово: {json_path} и {md_path}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
