# Lab 10.1. What did they read?

Tier T0, about 3 hours, dataset DS-10. Python 3.11 or later. All data is synthetic.

    python -m pip install -r requirements.txt
    python load.py
    python q.py queries/01_identity.sql      # then 02 to 05
    python run.py starter/finding.yaml       # fails until you complete it
    python lab-changes/widen_gap.py          # break it safely
    python run.py starter/finding.yaml lab-changes/exhibits

1. Write a coverage table: what each log covers, and when.
2. Trace the supplier account across the three planes.
3. Count distinct people. Explain why `03_rows_trap.sql` gives a bigger number.
4. Find the logging gap and state what was reachable in it.
5. Draw the lineage from `08_lineage_notes.txt`, with evidence on every arrow.

To query the damaged copy, run `python load.py lab-changes/exhibits`. Worked answers are in `solution/`. Try first.
