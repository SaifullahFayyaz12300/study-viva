#!/usr/bin/env python3
"""study-viva helper: split notes into a topic outline and a revision sheet.

Offline, standard library only, no keys, no network. The teaching itself
is done by SKILL.md inside an AI chat; this tool does the mechanical part:
find the topics in your notes, keep them in source order, and lay out a
one-page revision skeleton you fill in with your own words.
"""

import argparse
import json
import random
import re
import sys
from dataclasses import dataclass, field

__version__ = "0.2.0"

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


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="study-viva",
        description="Split notes into topics, a session plan, or a "
                    "one-page revision skeleton. Offline, no keys.")
    parser.add_argument("command", choices=["outline", "plan", "revision", "questions"],
                        help="what to make from the notes")
    parser.add_argument("file", nargs="?", default="-",
                        help="notes file (Markdown or text), - for stdin")
    parser.add_argument("--title", default="One-page revision",
                        help="title for the revision sheet")
    parser.add_argument("--shuffle", action="store_true",
                        help="mix topic order in the question deck")
    parser.add_argument("--seed", type=int, default=1,
                        help="shuffle seed, so one deck can be repeated")
    parser.add_argument("--json", action="store_true",
                        help="print topics as JSON instead")
    parser.add_argument("--version", action="version",
                        version="study-viva %s" % __version__)
    args = parser.parse_args(argv)

    if args.file == "-":
        text = sys.stdin.read()
    else:
        with open(args.file, encoding="utf-8") as handle:
            text = handle.read()

    topics = parse_notes(text)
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
