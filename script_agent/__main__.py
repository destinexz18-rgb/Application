"""CLI: python -m script_agent --structure structure.md [опции]"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List

import anthropic

from .agent import DEFAULT_MODEL, AgentError, ScriptAgent, ScriptConfig
from .models import Issue
from .report import to_markdown


def ask_approval(issues: List[Issue]) -> List[str]:
    """Интерактивное обсуждение правок, меняющих архитектуру."""
    print("\nРедактор предлагает изменить утверждённую структуру:", file=sys.stderr)
    for i in issues:
        print(f"  {i.id} [{i.severity}] {i.location}: {i.problem}\n      → {i.fix}", file=sys.stderr)
    answer = input("Какие утвердить? id через запятую, Enter — ни одного: ").strip()
    ids = {x.strip() for x in answer.replace(" ", ",").split(",") if x.strip()}
    known = {i.id for i in issues}
    unknown = ids - known
    if unknown:
        print(f"  пропускаю неизвестные id: {', '.join(sorted(unknown))}", file=sys.stderr)
    return sorted(ids & known)


def read(path: Path | None) -> str:
    return path.read_text(encoding="utf-8") if path else ""


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="script_agent",
        description="Пишет сценарий документального фильма по утверждённой структуре и проводит драматургическую редактуру.",
    )
    p.add_argument("--structure", type=Path, required=True, help="Файл с утверждённой структурой (архитектурой)")
    p.add_argument("--facts", type=Path, help="Факты: JSON от fact_agent или текстовый файл")
    p.add_argument("--brief", default="", help="Бриф: аудитория, тон, платформа, пожелания")
    p.add_argument("--brief-file", type=Path, help="Бриф из файла")
    p.add_argument("--script", type=Path, help="Готовый сценарий — пропустить написание, только редактура")
    p.add_argument("--minutes", type=int, default=20, help="Целевой хронометраж")
    p.add_argument("--rounds", type=int, default=2, help="Максимум раундов «разбор → правка»")
    p.add_argument("--min-severity", choices=["low", "medium", "high"], default="medium",
                   help="Исправлять проблемы этой важности и выше")
    p.add_argument("--interactive", action="store_true",
                   help="Спрашивать, какие изменения архитектуры утвердить")
    p.add_argument("--effort", choices=["low", "medium", "high", "xhigh", "max"], default="high")
    p.add_argument("--lang", choices=["ru", "en"], default="ru")
    p.add_argument("--model", default=DEFAULT_MODEL)
    p.add_argument("--out", type=Path, help="Базовое имя файлов вывода (без расширения)")
    p.add_argument("-q", "--quiet", action="store_true")
    args = p.parse_args(argv)

    if args.rounds < 0 or args.minutes <= 0:
        p.error("--rounds должен быть ≥ 0, --minutes > 0")

    config = ScriptConfig(
        model=args.model,
        minutes=args.minutes,
        max_rounds=args.rounds,
        min_severity=args.min_severity,
        effort=args.effort,
        lang=args.lang,
        verbose=not args.quiet,
    )
    brief = "\n".join(x for x in (args.brief, read(args.brief_file)) if x)

    try:
        data = ScriptAgent(config).run(
            structure=read(args.structure),
            facts=read(args.facts),
            brief=brief,
            script=read(args.script) or None,
            approve=ask_approval if args.interactive else None,
        )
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

    base = args.out or Path(args.structure.stem + "_script")
    paths = {
        "script": base.with_name(base.name + ".script.md"),
        "review": base.with_name(base.name + ".review.md"),
        "json": base.with_suffix(".json"),
    }
    paths["script"].write_text(data["script"] + "\n", encoding="utf-8")
    paths["review"].write_text(to_markdown(data), encoding="utf-8")
    paths["json"].write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Готово: " + ", ".join(str(x) for x in paths.values()), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
