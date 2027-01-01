# Lab 5.1. The containment clock
T0, about 2 hours, Python 3.11 or later. All data is synthetic (dataset DS-05).

1. Read one inject at a time: python clock.py show 1
2. Enter your choice, authoriser (where containment needs one) and reason in
   decisions.csv. Do not read ahead or open injects.json.
3. Run: python clock.py decisions.csv
4. Write evidence-loss.md: what was lost, when, by which decision.

Break it safely: copy `decisions.csv` to `decisions-early-off.csv`, change inject 3 to A, and run
`python clock.py decisions-early-off.csv`. One worked log is in `solution/`. Try first.
