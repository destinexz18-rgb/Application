"""Конвейер: тема → исследование и драматургия → сценарий → фактчек и визуальный план.

Этапы:
  1. story_agent    — досье и архитектура фильма   → <out>/1_story.{json,md}
  2. script_agent   — сценарий и редактура          → <out>/2_script.{script.md,review.md,json}
  3. script_checker — фактчек и визуальная разработка → <out>/3_checked.{md,json}, <out>/3_checked_script.txt

Каждый этап сохраняет свой результат, поэтому конвейер можно продолжить с любого этапа.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional

from script_agent.agent import ScriptAgent, ScriptConfig
from script_agent.report import to_markdown as script_markdown
from script_checker.agent import CheckerConfig, ScriptChecker
from script_checker.report import corrected_script_text, to_markdown as checker_markdown
from story_agent.agent import StoryArchitect, StoryConfig
from story_agent.report import to_markdown as story_markdown

STAGES = ("story", "script", "check")

# Разделы отчёта story_agent, с которых начинается досье: в «структуру» для сценариста они не входят,
# факты передаются отдельно, с исходными id.
_DOSSIER_HEADINGS = ("## Истории внутри темы", "## Фактическая база")


@dataclass
class PipelineConfig:
    out_dir: Path = Path("film")
    lang: str = "ru"
    model: Optional[str] = None
    # этап 1
    runtime_minutes: int = 52
    film_format: str = ""
    audience: str = ""
    effort: str = "high"
    # этап 2
    brief: str = ""
    rounds: int = 2
    min_severity: str = "medium"
    # этап 3
    skip_visuals: bool = False
    instructions: str = ""
    blocked_domains: List[str] = field(default_factory=list)
    verbose: bool = True


def structure_from_story(story: dict) -> str:
    """Драматургия и архитектура фильма из отчёта story_agent, без досье."""
    md = story_markdown(story)
    cut = min((md.find(h) for h in _DOSSIER_HEADINGS if h in md), default=-1)
    return (md[:cut] if cut >= 0 else md).rstrip() + "\n"


def facts_from_story(story: dict) -> str:
    """Факты досье в текстовом виде с исходными id (F1, F2…), на которые ссылается архитектура."""
    lines = []
    for f in story["dossier"].get("facts", []):
        line = f"{f['id']}. {f['statement'].strip()}"
        date = f.get("event_date") or f.get("published")
        if date:
            line += f" ({date})"
        if f.get("source_url"):
            line += f" — {f['source_url']}"
        if f.get("confidence") == "low" or f.get("url_seen_in_research") is False:
            line += " [low confidence]"
        lines.append(line)
    return "\n".join(lines)


def script_for_checker(script: str) -> str:
    """Приклеивает строки-заголовки (## Блок …) к следующему абзацу,
    чтобы фактчекер не делал из них отдельные фрагменты."""
    parts = [p.strip() for p in re.split(r"\n\s*\n", script.replace("\r\n", "\n")) if p.strip()]
    out: List[str] = []
    pending = ""
    for p in parts:
        if re.fullmatch(r"#+ [^\n]*", p):
            pending = f"{pending}\n{p}" if pending else p
            continue
        out.append(f"{pending}\n{p}" if pending else p)
        pending = ""
    if pending:
        out.append(pending)
    return "\n\n".join(out) + "\n"


def _write(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


def _dump(path: Path, data: dict) -> Path:
    return _write(path, json.dumps(data, ensure_ascii=False, indent=2))


class FilmPipeline:
    def __init__(self, config: PipelineConfig, client=None):
        self.config = config
        self.client = client
        config.out_dir.mkdir(parents=True, exist_ok=True)

    def _log(self, msg: str) -> None:
        if self.config.verbose:
            print(msg, file=sys.stderr)

    def _model(self) -> dict:
        return {"model": self.config.model} if self.config.model else {}

    def path(self, name: str) -> Path:
        return self.config.out_dir / name

    # ---------- этапы ----------

    def story(self, topic: str) -> dict:
        c = self.config
        cfg = StoryConfig(
            **self._model(), runtime_minutes=c.runtime_minutes, film_format=c.film_format,
            audience=c.audience, effort=c.effort, architect_effort=c.effort, out_lang=c.lang,
            blocked_domains=c.blocked_domains, verbose=c.verbose,
        )
        data = StoryArchitect(cfg, client=self.client).run(topic, c.instructions)
        _dump(self.path("1_story.json"), data)
        _write(self.path("1_story.md"), story_markdown(data))
        return data

    def script(self, story: dict, approve: Optional[Callable] = None) -> dict:
        c = self.config
        minutes = story.get("stats", {}).get("planned_minutes") or c.runtime_minutes
        cfg = ScriptConfig(
            **self._model(), minutes=minutes, max_rounds=c.rounds, min_severity=c.min_severity,
            effort=c.effort, lang=c.lang, verbose=c.verbose,
        )
        brief = "\n".join(x for x in (
            f"Формат: {c.film_format}" if c.film_format else "",
            f"Аудитория: {c.audience}" if c.audience else "",
            c.brief,
        ) if x)
        data = ScriptAgent(cfg, client=self.client).run(
            structure=structure_from_story(story),
            facts=facts_from_story(story),
            brief=brief,
            approve=approve,
        )
        _write(self.path("2_script.script.md"), data["script"] + "\n")
        _write(self.path("2_script.review.md"), script_markdown(data))
        _dump(self.path("2_script.json"), data)
        return data

    def check(self, script: str, topic: str) -> dict:
        c = self.config
        cfg = CheckerConfig(
            **self._model(), effort=c.effort, out_lang=c.lang, skip_visuals=c.skip_visuals,
            blocked_domains=c.blocked_domains, verbose=c.verbose,
        )
        data = ScriptChecker(cfg, client=self.client).run(script_for_checker(script), topic, c.instructions)
        _dump(self.path("3_checked.json"), data)
        _write(self.path("3_checked.md"), checker_markdown(data))
        _write(self.path("3_checked_script.txt"), corrected_script_text(data))
        return data

    # ---------- полный прогон ----------

    def run(self, topic: str = "", start: str = "story", approve: Optional[Callable] = None) -> dict:
        """Запускает конвейер с этапа start; результаты предыдущих этапов берёт из out_dir."""
        if start not in STAGES:
            raise ValueError(f"неизвестный этап: {start}")
        i = STAGES.index(start)
        result: dict = {}

        if i == 0:
            if not topic:
                raise ValueError("для этапа story нужна тема")
            self._log("━━ Этап 1/3: исследование и драматургия (story_agent)")
            story = self.story(topic)
        elif i == 1:
            story = json.loads(self.path("1_story.json").read_text(encoding="utf-8"))
        else:
            story = None
        if story is not None:
            result["story"] = story
            topic = topic or story["dossier"]["topic"]

        if i <= 1:
            self._log("━━ Этап 2/3: сценарий и драматургическая редактура (script_agent)")
            script = self.script(story, approve)["script"]
            result["script"] = script
        else:
            script = self.path("2_script.script.md").read_text(encoding="utf-8")
            if not topic and self.path("1_story.json").exists():
                topic = json.loads(self.path("1_story.json").read_text(encoding="utf-8"))["dossier"]["topic"]

        self._log("━━ Этап 3/3: фактчек и визуальный план (script_checker)")
        result["check"] = self.check(script, topic)
        self._log(f"Готово. Все файлы в {self.config.out_dir}/")
        return result
