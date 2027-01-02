# Marks and time plan: stop one answer eating the paper

Two ways marks leak in a written exam: twenty minutes spent on a
five-mark answer, and practice split evenly over weak and known
parts. Give the planner the paper and your known/weak marks:

```bash
python3 study_viva.py marks notes.md --total-marks 50 --minutes 180 \
  --weak "Bayes theorem" --known "Joint probability"
```

## Output (shortened)

```text
# Marks and time plan

Paper: 50 marks in 180 minutes. Keep 15 minutes back for reading
and checking, so 165 minutes of writing: about 3.3 minutes per mark.

## How long each answer gets (estimate)

- 2 marks: about 6.6 minutes, roughly 99 words at 15 words a minute
- 5 marks: about 16.5 minutes, roughly 248 words at 15 words a minute
- 10 marks: about 33.0 minutes, roughly 495 words at 15 words a minute
- 15 marks: about 49.5 minutes, roughly 742 words at 15 words a minute

A five-mark answer that takes twenty minutes has stolen fifteen
from another question. When the time for a question ends, leave a
gap and move; come back only in the reserve.

## One 60-minute practice sitting, split by part

- Joint probability (known): 11 minutes
- Marginal probability (untested): 21 minutes
- Bayes theorem (weak): 28 minutes

Practise first: Bayes theorem, Marginal probability, Joint
probability.
```

Options: `--reserve N` minutes kept back (default 15),
`--practice-minutes N` for the sitting split (default 60), `--wpm N`
your writing speed (default 15), `--marks marks.json` to load saved
known/weak marks, `--json` for other tools.

These are planning estimates from your notes size and marks, not the
examiner's marking scheme. If the paper states its own split, the
paper wins.
