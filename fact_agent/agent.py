"""Агент сбора фактов из русско- и англоязычных источников.

Этап 1 (исследование): Claude сам ищет и читает страницы через серверные инструменты
web_search / web_fetch и пишет заметки с цитатами и URL.
Этап 2 (извлечение): заметки превращаются в проверенный по схеме FactReport.
После этого каждый факт помечается, встречался ли его URL среди реально полученных страниц.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from typing import Callable, Iterable, List, Optional
from urllib.parse import urlsplit, urlunsplit

import anthropic

from .models import FactReport
from .prompts import (
    EXTRACT_SYSTEM,
    EXTRACT_USER,
    LANG_NAMES,
    RESEARCH_SYSTEM,
    RESEARCH_USER,
)

DEFAULT_MODEL = "claude-opus-5-5"
FALLBACK_BETA = "server-side-fallback-2026-07-01"
MAX_CONTINUATIONS = 8  # сколько раз продолжать после pause_turn


class AgentError(RuntimeError):
    pass


@dataclass
class Source:
    url: str
    title: str = ""
    fetched: bool = False  # True — страница была открыта целиком, а не только найдена в поиске


@dataclass
class ResearchResult:
    notes: str
    sources: dict = field(default_factory=dict)  # normalized url -> Source
    queries: List[str] = field(default_factory=list)


@dataclass
class AgentConfig:
    model: str = DEFAULT_MODEL
    max_facts: int = 30
    sources_per_lang: int = 5
    max_searches: int = 30
    max_fetches: int = 25
    effort: str = "high"
    out_lang: str = "ru"
    blocked_domains: List[str] = field(default_factory=list)
    allowed_domains: List[str] = field(default_factory=list)
    verbose: bool = True


def normalize_url(url: str) -> str:
    """Приводит URL к виду для сравнения: без фрагмента, без www, без завершающего слэша."""
    parts = urlsplit(url.strip())
    host = parts.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    path = parts.path.rstrip("/")
    return urlunsplit((parts.scheme.lower() or "https", host, path, parts.query, ""))


def collect_sources(blocks: Iterable, sources: dict, queries: List[str]) -> None:
    """Достаёт из ответа поисковые запросы и URL найденных/открытых страниц."""
    for block in blocks:
        btype = getattr(block, "type", None)
        if btype == "server_tool_use":
            inp = getattr(block, "input", None) or {}
            if getattr(block, "name", "") == "web_search" and inp.get("query"):
                queries.append(inp["query"])
        elif btype == "web_search_tool_result":
            content = getattr(block, "content", None)
            if isinstance(content, list):  # при ошибке content — объект, а не список
                for r in content:
                    url = getattr(r, "url", None)
                    if url:
                        key = normalize_url(url)
                        sources.setdefault(key, Source(url=url, title=getattr(r, "title", "") or ""))
        elif btype == "web_fetch_tool_result":
            content = getattr(block, "content", None)
            url = getattr(content, "url", None)
            if url and getattr(content, "type", "") == "web_fetch_result":
                key = normalize_url(url)
                src = sources.setdefault(key, Source(url=url))
                src.fetched = True


def check_stop(message, stage: str) -> None:
    if message.stop_reason == "refusal":
        details = getattr(message, "stop_details", None)
        cat = getattr(details, "category", None)
        raise AgentError(f"{stage}: модель отказалась выполнять запрос (категория: {cat})")


def build_web_tools(max_searches: int, max_fetches: int,
                    allowed_domains: List[str], blocked_domains: List[str]) -> list:
    search = {"type": "web_search_20260209", "name": "web_search", "max_uses": max_searches}
    fetch = {"type": "web_fetch_20260209", "name": "web_fetch", "max_uses": max_fetches}
    for tool in (search, fetch):
        if allowed_domains:
            tool["allowed_domains"] = list(allowed_domains)
        elif blocked_domains:
            tool["blocked_domains"] = list(blocked_domains)
    return [search, fetch]


def run_research_loop(client, *, common: dict, system: str, user, tools: list, effort: str,
                      log: Callable[[str], None], stage: str,
                      result: Optional[ResearchResult] = None) -> ResearchResult:
    """Один исследовательский ход Claude с серверными web_search/web_fetch.

    Продолжает ход после pause_turn, собирает URL найденных и открытых страниц.
    Если передан result, источники и запросы добавляются в него (общий учёт на несколько этапов).
    """
    messages: list = [{"role": "user", "content": user}]
    result = result if result is not None else ResearchResult(notes="")
    text_parts: List[str] = []

    for _ in range(MAX_CONTINUATIONS + 1):
        with client.beta.messages.stream(
            **common,
            max_tokens=64000,
            system=system,
            messages=messages,
            tools=tools,
            thinking={"type": "adaptive"},
            output_config={"effort": effort},
        ) as stream:
            for event in stream:
                if event.type == "content_block_stop":
                    block = getattr(event, "content_block", None)
                    if getattr(block, "type", None) == "server_tool_use":
                        inp = getattr(block, "input", None) or {}
                        if block.name == "web_search":
                            log(f"  🔎 {inp.get('query', '')}")
                        elif block.name == "web_fetch":
                            log(f"  📄 {inp.get('url', '')}")
            message = stream.get_final_message()

        check_stop(message, stage)
        collect_sources(message.content, result.sources, result.queries)
        text_parts.extend(b.text for b in message.content if b.type == "text")

        if message.stop_reason == "pause_turn":
            # Серверный цикл инструментов упёрся в лимит итераций — продолжаем тот же ход.
            log("  … продолжаю")
            # Ответ-продолжение содержит только новые блоки, поэтому склеиваем их
            # с уже накопленным ходом ассистента (два assistant-сообщения подряд нельзя).
            if messages[-1]["role"] == "assistant":
                messages[-1]["content"] = list(messages[-1]["content"]) + list(message.content)
            else:
                messages.append({"role": "assistant", "content": list(message.content)})
            continue
        if message.stop_reason == "max_tokens":
            log("  ⚠ ответ обрезан по max_tokens — заметки могут быть неполными")
        break
    else:
        log("  ⚠ достигнут лимит продолжений, использую то, что собрано")

    result.notes = "".join(text_parts).strip()
    if not result.notes:
        raise AgentError(f"{stage}: модель не вернула текста заметок")
    return result


class FactAgent:
    def __init__(self, config: AgentConfig, client: Optional[anthropic.Anthropic] = None):
        self.config = config
        self.client = client or anthropic.Anthropic()

    # ---------- общие параметры запроса ----------

    def _log(self, msg: str) -> None:
        if self.config.verbose:
            print(msg, file=sys.stderr, flush=True)

    def _common(self) -> dict:
        # Серверный fallback: если классификатор безопасности отклонит запрос,
        # API сам повторит его на подходящей модели.
        return {
            "model": self.config.model,
            "betas": [FALLBACK_BETA],
            "fallbacks": "default",
        }

    def _tools(self) -> list:
        cfg = self.config
        return build_web_tools(cfg.max_searches, cfg.max_fetches, cfg.allowed_domains, cfg.blocked_domains)

    _check_stop = staticmethod(check_stop)

    # ---------- этап 1: исследование ----------

    def research(
        self,
        topic: str,
        extra_instructions: str = "",
        *,
        system: Optional[str] = None,
        user: Optional[str] = None,
    ) -> ResearchResult:
        """Этап исследования. system/user позволяют другим агентам (story_agent)
        переиспользовать этот цикл поиска со своими промптами."""
        cfg = self.config
        if system is None:
            system = RESEARCH_SYSTEM.format(per_lang=cfg.sources_per_lang)
        if user is None:
            extra = f"\n\nAdditional instructions: {extra_instructions}" if extra_instructions else ""
            user = RESEARCH_USER.format(topic=topic, max_facts=cfg.max_facts, extra=extra)
        return run_research_loop(
            self.client,
            common=self._common(),
            system=system,
            user=user,
            tools=self._tools(),
            effort=cfg.effort,
            log=self._log,
            stage="Исследование",
        )

    # ---------- этап 2: структурирование ----------

    def extract(self, topic: str, research: ResearchResult) -> FactReport:
        cfg = self.config
        sources_list = "\n".join(
            f"- {s.url}" + (" (fetched)" if s.fetched else "") + (f" — {s.title}" if s.title else "")
            for s in research.sources.values()
        ) or "(none recorded)"
        response = self.client.beta.messages.parse(
            **self._common(),
            max_tokens=16000,
            system=EXTRACT_SYSTEM.format(out_lang_name=LANG_NAMES.get(cfg.out_lang, cfg.out_lang)),
            messages=[{
                "role": "user",
                "content": EXTRACT_USER.format(
                    topic=topic, notes=research.notes, sources=sources_list, max_facts=cfg.max_facts
                ),
            }],
            output_format=FactReport,
        )
        self._check_stop(response, "Извлечение")
        report = response.parsed_output
        if report is None:
            raise AgentError(f"Не удалось разобрать структурированный ответ (stop_reason={response.stop_reason})")
        return report

    # ---------- полный прогон ----------

    def run(self, topic: str, extra_instructions: str = "") -> dict:
        self._log(f"▶ Тема: {topic}\n▶ Этап 1: поиск и чтение источников (ru + en)")
        research = self.research(topic, extra_instructions)
        self._log(
            f"▶ Найдено источников: {len(research.sources)}, "
            f"открыто страниц: {sum(s.fetched for s in research.sources.values())}, "
            f"запросов: {len(research.queries)}"
        )
        self._log("▶ Этап 2: структурирование фактов")
        report = self.extract(topic, research)
        return build_output(report, research)


def build_output(report: FactReport, research: ResearchResult) -> dict:
    """Добавляет к отчёту пометку о проверке URL и статистику."""
    facts = []
    for fact in report.facts:
        d = fact.model_dump()
        src = research.sources.get(normalize_url(fact.source_url))
        d["url_seen_in_research"] = src is not None
        d["page_fetched"] = bool(src and src.fetched)
        facts.append(d)
    by_lang = {"ru": 0, "en": 0}
    for f in facts:
        by_lang[f["source_language"]] = by_lang.get(f["source_language"], 0) + 1
    return {
        "topic": report.topic,
        "summary": report.summary,
        "facts": facts,
        "contradictions": [c.model_dump() for c in report.contradictions],
        "gaps": report.gaps,
        "stats": {
            "facts_total": len(facts),
            "facts_by_language": by_lang,
            "facts_with_unverified_url": sum(not f["url_seen_in_research"] for f in facts),
            "sources_seen": len(research.sources),
            "pages_fetched": sum(s.fetched for s in research.sources.values()),
            "search_queries": research.queries,
        },
    }
