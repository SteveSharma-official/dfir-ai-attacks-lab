# Lab 2.1. Agent, script or person?

Tier T0, about 2.5 hours, dataset DS-02. Python 3.11 or later. All data is synthetic.

    python -m pip install -r requirements.txt
    cp -r starter work && cd work       # PowerShell: Copy-Item -Recurse starter work; cd work
    python run.py verify
    python run.py measure               # the SQL is in ../queries/measure.sql
    python run.py check                 # FAIL (4) before you answer
    python ../lab-changes/break.py      # break it safely
    python run.py check --exhibits broken
    python run.py seal

Complete `findings.yaml` and `mapping.yaml`. Thresholds in the checker suit this dataset only. They are not detection rules.
Worked answers are in `solution/`. Try first.
