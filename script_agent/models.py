"""Схемы драматургического разбора (структурированный вывод Claude)."""

from __future__ import annotations

from typing import List, Literal

from pydantic import BaseModel, Field

IssueType = Literal[
    "weak_hook",         # слабое начало / нет крючка
    "repetition",        # повтор мысли, факта, формулировки
    "plateau",           # информационное плато: факты без развития и напряжения
    "pacing",            # темп: затянуто или скомкано
    "weak_transition",   # нелогичный или механический переход
    "premature_reveal",  # раскрытие слишком рано, интрига «сгорает»
    "logic_gap",         # разрыв причинно-следственной логики
    "weak_climax",       # кульминация не работает
    "weak_ending",       # финал не закрывает заданные вопросы
    "clarity",           # непонятно зрителю
    "other",
]


class Issue(BaseModel):
    id: str = Field(description="Короткий идентификатор: I1, I2, …")
    type: IssueType
    location: str = Field(description="Блок/сцена, где проблема")
    excerpt: str = Field(description="Короткая дословная выдержка из сценария, по которой находится место")
    problem: str = Field(description="В чём проблема и почему зритель здесь теряет интерес или нить")
    fix: str = Field(description="Конкретное предложение, как исправить")
    severity: Literal["high", "medium", "low"]
    changes_architecture: bool = Field(
        description="true, если исправление требует переставить, добавить, удалить, объединить "
        "или разделить блоки утверждённой структуры либо сменить их функцию"
    )


class SectionAssessment(BaseModel):
    section: str = Field(description="Название блока сценария")
    arc_part: Literal["opening", "development", "climax", "ending"]
    retention: int = Field(description="Оценка удержания внимания от 1 до 10")
    note: str = Field(description="Что работает и что проседает, 1–2 предложения")


class ArcAnalysis(BaseModel):
    opening: str
    middle: str
    climax: str
    ending: str


class StoryReview(BaseModel):
    logline: str = Field(description="О чём фильм в одном предложении, как он читается из сценария")
    overall_retention: int = Field(description="Общая оценка удержания от 1 до 10")
    narrative_verdict: str = Field(description="Анализ сценария как единого повествования: арка, напряжение, ритм")
    arc: ArcAnalysis
    sections: List[SectionAssessment]
    issues: List[Issue]
    architecture_deviations: List[str] = Field(
        description="Где текст сценария отклоняется от утверждённой структуры (пропущен, переставлен, "
        "добавлен блок). Пусто, если структура соблюдена"
    )
