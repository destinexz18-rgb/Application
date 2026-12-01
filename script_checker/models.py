"""Схемы структурированного вывода: фактчек сценария и визуальный план."""

from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel, Field

Verdict = Literal[
    "confirmed",      # подтверждено
    "partly_true",    # частично верно
    "inaccurate",     # неточно (цифры, даты, имена)
    "false",          # ложно
    "unverified",     # не удалось подтвердить
    "outdated",       # устарело
    "needs_context",  # верно, но вводит в заблуждение без контекста
]
Category = Literal["medical", "historical", "statistical", "scientific", "quote", "biographical", "other"]
Severity = Literal["critical", "major", "minor", "none"]

VisualKind = Literal[
    "archival_photo",   # архивная фотография
    "newsreel",         # кинохроника
    "document",         # документ, газета, письмо
    "interview",        # интервью, архивная запись речи
    "map",              # карта
    "diagram",          # схема
    "animation",        # анимация / моушн-графика
    "infographic",      # инфографика с цифрами
    "b_roll",           # современные съёмки, сток
    "reconstruction",   # реконструкция / постановка
]


class SourceRef(BaseModel):
    url: str = Field(description="Точный URL, который агент видел при исследовании")
    title: str
    quote: Optional[str] = Field(description="Дословная цитата из источника, подтверждающая вывод")


class ClaimCheck(BaseModel):
    fragment_id: str = Field(description="Идентификатор фрагмента сценария, например F3")
    claim: str = Field(description="Проверяемое утверждение, как оно звучит в сценарии")
    category: Category
    verdict: Verdict
    severity: Severity = Field(description="Насколько опасно оставить как есть; none — для подтверждённых")
    explanation: str = Field(description="Что не так или почему верно, со ссылкой на источники")
    original_text: Optional[str] = Field(
        description="Точная подстрока фрагмента, которую нужно заменить (копия символ в символ); null, если правка не нужна"
    )
    suggested_text: Optional[str] = Field(description="Исправленная формулировка для замены original_text")
    sources: List[SourceRef]


class FactCheckReport(BaseModel):
    summary: str = Field(description="Общая оценка фактологии сценария, 3–6 предложений")
    checks: List[ClaimCheck]
    gaps: List[str] = Field(description="Что проверить не удалось и что стоит уточнить у эксперта")


class VisualItem(BaseModel):
    fragment_id: str
    kind: VisualKind
    description: str = Field(description="Что именно в кадре")
    source_name: Optional[str] = Field(description="Архив / коллекция / издание, например «Госфильмофонд», «British Pathé»")
    url: Optional[str] = Field(description="Ссылка на конкретную единицу хранения или страницу поиска в архиве")
    archive_reference: Optional[str] = Field(description="Шифр, номер единицы хранения, ID ролика, если известен")
    material_date: Optional[str] = Field(description="Дата съёмки / создания материала")
    rights: str = Field(description="Права и лицензия: public domain, CC BY, лицензирование у архива, неизвестно")
    on_screen_text: Optional[str] = Field(description="Титр / подпись / плашка для кадра")
    production_brief: Optional[str] = Field(
        description="Для карт, схем, анимации, инфографики — ТЗ дизайнеру: что показать, данные, источник данных"
    )
    priority: Literal["must", "nice", "alternative"]


class VisualPlan(BaseModel):
    concept: str = Field(description="Общая визуальная концепция фильма в 3–5 предложениях")
    items: List[VisualItem]
    archives_to_contact: List[str] = Field(description="Архивы, куда стоит сделать запрос, и что запросить")
    risks: List[str] = Field(description="Риски: права, качество, недостоверная атрибуция снимков")
