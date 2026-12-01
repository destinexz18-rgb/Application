"""Агент, вычитывающий русский текст на неясность и неестественное звучание."""

from __future__ import annotations

import json
from dataclasses import dataclass, field

import anthropic

from .prompt import SYSTEM_PROMPT, USER_TEMPLATE

MODEL = "claude-opus-5-5"

SEVERITIES = ["критично", "заметно", "мелочь"]
CATEGORIES = [
    "неясность",
    "двусмысленность",
    "калька",
    "канцелярит",
    "порядок слов",
    "сочетаемость",
    "грамматика",
    "повтор",
    "стиль",
    "орфография",
    "пунктуация",
]

REPORT_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {
            "type": "string",
            "description": "Общий отзыв о тексте в 2–4 предложениях.",
        },
        "naturalness_score": {
            "type": "integer",
            "description": "Насколько естественно звучит текст, от 1 до 10.",
        },
        "issues": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "quote": {"type": "string", "description": "Дословная цитата из текста."},
                    "category": {"type": "string", "enum": CATEGORIES},
                    "severity": {"type": "string", "enum": SEVERITIES},
                    "explanation": {"type": "string"},
                    "suggestion": {"type": "string", "description": "Исправленный вариант фрагмента."},
                },
                "required": ["quote", "category", "severity", "explanation", "suggestion"],
                "additionalProperties": False,
            },
        },
        "revised_text": {
            "type": "string",
            "description": "Весь текст с внесёнными исправлениями.",
        },
    },
    "required": ["summary", "naturalness_score", "issues", "revised_text"],
    "additionalProperties": False,
}


@dataclass
class Issue:
    quote: str
    category: str
    severity: str
    explanation: str
    suggestion: str
    found_in_text: bool = True


@dataclass
class Report:
    summary: str
    naturalness_score: int
    issues: list[Issue] = field(default_factory=list)
    revised_text: str = ""


class ProofreadError(RuntimeError):
    pass


class RussianProofreader:
    def __init__(self, client: anthropic.Anthropic | None = None, model: str = MODEL,
                 effort: str = "high"):
        self.client = client or anthropic.Anthropic()
        self.model = model
        self.effort = effort

    def check(self, text: str, context: str = "не указан") -> Report:
        if not text.strip():
            raise ProofreadError("Пустой текст.")

        with self.client.beta.messages.stream(
            model=self.model,
            max_tokens=64000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            thinking={"type": "adaptive"},
            output_config={
                "effort": self.effort,
                "format": {"type": "json_schema", "schema": REPORT_SCHEMA},
            },
            system=SYSTEM_PROMPT,
            messages=[{
                "role": "user",
                "content": USER_TEMPLATE.format(context=context, text=text),
            }],
        ) as stream:
            response = stream.get_final_message()

        if response.stop_reason == "refusal":
            raise ProofreadError("Модель отказалась обрабатывать этот текст.")
        if response.stop_reason == "max_tokens":
            raise ProofreadError("Ответ обрезан: текст слишком длинный, разбейте его на части.")

        raw = "".join(b.text for b in response.content if b.type == "text")
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as e:
            raise ProofreadError(f"Не удалось разобрать ответ модели: {e}") from e

        issues = [Issue(**item, found_in_text=item["quote"] in text) for item in data["issues"]]
        order = {s: i for i, s in enumerate(SEVERITIES)}
        issues.sort(key=lambda i: order.get(i.severity, 99))
        return Report(
            summary=data["summary"],
            naturalness_score=data["naturalness_score"],
            issues=issues,
            revised_text=data["revised_text"],
        )
