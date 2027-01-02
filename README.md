# study-viva

Your notes in, learned part by part, in your own words.

Most studying fails the same way: you read the whole lecture, it
feels familiar, and in the viva you cannot say any of it. Reading is
not knowing. study-viva teaches your own notes one small part at a
time, in easy words, and after each part you say it back. What you
can say without looking is what you know.

**Before:** one full lecture dumped at once, skimmed, forgotten by
morning.

**After:** "Part 2.8, Bayes. Prior is your belief before the
evidence, posterior is after. In your own words, what is the
prior?" You answer, get corrected gently, say next. One part at a
time, in the order your notes give.

## What it does

- Teaches main topics AND subtopics in source order, nothing skipped
- One small part at a time in easy words, one example, one check
  question, then it waits for your restatement
- Corrects gently and exactly; mixed-up terms go side by side
- Viva mode: examiner-style questions, one at a time, weak answers
  followed up, ending with the list you could not say
- Exam format help: where the marks are, each answer format shown
  once, then you write one and get it corrected
- Mock viva deck: three examiner questions per topic (what it is,
  an example, what it is confused with), check lines kept at the end
  so you answer out loud before looking; shuffled order on request
- Progress tracker: mark each part known or weak after a sitting,
  weak parts come back first next time, marks save to a file so no
  sitting starts from page one again
- Spaced revisit schedule: weak parts return soon and often,
  known parts get a light touch, everything fits before the exam
  date with a final check the day before
- Confusion-pair sheet: the parts students mix up, side by side.
  Pairs come from your own notes - titles sharing a word (joint,
  marginal, conditional probability) and neighbouring subtopics -
  weak pairs first, both key lines together, one blank line for
  the difference and an examiner follow-up for each pair
- Marks and time planner: give it the paper (total marks, minutes)
  and it works out minutes per mark after a reserve for reading and
  checking, how long an answer of each size should be in minutes
  and words, and how one practice sitting splits across your parts
  - weak and bigger parts get more, known parts a light touch
- Diagram drill: finds the parts that are diagrams in words - a
  flow, a cycle, layers, an arrow chain - and makes you draw them
  from memory, label every box and arrow, and say the flow in one
  breath. Weak diagram parts first, check lines (the labels your
  own notes give) kept at the end, and parts with no diagram in
  them are named, not drilled
- One-page revision sheet at the end of a topic

No model training, no API key, no network. The skill is rules and
examples; any good AI chat can follow it. The helper is a small
Python tool that splits your notes into a topic outline, a session
plan, or a revision skeleton offline. One job only: it teaches and
politely declines everything else.

## Try it

Paste `SKILL.md` into any AI chat, then give it your notes and say
"teach me part by part". Or split notes yourself first:

```bash
python3 study_viva.py outline notes.md
python3 study_viva.py plan notes.md
python3 study_viva.py revision notes.md
python3 study_viva.py questions notes.md --shuffle
python3 study_viva.py progress notes.md --weak "Bayes theorem" --save-marks marks.json
python3 study_viva.py schedule notes.md --exam 2027-01-20 --marks marks.json
python3 study_viva.py pairs notes.md --marks marks.json
python3 study_viva.py marks notes.md --total-marks 50 --minutes 180 --marks marks.json
python3 study_viva.py diagram notes.md --marks marks.json
```

Examples: [examples/](examples/) · MIT licence
