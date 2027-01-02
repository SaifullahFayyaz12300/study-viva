#!/usr/bin/env python3
"""study-viva helper: split notes into a topic outline and a revision sheet.

Offline, standard library only, no keys, no network. The teaching itself
is done by SKILL.md inside an AI chat; this tool does the mechanical part:
find the topics in your notes, keep them in source order, and lay out a
one-page revision skeleton you fill in with your own words.
"""

import argparse
import datetime
import json
import random
import re
import sys
from dataclasses import dataclass, field

__version__ = "0.5.0"

HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
NUMBERED_RE = re.compile(r"^(\d+(?:\.\d+)*)[.)]?\s+([A-Z][^\n]{2,80})$")
SENTENCE_RE = re.compile(r"[^.!?]+[.!?]")


@dataclass
class Topic:
    title: str
    level: int
    body: list = field(default_factory=list)

    @property
    def words(self):
        return sum(len(line.split()) for line in self.body)

    @property
    def key_line(self):
        """First full sentence of the body, trimmed, or empty string."""
        text = " ".join(line.strip() for line in self.body if line.strip())
        match = SENTENCE_RE.search(text)
        if not match:
            return text[:120].strip()
        return match.group(0).strip()[:160]


def parse_notes(text):
    """Split notes into topics in source order.

    Markdown headings (#, ##, ...) and numbered section lines
    (1, 1.1, 2.3 ...) both start a topic. Everything else is body text
    belonging to the topic above it. Text before the first heading
    becomes an "Introduction" topic only if it has real content.
    """
    topics = []
    current = None

    def start(title, level):
        nonlocal current
        current = Topic(title=title.strip(), level=level)
        topics.append(current)

    for raw in text.splitlines():
        line = raw.rstrip()
        heading = HEADING_RE.match(line)
        numbered = NUMBERED_RE.match(line.strip()) if not heading else None
        if heading:
            start(heading.group(2), len(heading.group(1)))
        elif numbered and len(line.strip()) < 90:
            start(numbered.group(2), numbered.group(1).count(".") + 1)
        elif line.strip():
            if current is None:
                start("Introduction", 1)
            current.body.append(line.strip())
    return [t for t in topics if t.title]


def main_topics(topics):
    """Topics at the shallowest level present."""
    if not topics:
        return []
    top = min(t.level for t in topics)
    return [t for t in topics if t.level == top]


def check_question(topic):
    """One honest check question for a topic. A template, not magic."""
    return "In your own words, what is %s, and why does it matter?" % topic.title


def render_outline(topics):
    lines = ["# Topic outline", ""]
    if not topics:
        lines.append("No topics found. Add headings (# Topic) or numbered")
        lines.append("section lines (1 Topic, 1.1 Subtopic) to your notes.")
        return "\n".join(lines) + "\n"
    top = min(t.level for t in topics)
    for i, topic in enumerate(topics, 1):
        indent = "  " * (topic.level - top)
        lines.append("%s%d. %s" % (indent, i, topic.title))
    lines += ["", "%d topics, taught in this order, one small part at a time."
              % len(topics)]
    return "\n".join(lines) + "\n"


def render_revision(topics, title="One-page revision"):
    """One-page revision skeleton: fill each line in your own words."""
    lines = ["# %s" % title, ""]
    if not topics:
        lines.append("No topics found in the notes.")
        return "\n".join(lines) + "\n"
    top = min(t.level for t in topics)
    for topic in topics:
        if topic.level == top:
            lines.append("## %s" % topic.title)
            if topic.key_line:
                lines.append("- Key line: %s" % topic.key_line)
            lines.append("- Say it in your words: ")
            lines.append("- Check: %s" % check_question(topic))
        else:
            lines.append("  - %s: " % topic.title)
        lines.append("")
    lines.append("Rule: if you cannot say it without looking, it is not")
    lines.append("learned yet. Go back to that part, not to page one.")
    return "\n".join(lines) + "\n"


def render_plan(topics):
    """Session plan: one part, one check question, wait for the student."""
    lines = ["# Study session plan", ""]
    if not topics:
        lines.append("No topics found in the notes.")
        return "\n".join(lines) + "\n"
    for i, topic in enumerate(topics, 1):
        lines.append("Part %d: %s" % (i, topic.title))
        lines.append("  Teach in easy words, one small part only.")
        lines.append("  Check: %s" % check_question(topic))
        lines.append("  Student restates. Correct gently. Next part only")
        lines.append("  when the student says next.")
        lines.append("")
    return "\n".join(lines) + "\n"


def viva_questions(topic):
    """Three examiner-style questions for one topic.

    What it is, an example of it, and what it is not. The third one is
    where viva marks are lost: students who can define a term but
    cannot separate it from its neighbour get followed up until they
    fold. Practise that separation before the examiner does it.
    """
    return [
        "What is %s? Say it in your own words, no reading."
        % topic.title,
        "Give one example of %s, and say where it is used."
        % topic.title,
        "What is %s often confused with, and what is the difference?"
        % topic.title,
    ]


def render_questions(topics, shuffle=False, seed=1):
    """A mock-viva question deck from the notes.

    Questions first, answers nowhere near them: the check lines sit in
    their own section at the end, so the student must say each answer
    out loud before looking. With shuffle on, topics come in a mixed
    order the way an examiner jumps around; the seed keeps one deck
    repeatable so a second run can be compared with the first.
    """
    lines = ["# Mock viva questions", ""]
    if not topics:
        lines.append("No topics found. Add headings (# Topic) or numbered")
        lines.append("section lines (1 Topic, 1.1 Subtopic) to your notes.")
        return "\n".join(lines) + "\n"
    deck = list(topics)
    if shuffle:
        random.Random(seed).shuffle(deck)
    lines.append("Answer out loud, one question at a time. Do not look")
    lines.append("at the check lines until you have said your answer.")
    lines.append("")
    number = 0
    for topic in deck:
        for question in viva_questions(topic):
            number += 1
            lines.append("%d. %s" % (number, question))
        lines.append("")
    lines.append("## Check lines - look only after answering")
    lines.append("")
    for topic in deck:
        if topic.key_line:
            lines.append("- %s: %s" % (topic.title, topic.key_line))
        else:
            lines.append("- %s: (no key line in your notes - add one)"
                         % topic.title)
    lines += ["", "Any question you could not answer is tomorrow's",
              "first part. Go back to that part, not to page one."]
    return "\n".join(lines) + "\n"



STATUSES = ("known", "weak", "untested")


def apply_marks(topics, marks):
    """Match student marks to topics.

    marks is a list of (title, status) pairs, status "known" or
    "weak". Matching ignores case and extra spaces, because a student
    typing a title from memory should not need it letter-perfect.
    A later mark for the same topic replaces the earlier one: the
    newest sitting is the truth. Titles that match no topic are
    returned separately, never silently dropped.
    """
    by_key = {}
    for topic in topics:
        by_key.setdefault(" ".join(topic.title.lower().split()), topic)
    status = {topic.title: "untested" for topic in topics}
    unmatched = []
    for title, mark in marks:
        key = " ".join(str(title).lower().split())
        topic = by_key.get(key)
        if topic is None:
            unmatched.append(title)
        elif mark in ("known", "weak"):
            status[topic.title] = mark
    return status, unmatched


def progress_report(topics, marks):
    """Where the student stands, and what to study next.

    Weak parts come first in source order: they are tomorrow's first
    part, not page one again. Untested parts follow, because "not
    asked yet" is not "known". The next part is the first weak one,
    else the first untested one, else nothing - the honest finish.
    """
    status, unmatched = apply_marks(topics, marks)
    known = [t.title for t in topics if status[t.title] == "known"]
    weak = [t.title for t in topics if status[t.title] == "weak"]
    untested = [t.title for t in topics if status[t.title] == "untested"]
    next_part = (weak or untested or [None])[0]
    return {
        "total": len(topics),
        "known": known,
        "weak": weak,
        "untested": untested,
        "unmatched": unmatched,
        "next_part": next_part,
        "ready": bool(topics) and not weak and not untested,
    }


def render_progress(topics, marks):
    report = progress_report(topics, marks)
    lines = ["# Progress", ""]
    if not topics:
        lines.append("No topics found in the notes.")
        return "\n".join(lines) + "\n"
    lines.append("%d of %d parts known, %d weak, %d not tested yet."
                 % (len(report["known"]), report["total"],
                    len(report["weak"]), len(report["untested"])))
    for title, key in (("Weak - study these first", "weak"),
                       ("Not tested yet", "untested"),
                       ("Known - say it without looking", "known")):
        lines += ["", "## " + title, ""]
        if report[key]:
            lines += ["- " + name for name in report[key]]
        else:
            lines.append("- none")
    if report["unmatched"]:
        lines += ["", "## Marks that matched no topic", "",
                  "Check the spelling against the outline:"]
        lines += ["- " + str(name) for name in report["unmatched"]]
    lines.append("")
    if report["ready"]:
        lines.append("Every part known. Do one shuffled mock viva, "
                     "then stop - more reading will not add marks.")
    else:
        lines.append("Next part: %s. Go back to that part, not to "
                     "page one." % report["next_part"])
    return "\n".join(lines) + "\n"


def marks_from_file(path):
    """Read saved marks: JSON object of title to status, or lines
    like "weak: Bayes theorem" / "known: Joint probability"."""
    with open(path, encoding="utf-8") as handle:
        text = handle.read().strip()
    if not text:
        return []
    if text.startswith("{"):
        data = json.loads(text)
        return [(title, str(status).lower())
                for title, status in data.items()]
    marks = []
    for line in text.splitlines():
        match = re.match(r"\s*(known|weak)\s*[:=-]\s*(.+?)\s*$",
                         line, re.IGNORECASE)
        if match:
            marks.append((match.group(2), match.group(1).lower()))
    return marks


def save_marks(path, topics, marks):
    """Save the current known/weak marks as JSON for the next sitting."""
    status, _ = apply_marks(topics, marks)
    kept = {title: mark for title, mark in status.items()
            if mark in ("known", "weak")}
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(kept, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    return kept


# Days from today to revisit a part, by how well it is known. Weak
# parts come back soon and often; known parts only need a light
# touch so they stay known. The gaps grow because each successful
# recall makes the next one easier to keep.
REVISIT_OFFSETS = {
    "weak": (0, 1, 3, 7, 14),
    "untested": (0, 2, 5, 10),
    "known": (3, 10),
}


def revisit_plan(topics, marks, today, exam=None):
    """Spaced revisit dates for every part, up to the exam.

    today and exam are datetime.date values. No revisit is planned
    on or after the exam day. Weak and untested parts also get a
    final check the day before the exam, because that is the last
    chance to find a part that still will not come out. If the
    exam is tomorrow, everything weak or untested is today.
    """
    if exam is not None and exam <= today:
        raise ValueError("exam date must be after today")
    status, unmatched = apply_marks(topics, marks)
    plan = []
    for topic in topics:
        state = status[topic.title]
        dates = [today + datetime.timedelta(days=offset)
                 for offset in REVISIT_OFFSETS[state]]
        if exam is not None:
            dates = [day for day in dates if day < exam]
            last_chance = exam - datetime.timedelta(days=1)
            if state != "known" and last_chance not in dates:
                dates.append(last_chance)
            if not dates:
                dates = [today]
        plan.append({
            "title": topic.title,
            "status": state,
            "dates": [day.isoformat() for day in sorted(set(dates))],
        })
    by_date = {}
    for entry in plan:
        for day in entry["dates"]:
            by_date.setdefault(day, []).append(
                {"title": entry["title"], "status": entry["status"]})
    return {
        "today": today.isoformat(),
        "exam": exam.isoformat() if exam else None,
        "plan": plan,
        "by_date": [{"date": day, "parts": by_date[day]}
                    for day in sorted(by_date)],
        "unmatched": unmatched,
    }


def render_schedule(topics, marks, today, exam=None):
    lines = ["# Revisit schedule", ""]
    if not topics:
        lines.append("No topics found in the notes.")
        return "\n".join(lines) + "\n"
    result = revisit_plan(topics, marks, today, exam)
    if exam:
        lines.append("Exam %s. Weak parts return soon and often, "
                     "known parts get a light touch, and nothing is "
                     "planned on the exam day itself."
                     % result["exam"])
    else:
        lines.append("Weak parts return soon and often, known parts "
                     "get a light touch. Give an exam date and the "
                     "plan fits inside it.")
    for day in result["by_date"]:
        lines += ["", "## %s" % day["date"], ""]
        for part in day["parts"]:
            lines.append("- %s (%s)" % (part["title"], part["status"]))
    if result["unmatched"]:
        lines += ["", "## Marks that matched no topic", "",
                  "Check the spelling against the outline:"]
        lines += ["- " + str(name) for name in result["unmatched"]]
    lines += ["", "On each date, say the part without looking first. "
                  "If it will not come out, mark it weak again and "
                  "it returns tomorrow."]
    return "\n".join(lines) + "\n"


# Words too common in titles to mean two topics are neighbours.
TITLE_STOPWORDS = {"the", "and", "with", "from", "into", "your",
                   "what", "when", "part", "chapter", "lecture",
                   "introduction", "overview", "basics", "basic"}


def _title_words(title):
    words = re.findall(r"[a-z][a-z\-]{3,}", title.lower())
    return {w.rstrip("s") for w in words if w not in TITLE_STOPWORDS}


def confusion_pairs(topics, marks=(), limit=10):
    """Pairs of topics a student is likely to mix up, worst first.

    Two honest signals from the notes themselves, nothing invented:
    titles sharing a real word (joint / marginal / conditional
    probability) and neighbouring subtopics under the same parent.
    A pair found both ways keeps both reasons and is listed once.
    Pairs touching a weak part come first, then untested, then
    known, because the sheet exists to fix the mix-up that already
    cost marks. Each pair carries both key lines side by side, so
    the difference can be said in one breath.
    """
    status, unmatched = apply_marks(topics, marks)
    found = {}  # (i, j) -> {"reasons": [...], "shared": [...]}

    def note(i, j, reason, shared=()):
        if i == j:
            return
        if i > j:
            i, j = j, i
        entry = found.setdefault((i, j), {"reasons": [], "shared": []})
        if reason not in entry["reasons"]:
            entry["reasons"].append(reason)
        for word in shared:
            if word not in entry["shared"]:
                entry["shared"].append(word)

    word_sets = [_title_words(t.title) for t in topics]
    for i in range(len(topics)):
        for j in range(i + 1, len(topics)):
            shared = sorted(word_sets[i] & word_sets[j])
            if shared:
                note(i, j, "titles share a word", shared)

    # Neighbouring subtopics: consecutive topics deeper than the top
    # level, under the same parent heading.
    if topics:
        top = min(t.level for t in topics)
        parent = None
        previous_child = None
        for index, topic in enumerate(topics):
            if topic.level == top:
                parent, previous_child = index, None
            elif parent is not None:
                if previous_child is not None:
                    note(previous_child, index,
                         "neighbouring subtopics in your notes")
                previous_child = index

    rank = {"weak": 0, "untested": 1, "known": 2}
    pairs = []
    for (i, j), entry in found.items():
        first, second = topics[i], topics[j]
        pairs.append({
            "first": first.title,
            "second": second.title,
            "first_status": status[first.title],
            "second_status": status[second.title],
            "reasons": entry["reasons"],
            "shared_words": entry["shared"],
            "first_key_line": first.key_line,
            "second_key_line": second.key_line,
            "_order": (rank[status[first.title]]
                       + rank[status[second.title]], i, j),
        })
    pairs.sort(key=lambda pair: pair["_order"])
    total = len(pairs)
    paired = set()
    for pair in pairs:
        paired.add(pair["first"])
        paired.add(pair["second"])
    if limit is not None and limit > 0:
        pairs = pairs[:limit]
    for pair in pairs:
        del pair["_order"]
    weak_unpaired = [t.title for t in topics
                     if status[t.title] == "weak"
                     and t.title not in paired]
    return {
        "pairs": pairs,
        "total_pairs": total,
        "shown": len(pairs),
        "weak_without_pair": weak_unpaired,
        "unmatched": unmatched,
    }


def render_pairs(topics, marks=(), limit=10):
    lines = ["# Confusion pairs - say the difference", ""]
    if not topics:
        lines.append("No topics found in the notes.")
        return "\n".join(lines) + "\n"
    result = confusion_pairs(topics, marks, limit=limit)
    if not result["pairs"]:
        lines += ["No likely confusion pairs in these notes: no two",
                  "titles share a word and no subtopics sit side by",
                  "side. Practise each part on its own instead."]
    else:
        lines.append("Examiners follow the mix-up, not the definition.")
        lines.append("For each pair, say both parts and the difference")
        lines.append("in one breath, without looking. Weak pairs first.")
        for number, pair in enumerate(result["pairs"], 1):
            why = "; ".join(pair["reasons"])
            if pair["shared_words"]:
                why += " (%s)" % ", ".join(pair["shared_words"])
            lines += ["", "## %d. %s  vs  %s" % (number, pair["first"],
                                                 pair["second"]),
                      "Why these two: %s. Status: %s / %s."
                      % (why, pair["first_status"],
                         pair["second_status"]), ""]
            for title, key in ((pair["first"], pair["first_key_line"]),
                               (pair["second"],
                                pair["second_key_line"])):
                lines.append("- %s: %s" % (title, key or
                             "(no key line in your notes - add one)"))
            lines += ["- The difference is: ",
                      "- Examiner follow-up: a student says \"%s\" "
                      "when they mean \"%s\". Correct them in one "
                      "line." % (pair["first"], pair["second"])]
        if result["total_pairs"] > result["shown"]:
            lines += ["", "Showing %d of %d pairs, weakest first. "
                      "Use --limit 0 for all of them."
                      % (result["shown"], result["total_pairs"])]
    if result["weak_without_pair"]:
        lines += ["", "## Weak, with no close neighbour in the notes",
                  ""]
        lines += ["- %s: say what it is, then what it is not."
                  % title for title in result["weak_without_pair"]]
    if result["unmatched"]:
        lines += ["", "## Marks that matched no topic", "",
                  "Check the spelling against the outline:"]
        lines += ["- " + str(name) for name in result["unmatched"]]
    lines += ["", "If you cannot say the difference without looking,",
              "both parts go back to weak. That is the honest mark."]
    return "\n".join(lines) + "\n"


def _parse_date(text, label):
    try:
        return datetime.date.fromisoformat(text)
    except (TypeError, ValueError):
        raise ValueError("%s must be a date like 2027-01-20" % label)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="study-viva",
        description="Split notes into topics, a session plan, or a "
                    "one-page revision skeleton. Offline, no keys.")
    parser.add_argument("command",
                        choices=["outline", "plan", "revision",
                                 "questions", "progress", "schedule",
                                 "pairs"],
                        help="what to make from the notes")
    parser.add_argument("file", nargs="?", default="-",
                        help="notes file (Markdown or text), - for stdin")
    parser.add_argument("--title", default="One-page revision",
                        help="title for the revision sheet")
    parser.add_argument("--shuffle", action="store_true",
                        help="mix topic order in the question deck")
    parser.add_argument("--seed", type=int, default=1,
                        help="shuffle seed, so one deck can be repeated")
    parser.add_argument("--weak", action="append", default=[],
                        metavar="TITLE",
                        help="progress: a part the student could not say")
    parser.add_argument("--known", action="append", default=[],
                        metavar="TITLE",
                        help="progress: a part the student said cleanly")
    parser.add_argument("--marks", metavar="FILE",
                        help="progress: saved marks file to load first")
    parser.add_argument("--save-marks", metavar="FILE",
                        help="progress: save marks to this file")
    parser.add_argument("--exam", metavar="YYYY-MM-DD",
                        help="schedule: exam date; revisits fit before it")
    parser.add_argument("--today", metavar="YYYY-MM-DD",
                        help="schedule: start date (default: today)")
    parser.add_argument("--limit", type=int, default=10, metavar="N",
                        help="pairs: most pairs to show, weakest "
                             "first (0 means all)")
    parser.add_argument("--json", action="store_true",
                        help="print topics (or progress) as JSON instead")
    parser.add_argument("--version", action="version",
                        version="study-viva %s" % __version__)
    args = parser.parse_args(argv)

    if args.file == "-":
        text = sys.stdin.read()
    else:
        with open(args.file, encoding="utf-8") as handle:
            text = handle.read()

    topics = parse_notes(text)
    if args.command in ("progress", "schedule", "pairs"):
        marks = marks_from_file(args.marks) if args.marks else []
        marks += [(title, "known") for title in args.known]
        marks += [(title, "weak") for title in args.weak]
        if args.save_marks:
            save_marks(args.save_marks, topics, marks)
        if args.command == "schedule":
            try:
                today = (_parse_date(args.today, "--today")
                         if args.today else datetime.date.today())
                exam = (_parse_date(args.exam, "--exam")
                        if args.exam else None)
                result = revisit_plan(topics, marks, today, exam)
            except ValueError as error:
                print(str(error), file=sys.stderr)
                return 2
            if args.json:
                print(json.dumps(result, indent=2))
            else:
                print(render_schedule(topics, marks, today, exam),
                      end="")
            return 0
        if args.command == "pairs":
            if args.json:
                print(json.dumps(
                    confusion_pairs(topics, marks, limit=args.limit),
                    indent=2))
            else:
                print(render_pairs(topics, marks, limit=args.limit),
                      end="")
            return 0
        if args.json:
            print(json.dumps(progress_report(topics, marks), indent=2))
        else:
            print(render_progress(topics, marks), end="")
        return 0
    if args.json:
        print(json.dumps(
            [{"title": t.title, "level": t.level, "words": t.words,
              "key_line": t.key_line} for t in topics], indent=2))
    elif args.command == "outline":
        print(render_outline(topics), end="")
    elif args.command == "plan":
        print(render_plan(topics), end="")
    elif args.command == "questions":
        print(render_questions(topics, shuffle=args.shuffle,
                               seed=args.seed), end="")
    else:
        print(render_revision(topics, title=args.title), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
