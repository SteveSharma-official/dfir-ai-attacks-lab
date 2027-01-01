# Lab 17.1. Finding to detection

Tier T0, about 3 hours, dataset DS-17. All data is synthetic and fictional.
Needs Python 3.11+ and:
    pip install pysigma==2.6.0 pysigma-backend-sqlite==2.4.0

    python generate.py
    python detect.py rules                                  # naive rules
    python run.py starter/findings.json rules               # fails
    python lab-changes/product_update.py                    # break it safely
    python run.py solution/findings.json solution/rules --logs lab-changes/exhibits
    python run.py solution/findings.json solution/rules --logs lab-changes/exhibits --map lab-changes/mapping.yml

Rule 2 needs correlation support in the backend.
solution/ and lab-changes/ contain worked answers: try first.
