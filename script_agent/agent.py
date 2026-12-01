"""Сценарист + редактор драматургии документального фильма.

Цикл работы:
1. Черновик: полный сценарий по утверждённой структуре (или берётся готовый сценарий).
2. Разбор: редактор оценивает сценарий как единое повествование (StoryReview):
   удержание по блокам, начало/середина/кульминация/финал, повторы, плато, переходы.
3. Правка: исправляются найденные проблемы. Правки, которые меняют архитектуру
   (добавить/убрать/переставить блоки), без согласования не вносятся — они уходят
   в список «на обсуждение» или утверждаются пользователем в интерактивном режиме.
Шаги 2–3 повторяются, пока остаются существенные проблемы или не исчерпан лимит раундов;
финальная версия всегда проходит ещё один разбор для отчёта.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from typing import Callable, List, Optional

import anthropic

from .models import Issue, StoryReview
from .prompts import (
    BASE_SYSTEM,
    DRAFT_USER,
    FACTS_RULE_WITH,
    FACTS_RULE_WITHOUT,
    LABELS,
    REVIEW_USER,
    REVISE_USER,
    WORDS_PER_MINUTE,
)

DEFAULT_MODEL = "claude-opus-5-5"
FALLBACK_BETA = "server-side-fallback-2026-07-01"

# Получает предложения, меняющие архитектуру; возвращает id тех, что пользователь утвердил.
ApproveFn = Callable[[List[Issue]], List[str]]


class AgentError(RuntimeError):
    pass


@dataclass
class ScriptConfig:
    model: str = DEFAULT_MODEL
    minutes: int = 20
    max_rounds: int = 2           # сколько раз максимум «разбор → правка»
    min_severity: str = "medium"  # править проблемы этой важности и выше
    effort: str = "high"
    lang: str = "ru"
    verbose: bool = True


SEVERITY_RANK = {"low": 0, "medium": 1, "high": 2}


def format_facts(raw: str) -> str:
    """Принимает JSON от fact_agent (берёт факты с источниками) или произвольный текст."""
    raw = (raw or "").strip()
    if not raw:
        return ""
    try:
        data = json.loads(raw)
    except ValueError:
        return raw
    facts = data.get("facts") if isinstance(data, dict) else None
    if not isinstance(facts, list):
        return raw
    lines = []
    for i, f in enumerate(facts, 1):
        if not isinstance(f, dict):
            continue
        line = f"F{i}. {f.get('statement', '').strip()}"
        if f.get("published"):
            line += f" ({f['published']})"
        if f.get("source_url"):
            line += f" — {f['source_url']}"
        if f.get("confidence") == "low" or f.get("url_seen_in_research") is False:
            line += " [low confidence]"
        lines.append(line)
    return "\n".join(lines)


_NARRATION = re.compile(
    r"\*\*\[(?:ЗК|VO)[^\]]*\]\*\*(.*?)(?=\*\*\[|^#|\Z)", re.DOTALL | re.MULTILINE
)


def narration_words(script: str) -> int:
    """Число слов закадрового текста (по меткам [ЗК] / [VO])."""
    return sum(len(re.findall(r"\w+", m)) for m in _NARRATION.findall(script))


def split_revision(text: str) -> tuple:
    """Разбирает ответ правки на сценарий и список изменений."""
    script_m = re.search(r"<script>\s*(.*?)\s*</script>", text, re.DOTALL)
    changes_m = re.search(r"<changes>\s*(.*?)\s*</changes>", text, re.DOTALL)
    script = script_m.group(1) if script_m else text.strip()
    changes = []
    if changes_m:
        changes = [ln.strip().lstrip("-•* ").strip() for ln in changes_m.group(1).splitlines()]
        changes = [c for c in changes if c]
    return script, changes


def issues_text(issues: List[Issue]) -> str:
    if not issues:
        return "(none)"
    return "\n".join(
        f"{i.id} [{i.type}, {i.severity}] {i.location}: «{i.excerpt}» — {i.problem} → {i.fix}"
        for i in issues
    )


class ScriptAgent:
    def __init__(self, config: ScriptConfig, client: Optional[anthropic.Anthropic] = None):
        if config.lang not in LABELS:
            raise AgentError(f"Неизвестный язык: {config.lang}")
        self.config = config
        self.client = client or anthropic.Anthropic()
        self._system: list = []

    # ---------- общие параметры ----------

    def _log(self, msg: str) -> None:
        if self.config.verbose:
            print(msg, file=sys.stderr, flush=True)

    @property
    def labels(self) -> dict:
        return LABELS[self.config.lang]

    @property
    def target_words(self) -> int:
        return self.config.minutes * WORDS_PER_MINUTE[self.config.lang]

    def _common(self) -> dict:
        # Серверный fallback: при отказе классификатора API сам повторит запрос на подходящей модели.
        return {
            "model": self.config.model,
            "betas": [FALLBACK_BETA],
            "fallbacks": "default",
            "system": self._system,
            "thinking": {"type": "adaptive"},
            "output_config": {"effort": self.config.effort},
        }

    def _set_context(self, structure: str, facts: str, brief: str) -> None:
        lb = self.labels
        rule = (FACTS_RULE_WITH if facts else FACTS_RULE_WITHOUT).format(verify=lb["verify"])
        text = BASE_SYSTEM.format(
            facts_rule=rule,
            structure=structure.strip(),
            facts=facts or "(none provided)",
            brief=brief.strip() or "(none)",
            **lb,
        )
        # Контекст одинаков для всех этапов — кэшируем его.
        self._system = [{"type": "text", "text": text, "cache_control": {"type": "ephemeral"}}]

    @staticmethod
    def _check_stop(message, stage: str) -> None:
        if message.stop_reason == "refusal":
            cat = getattr(getattr(message, "stop_details", None), "category", None)
            raise AgentError(f"{stage}: модель отказалась выполнять запрос (категория: {cat})")

    def _write(self, user: str, stage: str) -> str:
        """Длинный текстовый ответ (черновик, правка) — через стриминг."""
        with self.client.beta.messages.stream(
            **self._common(),
            max_tokens=64000,
            messages=[{"role": "user", "content": user}],
        ) as stream:
            message = stream.get_final_message()
        self._check_stop(message, stage)
        if message.stop_reason == "max_tokens":
            self._log(f"  ⚠ {stage}: ответ обрезан по max_tokens")
        text = "".join(b.text for b in message.content if b.type == "text").strip()
        if not text:
            raise AgentError(f"{stage}: пустой ответ")
        return text

    # ---------- этапы ----------

    def draft(self) -> str:
        user = DRAFT_USER.format(minutes=self.config.minutes, words=self.target_words, vo=self.labels["vo"])
        return self._write(user, "Черновик")

    def review(self, script: str) -> StoryReview:
        response = self.client.beta.messages.parse(
            **self._common(),
            max_tokens=16000,
            messages=[{
                "role": "user",
                "content": REVIEW_USER.format(script=script, lang_name=self.labels["lang_name"]),
            }],
            output_format=StoryReview,
        )
        self._check_stop(response, "Разбор")
        review = response.parsed_output
        if review is None:
            raise AgentError(f"Не удалось разобрать структурированный ответ (stop_reason={response.stop_reason})")
        return review

    def revise(self, script: str, fix: List[Issue], hold: List[Issue], drift: List[str]) -> tuple:
        user = REVISE_USER.format(
            fix=issues_text(fix),
            do_not_apply=issues_text(hold),
            drift="\n".join(f"- {d}" for d in drift) or "(none)",
            script=script,
            words=self.target_words,
            verify=self.labels["verify"],
        )
        return split_revision(self._write(user, "Правка"))

    # ---------- полный прогон ----------

    def run(
        self,
        structure: str,
        facts: str = "",
        brief: str = "",
        script: Optional[str] = None,
        approve: Optional[ApproveFn] = None,
    ) -> dict:
        cfg = self.config
        if not structure.strip():
            raise AgentError("Нужна утверждённая структура")
        self._set_context(structure, format_facts(facts), brief)

        given = bool(script)
        if given:
            self._log("▶ Сценарий передан — только редактура")
        else:
            self._log(f"▶ Пишу сценарий (~{cfg.minutes} мин, ~{self.target_words} слов ЗК)")
            script = self.draft()
            self._log(f"  готово: {narration_words(script)} слов закадрового текста")

        versions = [{"stage": "input" if given else "draft", "script": script, "changes": []}]
        rounds = []
        held: dict = {}  # предложения по архитектуре, не утверждённые пользователем
        threshold = SEVERITY_RANK[cfg.min_severity]

        for rnd in range(cfg.max_rounds + 1):
            self._log(f"▶ Драматургический разбор (раунд {rnd + 1})")
            review = self.review(script)
            self._log(
                f"  удержание: {review.overall_retention}/10, проблем: {len(review.issues)}, "
                f"отклонений от структуры: {len(review.architecture_deviations)}"
            )
            arch = [i for i in review.issues if i.changes_architecture]
            # id проблем уникальны только внутри раунда, поэтому утверждение — тоже на раунд.
            approved_ids = set(approve(arch)) if arch and approve and rnd < cfg.max_rounds else set()
            fix = [
                i for i in review.issues
                if SEVERITY_RANK[i.severity] >= threshold
                and (not i.changes_architecture or i.id in approved_ids)
            ]
            hold = [i for i in arch if i.id not in approved_ids]
            for i in hold:
                held.setdefault(i.problem, i)
            rounds.append({"review": review.model_dump(), "fixed": [i.id for i in fix],
                           "held_for_discussion": [i.id for i in hold]})

            if rnd == cfg.max_rounds or (not fix and not review.architecture_deviations):
                break
            self._log(f"▶ Правка: {len(fix)} проблем; на обсуждение отложено: {len(hold)}")
            script, changes = self.revise(script, fix, hold, review.architecture_deviations)
            versions.append({"stage": f"revision_{rnd + 1}", "script": script, "changes": changes})

        final = rounds[-1]["review"]
        words = narration_words(script)
        return {
            "script": script,
            "final_review": final,
            "proposals_for_discussion": [i.model_dump() for i in held.values()],
            "rounds": rounds,
            "versions": versions,
            "stats": {
                "revisions": len(versions) - 1,
                "narration_words": words,
                "target_narration_words": self.target_words,
                "estimated_minutes": round(words / WORDS_PER_MINUTE[cfg.lang], 1),
                "target_minutes": cfg.minutes,
                "unverified_marks": script.count(self.labels["verify"]),
                "retention_by_round": [r["review"]["overall_retention"] for r in rounds],
            },
        }
