"""Офлайн-тесты Fact-checker & Visual Researcher: API подменяется фейковым клиентом."""

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest import mock

from script_checker.agent import CheckerConfig, ScriptChecker, apply_fixes, split_script
from script_checker.models import ClaimCheck, FactCheckReport, SourceRef, VisualItem, VisualPlan
from script_checker.report import corrected_script_text, to_markdown

SCRIPT = """Фильм о Луи Пастере.

В 1885 году Пастер впервые применил вакцину против бешенства, спасши Жозефа Майстера.

Антибиотики лечат любые вирусные инфекции.
"""


def msg(content, stop_reason="end_turn"):
    return NS(content=content, stop_reason=stop_reason, stop_details=None)


def search(url, title):
    return NS(type="web_search_tool_result", content=[NS(url=url, title=title)])


def fetch(url):
    return NS(type="web_fetch_tool_result", content=NS(type="web_fetch_result", url=url))


def text(t):
    return NS(type="text", text=t)


class FakeStream:
    def __init__(self, message):
        self.message = message

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def __iter__(self):
        return iter(())

    def get_final_message(self):
        return self.message


class FakeMessages:
    def __init__(self, stream_msgs, parsed):
        self.stream_msgs = list(stream_msgs)
        self.parsed = parsed  # schema -> object
        self.stream_calls, self.parse_calls = [], []

    def stream(self, **kw):
        self.stream_calls.append(kw)
        return FakeStream(self.stream_msgs.pop(0))

    def parse(self, **kw):
        self.parse_calls.append(kw)
        return NS(parsed_output=self.parsed[kw["output_format"]], stop_reason="end_turn", stop_details=None)


FC = FactCheckReport(
    summary="Есть одна грубая медицинская ошибка.",
    checks=[
        ClaimCheck(
            fragment_id="F3", claim="Антибиотики лечат любые вирусные инфекции.", category="medical",
            verdict="false", severity="critical", explanation="Антибиотики не действуют на вирусы.",
            original_text="Антибиотики лечат любые вирусные инфекции.",
            suggested_text="Антибиотики действуют на бактерии, но не на вирусы.",
            sources=[SourceRef(url="https://www.who.int/news-room/fact-sheets/detail/antibiotic-resistance",
                               title="WHO", quote="Antibiotics do not work against viruses")],
        ),
        ClaimCheck(
            fragment_id="F2", claim="В 1885 году Пастер применил вакцину", category="historical",
            verdict="confirmed", severity="none", explanation="Подтверждено.",
            original_text=None, suggested_text=None,
            sources=[SourceRef(url="https://example.org/invented", title="X", quote=None)],
        ),
        ClaimCheck(
            fragment_id="F2", claim="впервые", category="historical", verdict="needs_context",
            severity="minor", explanation="Первое применение на человеке.",
            original_text="фраза, которой нет", suggested_text="что-то", sources=[],
        ),
    ],
    gaps=["нет"],
)

VP = VisualPlan(
    concept="Архив + анимация.",
    items=[
        VisualItem(fragment_id="F2", kind="archival_photo", description="Пастер в лаборатории",
                   source_name="Wellcome Collection", url="https://wellcomecollection.org/works/abc",
                   archive_reference="V0026953", material_date="1885", rights="CC BY",
                   on_screen_text="Луи Пастер, 1885", production_brief=None, priority="must"),
        VisualItem(fragment_id="F3", kind="animation", description="Бактерия vs вирус",
                   source_name=None, url=None, archive_reference=None, material_date=None,
                   rights="собственное производство", on_screen_text=None,
                   production_brief="Сравнить размеры и мишени антибиотиков", priority="must"),
    ],
    archives_to_contact=["Institut Pasteur — фотоархив"],
    risks=["права на снимки"],
)


def make_client():
    msgs = [
        msg([search("https://www.who.int/news-room/fact-sheets/detail/antibiotic-resistance", "WHO"),
             text("CLAIM: ...")], "pause_turn"),
        msg([fetch("https://who.int/news-room/fact-sheets/detail/antibiotic-resistance/"), text(" more")]),
        msg([fetch("https://wellcomecollection.org/works/abc"), text("FRAGMENT: F2 ...")]),
    ]
    m = FakeMessages(msgs, {FactCheckReport: FC, VisualPlan: VP})
    return NS(beta=NS(messages=m)), m


class Tests(unittest.TestCase):
    def test_split(self):
        frags = split_script(SCRIPT)
        self.assertEqual([f.id for f in frags], ["F1", "F2", "F3"])

    def test_apply_fixes(self):
        frags = split_script(SCRIPT)
        checks = [c.model_dump() for c in FC.checks]
        fixed = apply_fixes(frags, checks)
        self.assertIn("не на вирусы", fixed[2].text)
        self.assertEqual(frags[2].text, "Антибиотики лечат любые вирусные инфекции.")  # оригинал не тронут
        self.assertEqual([c["fix_applied"] for c in checks], [True, False, False])

    def test_full_run(self):
        client, m = make_client()
        data = ScriptChecker(CheckerConfig(verbose=False), client=client).run(SCRIPT, "Пастер")

        self.assertEqual(len(m.stream_calls), 3)
        self.assertEqual(len(m.parse_calls), 2)
        self.assertEqual(m.stream_calls[0]["fallbacks"], "default")
        # визуальный этап получает исправленный сценарий с пометкой ⚠
        vis_prompt = m.stream_calls[2]["messages"][0]["content"]
        self.assertIn("[F3] ⚠ Антибиотики действуют на бактерии", vis_prompt)

        st = data["stats"]
        self.assertEqual(st["claims_checked"], 3)
        self.assertEqual(st["critical"], 1)
        self.assertEqual(st["fixes_applied"], 1)
        self.assertEqual(st["fixes_not_applied"], 1)
        self.assertEqual(st["links_not_seen_in_research"], 1)  # example.org/invented

        who = data["fact_check"]["checks"][0]["sources"][0]
        self.assertTrue(who["url_seen_in_research"] and who["page_fetched"])
        items = data["visual_plan"]["items"]
        self.assertTrue(items[0]["page_fetched"])
        self.assertIsNone(items[1]["url_seen_in_research"])

        md = to_markdown(data)
        for s in ("## 1. Фактчек", "❌ ложно", "## 2. Проверенный сценарий", "[F3] ✏️",
                  "## 3. Монтажный визуальный план", "Wellcome Collection", "ТЗ (✨ анимация)",
                  "не внесено"):
            self.assertIn(s, md)
        self.assertIn("не на вирусы", corrected_script_text(data))

    def test_skip_visuals(self):
        client, m = make_client()
        m.stream_msgs = m.stream_msgs[:2]
        data = ScriptChecker(CheckerConfig(verbose=False, skip_visuals=True), client=client).run(SCRIPT)
        self.assertIsNone(data["visual_plan"])
        self.assertNotIn("## 3.", to_markdown(data))

    def test_cli_writes_files(self):
        from script_checker.__main__ import main

        client, _ = make_client()
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "film.txt"
            path.write_text(SCRIPT, encoding="utf-8")
            with mock.patch("script_checker.agent.anthropic.Anthropic", return_value=client):
                self.assertEqual(main([str(path), "-q"]), 0)
            self.assertTrue((Path(d) / "film_checked.md").exists())
            self.assertTrue((Path(d) / "film_checked_script.txt").exists())
            data = json.loads((Path(d) / "film_checked.json").read_text(encoding="utf-8"))
            self.assertEqual(data["stats"]["fragments"], 3)


if __name__ == "__main__":
    unittest.main()
