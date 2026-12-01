"""Схемы данных Research & Story Architect (структурированный вывод Claude).

Два уровня:
  ResearchDossier  — фактическая база и найденные внутри темы истории (этап 2);
  FilmArchitecture — драматургия и архитектура фильма, опирающаяся на факты по их id (этап 3).
"""

from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel, Field

SourceType = Literal[
    "scientific_paper",    # научная публикация, препринт, диссертация
    "archive_document",    # архивный документ, рассекреченные материалы
    "official_document",   # закон, отчёт ведомства, статистика, судебное решение
    "testimony",           # свидетельство очевидца, мемуары, дневник, письмо
    "interview",           # интервью с участником или экспертом
    "book",                # монография, историческое исследование
    "news",                # СМИ, репортаж
    "reference",           # энциклопедия, справочник
    "other",
]

Level = Literal["high", "medium", "low"]


# ---------------- этап 2: фактическая база ----------------


class SourcedFact(BaseModel):
    id: str = Field(description="Короткий идентификатор: F1, F2, …")
    statement: str = Field(description="Факт, сформулированный кратко и проверяемо")
    quote: str = Field(description="Дословная цитата из источника на языке оригинала")
    source_url: str = Field(description="Точный URL источника из списка просмотренных")
    source_title: str
    source_type: SourceType
    source_language: Literal["ru", "en", "other"]
    published: Optional[str] = Field(description="Дата публикации/документа (YYYY-MM-DD, YYYY-MM или YYYY)")
    event_date: Optional[str] = Field(description="Когда произошло описанное событие, если применимо")
    confidence: Level
    corroborating_urls: List[str]


class Person(BaseModel):
    name: str
    role: str = Field(description="Кто это в истории: участник, свидетель, исследователь, противник…")
    fact_ids: List[str]


class SourceDispute(BaseModel):
    description: str = Field(description="В чём источники расходятся")
    fact_ids: List[str]
    source_urls: List[str]


class StoryCandidate(BaseModel):
    id: str = Field(description="S1, S2, …")
    title: str
    logline: str = Field(description="Одно-два предложения: кто, чего хочет, что мешает, что на кону")
    protagonists: List[str]
    why_compelling: str = Field(description="Почему это захватывает зрителя")
    built_in_conflict: str
    fact_ids: List[str] = Field(description="Факты, на которых держится история")
    evidence_strength: Level = Field(description="Насколько история подтверждена источниками")
    dramatic_potential: Level
    weaknesses: str = Field(description="Чего не хватает: пробелы в фактах, нет героя, нет развязки…")


class ResearchDossier(BaseModel):
    topic: str
    summary: str
    facts: List[SourcedFact]
    people: List[Person]
    disputes: List[SourceDispute] = Field(description="Противоречия между источниками")
    story_candidates: List[StoryCandidate] = Field(description="Самые интересные истории внутри темы, лучшие первыми")
    gaps: List[str] = Field(description="Что не удалось найти или подтвердить; какие архивы/люди могут помочь")


# ---------------- этап 3: драматургия и архитектура ----------------


class Character(BaseModel):
    name: str
    function: str = Field(description="Драматургическая функция: протагонист, антагонист, проводник, свидетель…")
    want: str = Field(description="Чего герой добивается (внешняя цель)")
    need: str = Field(description="Что на самом деле решается для героя или для зрителя")
    fact_ids: List[str]


class Conflict(BaseModel):
    kind: Literal[
        "person_vs_person",
        "person_vs_institution",
        "person_vs_nature",
        "person_vs_self",
        "idea_vs_idea",
        "version_vs_version",
    ]
    sides: List[str]
    description: str
    fact_ids: List[str]


class Contradiction(BaseModel):
    description: str = Field(description="Противоречие, парадокс или неудобный факт")
    dramatic_use: str = Field(description="Как использовать его в фильме")
    fact_ids: List[str]


class TurningPoint(BaseModel):
    description: str
    what_changes: str = Field(description="Как меняется понимание зрителя или положение героя")
    fact_ids: List[str]


class Stake(BaseModel):
    level: Literal["personal", "community", "societal", "global", "historical_truth"]
    description: str


class Block(BaseModel):
    number: int
    title: str
    act: str = Field(description="Акт или часть структуры, к которой относится блок")
    est_minutes: int = Field(description="Примерный хронометраж блока в минутах")
    purpose: str = Field(description="Зачем этот блок фильму")
    content: str = Field(description="Что показываем и рассказываем")
    fact_ids: List[str]
    question_raised: str = Field(description="Какой вопрос блок оставляет зрителю")
    question_answered: Optional[str] = Field(description="На какой ранее поставленный вопрос отвечает")
    emotional_beat: str
    materials: List[str] = Field(description="Чем снимать: архив, документы, интервью, реконструкция, локации…")
    transition: str = Field(description="Как блок передаёт эстафету следующему")


class Reveal(BaseModel):
    information: str = Field(description="Что именно узнаёт зритель")
    fact_ids: List[str]
    planted_in_block: Optional[int] = Field(description="Блок, где это подготавливается (setup), если есть")
    revealed_in_block: int
    technique: Literal[
        "setup_payoff",
        "twist",
        "dramatic_irony",
        "delayed_reveal",
        "gradual_disclosure",
        "red_herring_correction",
        "direct_exposition",
    ]
    why_here: str = Field(description="Почему раскрываем именно в этот момент, а не раньше/позже")


class AlternativeOrder(BaseModel):
    description: str
    why_rejected: str


class FilmArchitecture(BaseModel):
    working_title: str
    chosen_story_id: str = Field(description="id выбранной истории из досье")
    why_this_story: str
    logline: str
    central_dramatic_question: str = Field(description="Главный вопрос, который держит зрителя до финала")
    answer_in_finale: str = Field(description="Как и когда фильм отвечает (или осознанно не отвечает) на вопрос")
    theme: str = Field(description="О чём фильм на самом деле — глубинная тема")
    characters: List[Character]
    conflicts: List[Conflict]
    contradictions: List[Contradiction]
    turning_points: List[TurningPoint]
    stakes: List[Stake]
    structure_model: str = Field(description="Модель структуры (три акта, расследование, хроника с рамкой, …)")
    structure_rationale: str
    blocks: List[Block] = Field(description="Блоки фильма в порядке показа")
    reveal_map: List[Reveal] = Field(description="Карта раскрытия информации в порядке показа")
    order_rationale: str = Field(description="Почему блоки идут именно в таком порядке")
    alternative_orders: List[AlternativeOrder]
    opening_hook: str = Field(description="Чем открываем фильм и почему зритель останется")
    ending: str = Field(description="Финальный образ и последнее, с чем уходит зритель")
    factual_risks: List[str] = Field(description="Что нужно перепроверить, этические риски, слабые места")
