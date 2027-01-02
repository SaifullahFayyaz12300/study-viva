# Spaced revisit schedule

Reading a part once feels learned and is gone by the exam. Parts
come back on growing gaps instead: weak parts soon and often,
known parts with a light touch, nothing planned on the exam day.

```bash
python3 study_viva.py schedule notes.md --exam 2027-01-20 \
    --known "Joint probability" --weak "Bayes theorem"
```

Real output, starting 2027-01-02, for notes with four parts where
Bayes is weak, Joint probability is known, and the rest are not
tested yet:

```text
# Revisit schedule

Exam 2027-01-20. Weak parts return soon and often, known parts get a light touch, and nothing is planned on the exam day itself.

## 2027-01-02

- Uncertainty (untested)
- Marginal probability (untested)
- Bayes theorem (weak)

## 2027-01-03

- Bayes theorem (weak)

## 2027-01-05

- Joint probability (known)
- Bayes theorem (weak)

## 2027-01-19

- Uncertainty (untested)
- Marginal probability (untested)
- Bayes theorem (weak)
```

Weak and untested parts also get a final check the day before the
exam, the last chance to find a part that still will not come out.
Marks can come from a saved file with `--marks marks.json`, the
same file the progress tracker writes. On each date, say the part
without looking first; if it will not come out, mark it weak again
and it returns tomorrow. `--json` gives the plan for scripts.
