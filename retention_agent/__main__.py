"""Запуск: python -m retention_agent facts.txt --topic "..." --duration 600"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import anthropic

from .agent import RefusalError, RetentionAgent, VideoBrief, result_to_json
from .report import to_markdown


def read_facts(path: str) -> list[str]:
    text = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    facts = []
    for line in text.splitlines():
        line = line.strip().lstrip("-•*").strip()
        # убираем ручную нумерацию "1." / "1)"
        head, _, rest = line.partition(" ")
        if head[-1:] in (".", ")") and head[:-1].isdigit() and rest:
            line = rest.strip()
        if line and not line.startswith("#"):
            facts.append(line)
    return facts


def main() -> int:
    p = argparse.ArgumentParser(description="ИИ-агент драматургии YouTube-видео")
    p.add_argument("facts", help="Файл с фактами, по одному на строку ('-' = stdin)")
    p.add_argument("--topic", required=True, help="Тема видео")
    p.add_argument("--duration", type=int, default=600, help="Длительность, сек (по умолчанию 600)")
    p.add_argument("--audience", default="широкая аудитория YouTube")
    p.add_argument("--style", default="научно-популярный, живой, без воды")
    p.add_argument("--notes", default="", help="Пожелания: что обязательно в хуке, формат рубрики и т.п.")
    p.add_argument("--effort", default="high", choices=["low", "medium", "high", "xhigh", "max"])
    p.add_argument("--revisions", type=int, default=2, help="Макс. число доработок после критики")
    p.add_argument("-o", "--out", default="video_plan", help="Префикс выходных файлов (.md и .json)")
    args = p.parse_args()

    facts = read_facts(args.facts)
    if len(facts) < 3:
        print("Нужно хотя бы 3 факта.", file=sys.stderr)
        return 1

    brief = VideoBrief(
        topic=args.topic,
        facts=facts,
        duration_sec=args.duration,
        audience=args.audience,
        style=args.style,
        notes=args.notes,
    )
    agent = RetentionAgent(effort=args.effort, max_revisions=args.revisions)
    try:
        result = agent.run(brief)
    except TypeError as e:
        if "authentication" not in str(e):
            raise
        print("Не найден ключ API: задайте переменную ANTHROPIC_API_KEY.", file=sys.stderr)
        return 2
    except RefusalError as e:
        print(f"Модель отказалась: {e}", file=sys.stderr)
        return 2
    except anthropic.AuthenticationError:
        print("Нет доступа к API: задайте ANTHROPIC_API_KEY.", file=sys.stderr)
        return 2
    except anthropic.RateLimitError:
        print("Превышен лимит запросов, попробуйте позже.", file=sys.stderr)
        return 2
    except anthropic.APIStatusError as e:
        print(f"Ошибка API {e.status_code}: {e.message}", file=sys.stderr)
        return 2
    except anthropic.APIConnectionError:
        print("Нет соединения с API.", file=sys.stderr)
        return 2

    Path(f"{args.out}.md").write_text(to_markdown(brief, result), encoding="utf-8")
    Path(f"{args.out}.json").write_text(result_to_json(result), encoding="utf-8")
    print(f"Готово: {args.out}.md, {args.out}.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
