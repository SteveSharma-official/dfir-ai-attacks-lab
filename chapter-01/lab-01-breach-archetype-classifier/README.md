# Lab 1.1. Classify five breach briefs

Tier T0, about 2 hours, dataset DS-01. Python 3.11 or later. No packages needed. All data is synthetic.

    python read_headers.py exhibits/extortion.eml
    python read_headers.py exhibits/forwarded.eml   # what a lost original looks like
    python egress.py exhibits/egress-sample.csv
    python check.py                                 # fails until you answer

1. Read `briefs.md`. Name the archetype, then label each statement.
2. Fill in `register.csv` (answer, source, date) and `evidence.csv` (record, and held, missing or not requested).
3. Run `check.py` until it passes.
4. Break it: copy `register.csv` to `register-broken.csv`, mark 6.S1 as confirmed, and run
   `python check.py register-broken.csv evidence.csv`.

Use the five archetype names from section 1.1. Worked answers are in `solution/`. Try first.
