"""Структуры данных, которые агент получает от модели (structured outputs)."""

from typing import List, Literal

from pydantic import BaseModel, Field

FactRole = Literal[
    "hook",        # годится для первых секунд: шок, парадокс, высокая ставка
    "context",     # нужен зрителю, чтобы понять остальное
    "escalation",  # повышает ставки по ходу видео
    "twist",       # переворачивает ожидание
    "payoff",      # ответ на главный вопрос / развязка
    "texture",     # живая деталь, цифра, цитата — "мясо" между ударными фактами
    "cut",         # слабый или лишний — лучше выкинуть
]

DeviceType = Literal[
    "open_loop",          # задать вопрос и не ответить сразу
    "cliffhanger",        # оборвать на пике перед переходом
    "pattern_interrupt",  # смена ритма/формата/визуала
    "stakes_raise",       # "и это было ещё не самое страшное"
    "foreshadowing",      # намёк на то, что будет позже
    "callback",           # возврат к ранее показанному
    "reveal",             # раскрытие обещанного
    "contrast",           # ожидание vs реальность
    "personal_stake",     # почему это касается зрителя
]


class FactAnalysis(BaseModel):
    id: int = Field(description="Номер факта из входного списка, начиная с 1")
    fact: str = Field(description="Факт, сжатый до одной фразы")
    surprise: int = Field(description="Неожиданность, 1-10")
    emotional_charge: int = Field(description="Эмоциональный заряд, 1-10")
    stakes: int = Field(description="Насколько высоки ставки / последствия, 1-10")
    clarity: int = Field(description="Насколько понятен без контекста, 1-10")
    depends_on: List[int] = Field(description="id фактов, которые зритель должен знать заранее")
    role: FactRole
    emotion: str = Field(description="Основная эмоция: удивление, страх, гнев, восхищение и т.п.")
    reasoning: str = Field(description="Коротко: почему такая роль")


class FactsReport(BaseModel):
    central_question: str = Field(description="Главный вопрос, который удерживает зрителя до конца")
    core_conflict: str = Field(description="Конфликт: кто/что против кого/чего")
    stakes: str = Field(description="Что поставлено на кон и почему зрителю не всё равно")
    best_hook_candidates: List[int] = Field(description="id 1-3 лучших фактов для хука")
    best_payoff_candidates: List[int] = Field(description="id лучших фактов для развязки")
    facts: List[FactAnalysis]
    missing_pieces: List[str] = Field(description="Чего не хватает для сильной истории (что доснять или доресёрчить)")


class RetentionDevice(BaseModel):
    type: DeviceType
    line: str = Field(description="Конкретная фраза диктора или приём, как это звучит в видео")


class Beat(BaseModel):
    order: int
    name: str = Field(description="Название блока: Хук, Обещание, Завязка, Эскалация 1, Твист, Кульминация, Развязка, Финал и т.п.")
    start_sec: int = Field(description="Начало блока, секунды от старта видео")
    end_sec: int = Field(description="Конец блока, секунды")
    purpose: str = Field(description="Драматургическая задача блока")
    fact_ids: List[int] = Field(description="id фактов, раскрываемых в этом блоке")
    narration_draft: str = Field(description="Черновик текста диктора для блока (тезисно или полностью)")
    devices: List[RetentionDevice]
    tension: int = Field(description="Уровень напряжения в конце блока, 1-10 (для кривой интереса)")
    visual_idea: str = Field(description="Что на экране: b-roll, графика, смена плана")
    exit_hook: str = Field(description="Фраза-мостик, которая тянет в следующий блок")


class OpenLoop(BaseModel):
    question: str
    opened_in_beat: int
    closed_in_beat: int


class VideoPlan(BaseModel):
    working_title: str
    title_options: List[str] = Field(description="3-5 вариантов заголовка")
    thumbnail_idea: str
    logline: str = Field(description="История в одном предложении")
    story_structure: str = Field(description="Выбранная модель: например 'расследование', 'путь героя', 'обратный отсчёт', 'in medias res'")
    first_30_seconds: str = Field(description="Дословный сценарий первых ~30 секунд")
    beats: List[Beat]
    open_loops: List[OpenLoop]
    cut_fact_ids: List[int] = Field(description="Факты, которые сознательно не вошли")
    ending: str = Field(description="Как закрывается главный вопрос и что остаётся зрителю (переход на след. видео / CTA)")


class Issue(BaseModel):
    severity: Literal["high", "medium", "low"]
    beat_order: int = Field(description="Номер блока, 0 если проблема общая")
    problem: str
    fix: str


class Critique(BaseModel):
    predicted_drop_points: List[str] = Field(description="Моменты, где зритель вероятнее всего уйдёт, и почему")
    issues: List[Issue]
    score: int = Field(description="Общая оценка удержания плана, 1-10")
    verdict: str
