"""Офлайн-тесты Research & Story Architect: API подменяется фейковым клиентом."""

import json
import tempfile
import unittest
from types import SimpleNamespace as NS

from fact_agent.agent import AgentError
from story_agent.agent import StoryArchitect, StoryConfig, load_dossier
from story_agent.models import (
    AlternativeOrder, Block, Character, Conflict, Contradiction, FilmArchitecture, Person,
    ResearchDossier, Reveal, SourcedFact, Stake, StoryCandidate, TurningPoint,
)
from story_agent.report import to_markdown


def msg(content, stop_reason, parsed=None):
    return NS(content=content, stop_reason=stop_reason, stop_details=None, parsed_output=parsed)


SEARCH_USE = NS(type="server_tool_use", name="web_search", input={"query": "Дятлов архив уголовного дела"})
SEARCH_RES = NS(type="web_search_tool_result", content=[NS(url="https://archive.example.ru/case/1", title="Дело")])
FETCH_RES = NS(type="web_fetch_tool_result", content=NS(type="web_fetch_result", url="https://archive.example.ru/case/1"))


class FakeStream:
    def __init__(self, message):
        self.message = message

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def __iter__(self):
        for b in self.message.content:
            yield NS(type="content_block_stop", content_block=b)

    def get_final_message(self):
        return self.message


class FakeMessages:
    def __init__(self, stream_msgs, dossier):
        self.stream_msgs = list(stream_msgs)
        self.dossier = dossier
        self.stream_calls = []
        self.parse_calls = []

    def stream(self, **kw):
        self.stream_calls.append(kw)
        return FakeStream(self.stream_msgs.pop(0))

    def parse(self, **kw):
        self.parse_calls.append(kw)
        return NS(parsed_output=self.dossier, stop_reason="end_turn", stop_details=None)


def fake_client(stream_msgs, dossier):
    m = FakeMessages(stream_msgs, dossier)
    return NS(beta=NS(messages=m)), m


DOSSIER = ResearchDossier(
    topic="Тема",
    summary="Кратко.",
    facts=[
        SourcedFact(id="F1", statement="Документ найден", quote="цитата", source_url="https://archive.example.ru/case/1/",
                    source_title="Дело", source_type="archive_document", source_language="ru",
                    published="1959", event_date="1959-02", confidence="high", corroborating_urls=[]),
        SourcedFact(id="F2", statement="Paper says", quote="quote", source_url="https://made.up/x",
                    source_title="X", source_type="scientific_paper", source_language="en",
                    published=None, event_date=None, confidence="medium", corroborating_urls=[]),
    ],
    people=[Person(name="Иван", role="свидетель", fact_ids=["F1"])],
    disputes=[],
    story_candidates=[StoryCandidate(
        id="S1", title="История", logline="Лог", protagonists=["Иван"], why_compelling="…",
        built_in_conflict="…", fact_ids=["F1"], evidence_strength="high", dramatic_potential="high",
        weaknesses="нет")],
    gaps=["нет протоколов"],
)


def make_arch(block_fact="F1", reveal_block=2):
    return FilmArchitecture(
        working_title="Фильм", chosen_story_id="S1", why_this_story="…", logline="…",
        central_dramatic_question="Что случилось?", answer_in_finale="…", theme="…",
        characters=[Character(name="Иван", function="протагонист", want="…", need="…", fact_ids=["F1"])],
        conflicts=[Conflict(kind="person_vs_institution", sides=["Иван", "следствие"], description="…", fact_ids=["F1"])],
        contradictions=[Contradiction(description="…", dramatic_use="…", fact_ids=["F2"])],
        turning_points=[TurningPoint(description="…", what_changes="…", fact_ids=["F1"])],
        stakes=[Stake(level="historical_truth", description="…")],
        structure_model="расследование", structure_rationale="…",
        blocks=[
            Block(number=1, title="Пролог", act="I", est_minutes=5, purpose="…", content="…", fact_ids=[block_fact],
                  question_raised="?", question_answered=None, emotional_beat="тревога", materials=["архив"], transition="…"),
            Block(number=2, title="Поворот", act="II", est_minutes=10, purpose="…", content="…", fact_ids=["F2"],
                  question_raised="?", question_answered="?", emotional_beat="шок", materials=["интервью"], transition="…"),
        ],
        reveal_map=[Reveal(information="Тайна", fact_ids=["F1"], planted_in_block=1, revealed_in_block=reveal_block,
                           technique="setup_payoff", why_here="…")],
        order_rationale="…", alternative_orders=[AlternativeOrder(description="хроника", why_rejected="скучно")],
        opening_hook="…", ending="…", factual_risks=["проверить F2"],
    )


class StoryTests(unittest.TestCase):
    def run_agent(self, arch):
        research = msg([SEARCH_USE, SEARCH_RES, FETCH_RES, NS(type="text", text="FACT: …\nSTORIES: …")], "end_turn")
        design = msg([], "end_turn", parsed=arch)
        client, m = fake_client([research, design], DOSSIER)
        cfg = StoryConfig(verbose=False, runtime_minutes=15, film_format="серия", architect_effort="max")
        return StoryArchitect(cfg, client=client).run("Тема"), m

    def test_full_run(self):
        data, m = self.run_agent(make_arch())
        # этап 1 — свои промпты, общий цикл поиска
        self.assertIn("archives", m.stream_calls[0]["system"])
        self.assertIn("серия", m.stream_calls[0]["messages"][0]["content"])
        # этап 3 — стрим со структурированным выводом и нужной глубиной
        self.assertIs(m.stream_calls[1]["output_format"], FilmArchitecture)
        self.assertEqual(m.stream_calls[1]["output_config"], {"effort": "max"})
        self.assertEqual(m.stream_calls[1]["fallbacks"], "default")
        self.assertIn('"F1"', m.stream_calls[1]["messages"][0]["content"])

        f1, f2 = data["dossier"]["facts"]
        self.assertTrue(f1["url_seen_in_research"] and f1["page_fetched"])
        self.assertFalse(f2["url_seen_in_research"])
        st = data["stats"]
        self.assertEqual(st["planned_minutes"], 15)
        self.assertEqual(st["facts_used_in_film"], 2)
        self.assertEqual(st["checks"]["unknown_fact_ids"], [])
        self.assertTrue(st["checks"]["chosen_story_in_dossier"])

        md = to_markdown(data)
        for part in ("Центральный драматургический вопрос", "Карта раскрытия информации",
                     "Почему именно такой порядок", "Истории внутри темы", "⚠ URL не встречался"):
            self.assertIn(part, md)
        self.assertNotIn("Автопроверка", md)

    def test_checks_flag_bad_refs(self):
        data, _ = self.run_agent(make_arch(block_fact="F99", reveal_block=7))
        checks = data["stats"]["checks"]
        self.assertEqual(checks["unknown_fact_ids"], ["F99"])
        self.assertEqual(checks["reveals_with_bad_block"], ["Тайна"])
        self.assertIn("Автопроверка", to_markdown(data))

    def test_from_dossier_roundtrip(self):
        data, _ = self.run_agent(make_arch())
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False)
        dossier = load_dossier(fh.name)
        self.assertEqual(dossier.facts[0].id, "F1")

        client, m = fake_client([msg([], "end_turn", parsed=make_arch())], dossier)
        out = StoryArchitect(StoryConfig(verbose=False), client=client).run_from_dossier(dossier)
        self.assertEqual(len(m.stream_calls), 1)  # без повторного поиска
        self.assertNotIn("sources_seen", out["stats"])
        to_markdown(out)

    def test_refusal_in_design_raises(self):
        research = msg([NS(type="text", text="FACT: …")], "end_turn")
        client, _ = fake_client([research, msg([], "refusal")], DOSSIER)
        with self.assertRaises(AgentError):
            StoryArchitect(StoryConfig(verbose=False), client=client).run("x")


if __name__ == "__main__":
    unittest.main()
