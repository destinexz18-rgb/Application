"""Офлайн-тесты конвейера: агенты подменяются, проверяется передача данных между этапами."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from film_pipeline import FilmPipeline, PipelineConfig
from film_pipeline.pipeline import facts_from_story, script_for_checker, structure_from_story
from script_checker.agent import split_script
from story_agent.agent import build_output
from tests.test_story_agent import DOSSIER, make_arch

STORY = build_output(DOSSIER, make_arch(), None)

SCRIPT = """## Блок 1. Пролог (≈ 05:00)

**[ВИЗУАЛ]** Архивные папки.

**[ЗК]** В 1959 году нашли документ.

## Блок 2. Поворот (≈ 10:00)

**[ЗК]** Но статья говорит иное.
"""

CHECKED = {
    "topic": "Тема",
    "fact_check": {"summary": "ok", "checks": [], "gaps": []},
    "script": {"original": [{"id": "F1", "text": "x"}], "corrected": [{"id": "F1", "text": "x"}]},
    "visual_plan": None,
    "stats": {"fragments": 1, "claims_checked": 0, "verdicts": {}, "problems": 0, "critical": 0,
              "fixes_applied": 0, "fixes_not_applied": 0, "visual_items": 0, "links_not_seen_in_research": 0},
}


class HelperTests(unittest.TestCase):
    def test_structure_has_architecture_but_not_dossier(self):
        s = structure_from_story(STORY)
        self.assertIn("## Архитектура фильма", s)
        self.assertIn("Пролог", s)
        self.assertNotIn("## Фактическая база", s)

    def test_facts_keep_original_ids(self):
        f = facts_from_story(STORY).splitlines()
        self.assertTrue(f[0].startswith("F1. Документ найден (1959-02)"))
        self.assertTrue(f[1].startswith("F2. Paper says"))

    def test_headings_glued_to_next_paragraph(self):
        frags = split_script(script_for_checker(SCRIPT))
        # заголовок + ВИЗУАЛ, ЗК, заголовок + ЗК
        self.assertEqual(len(frags), 3)
        self.assertTrue(frags[0].text.startswith("## Блок 1"))
        self.assertIn("[ВИЗУАЛ]", frags[0].text)
        self.assertTrue(frags[2].text.startswith("## Блок 2"))
        self.assertIn("[ЗК]", frags[2].text)


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "film"
        self.config = PipelineConfig(out_dir=self.out, verbose=False, brief="YouTube", audience="25–45")

    def tearDown(self):
        self.tmp.cleanup()

    def test_full_run_passes_data_between_stages(self):
        with mock.patch("film_pipeline.pipeline.StoryArchitect") as SA, \
             mock.patch("film_pipeline.pipeline.ScriptAgent") as SC, \
             mock.patch("film_pipeline.pipeline.ScriptChecker") as CH, \
             mock.patch("film_pipeline.pipeline.script_markdown", return_value="review"):
            SA.return_value.run.return_value = STORY
            SC.return_value.run.return_value = {"script": SCRIPT}
            CH.return_value.run.return_value = CHECKED
            FilmPipeline(self.config).run("Тема")

        kw = SC.return_value.run.call_args.kwargs
        self.assertIn("Пролог", kw["structure"])
        self.assertIn("F2. Paper says", kw["facts"])
        self.assertIn("Аудитория: 25–45", kw["brief"])
        self.assertEqual(SC.call_args.args[0].minutes, 15)  # хронометраж из архитектуры

        script_arg, topic_arg, _ = CH.return_value.run.call_args.args
        self.assertEqual(topic_arg, "Тема")
        self.assertTrue(script_arg.startswith("## Блок 1. Пролог (≈ 05:00)\n**[ВИЗУАЛ]**"))

        for name in ("1_story.json", "1_story.md", "2_script.script.md", "2_script.review.md",
                     "2_script.json", "3_checked.json", "3_checked.md", "3_checked_script.txt"):
            self.assertTrue((self.out / name).exists(), name)

    def test_resume_from_check_uses_saved_files(self):
        self.out.mkdir(parents=True)
        (self.out / "1_story.json").write_text(json.dumps(STORY, ensure_ascii=False), encoding="utf-8")
        (self.out / "2_script.script.md").write_text(SCRIPT, encoding="utf-8")
        with mock.patch("film_pipeline.pipeline.StoryArchitect") as SA, \
             mock.patch("film_pipeline.pipeline.ScriptAgent") as SC, \
             mock.patch("film_pipeline.pipeline.ScriptChecker") as CH:
            CH.return_value.run.return_value = CHECKED
            FilmPipeline(self.config).run(start="check")
        SA.assert_not_called()
        SC.assert_not_called()
        self.assertEqual(CH.return_value.run.call_args.args[1], "Тема")

    def test_story_stage_requires_topic(self):
        with self.assertRaises(ValueError):
            FilmPipeline(self.config).run("")


if __name__ == "__main__":
    unittest.main()
