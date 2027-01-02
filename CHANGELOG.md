# Changelog

## 0.4.0 — spaced revisit schedule

- `study_viva.py schedule notes.md --exam 2027-01-20` turns the
  known/weak marks into revisit dates: weak parts return today,
  tomorrow, then on growing gaps; untested parts a little slower;
  known parts only a light touch. Nothing is planned on or after
  the exam day, weak and untested parts get a final check the day
  before, and an exam tomorrow means everything weak is today.
  Marks come from `--known`/`--weak` or the saved `--marks` file.
  `--today` sets the start date; `--json` prints the plan.
- SKILL.md: with an exam date, plan revisits instead of rereading.
- Example: examples/revisit-schedule.md. Tests: 35.

## 0.3.0 — progress tracker

- `study_viva.py progress notes.md --known "..." --weak "..."`
  reports known, weak and not-yet-tested parts in source order and
  names the next part: first weak, else first untested, else an
  honest "every part known". Titles match ignoring case and extra
  spaces, the newest mark for a part wins, and a mark matching no
  topic is named instead of dropped.
- Marks persist between sittings: `--save-marks marks.json` writes
  them, `--marks marks.json` loads them. A plain-text file with
  `weak: Title` lines works too. `--json` prints the report.
- SKILL.md: keep the known/weak list between sittings, start at the
  first weak part. Example: examples/progress-tracker.md. Tests: 29.

## 0.2.0 — mock viva question deck

- `study_viva.py questions notes.md` makes three examiner questions
  per topic: what it is in your own words, one example and where it
  is used, and what it is often confused with and the difference.
  Check lines sit in their own section at the end, so you answer out
  loud before looking. `--shuffle --seed N` mixes topic order the
  way an examiner jumps around, repeatably.
- SKILL.md: the same three-question rule for mock vivas in chat.
- Example: examples/mock-viva-questions.md. Tests: 21.

## 0.1.0 — 2027-01-01

First proof version.

- SKILL.md: teach notes part by part in source order, easy words,
  check question, student restates, gentle correction, next part
  only on the student's word. Viva mode, exam format help,
  one-page revision. One job only.
- study_viva.py: offline helper that splits notes into a topic
  outline, a session plan, or a one-page revision skeleton.
  Standard library only, no network, no keys.
- Three examples: viva walkthrough, exam format, one-page revision.
- Tests for the helper.
