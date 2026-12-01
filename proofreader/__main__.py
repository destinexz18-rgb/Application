"""CLI: python -m proofreader файл.txt  |  echo "текст" | python -m proofreader"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict

import anthropic

from .agent import ProofreadError, Report, RussianProofreader

ICONS = {"критично": "🔴", "заметно": "🟡", "мелочь": "⚪"}


def render(report: Report, show_revised: bool) -> str:
    lines = [f"Естественность: {report.naturalness_score}/10", "", report.summary, ""]
    if not report.issues:
        lines.append("Замечаний нет.")
    for n, issue in enumerate(report.issues, 1):
        mark = "" if issue.found_in_text else "  (цитата не найдена в тексте дословно)"
        lines += [
            f"{n}. {ICONS.get(issue.severity, '•')} [{issue.category}, {issue.severity}]{mark}",
            f"   Было:  «{issue.quote}»",
            f"   Стало: «{issue.suggestion}»",
            f"   Почему: {issue.explanation}",
            "",
        ]
    if show_revised:
        lines += ["── Исправленный текст ──", report.revised_text]
    return "\n".join(lines)


def main() -> int:
    p = argparse.ArgumentParser(
        prog="proofreader",
        description="Вычитка русского текста на неясность и неестественное звучание.",
    )
    p.add_argument("file", nargs="?", help="Файл с текстом (по умолчанию читается stdin).")
    p.add_argument("-c", "--context", default="не указан",
                   help="Жанр/контекст: «статья в блог», «деловое письмо», «перевод с английского»…")
    p.add_argument("-r", "--revised", action="store_true", help="Показать исправленный текст целиком.")
    p.add_argument("--json", action="store_true", help="Вывести отчёт в JSON.")
    p.add_argument("--effort", default="high", choices=["low", "medium", "high", "xhigh", "max"])
    args = p.parse_args()

    text = open(args.file, encoding="utf-8").read() if args.file else sys.stdin.read()

    try:
        report = RussianProofreader(effort=args.effort).check(text, context=args.context)
    except ProofreadError as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        return 1
    except TypeError as e:
        if "authentication" not in str(e):
            raise
        print("Ошибка: не найден ключ API. Задайте ANTHROPIC_API_KEY.", file=sys.stderr)
        return 1
    except anthropic.AuthenticationError:
        print("Ошибка: нет доступа к API. Задайте ANTHROPIC_API_KEY.", file=sys.stderr)
        return 1
    except anthropic.RateLimitError:
        print("Ошибка: превышен лимит запросов, попробуйте позже.", file=sys.stderr)
        return 1
    except anthropic.APIStatusError as e:
        print(f"Ошибка API ({e.status_code}): {e.message}", file=sys.stderr)
        return 1
    except anthropic.APIConnectionError:
        print("Ошибка: нет соединения с API.", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(asdict(report), ensure_ascii=False, indent=2))
    else:
        print(render(report, args.revised))
    return 0


if __name__ == "__main__":
    sys.exit(main())
