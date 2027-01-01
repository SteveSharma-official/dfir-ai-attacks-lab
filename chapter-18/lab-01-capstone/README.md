# Lab 18.1. Capstone: full investigation and board briefing

Tier T1. Allow about 8 hours. All data is synthetic. No real organisation, person or victim is represented.

## Needs
Python 3.11 or later, and `pip install -r requirements.txt` (PyYAML). Keep the `shared/generators` folder from the same download: the late-evidence step uses it.

## Run it
From this folder:

```
python -m pip install -r requirements.txt
cp -r starter work            # PowerShell: Copy-Item -Recurse starter work
cd work
python run.py verify          # expect: OK   DS-18: 20 exhibits match the lock file
python run.py index
python run.py check           # expect: FAIL (13) before you answer
```

Complete `findings.yaml`, write your report and board brief, and reach `PASS`. Only then:

```
python ../lab-changes/break.py
python run.py check           # expect: FAIL, late exhibits present
```

Correct the findings, record each change under `corrections` (finding, was, now, why, date, told), reach `PASS`, then `python run.py seal`.

## Hand in
Report, exhibit register, board brief, answers to the fifteen questions, `findings.yaml` and `seal.json`.

## What the checker does not do
It tests the short answers, their states, the key exhibits cited and that a limit is written. It does not judge your report, your brief or your answers to the questions.

Do not open `solution/` until you have sealed your work.
