"""Fact-checker & Visual Researcher: проверка сценария + визуальная разработка.

Этап 1 (фактчек): Claude с web_search / web_fetch проверяет каждое утверждение сценария.
Этап 2 (структурирование): заметки → FactCheckReport; правки применяются к тексту сценария.
Этап 3 (визуальное исследование): поиск архивных фото, хроники, документов, интервью
         и идей для карт / схем / анимации по исправленному сценарию.
Этап 4 (структурирование): заметки → VisualPlan.
В конце каждая ссылка помечается, встречалась ли она среди реально полученных страниц.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from typing import List, Optional, Type

import anthropic
from pydantic import BaseModel

from fact_agent.agent import (
    DEFAULT_MODEL,
    FALLBACK_BETA,
    AgentError,
    ResearchResult,
    build_web_tools,
    check_stop,
    normalize_url,
    run_research_loop,
)

from .models import FactCheckReport, VisualPlan
from .prompts import (
    EXTRACT_FACTCHECK_SYSTEM,
    EXTRACT_FACTCHECK_USER,
    EXTRACT_VISUAL_SYSTEM,
    EXTRACT_VISUAL_USER,
    FACTCHECK_SYSTEM,
    FACTCHECK_USER,
    LANG_NAMES,
    VISUAL_SYSTEM,
    VISUAL_USER,
)

PROBLEM_VERDICTS = {"partly_true", "inaccurate", "false", "unverified", "outdated", "needs_context"}


@dataclass
class Fragment:
    id: str
    text: str


@dataclass
class CheckerConfig:
    model: str = DEFAULT_MODEL
    effort: str = "high"
    out_lang: str = "ru"
    # фактчек
    fc_max_searches: int = 40
    fc_max_fetches: int = 30
    # визуальное исследование
    vis_max_searches: int = 40
    vis_max_fetches: int = 30
    visuals_per_fragment: int = 2
    skip_visuals: bool = False
    blocked_domains: List[str] = field(default_factory=list)
    verbose: bool = True


def split_script(text: str) -> List[Fragment]:
    """Делит сценарий на фрагменты по пустым строкам: F1, F2, …"""
    parts = [p.strip() for p in re.split(r"\n\s*\n", text.replace("\r\n", "\n")) if p.strip()]
    return [Fragment(id=f"F{i}", text=p) for i, p in enumerate(parts, 1)]


def render_script(fragments: List[Fragment], marked: Optional[set] = None) -> str:
    marked = marked or set()
    return "\n\n".join(
        f"[{f.id}]{' ⚠' if f.id in marked else ''} {f.text}" for f in fragments
    )


def apply_fixes(fragments: List[Fragment], checks: List[dict]) -> List[Fragment]:
    """Применяет правки фактчека к фрагментам. Отмечает в каждой проверке, применилась ли правка."""
    by_id = {f.id: Fragment(f.id, f.text) for f in fragments}
    for c in checks:
        orig, new = c.get("original_text"), c.get("suggested_text")
        c["fix_applied"] = False
        if not orig or new is None or c["verdict"] == "confirmed":
            continue
        frag = by_id.get(c["fragment_id"])
        if frag and orig in frag.text:
            frag.text = frag.text.replace(orig, new, 1)
            c["fix_applied"] = True
    return [by_id[f.id] for f in fragments]


def sources_listing(research: ResearchResult) -> str:
    return "\n".join(
        f"- {s.url}" + (" (fetched)" if s.fetched else "") + (f" — {s.title}" if s.title else "")
        for s in research.sources.values()
    ) or "(none recorded)"


class ScriptChecker:
    def __init__(self, config: CheckerConfig, client: Optional[anthropic.Anthropic] = None):
        self.config = config
        self.client = client or anthropic.Anthropic()

    def _log(self, msg: str) -> None:
        if self.config.verbose:
            print(msg, file=sys.stderr, flush=True)

    def _common(self) -> dict:
        # Серверный fallback: при отказе классификатора API сам повторит запрос на подходящей модели.
        return {"model": self.config.model, "betas": [FALLBACK_BETA], "fallbacks": "default"}

    def _research(self, system: str, user: str, searches: int, fetches: int, stage: str) -> ResearchResult:
        return run_research_loop(
            self.client,
            common=self._common(),
            system=system,
            user=user,
            tools=build_web_tools(searches, fetches, [], self.config.blocked_domains),
            effort=self.config.effort,
            log=self._log,
            stage=stage,
        )

    def _extract(self, schema: Type[BaseModel], system: str, user: str, stage: str):
        response = self.client.beta.messages.parse(
            **self._common(),
            max_tokens=20000,
            system=system,
            messages=[{"role": "user", "content": user}],
            output_format=schema,
        )
        check_stop(response, stage)
        if response.parsed_output is None:
            raise AgentError(f"{stage}: не удалось разобрать ответ (stop_reason={response.stop_reason})")
        return response.parsed_output

    # ---------- фактчек ----------

    def fact_check(self, topic: str, fragments: List[Fragment], extra: str = ""):
        script = render_script(fragments)
        research = self._research(
            FACTCHECK_SYSTEM,
            FACTCHECK_USER.format(topic=topic, script=script, extra=f"\n\nAdditional instructions: {extra}" if extra else ""),
            self.config.fc_max_searches,
            self.config.fc_max_fetches,
            "Фактчек",
        )
        report: FactCheckReport = self._extract(
            FactCheckReport,
            EXTRACT_FACTCHECK_SYSTEM.format(out_lang_name=LANG_NAMES.get(self.config.out_lang, self.config.out_lang)),
            EXTRACT_FACTCHECK_USER.format(script=script, notes=research.notes, sources=sources_listing(research)),
            "Структурирование фактчека",
        )
        return report, research

    # ---------- визуальное исследование ----------

    def visual_research(self, topic: str, fragments: List[Fragment], marked: set, extra: str = ""):
        script = render_script(fragments, marked)
        research = self._research(
            VISUAL_SYSTEM,
            VISUAL_USER.format(
                topic=topic, script=script, per_fragment=self.config.visuals_per_fragment,
                extra=f"\n\nAdditional instructions: {extra}" if extra else "",
            ),
            self.config.vis_max_searches,
            self.config.vis_max_fetches,
            "Визуальное исследование",
        )
        plan: VisualPlan = self._extract(
            VisualPlan,
            EXTRACT_VISUAL_SYSTEM.format(out_lang_name=LANG_NAMES.get(self.config.out_lang, self.config.out_lang)),
            EXTRACT_VISUAL_USER.format(script=script, notes=research.notes, sources=sources_listing(research)),
            "Структурирование визуального плана",
        )
        return plan, research

    # ---------- полный прогон ----------

    def run(self, script_text: str, topic: str = "", extra_instructions: str = "") -> dict:
        fragments = split_script(script_text)
        if not fragments:
            raise AgentError("Сценарий пуст")
        topic = topic or fragments[0].text[:120]
        self._log(f"▶ Фрагментов в сценарии: {len(fragments)}")

        self._log("▶ Этап 1/2: фактчек по источникам")
        fc_report, fc_research = self.fact_check(topic, fragments, extra_instructions)
        checks = [mark_source_urls(c.model_dump(), fc_research) for c in fc_report.checks]
        corrected = apply_fixes(fragments, checks)
        marked = {c["fragment_id"] for c in checks if c["fix_applied"]}
        self._log(f"  проверено утверждений: {len(checks)}, исправлено фрагментов: {len(marked)}")

        visual = None
        vis_research = None
        if not self.config.skip_visuals:
            self._log("▶ Этап 2/2: визуальное исследование и монтажный план")
            plan, vis_research = self.visual_research(topic, corrected, marked, extra_instructions)
            visual = {
                "concept": plan.concept,
                "items": [mark_visual_url(v.model_dump(), vis_research) for v in plan.items],
                "archives_to_contact": plan.archives_to_contact,
                "risks": plan.risks,
            }

        return build_output(topic, fragments, corrected, fc_report, checks, visual, fc_research, vis_research)


def _seen(url: Optional[str], research: Optional[ResearchResult]):
    if not url or research is None:
        return None
    return research.sources.get(normalize_url(url))


def mark_source_urls(check: dict, research: ResearchResult) -> dict:
    for s in check["sources"]:
        src = _seen(s["url"], research)
        s["url_seen_in_research"] = src is not None
        s["page_fetched"] = bool(src and src.fetched)
    return check


def mark_visual_url(item: dict, research: ResearchResult) -> dict:
    src = _seen(item.get("url"), research)
    item["url_seen_in_research"] = None if not item.get("url") else src is not None
    item["page_fetched"] = bool(src and src.fetched)
    return item


def build_output(topic, original, corrected, fc_report, checks, visual, fc_research, vis_research) -> dict:
    verdicts: dict = {}
    for c in checks:
        verdicts[c["verdict"]] = verdicts.get(c["verdict"], 0) + 1
    unverified_urls = sum(
        1 for c in checks for s in c["sources"] if not s["url_seen_in_research"]
    )
    if visual:
        unverified_urls += sum(1 for v in visual["items"] if v["url_seen_in_research"] is False)
    return {
        "topic": topic,
        "fact_check": {
            "summary": fc_report.summary,
            "checks": checks,
            "gaps": fc_report.gaps,
        },
        "script": {
            "original": [{"id": f.id, "text": f.text} for f in original],
            "corrected": [{"id": f.id, "text": f.text} for f in corrected],
        },
        "visual_plan": visual,
        "stats": {
            "fragments": len(original),
            "claims_checked": len(checks),
            "verdicts": verdicts,
            "problems": sum(c["verdict"] in PROBLEM_VERDICTS for c in checks),
            "critical": sum(c["severity"] == "critical" for c in checks),
            "fixes_applied": sum(c["fix_applied"] for c in checks),
            "fixes_not_applied": sum(
                bool(c.get("original_text")) and c["verdict"] != "confirmed" and not c["fix_applied"]
                for c in checks
            ),
            "visual_items": len(visual["items"]) if visual else 0,
            "links_not_seen_in_research": unverified_urls,
            "factcheck_pages_fetched": sum(s.fetched for s in fc_research.sources.values()),
            "visual_pages_fetched": sum(s.fetched for s in vis_research.sources.values()) if vis_research else 0,
        },
    }
