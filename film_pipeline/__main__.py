"""CLI: python -m film_pipeline "тема" [опции]"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import anthropic

from fact_agent.__main__ import slugify
from fact_agent.agent import AgentError
from script_agent.__main__ import ask_approval

from .pipeline import STAGES, FilmPipeline, PipelineConfig

EFFORTS = ["low", "medium", "high", "xhigh", "max"]


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="film_pipeline",
        description="Полный цикл: исследование и драматургия → сценарий → фактчек и визуальный план.",
    )
    p.add_argument("topic", nargs="?", default="", help="Тема фильма")
    p.add_argument("--out", type=Path, help="Папка для результатов (по умолчанию film_<тема>)")
    p.add_argument("--from", dest="start", choices=STAGES, default="story",
                   help="С какого этапа начать; предыдущие результаты берутся из --out")
    p.add_argument("--runtime", type=int, default=52, help="Целевой хронометраж, мин")
    p.add_argument("--format", dest="film_format", default="", help="Формат: полный метр, серия, YouTube…")
    p.add_argument("--audience", default="", help="Целевая аудитория")
    p.add_argument("--brief", default="", help="Бриф для сценариста: тон, платформа, пожелания")
    p.add_argument("--rounds", type=int, default=2, help="Раундов редактуры сценария")
    p.add_argument("--min-severity", choices=["low", "medium", "high"], default="medium")
    p.add_argument("--interactive", action="store_true", help="Спрашивать, какие изменения архитектуры утвердить")
    p.add_argument("--no-visuals", action="store_true", help="На этапе 3 только фактчек, без визуального плана")
    p.add_argument("--effort", choices=EFFORTS, default="high")
    p.add_argument("--lang", choices=["ru", "en"], default="ru")
    p.add_argument("--model", default=None)
    p.add_argument("--block-domain", action="append", default=[])
    p.add_argument("--instructions", default="", help="Доп. указания исследователю и фактчекеру")
    p.add_argument("-q", "--quiet", action="store_true")
    args = p.parse_args(argv)

    if args.start == "story" and not args.topic:
        p.error("укажите тему (или --from script/check вместе с --out)")
    if args.start != "story" and not args.out:
        p.error("при --from script/check укажите --out с результатами предыдущих этапов")

    config = PipelineConfig(
        out_dir=args.out or Path("film_" + slugify(args.topic)),
        lang=args.lang,
        model=args.model,
        runtime_minutes=args.runtime,
        film_format=args.film_format,
        audience=args.audience,
        effort=args.effort,
        brief=args.brief,
        rounds=args.rounds,
        min_severity=args.min_severity,
        skip_visuals=args.no_visuals,
        instructions=args.instructions,
        blocked_domains=args.block_domain,
        verbose=not args.quiet,
    )

    try:
        FilmPipeline(config).run(args.topic, args.start, ask_approval if args.interactive else None)
    except (AgentError, ValueError, FileNotFoundError) as e:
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
    return 0


if __name__ == "__main__":
    sys.exit(main())
