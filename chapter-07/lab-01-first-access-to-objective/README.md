# Lab 7.1. First access to objective

Tier T1, about 4 hours, dataset DS-07. All data is synthetic and fictional.
Needs Python 3.11+ and `pip install duckdb==2.0.1`. Plaso 20261229 is optional.

    python generate.py                       # rebuild DS-07 and evidence.lock.json
    python load.py                           # verify hashes, load case.duckdb
    python q.py queries/02_offset_flows.sql  # run any query
    python run.py starter/findings.json      # fails until you complete it
    python lab-changes/drop_proxy_window.py  # break it safely
    python run.py solution/findings.json lab-changes/exhibits
    python run.py lab-changes/findings_repaired.json lab-changes/exhibits

Times in the exhibits are each source's own clock. CSV times are UTC, except
where a clock is wrong. PRE01/pfirewall.log is in Victorian local time.
solution/ and lab-changes/ contain worked answers: try first.
