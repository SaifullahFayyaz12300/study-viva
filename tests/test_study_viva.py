import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import study_viva as sv

NOTES = """# Uncertainty

We rarely know everything. Agents must act anyway.

## Sources of uncertainty

Incomplete knowledge is one source. Noise is another.

## Probability basics

2.1 Joint probability
Both things together.
2.2 Marginal probability
One thing alone.
"""

NUMBERED = """1 Introduction
First part body.
1.1 Background
Some background text here.
2 Methods
Method body text.
"""


class TestParse(unittest.TestCase):
    def test_headings_in_source_order(self):
        topics = sv.parse_notes(NOTES)
        titles = [t.title for t in topics]
        self.assertEqual(titles[:3], ["Uncertainty",
                                      "Sources of uncertainty",
                                      "Probability basics"])

    def test_numbered_subtopics_found(self):
        titles = [t.title for t in sv.parse_notes(NOTES)]
        self.assertIn("Joint probability", titles)
        self.assertIn("Marginal probability", titles)

    def test_levels(self):
        topics = sv.parse_notes(NUMBERED)
        self.assertEqual([(t.title, t.level) for t in topics],
                         [("Introduction", 1), ("Background", 2),
                          ("Methods", 1)])

    def test_body_belongs_to_topic_above(self):
        topics = sv.parse_notes(NOTES)
        self.assertIn("Incomplete knowledge", " ".join(topics[1].body))

    def test_empty_notes(self):
        self.assertEqual(sv.parse_notes(""), [])
        self.assertEqual(sv.parse_notes("\n\n  \n"), [])

    def test_leading_text_becomes_introduction(self):
        topics = sv.parse_notes("Some opening text.\n\n# First topic\nBody.")
        self.assertEqual(topics[0].title, "Introduction")
        self.assertEqual(topics[1].title, "First topic")

    def test_key_line_is_first_sentence(self):
        topics = sv.parse_notes("# Topic\nFirst sentence here. Second one.")
        self.assertEqual(topics[0].key_line, "First sentence here.")

    def test_main_topics(self):
        topics = sv.parse_notes(NUMBERED)
        self.assertEqual([t.title for t in sv.main_topics(topics)],
                         ["Introduction", "Methods"])


class TestRender(unittest.TestCase):
    def setUp(self):
        self.topics = sv.parse_notes(NOTES)

    def test_outline_lists_all_topics_numbered(self):
        out = sv.render_outline(self.topics)
        self.assertIn("1. Uncertainty", out)
        self.assertIn("Joint probability", out)
        self.assertIn("taught in this order", out)

    def test_outline_empty_is_honest(self):
        self.assertIn("No topics found", sv.render_outline([]))

    def test_plan_has_check_and_wait(self):
        out = sv.render_plan(self.topics)
        self.assertIn("Part 1: Uncertainty", out)
        self.assertIn("Check:", out)
        self.assertIn("only", out)
        self.assertIn("when the student says next", out)

    def test_revision_skeleton(self):
        out = sv.render_revision(self.topics, title="My revision")
        self.assertIn("# My revision", out)
        self.assertIn("Say it in your words:", out)
        self.assertIn("not\nlearned yet", out)

    def test_revision_keeps_subtopics(self):
        out = sv.render_revision(self.topics)
        self.assertIn("Joint probability", out)

    def test_check_question_names_topic(self):
        topic = sv.Topic(title="Bayes theorem", level=1)
        self.assertIn("Bayes theorem", sv.check_question(topic))


class TestCli(unittest.TestCase):
    def test_main_outline_from_stdin(self):
        import io
        old_stdin, old_stdout = sys.stdin, sys.stdout
        try:
            sys.stdin = io.StringIO(NOTES)
            sys.stdout = io.StringIO()
            rc = sv.main(["outline", "-"])
            out = sys.stdout.getvalue()
        finally:
            sys.stdin, sys.stdout = old_stdin, old_stdout
        self.assertEqual(rc, 0)
        self.assertIn("Topic outline", out)

    def test_main_json(self):
        import io
        import json
        old_stdin, old_stdout = sys.stdin, sys.stdout
        try:
            sys.stdin = io.StringIO(NUMBERED)
            sys.stdout = io.StringIO()
            sv.main(["outline", "-", "--json"])
            data = json.loads(sys.stdout.getvalue())
        finally:
            sys.stdin, sys.stdout = old_stdin, old_stdout
        self.assertEqual([d["title"] for d in data],
                         ["Introduction", "Background", "Methods"])


if __name__ == "__main__":
    unittest.main()


class TestQuestions(unittest.TestCase):
    def setUp(self):
        self.topics = sv.parse_notes(NOTES)

    def test_three_questions_per_topic(self):
        for topic in self.topics:
            self.assertEqual(len(sv.viva_questions(topic)), 3)

    def test_deck_questions_before_check_lines(self):
        out = sv.render_questions(self.topics)
        self.assertLess(out.index("1. What is"),
                        out.index("Check lines"))
        self.assertIn("often confused with", out)

    def test_shuffle_is_repeatable_with_seed(self):
        first = sv.render_questions(self.topics, shuffle=True, seed=7)
        second = sv.render_questions(self.topics, shuffle=True, seed=7)
        self.assertEqual(first, second)

    def test_questions_empty_is_honest(self):
        self.assertIn("No topics found", sv.render_questions([]))

    def test_cli_questions(self):
        import io
        old_stdin, old_stdout = sys.stdin, sys.stdout
        try:
            sys.stdin = io.StringIO(NOTES)
            sys.stdout = io.StringIO()
            rc = sv.main(["questions", "-", "--shuffle", "--seed", "3"])
            out = sys.stdout.getvalue()
        finally:
            sys.stdin, sys.stdout = old_stdin, old_stdout
        self.assertEqual(rc, 0)
        self.assertIn("Mock viva questions", out)


class TestProgress(unittest.TestCase):
    def setUp(self):
        self.topics = sv.parse_notes(NOTES)

    def test_weak_first_and_next_part(self):
        report = sv.progress_report(
            self.topics,
            [("Joint probability", "known"),
             ("Marginal probability", "weak")])
        self.assertEqual(report["known"], ["Joint probability"])
        self.assertEqual(report["weak"], ["Marginal probability"])
        self.assertEqual(report["next_part"], "Marginal probability")
        self.assertFalse(report["ready"])

    def test_matching_ignores_case_and_spaces(self):
        report = sv.progress_report(
            self.topics, [("  joint   PROBABILITY ", "known")])
        self.assertEqual(report["known"], ["Joint probability"])
        self.assertEqual(report["unmatched"], [])

    def test_unmatched_marks_are_named_not_dropped(self):
        report = sv.progress_report(
            self.topics, [("Bayes theorem", "weak")])
        self.assertEqual(report["unmatched"], ["Bayes theorem"])
        self.assertIn("matched no topic",
                      sv.render_progress(self.topics,
                                         [("Bayes theorem", "weak")]))

    def test_latest_mark_wins(self):
        report = sv.progress_report(
            self.topics,
            [("Joint probability", "weak"),
             ("Joint probability", "known")])
        self.assertEqual(report["known"], ["Joint probability"])
        self.assertEqual(report["weak"], [])

    def test_all_known_is_ready(self):
        marks = [(t.title, "known") for t in self.topics]
        report = sv.progress_report(self.topics, marks)
        self.assertTrue(report["ready"])
        self.assertIsNone(report["next_part"])
        self.assertIn("Every part known",
                      sv.render_progress(self.topics, marks))

    def test_marks_file_round_trip(self):
        import tempfile
        marks = [("Joint probability", "known"),
                 ("Marginal probability", "weak")]
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "marks.json")
            sv.save_marks(path, self.topics, marks)
            loaded = sv.marks_from_file(path)
        report = sv.progress_report(self.topics, loaded)
        self.assertEqual(report["known"], ["Joint probability"])
        self.assertEqual(report["weak"], ["Marginal probability"])

    def test_marks_plain_lines_file(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "marks.txt")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("weak: Joint probability\n"
                             "known: Marginal probability\n")
            loaded = sv.marks_from_file(path)
        self.assertEqual(loaded, [("Joint probability", "weak"),
                                  ("Marginal probability", "known")])

    def test_cli_progress_json(self):
        import io
        import json
        old_stdin, old_stdout = sys.stdin, sys.stdout
        try:
            sys.stdin = io.StringIO(NOTES)
            sys.stdout = io.StringIO()
            rc = sv.main(["progress", "-", "--json",
                          "--weak", "Joint probability"])
            data = json.loads(sys.stdout.getvalue())
        finally:
            sys.stdin, sys.stdout = old_stdin, old_stdout
        self.assertEqual(rc, 0)
        self.assertEqual(data["next_part"], "Joint probability")



class TestSchedule(unittest.TestCase):
    def setUp(self):
        import datetime
        self.today = datetime.date(2027, 1, 2)
        self.topics = sv.parse_notes(NOTES)
        self.marks = [("Joint probability", "known"),
                      ("Marginal probability", "weak")]

    def plan_for(self, title, exam=None):
        result = sv.revisit_plan(self.topics, self.marks,
                                 self.today, exam)
        return [e for e in result["plan"] if e["title"] == title][0]

    def test_weak_returns_soon_and_often(self):
        weak = self.plan_for("Marginal probability")
        known = self.plan_for("Joint probability")
        self.assertEqual(weak["dates"][0], "2027-01-02")
        self.assertGreater(len(weak["dates"]), len(known["dates"]))
        self.assertEqual(known["dates"][0], "2027-01-05")

    def test_nothing_on_or_after_exam_and_final_check(self):
        import datetime
        exam = datetime.date(2027, 1, 9)
        result = sv.revisit_plan(self.topics, self.marks,
                                 self.today, exam)
        for entry in result["plan"]:
            self.assertTrue(all(day < "2027-01-09"
                                for day in entry["dates"]))
        weak = self.plan_for("Marginal probability", exam)
        self.assertIn("2027-01-08", weak["dates"])

    def test_exam_tomorrow_means_weak_today(self):
        import datetime
        weak = self.plan_for("Marginal probability",
                             datetime.date(2027, 1, 3))
        self.assertEqual(weak["dates"], ["2027-01-02"])

    def test_exam_not_after_today_rejected(self):
        with self.assertRaises(ValueError):
            sv.revisit_plan(self.topics, self.marks,
                            self.today, self.today)

    def test_render_groups_by_date(self):
        import datetime
        text = sv.render_schedule(self.topics, self.marks, self.today,
                                  datetime.date(2027, 1, 20))
        self.assertIn("## 2027-01-02", text)
        self.assertIn("Marginal probability (weak)", text)

    def test_cli_schedule_json_and_bad_date(self):
        import io
        import json
        old_stdin, old_stdout = sys.stdin, sys.stdout
        try:
            sys.stdin = io.StringIO(NOTES)
            sys.stdout = io.StringIO()
            rc = sv.main(["schedule", "-", "--json",
                          "--today", "2027-01-02",
                          "--exam", "2027-01-20",
                          "--weak", "Joint probability"])
            data = json.loads(sys.stdout.getvalue())
            sys.stdin = io.StringIO(NOTES)
            bad = sv.main(["schedule", "-", "--exam", "20 Jan"])
        finally:
            sys.stdin, sys.stdout = old_stdin, old_stdout
        self.assertEqual(rc, 0)
        self.assertEqual(data["exam"], "2027-01-20")
        self.assertEqual(bad, 2)


PAIR_NOTES = """# Uncertainty

We rarely know everything. Agents must act anyway.

## Joint probability

Both things together.

## Marginal probability

One thing alone, summed over the other.

## Conditional probability

One thing given another is known.

# Bayes theorem

Prior belief updated by evidence.
"""


class TestConfusionPairs(unittest.TestCase):
    def setUp(self):
        self.topics = sv.parse_notes(PAIR_NOTES)

    def test_shared_title_word_makes_a_pair(self):
        result = sv.confusion_pairs(self.topics)
        names = [(p["first"], p["second"]) for p in result["pairs"]]
        self.assertIn(("Joint probability", "Marginal probability"),
                      names)
        self.assertIn(("Joint probability",
                       "Conditional probability"), names)
        for pair in result["pairs"]:
            self.assertIn("probability", pair["shared_words"])

    def test_pair_found_two_ways_listed_once_with_both_reasons(self):
        result = sv.confusion_pairs(self.topics)
        matches = [p for p in result["pairs"]
                   if p["first"] == "Joint probability"
                   and p["second"] == "Marginal probability"]
        self.assertEqual(len(matches), 1)
        self.assertEqual(len(matches[0]["reasons"]), 2)

    def test_weak_pairs_come_first(self):
        marks = [("Marginal probability", "weak"),
                 ("Joint probability", "known")]
        result = sv.confusion_pairs(self.topics, marks)
        first = result["pairs"][0]
        self.assertIn("weak", (first["first_status"],
                               first["second_status"]))
        self.assertEqual(first["first"], "Marginal probability")

    def test_key_lines_side_by_side_and_difference_blank(self):
        text = sv.render_pairs(self.topics)
        self.assertIn("Both things together.", text)
        self.assertIn("One thing alone", text)
        self.assertIn("The difference is:", text)
        self.assertIn("Examiner follow-up", text)

    def test_limit_and_total(self):
        result = sv.confusion_pairs(self.topics, limit=1)
        self.assertEqual(result["shown"], 1)
        self.assertEqual(result["total_pairs"], 3)
        self.assertIn("Showing 1 of 3",
                      sv.render_pairs(self.topics, limit=1))
        self.assertEqual(
            sv.confusion_pairs(self.topics, limit=0)["shown"], 3)

    def test_weak_without_neighbour_named(self):
        marks = [("Bayes theorem", "weak")]
        result = sv.confusion_pairs(self.topics, marks)
        self.assertEqual(result["weak_without_pair"],
                         ["Bayes theorem"])
        self.assertIn("no close neighbour",
                      sv.render_pairs(self.topics, marks))

    def test_no_pairs_is_honest(self):
        topics = sv.parse_notes("# Alpha\n\nOne thing.\n\n"
                                "# Zebra\n\nAnother thing.\n")
        result = sv.confusion_pairs(topics)
        self.assertEqual(result["pairs"], [])
        self.assertIn("No likely confusion pairs",
                      sv.render_pairs(topics))

    def test_unmatched_marks_named(self):
        result = sv.confusion_pairs(
            self.topics, [("No such topic", "weak")])
        self.assertEqual(result["unmatched"], ["No such topic"])

    def test_cli_pairs_json(self):
        import io
        import json
        old_stdin, old_stdout = sys.stdin, sys.stdout
        try:
            sys.stdin = io.StringIO(PAIR_NOTES)
            sys.stdout = io.StringIO()
            rc = sv.main(["pairs", "-", "--json",
                          "--weak", "Marginal probability",
                          "--known", "Joint probability"])
            data = json.loads(sys.stdout.getvalue())
        finally:
            sys.stdin, sys.stdout = old_stdin, old_stdout
        self.assertEqual(rc, 0)
        self.assertEqual(data["total_pairs"], 3)
        self.assertEqual(data["pairs"][0]["first"],
                         "Marginal probability")


class TestMarksPlan(unittest.TestCase):
    def setUp(self):
        self.topics = sv.parse_notes(PAIR_NOTES)

    def test_minutes_per_mark_after_reserve(self):
        plan = sv.marks_plan(self.topics, total_marks=50, minutes=180,
                             reserve_minutes=15)
        self.assertEqual(plan["usable_minutes"], 165)
        self.assertEqual(plan["minutes_per_mark"], 3.3)
        five = [s for s in plan["answer_sizes"] if s["marks"] == 5][0]
        self.assertEqual(five["minutes"], 16.5)
        self.assertEqual(five["words"], 248)

    def test_answer_sizes_capped_at_total(self):
        plan = sv.marks_plan(self.topics, total_marks=10, minutes=60)
        self.assertEqual([s["marks"] for s in plan["answer_sizes"]],
                         [2, 5, 10])

    def test_practice_split_sums_exactly(self):
        plan = sv.marks_plan(self.topics, practice_minutes=47)
        self.assertEqual(
            sum(r["practice_minutes"] for r in plan["topics"]), 47)

    def test_weak_gets_more_than_known_same_size(self):
        topics = sv.parse_notes(
            "# Alpha part\n\nSame size body here.\n\n"
            "# Beta part\n\nSame size body here.\n")
        marks = [("Alpha part", "weak"), ("Beta part", "known")]
        plan = sv.marks_plan(topics, marks, practice_minutes=60)
        rows = {r["title"]: r["practice_minutes"]
                for r in plan["topics"]}
        self.assertGreater(rows["Alpha part"], rows["Beta part"])
        self.assertEqual(plan["practice_first"][0], "Alpha part")

    def test_bad_numbers_rejected(self):
        for options in ({"total_marks": 0}, {"minutes": 0},
                        {"minutes": 60, "reserve_minutes": 60},
                        {"practice_minutes": 0},
                        {"words_per_minute": 0}):
            with self.assertRaises(ValueError):
                sv.marks_plan(self.topics, **options)

    def test_render_is_honest_estimate(self):
        text = sv.render_marks(self.topics)
        self.assertIn("minutes per mark", text)
        self.assertIn("estimate", text)
        self.assertIn("not the examiner's marking", text)

    def test_cli_marks_json_and_bad_reserve(self):
        import io
        import json
        old_stdin, old_stdout = sys.stdin, sys.stdout
        try:
            sys.stdin = io.StringIO(PAIR_NOTES)
            sys.stdout = io.StringIO()
            rc = sv.main(["marks", "-", "--json", "--total-marks",
                          "50", "--minutes", "180",
                          "--weak", "Marginal probability"])
            data = json.loads(sys.stdout.getvalue())
            sys.stdin = io.StringIO(PAIR_NOTES)
            rc_bad = sv.main(["marks", "-", "--minutes", "30",
                              "--reserve", "30"])
        finally:
            sys.stdin, sys.stdout = old_stdin, old_stdout
        self.assertEqual(rc, 0)
        self.assertEqual(data["minutes_per_mark"], 3.3)
        self.assertEqual(rc_bad, 2)


DIAGRAM_NOTES = """# Network design

The network architecture has three layers. First the core, then
distribution, finally access.

## Packet flow

The process is: **sender** -> **router** -> **receiver**.
First the sender builds the packet, then the router forwards it.

## Definitions

A subnet is a smaller part of a network. It has its own range.
"""


class TestDiagramDrill(unittest.TestCase):
    def setUp(self):
        self.topics = sv.parse_notes(DIAGRAM_NOTES)

    def test_diagram_parts_found_definitions_not_drilled(self):
        result = sv.diagram_drill(self.topics)
        titles = [d["title"] for d in result["drills"]]
        self.assertIn("Packet flow", titles)
        self.assertIn("Network design", titles)
        self.assertIn("Definitions", result["no_diagram"])

    def test_labels_come_from_notes_only(self):
        result = sv.diagram_drill(self.topics)
        flow = [d for d in result["drills"]
                if d["title"] == "Packet flow"][0]
        for label in ("sender", "router", "receiver"):
            self.assertIn(label, flow["labels"])
        self.assertTrue(flow["flow_steps"])

    def test_weak_diagram_first(self):
        marks = [("Packet flow", "known"),
                 ("Network design", "weak")]
        result = sv.diagram_drill(self.topics, marks)
        self.assertEqual(result["drills"][0]["title"],
                         "Network design")
        self.assertEqual(result["drills"][0]["status"], "weak")

    def test_limit_and_total(self):
        result = sv.diagram_drill(self.topics, limit=1)
        self.assertEqual(result["shown"], 1)
        self.assertEqual(result["total_diagrams"], 2)
        self.assertIn("--limit 0", sv.render_diagram(self.topics,
                                                     limit=1))

    def test_no_diagram_notes_say_so(self):
        topics = sv.parse_notes("# Bayes\n\nPrior is belief before "
                                "evidence. Posterior is after.\n")
        result = sv.diagram_drill(topics)
        self.assertEqual(result["drills"], [])
        self.assertIn("No diagram-like parts",
                      sv.render_diagram(topics))

    def test_render_checks_after_drawing(self):
        text = sv.render_diagram(self.topics)
        self.assertIn("draw it from memory", text)
        self.assertLess(text.index("Draw the boxes"),
                        text.index("Check lines"))
        self.assertIn("Labels your notes give", text)

    def test_cli_diagram_json(self):
        import io
        import json
        old_stdin, old_stdout = sys.stdin, sys.stdout
        try:
            sys.stdin = io.StringIO(DIAGRAM_NOTES)
            sys.stdout = io.StringIO()
            rc = sv.main(["diagram", "-", "--json",
                          "--weak", "Packet flow"])
            data = json.loads(sys.stdout.getvalue())
        finally:
            sys.stdin, sys.stdout = old_stdin, old_stdout
        self.assertEqual(rc, 0)
        self.assertEqual(data["drills"][0]["title"], "Packet flow")
