"""Схемы данных, которые агент возвращает (структурированный вывод Claude)."""

from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class Fact(BaseModel):
    statement: str = Field(description="Факт, сформулированный кратко и проверяемо")
    quote: str = Field(description="Дословная цитата из источника на языке оригинала")
    source_url: str = Field(description="Точный URL источника из списка просмотренных")
    source_title: str
    source_language: Literal["ru", "en"]
    published: Optional[str] = Field(description="Дата публикации, если известна (YYYY-MM-DD или YYYY)")
    confidence: Literal["high", "medium", "low"]
    corroborating_urls: List[str] = Field(description="Другие источники, подтверждающие факт")


class Contradiction(BaseModel):
    description: str
    source_urls: List[str]


class FactReport(BaseModel):
    topic: str
    summary: str
    facts: List[Fact]
    contradictions: List[Contradiction]
    gaps: List[str] = Field(description="Что не удалось найти или подтвердить")
