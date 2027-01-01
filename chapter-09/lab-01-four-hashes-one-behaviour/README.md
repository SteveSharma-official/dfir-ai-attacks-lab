# Lab 9.1. Four hashes, one behaviour

Tier T0, about 3 hours, dataset DS-09. Python 3.11 or later.

**Nothing here is malware.** The samples are harmless simulators. They write marked files under the lab folder and try one
connection to your own machine (127.0.0.1). `trace.py` is not a sandbox: never use it on unknown code.

    python -m pip install -r requirements.txt
    python make_samples.py
    python trace.py samples/variant_1.py traces/variant_1.jsonl
    python run_tests.py                 # one wrong verdict is expected, and it is the point

Write your own rules over the ones in `rules/`, test them, then complete `authorship-statement.md`.
Optional: compile `capa/benign.c` and compare what capa reports with the source.
