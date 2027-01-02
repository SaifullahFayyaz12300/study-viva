# Confusion pairs: say the difference

Examiners follow the mix-up, not the definition. Joint, marginal
and conditional probability are three parts students swap under
pressure, so practise them against each other, not one by one:

```bash
python3 study_viva.py pairs notes.md \
    --weak "Marginal probability" --known "Joint probability"
```

Real output for notes with those three parts under one heading,
plus Bayes theorem on its own:

```text
# Confusion pairs - say the difference

Examiners follow the mix-up, not the definition.
For each pair, say both parts and the difference
in one breath, without looking. Weak pairs first.

## 1. Marginal probability  vs  Conditional probability
Why these two: titles share a word; neighbouring subtopics in your notes (probability). Status: weak / untested.

- Marginal probability: One thing alone, summed over the other.
- Conditional probability: One thing given another is known.
- The difference is:
- Examiner follow-up: a student says "Marginal probability" when they mean "Conditional probability". Correct them in one line.

## 2. Joint probability  vs  Marginal probability
Why these two: titles share a word; neighbouring subtopics in your notes (probability). Status: known / weak.

- Joint probability: Both things together.
- Marginal probability: One thing alone, summed over the other.
- The difference is:
- Examiner follow-up: a student says "Joint probability" when they mean "Marginal probability". Correct them in one line.
```

Pairs come from your own notes: titles sharing a word, and
neighbouring subtopics under the same heading. A pair found both
ways is listed once. Weak pairs come first, marks can come from
the saved `--marks` file, and a weak part with no close neighbour
is named instead of dropped. Say both key lines and the difference
without looking; if the difference will not come out, both parts
go back to weak. `--limit 0` shows every pair, `--json` gives the
sheet for scripts.
