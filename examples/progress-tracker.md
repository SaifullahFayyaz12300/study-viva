# Example: progress tracker

After a sitting, mark what the student could say and what they
could not. Weak parts come back first next time, not page one.

```bash
python3 study_viva.py progress notes.md \
  --known "Joint probability" \
  --weak "Marginal probability" \
  --save-marks marks.json
```

Output:

```text
# Progress

1 of 5 parts known, 1 weak, 3 not tested yet.

## Weak - study these first

- Marginal probability

## Not tested yet

- Uncertainty
- Sources of uncertainty
- Probability basics

## Known - say it without looking

- Joint probability

Next part: Marginal probability. Go back to that part, not to page one.
```

Next sitting, load the saved marks and add the new ones:

```bash
python3 study_viva.py progress notes.md --marks marks.json \
  --known "Marginal probability" --save-marks marks.json
```

The newest mark for a part wins, titles match ignoring case, and a
mark that matches no topic is named, never silently dropped. A
plain-text marks file also works, one per line: `weak: Bayes theorem`.
