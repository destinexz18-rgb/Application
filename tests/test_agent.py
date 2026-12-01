"""Офлайн-тесты: API подменяется фейковым клиентом, сеть и ключ не нужны."""

import unittest
from types import SimpleNamespace as NS

from fact_agent.agent import AgentConfig, FactAgent, collect_sources, normalize_url
from fact_agent.models import Fact, FactReport
from fact_agent.report import to_markdown


def msg(content, stop_reason):
    return NS(content=content, stop_reason=stop_reason, stop_details=None)


SEARCH_USE = NS(type="server_tool_use", name="web_search", input={"query": "население Москвы 2025"})
SEARCH_RES = NS(type="web_search_tool_result", content=[
    NS(url="https://www.rosstat.gov.ru/folder/12781/", title="Росстат"),
    NS(url="https://en.wikipedia.org/wiki/Moscow", title="Moscow"),
])
FETCH_RES = NS(type="web_fetch_tool_result", content=NS(type="web_fetch_result", url="https://rosstat.gov.ru/folder/12781"))
SEARCH_ERR = NS(type="web_search_tool_result", content=NS(type="web_search_tool_result_error", error_code="max_uses_exceeded"))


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
    def __init__(self, stream_msgs, report):
        self.stream_msgs = list(stream_msgs)
        self.report = report
        self.stream_calls = []

    def stream(self, **kw):
        self.stream_calls.append(kw)
        return FakeStream(self.stream_msgs.pop(0))

    def parse(self, **kw):
        self.parse_kwargs = kw
        return NS(parsed_output=self.report, stop_reason="end_turn", stop_details=None)


def fake_client(stream_msgs, report):
    m = FakeMessages(stream_msgs, report)
    return NS(beta=NS(messages=m)), m


REPORT = FactReport(
    topic="Москва",
    summary="Кратко.",
    facts=[
        Fact(statement="Факт 1", quote="цитата", source_url="https://rosstat.gov.ru/folder/12781/",
             source_title="Росстат", source_language="ru", published="2025", confidence="high",
             corroborating_urls=[]),
        Fact(statement="Fact 2", quote="quote", source_url="https://example.com/made-up",
             source_title="X", source_language="en", published=None, confidence="low",
             corroborating_urls=["https://en.wikipedia.org/wiki/Moscow"]),
    ],
    contradictions=[],
    gaps=["нет данных за 2026"],
)


class Tests(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(normalize_url("https://www.Site.ru/a/#x"), normalize_url("https://site.ru/a"))

    def test_collect_sources_handles_errors(self):
        sources, queries = {}, []
        collect_sources([SEARCH_USE, SEARCH_RES, FETCH_RES, SEARCH_ERR], sources, queries)
        self.assertEqual(queries, ["население Москвы 2025"])
        self.assertEqual(len(sources), 2)
        self.assertTrue(sources[normalize_url("https://rosstat.gov.ru/folder/12781")].fetched)

    def test_run_with_pause_turn(self):
        first = msg([SEARCH_USE, SEARCH_RES, NS(type="text", text="FACT: часть 1\n")], "pause_turn")
        second = msg([FETCH_RES, NS(type="text", text="FACT: часть 2")], "end_turn")
        client, m = fake_client([first, second], REPORT)
        agent = FactAgent(AgentConfig(verbose=False), client=client)
        data = agent.run("Москва")

        self.assertEqual(len(m.stream_calls), 2)
        # продолжение: история = user + один склеенный assistant-ход
        cont = m.stream_calls[1]["messages"]
        self.assertEqual([x["role"] for x in cont], ["user", "assistant"])
        self.assertEqual(m.stream_calls[0]["fallbacks"], "default")
        self.assertIn("часть 1", m.parse_kwargs["messages"][0]["content"])
        self.assertIn("часть 2", m.parse_kwargs["messages"][0]["content"])

        f1, f2 = data["facts"]
        self.assertTrue(f1["url_seen_in_research"] and f1["page_fetched"])
        self.assertFalse(f2["url_seen_in_research"])
        self.assertEqual(data["stats"]["facts_by_language"], {"ru": 1, "en": 1})
        md = to_markdown(data)
        self.assertIn("⚠ URL не встречался", md)
        self.assertIn("## Пробелы", md)

    def test_refusal_raises(self):
        from fact_agent.agent import AgentError
        client, _ = fake_client([msg([], "refusal")], REPORT)
        with self.assertRaises(AgentError):
            FactAgent(AgentConfig(verbose=False), client=client).run("x")

    def test_domain_filters(self):
        agent = FactAgent(AgentConfig(blocked_domains=["pinterest.com"]), client=NS())
        self.assertTrue(all(t["blocked_domains"] == ["pinterest.com"] for t in agent._tools()))


if __name__ == "__main__":
    unittest.main()
