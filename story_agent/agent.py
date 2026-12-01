"""Research & Story Architect — агент исследования и драматургии документального фильма.

Этап 1 (исследование): Claude с web_search / web_fetch ищет научные публикации, архивы,
документы и свидетельства на русском и английском и пишет заметки (цикл поиска общий
с fact_agent).
Этап 2 (досье): заметки превращаются в ResearchDossier — факты с id и источниками,
люди, противоречия, истории-кандидаты, пробелы. URL каждого факта сверяется со страницами,
реально полученными при поиске.
Этап 3 (архитектура): по досье строится FilmArchitecture — центральный драматургический
вопрос, конфликты, повороты, ставки, блоки фильма, карта раскрытия информации и обоснование
порядка. Ссылки на несуществующие факты помечаются.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import List, Optional

import anthropic

from fact_agent.agent import (
    AgentConfig,
    AgentError,
    FactAgent,
    ResearchResult,
    normalize_url,
)

from .models import FilmArchitecture, ResearchDossier
from .prompts import (
    ARCHITECT_SYSTEM,
    ARCHITECT_USER,
    DOSSIER_SYSTEM,
    DOSSIER_USER,
    LANG_NAMES,
    RESEARCH_SYSTEM,
    RESEARCH_USER,
)


@dataclass
class StoryConfig(AgentConfig):
    max_facts: int = 40
    max_searches: int = 40
    max_fetches: int = 30
    runtime_minutes: int = 52          # целевой хронометраж фильма
    film_format: str = ""              # «полный метр», «серия из 3 эпизодов», «YouTube-документалка»…
    audience: str = ""                 # для кого фильм
    architect_effort: str = "high"     # глубина рассуждений на этапе драматургии


class StoryArchitect:
    def __init__(self, config: StoryConfig, client: Optional[anthropic.Anthropic] = None):
        self.config = config
        # FactAgent даёт общий цикл исследования, логирование и параметры запросов.
        self._base = FactAgent(config, client=client)
        self.client = self._base.client

    def _log(self, msg: str) -> None:
        self._base._log(msg)

    def _lang_name(self) -> str:
        return LANG_NAMES.get(self.config.out_lang, self.config.out_lang)

    def film_context(self) -> str:
        cfg = self.config
        parts = [f"target runtime {cfg.runtime_minutes} min"]
        if cfg.film_format:
            parts.append(f"format: {cfg.film_format}")
        if cfg.audience:
            parts.append(f"audience: {cfg.audience}")
        return "; ".join(parts)

    # ---------- этап 1 ----------

    def research(self, topic: str, extra_instructions: str = "") -> ResearchResult:
        cfg = self.config
        extra = f"\n\nAdditional instructions: {extra_instructions}" if extra_instructions else ""
        return self._base.research(
            topic,
            system=RESEARCH_SYSTEM.format(per_lang=cfg.sources_per_lang),
            user=RESEARCH_USER.format(
                topic=topic, film_context=self.film_context(), max_facts=cfg.max_facts, extra=extra
            ),
        )

    # ---------- этап 2 ----------

    def build_dossier(self, topic: str, research: ResearchResult) -> ResearchDossier:
        cfg = self.config
        sources_list = "\n".join(
            f"- {s.url}" + (" (fetched)" if s.fetched else "") + (f" — {s.title}" if s.title else "")
            for s in research.sources.values()
        ) or "(none recorded)"
        response = self.client.beta.messages.parse(
            **self._base._common(),
            max_tokens=32000,
            system=DOSSIER_SYSTEM.format(out_lang_name=self._lang_name()),
            messages=[{
                "role": "user",
                "content": DOSSIER_USER.format(
                    topic=topic, notes=research.notes, sources=sources_list, max_facts=cfg.max_facts
                ),
            }],
            output_format=ResearchDossier,
        )
        self._base._check_stop(response, "Досье")
        dossier = response.parsed_output
        if dossier is None:
            raise AgentError(f"Не удалось разобрать досье (stop_reason={response.stop_reason})")
        return dossier

    # ---------- этап 3 ----------

    def design(self, dossier: ResearchDossier, extra_instructions: str = "") -> FilmArchitecture:
        cfg = self.config
        extra = f"\nAdditional instructions: {extra_instructions}\n" if extra_instructions else ""
        # Ответ большой — стримим, чтобы не упереться в таймаут HTTP.
        with self.client.beta.messages.stream(
            **self._base._common(),
            max_tokens=64000,
            system=ARCHITECT_SYSTEM.format(out_lang_name=self._lang_name()),
            messages=[{
                "role": "user",
                "content": ARCHITECT_USER.format(
                    film_context=self.film_context(),
                    dossier=dossier.model_dump_json(indent=1),
                    extra=extra,
                    runtime=cfg.runtime_minutes,
                ),
            }],
            thinking={"type": "adaptive"},
            output_config={"effort": cfg.architect_effort},
            output_format=FilmArchitecture,
        ) as stream:
            message = stream.get_final_message()
        self._base._check_stop(message, "Драматургия")
        arch = message.parsed_output
        if arch is None:
            raise AgentError(f"Не удалось разобрать архитектуру фильма (stop_reason={message.stop_reason})")
        return arch

    # ---------- полный прогон ----------

    def run(self, topic: str, extra_instructions: str = "") -> dict:
        self._log(f"▶ Тема: {topic}\n▶ Этап 1/3: исследование (публикации, архивы, документы, свидетельства)")
        research = self.research(topic, extra_instructions)
        self._log(
            f"▶ Найдено источников: {len(research.sources)}, "
            f"открыто страниц: {sum(s.fetched for s in research.sources.values())}, "
            f"запросов: {len(research.queries)}"
        )
        self._log("▶ Этап 2/3: фактическая база и истории внутри темы")
        dossier = self.build_dossier(topic, research)
        self._log(f"▶ Фактов: {len(dossier.facts)}, историй-кандидатов: {len(dossier.story_candidates)}")
        self._log("▶ Этап 3/3: драматургия и архитектура фильма")
        arch = self.design(dossier, extra_instructions)
        return build_output(dossier, arch, research)

    def run_from_dossier(self, dossier: ResearchDossier, extra_instructions: str = "") -> dict:
        """Пересобрать драматургию по готовому досье (без повторного поиска)."""
        self._log("▶ Драматургия и архитектура фильма по готовому досье")
        arch = self.design(dossier, extra_instructions)
        return build_output(dossier, arch, None)


def _fact_refs(arch: FilmArchitecture) -> List[str]:
    refs: List[str] = []
    for group in (arch.characters, arch.conflicts, arch.contradictions, arch.turning_points,
                  arch.blocks, arch.reveal_map):
        for item in group:
            refs.extend(item.fact_ids)
    return refs


def build_output(
    dossier: ResearchDossier, arch: FilmArchitecture, research: Optional[ResearchResult]
) -> dict:
    """Собирает итог: досье + архитектура + проверки ссылок и статистика."""
    facts = []
    for fact in dossier.facts:
        d = fact.model_dump()
        if research is not None:
            src = research.sources.get(normalize_url(fact.source_url))
            d["url_seen_in_research"] = src is not None
            d["page_fetched"] = bool(src and src.fetched)
        facts.append(d)

    known_ids = {f.id for f in dossier.facts}
    unknown = sorted({r for r in _fact_refs(arch) if r not in known_ids})
    used = {r for r in _fact_refs(arch) if r in known_ids}
    block_numbers = {b.number for b in arch.blocks}
    bad_reveals = [
        r.information for r in arch.reveal_map
        if r.revealed_in_block not in block_numbers
        or (r.planted_in_block is not None and r.planted_in_block not in block_numbers)
    ]
    story_ids = {s.id for s in dossier.story_candidates}

    by_type: dict = {}
    for f in dossier.facts:
        by_type[f.source_type] = by_type.get(f.source_type, 0) + 1

    dossier_d = dossier.model_dump()
    dossier_d["facts"] = facts
    stats = {
        "facts_total": len(facts),
        "facts_by_source_type": by_type,
        "facts_used_in_film": len(used),
        "planned_minutes": sum(b.est_minutes for b in arch.blocks),
        "checks": {
            "unknown_fact_ids": unknown,
            "reveals_with_bad_block": bad_reveals,
            # допускаем комбинацию историй: «S1+S3», «S1, S3»
            "chosen_story_in_dossier": any(
                part.strip() in story_ids
                for part in arch.chosen_story_id.replace("+", ",").split(",")
            ),
        },
    }
    if research is not None:
        stats.update({
            "facts_with_unverified_url": sum(not f["url_seen_in_research"] for f in facts),
            "sources_seen": len(research.sources),
            "pages_fetched": sum(s.fetched for s in research.sources.values()),
            "search_queries": research.queries,
        })
    return {"dossier": dossier_d, "architecture": arch.model_dump(), "stats": stats}


def load_dossier(path) -> ResearchDossier:
    """Читает досье из JSON, сохранённого агентом (поддерживает и полный вывод, и голое досье)."""
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    raw = data.get("dossier", data)
    for f in raw.get("facts", []):
        f.pop("url_seen_in_research", None)
        f.pop("page_fetched", None)
    return ResearchDossier.model_validate(raw)
