"""Агент драматургии: анализ фактов -> план видео -> критика и доработка в цикле."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Callable, List, Optional, Type, TypeVar

import anthropic
from pydantic import BaseModel

from . import prompts
from .schemas import Critique, FactsReport, Issue, VideoPlan

MODEL = "claude-opus-5-5"
T = TypeVar("T", bound=BaseModel)


@dataclass
class VideoBrief:
    topic: str
    facts: List[str]
    duration_sec: int = 600
    audience: str = "широкая аудитория YouTube"
    style: str = "научно-популярный, живой, без воды"
    notes: str = ""  # пожелания автора: обязательный факт в хуке, рубрика и т.п.

    def numbered_facts(self) -> str:
        return "\n".join(f"{i}. {f}" for i, f in enumerate(self.facts, 1))


@dataclass
class AgentResult:
    analysis: FactsReport
    plan: VideoPlan
    critiques: List[Critique] = field(default_factory=list)
    local_issues: List[Issue] = field(default_factory=list)


class RefusalError(RuntimeError):
    pass


class RetentionAgent:
    def __init__(
        self,
        client: Optional[anthropic.Anthropic] = None,
        model: str = MODEL,
        effort: str = "high",
        max_revisions: int = 2,
        min_score: int = 8,
        log: Callable[[str], None] = print,
    ):
        self.client = client or anthropic.Anthropic()
        self.model = model
        self.effort = effort
        self.max_revisions = max_revisions
        self.min_score = min_score
        self.log = log

    # --- вызов модели -----------------------------------------------------

    def _ask(self, prompt: str, schema: Type[T]) -> T:
        # Стриминг: план с размышлениями может генерироваться долго, обычный запрос упёрся бы в таймаут.
        with self.client.beta.messages.stream(
            model=self.model,
            max_tokens=64000,
            system=prompts.SYSTEM,
            messages=[{"role": "user", "content": prompt}],
            output_format=schema,
            output_config={"effort": self.effort},
            # Если модель откажется по ошибке классификатора — API сам повторит на запасной модели.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        ) as stream:
            response = stream.get_final_message()
        if response.stop_reason == "refusal":
            raise RefusalError(getattr(response.stop_details, "explanation", None) or "Модель отказалась отвечать")
        if response.stop_reason == "max_tokens":
            raise RuntimeError("Ответ обрезан по max_tokens — уменьшите число фактов или длительность")
        if response.parsed_output is None:
            raise RuntimeError("Модель не вернула структурированный ответ")
        return response.parsed_output

    # --- шаги ---------------------------------------------------------------

    def analyze(self, brief: VideoBrief) -> FactsReport:
        return self._ask(
            prompts.ANALYZE.format(
                topic=brief.topic,
                duration=brief.duration_sec,
                audience=brief.audience,
                style=brief.style,
                facts=brief.numbered_facts(),
            ),
            FactsReport,
        )

    def build(self, brief: VideoBrief, analysis: FactsReport) -> VideoPlan:
        extra = f"Пожелания автора: {brief.notes}\n" if brief.notes else ""
        return self._ask(
            prompts.BUILD.format(
                topic=brief.topic,
                duration=brief.duration_sec,
                audience=brief.audience,
                style=brief.style,
                extra=extra,
                facts=brief.numbered_facts(),
                analysis=analysis.model_dump_json(indent=1),
            ),
            VideoPlan,
        )

    def critique(self, brief: VideoBrief, plan: VideoPlan) -> Critique:
        return self._ask(
            prompts.CRITIQUE.format(
                duration=brief.duration_sec,
                facts=brief.numbered_facts(),
                plan=plan.model_dump_json(indent=1),
            ),
            Critique,
        )

    def revise(self, plan: VideoPlan, critique: Critique) -> VideoPlan:
        return self._ask(
            prompts.REVISE.format(
                plan=plan.model_dump_json(indent=1),
                critique=critique.model_dump_json(indent=1),
            ),
            VideoPlan,
        )

    # --- основной цикл ----------------------------------------------------

    def run(self, brief: VideoBrief) -> AgentResult:
        self.log("1/3 Анализирую факты…")
        analysis = self.analyze(brief)

        self.log("2/3 Строю драматургию…")
        plan = self.build(brief, analysis)
        result = AgentResult(analysis=analysis, plan=plan)

        for round_no in range(1, self.max_revisions + 2):
            self.log(f"3/3 Проверка удержания, раунд {round_no}…")
            crit = self.critique(brief, plan)
            local = check_plan(plan, analysis, brief)
            # Формальные ошибки, найденные кодом, добавляем к замечаниям критика.
            crit.issues = local + crit.issues
            result.critiques.append(crit)
            result.local_issues = local

            has_high = any(i.severity == "high" for i in crit.issues)
            self.log(f"   оценка {crit.score}/10, серьёзных проблем: {sum(i.severity == 'high' for i in crit.issues)}")
            if (crit.score >= self.min_score and not has_high) or round_no > self.max_revisions:
                break

            self.log("   дорабатываю план…")
            plan = self.revise(plan, crit)
            result.plan = plan

        return result


def check_plan(plan: VideoPlan, analysis: FactsReport, brief: VideoBrief) -> List[Issue]:
    """Детерминированные проверки, которые не стоит доверять модели."""
    issues: List[Issue] = []
    n = len(brief.facts)
    beats = sorted(plan.beats, key=lambda b: b.start_sec)

    # Тайминги: начинается с 0, без дыр/наложений, заканчивается на длительности.
    if not beats:
        return [Issue(severity="high", beat_order=0, problem="В плане нет блоков", fix="Построить блоки")]
    if beats[0].start_sec != 0:
        issues.append(Issue(severity="medium", beat_order=beats[0].order, problem="Видео начинается не с 0 сек", fix="Сдвинуть первый блок на 0"))
    if beats[0].end_sec - beats[0].start_sec > 30:
        issues.append(Issue(severity="high", beat_order=beats[0].order, problem=f"Хук длится {beats[0].end_sec - beats[0].start_sec} сек (> 30)", fix="Сократить хук до 30 сек"))
    for a, b in zip(beats, beats[1:]):
        if a.end_sec != b.start_sec:
            issues.append(Issue(severity="medium", beat_order=b.order, problem=f"Разрыв/наложение таймингов между блоками {a.order} и {b.order} ({a.end_sec}→{b.start_sec})", fix="Состыковать тайминги"))
    total = beats[-1].end_sec
    if abs(total - brief.duration_sec) > brief.duration_sec * 0.1:
        issues.append(Issue(severity="medium", beat_order=0, problem=f"Длительность плана {total} сек, а нужно {brief.duration_sec}", fix="Подогнать хронометраж"))
    for b in beats:
        if b.end_sec - b.start_sec > 120 and len(b.devices) < 2:
            issues.append(Issue(severity="medium", beat_order=b.order, problem=f"Блок {b.end_sec - b.start_sec} сек всего с {len(b.devices)} приёмом удержания", fix="Разбить блок или добавить импульс в середине"))

    # Факты: несуществующие id, зависимости, неиспользованные.
    first_seen = {}
    for b in beats:
        for fid in b.fact_ids:
            if not 1 <= fid <= n:
                issues.append(Issue(severity="high", beat_order=b.order, problem=f"Ссылка на несуществующий факт #{fid}", fix="Использовать только исходные факты"))
            first_seen.setdefault(fid, b.start_sec)
    for fa in analysis.facts:
        if fa.id not in first_seen:
            continue
        for dep in fa.depends_on:
            if dep in first_seen and first_seen[dep] > first_seen[fa.id]:
                issues.append(Issue(severity="medium", beat_order=0, problem=f"Факт #{fa.id} идёт раньше факта #{dep}, от которого зависит", fix=f"Дать #{dep} раньше или пояснить его в момент #{fa.id}"))
            elif dep not in first_seen:
                issues.append(Issue(severity="low", beat_order=0, problem=f"Факт #{fa.id} опирается на #{dep}, которого нет в видео", fix=f"Добавить #{dep} или переформулировать #{fa.id}"))
    unused = sorted(set(range(1, n + 1)) - set(first_seen) - set(plan.cut_fact_ids))
    if unused:
        issues.append(Issue(severity="low", beat_order=0, problem=f"Факты {unused} не использованы и не помечены как вырезанные", fix="Распределить или явно вырезать"))

    # Открытые вопросы должны закрываться позже, чем открываются.
    orders = {b.order for b in beats}
    for loop in plan.open_loops:
        if loop.closed_in_beat <= loop.opened_in_beat or loop.closed_in_beat not in orders:
            issues.append(Issue(severity="medium", beat_order=loop.opened_in_beat, problem=f"Вопрос «{loop.question}» не закрыт корректно", fix="Закрыть в одном из следующих блоков"))
    return issues


def result_to_json(result: AgentResult) -> str:
    return json.dumps(
        {
            "analysis": result.analysis.model_dump(),
            "plan": result.plan.model_dump(),
            "critiques": [c.model_dump() for c in result.critiques],
        },
        ensure_ascii=False,
        indent=2,
    )
