# Lab 11.1. Interrogate the supplier pack

Tier T0, about 2.5 hours, dataset DS-11. All data is synthetic and fictional.
Needs Python 3.11+ and `pip install duckdb==2.0.1`.

    python generate.py
    python load.py
    python q.py queries/02_night.sql
    python run.py starter/register.json       # fails until complete
    python lab-changes/screenshot_swap.py     # break it safely
    python run.py solution/register.json lab-changes/exhibits
    python run.py lab-changes/register_repaired.json lab-changes/exhibits

Start with starter/exhibits/supplier/S0_incident_statement.md.
solution/ and lab-changes/ contain worked answers: try first.
