# Lab 6.1. Four-hour triage

Tier T0 for the core path, about 4 hours, dataset DS-06. Python 3.11 or later. All data is synthetic.

DS-06 is a **triage pack of saved tool output**. It is not a memory image, and the tools were not run to make it.
The task is the part that fails most often in practice: registering versions, reconciling tools and choosing verbs.

    python -m pip install -r requirements.txt
    cp -r starter work && cd work       # PowerShell: Copy-Item -Recurse starter work; cd work
    python run.py verify
    python run.py compare               # four tools, one record
    python run.py check                 # fails until you complete register.yaml and findings.yaml
    python ../lab-changes/new_parser.py # break it safely
    python run.py check --exhibits broken
    python run.py seal

Version labels in DS-06 are part of the exercise. `99.0-lab` is invented.

Worked answers are in `solution/`. Try first.

**Tool practice (T1, optional).** Run Volatility 3, Hayabusa and Dissect on a practice image you are licensed to use,
or on memory captured from your own test machine. Save the outputs, then fill in the same register and findings files.
