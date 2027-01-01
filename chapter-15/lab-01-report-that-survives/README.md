# Lab 15.1. Write it, then attack it

Tier T0, about 3.5 hours, dataset DS-15. Python 3.11 or later. All data is synthetic.

    python -m pip install -r requirements.txt
    python make_exhibits.py
    python lint.py
    python lint.py --withdraw EX-15-02  # break it safely

Write your own findings before you read `findings.yaml` and `summary.md`. They are a competent draft with at least one
flaw left in. Answer `challenge-questions.md` in `response-to-challenge.md`. A passing lint is not a review.
