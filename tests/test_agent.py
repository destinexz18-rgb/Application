"""Офлайн-тесты: модель подменена заглушкой, API-ключ не нужен.

Запуск: python -m unittest discover tests
"""

import unittest
from types import SimpleNamespace

from retention_agent import RetentionAgent, VideoBrief, check_plan, to_markdown
from retention_agent.__main__ import read_facts
from retention_agent.schemas import (
    Beat, Critique, FactAnalysis, FactsReport, OpenLoop, RetentionDevice, VideoPlan,
)

FACTS = ["Факт А", "Факт Б зависит от А", "Факт В — шок", "Слабый факт Г"]


def analysis():
    mk = lambda i, role, deps=(): FactAnalysis(
        id=i, fact=FACTS[i - 1], surprise=5, emotional_charge=5, stakes=5, clarity=5,
        depends_on=list(deps), role=role, emotion="удивление", reasoning="-",
    )
    return FactsReport(
        central_question="Почему?", core_conflict="X против Y", stakes="всё",
        best_hook_candidates=[3], best_payoff_candidates=[2],
        facts=[mk(1, "context"), mk(2, "payoff", [1]), mk(3, "hook"), mk(4, "cut")],
        missing_pieces=[],
    )


def beat(order, start, end, facts, tension=5):
    return Beat(
        order=order, name=f"Блок {order}", start_sec=start, end_sec=end, purpose="-",
        fact_ids=facts, narration_draft="-",
        devices=[RetentionDevice(type="open_loop", line="Но почему?")],
        tension=tension, visual_idea="-", exit_hook="-",
    )


def plan(beats, loops=(), cut=(4,)):
    return VideoPlan(
        working_title="Т", title_options=["Т"], thumbnail_idea="-", logline="-",
        story_structure="in medias res", first_30_seconds="-", beats=beats,
        open_loops=list(loops), cut_fact_ids=list(cut), ending="-",
    )


GOOD = plan(
    [beat(1, 0, 20, [3], 7), beat(2, 20, 60, [1], 6), beat(3, 60, 120, [2], 9)],
    loops=[OpenLoop(question="Почему?", opened_in_beat=1, closed_in_beat=3)],
)
BAD = plan([beat(1, 0, 45, [2], 7), beat(2, 50, 120, [1, 9], 6)], cut=())


class FakeClient:
    """Отвечает заранее заданными объектами в порядке вызовов."""

    def __init__(self, outputs):
        self.outputs = list(outputs)
        self.calls = []
        self.beta = SimpleNamespace(messages=SimpleNamespace(stream=self._stream))

    def _stream(self, **kw):
        self.calls.append(kw)
        out = self.outputs.pop(0)
        assert isinstance(out, kw["output_format"]), (type(out), kw["output_format"])
        msg = SimpleNamespace(stop_reason="end_turn", stop_details=None, parsed_output=out)
        return _Ctx(SimpleNamespace(get_final_message=lambda: msg))


class _Ctx:
    def __init__(self, value):
        self.value = value

    def __enter__(self):
        return self.value

    def __exit__(self, *exc):
        return False


BRIEF = VideoBrief(topic="Тест", facts=FACTS, duration_sec=120)


class CheckPlanTest(unittest.TestCase):
    def test_good_plan_has_no_issues(self):
        self.assertEqual(check_plan(GOOD, analysis(), BRIEF), [])

    def test_bad_plan_issues(self):
        problems = " | ".join(i.problem for i in check_plan(BAD, analysis(), BRIEF))
        self.assertIn("Хук длится 45", problems)
        self.assertIn("Разрыв/наложение", problems)
        self.assertIn("несуществующий факт #9", problems)
        self.assertIn("#2 идёт раньше факта #1", problems)
        self.assertIn("не использованы", problems)


class AgentLoopTest(unittest.TestCase):
    def test_revises_until_good(self):
        weak = Critique(predicted_drop_points=["2:00"], issues=[], score=5, verdict="слабо")
        strong = Critique(predicted_drop_points=[], issues=[], score=9, verdict="ок")
        client = FakeClient([analysis(), BAD, weak, GOOD, strong])
        result = RetentionAgent(client=client, log=lambda *_: None).run(BRIEF)
        self.assertIs(result.plan, GOOD)
        self.assertEqual(len(result.critiques), 2)
        self.assertEqual(len(client.calls), 5)
        self.assertEqual(client.calls[0]["model"], "claude-opus-5-5")
        self.assertEqual(client.calls[0]["output_config"], {"effort": "high"})
        # Формальные ошибки из check_plan попали в замечания перед доработкой
        self.assertTrue(any("Хук длится" in i.problem for i in result.critiques[0].issues))
        md = to_markdown(BRIEF, result)
        self.assertIn("## Кривая напряжения", md)
        self.assertIn("Оценка редактора: 9/10", md)

    def test_stops_after_max_revisions(self):
        weak = Critique(predicted_drop_points=[], issues=[], score=4, verdict="-")
        client = FakeClient([analysis(), GOOD, weak, GOOD, weak])
        result = RetentionAgent(client=client, max_revisions=1, log=lambda *_: None).run(BRIEF)
        self.assertEqual(len(result.critiques), 2)


class ReadFactsTest(unittest.TestCase):
    def test_parsing(self):
        import tempfile, os
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write("# коммент\n1. Первый\n- Второй\n\n3) Третий\n2024 год стал рекордным\n")
        try:
            self.assertEqual(read_facts(f.name), ["Первый", "Второй", "Третий", "2024 год стал рекордным"])
        finally:
            os.unlink(f.name)


if __name__ == "__main__":
    unittest.main()
