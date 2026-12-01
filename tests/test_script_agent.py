"""Офлайн-тесты сценарного агента: API подменяется фейковым клиентом."""

import json
import unittest
from types import SimpleNamespace as NS

from script_agent.agent import (
    AgentError,
    ScriptAgent,
    ScriptConfig,
    format_facts,
    narration_words,
    split_revision,
)
from script_agent.models import ArcAnalysis, Issue, SectionAssessment, StoryReview
from script_agent.report import to_markdown

DRAFT = """# Фильм
## Блок 1. Крючок (≈ 01:00)
**[ВИЗУАЛ]** Пустой цех.
**[ЗК]** В 1986 году здесь работали десять тысяч человек. [ПРОВЕРИТЬ]
## Блок 2. Развязка (≈ 01:00)
**[ЗК]** Сегодня тут тишина.
"""

REVISED = DRAFT.replace("Сегодня тут тишина.", "Сегодня тут слышно, как капает вода.")


def issue(id_, sev="high", arch=False):
    return Issue(id=id_, type="plateau", location="Блок 1", excerpt="десять тысяч", problem=f"проблема {id_}",
                 fix="усилить", severity=sev, changes_architecture=arch)


def review(issues, retention=6, drift=None):
    return StoryReview(
        logline="История завода.", overall_retention=retention, narrative_verdict="Арка есть.",
        arc=ArcAnalysis(opening="ок", middle="плато", climax="слабая", ending="ок"),
        sections=[SectionAssessment(section="Блок 1", arc_part="opening", retention=retention, note="ок")],
        issues=issues, architecture_deviations=drift or [],
    )


def msg(text, stop="end_turn"):
    return NS(content=[NS(type="text", text=text)], stop_reason=stop, stop_details=None)


class FakeStream:
    def __init__(self, m):
        self.m = m

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def get_final_message(self):
        return self.m


class FakeMessages:
    def __init__(self, writes, reviews):
        self.writes, self.reviews = list(writes), list(reviews)
        self.stream_calls, self.parse_calls = [], []

    def stream(self, **kw):
        self.stream_calls.append(kw)
        return FakeStream(self.writes.pop(0))

    def parse(self, **kw):
        self.parse_calls.append(kw)
        return NS(parsed_output=self.reviews.pop(0), stop_reason="end_turn", stop_details=None)


def section(prompt, tag):
    """Содержимое блока <tag>…</tag> в промпте правки."""
    return prompt.split(f"<{tag}>\n")[1].split(f"\n</{tag}>")[0]


def make(writes, reviews, **cfg):
    m = FakeMessages(writes, reviews)
    agent = ScriptAgent(ScriptConfig(verbose=False, **cfg), client=NS(beta=NS(messages=m)))
    return agent, m


class Helpers(unittest.TestCase):
    def test_narration_words(self):
        self.assertEqual(narration_words(DRAFT), 12)

    def test_split_revision(self):
        script, changes = split_revision("<script>\nТекст\n</script>\n<changes>\n- убрал повтор (I1)\n</changes>")
        self.assertEqual(script, "Текст")
        self.assertEqual(changes, ["убрал повтор (I1)"])
        self.assertEqual(split_revision("просто текст"), ("просто текст", []))

    def test_format_facts_from_fact_agent(self):
        data = {"facts": [{"statement": "Завод открыт в 1932.", "source_url": "https://a.ru", "published": "2020",
                           "confidence": "low", "url_seen_in_research": True}]}
        out = format_facts(json.dumps(data, ensure_ascii=False))
        self.assertIn("F1. Завод открыт в 1932. (2020) — https://a.ru [low confidence]", out)
        self.assertEqual(format_facts("свободный текст"), "свободный текст")


class Flow(unittest.TestCase):
    def test_full_cycle_holds_architecture_changes(self):
        r1 = review([issue("I1"), issue("I2", sev="low"), issue("I3", arch=True)], retention=5)
        r2 = review([], retention=8)
        revision = f"<script>\n{REVISED}</script>\n<changes>\n- оживил финал (I1)\n</changes>"
        agent, m = make([msg(DRAFT), msg(revision)], [r1, r2])
        data = agent.run("1. Крючок\n2. Развязка", facts="", brief="для YouTube")

        self.assertEqual(data["script"].strip(), REVISED.strip())
        self.assertEqual(data["rounds"][0]["fixed"], ["I1"])            # low отфильтрован
        self.assertEqual(data["rounds"][0]["held_for_discussion"], ["I3"])
        self.assertEqual([p["id"] for p in data["proposals_for_discussion"]], ["I3"])
        self.assertEqual(data["stats"]["retention_by_round"], [5, 8])
        self.assertEqual(data["stats"]["unverified_marks"], 1)

        revise_prompt = m.stream_calls[1]["messages"][0]["content"]
        self.assertIn("I1", section(revise_prompt, "fix"))
        self.assertNotIn("I3", section(revise_prompt, "fix"))
        self.assertIn("I3", section(revise_prompt, "do_not_apply"))
        # общий контекст одинаков для всех вызовов и кэшируется
        systems = [c["system"] for c in m.stream_calls + m.parse_calls]
        self.assertTrue(all(s == systems[0] for s in systems))
        self.assertEqual(systems[0][0]["cache_control"], {"type": "ephemeral"})
        self.assertIn("1. Крючок", systems[0][0]["text"])
        self.assertEqual(m.parse_calls[0]["fallbacks"], "default")

        md = to_markdown(data)
        self.assertIn("Требует обсуждения", md)
        self.assertIn("оживил финал (I1)", md)

    def test_interactive_approval_applies_architecture_change(self):
        r1 = review([issue("I1", arch=True)])
        agent, m = make([msg("<script>\nНовый\n</script>")], [r1, review([])])
        data = agent.run("структура", script=DRAFT, approve=lambda issues: ["I1"])
        self.assertEqual(len(m.stream_calls), 1)                      # черновик не писался
        self.assertEqual(data["versions"][0]["stage"], "input")
        self.assertIn("I1", section(m.stream_calls[0]["messages"][0]["content"], "fix"))
        self.assertEqual(data["proposals_for_discussion"], [])

    def test_stops_when_nothing_to_fix(self):
        agent, m = make([msg(DRAFT)], [review([issue("I1", sev="low")])])
        data = agent.run("структура")
        self.assertEqual(len(m.parse_calls), 1)
        self.assertEqual(data["stats"]["revisions"], 0)

    def test_round_limit(self):
        revision = "<script>\nv\n</script>"
        agent, m = make([msg(DRAFT), msg(revision)], [review([issue("I1")]), review([issue("I2")])], max_rounds=1)
        data = agent.run("структура")
        self.assertEqual(len(m.parse_calls), 2)
        self.assertEqual(data["stats"]["revisions"], 1)

    def test_refusal_and_empty_structure(self):
        agent, _ = make([msg("", stop="refusal")], [])
        with self.assertRaises(AgentError):
            agent.run("структура")
        with self.assertRaises(AgentError):
            agent.run("   ")


if __name__ == "__main__":
    unittest.main()
