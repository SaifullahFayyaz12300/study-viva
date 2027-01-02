# Changelog

## 0.7.0 — diagram drill

- `study_viva.py diagram notes.md` finds the parts that are
  diagrams in words - a flow, a cycle, layers, a topology, an
  arrow chain - and turns each into draw-from-memory practice:
  draw the boxes, label every box and arrow, say the flow in one
  breath, say what breaks if one box is removed. Weak diagram
  parts come first (marks from `--known`/`--weak` or `--marks`).
- Check lines sit at the end, after the drawing: the box labels
  and flow steps your own notes give (bold terms, arrow chains,
  list items), nothing invented. A part whose notes name no
  labels is told to add them, not to invent boxes in the exam
  hall. Parts with no diagram in them are named, not drilled -
  a definition that merely mentions a network is not a diagram.
  `--limit N` caps the sheet, weakest first; `--json` prints it.
- SKILL.md: diagram parts are drawn from memory, not reread.
  Example: examples/diagram-drill.md. Tests: 58.

## 0.6.0 — marks and time planner

- `study_viva.py marks notes.md --total-marks 50 --minutes 180`
  does the exam arithmetic before the exam: minutes kept back for
  reading and checking (`--reserve`, default 15), minutes per mark
  on what is left, and how long an answer of each size should be
  in minutes and words (`--wpm`, default 15). A five-mark answer
  that takes twenty minutes has stolen fifteen from another
  question, and the plan says so in plain words.
- The same command splits one practice sitting
  (`--practice-minutes`, default 60) across the parts by notes
  size and known/weak status: weak parts get the most, known parts
  a light touch, and the split always sums to the sitting length.
  Marks come from `--known`/`--weak` or the saved `--marks` file.
  Bad numbers (a reserve that eats the whole paper, zero marks)
  are rejected with the reason. `--json` prints the plan.
- Every number is labelled an estimate, not the examiner's marking
  scheme. SKILL.md: do the marks arithmetic before practising.
  Example: examples/marks-time-plan.md. Tests: 51.

## 0.5.0 — confusion-pair sheet

- `study_viva.py pairs notes.md` finds the parts a student is
  likely to mix up, from the notes themselves: titles sharing a
  real word (joint / marginal / conditional probability) and
  neighbouring subtopics under the same heading. A pair found both
  ways is listed once with both reasons. Nothing is invented: if
  no pair exists, it says so.
- Weak pairs come first (marks from `--known`/`--weak` or the saved
  `--marks` file), then untested, then known. Each pair shows both
  key lines side by side, a blank "the difference is" line to say
  out loud, and an examiner follow-up. A weak part with no close
  neighbour is named too. `--limit N` caps the sheet, weakest
  first; `--limit 0` shows all; `--json` prints the pairs.
- SKILL.md: mixed-up parts go side by side until the difference
  can be said in one breath. Example:
  examples/confusion-pairs.md. Tests: 44.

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
