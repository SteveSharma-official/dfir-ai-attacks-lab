"""Lab 17.1 checker. Usage: python run.py findings.json rules_folder [--map m.yml] [--logs folder]"""
import argparse, csv, hashlib, json, statistics
from datetime import datetime
from pathlib import Path
from detect import run
here = Path(__file__).parent
a = argparse.ArgumentParser()
a.add_argument("findings"); a.add_argument("rules"); a.add_argument("--map"); a.add_argument("--logs")
x = a.parse_args()
F = json.loads(Path(x.findings).read_text())
logs = Path(x.logs or here / "starter" / "exhibits")
fails = []
results = run(x.rules, logs, x.map)
for name, (hit, fp) in results.items():
    if not hit: fails.append(f"{name}: no alert on the attack replay")
    if fp: fails.append(f"{name}: {fp} alerts on 14 clean days")
    if not F.get("tuning", {}).get(name, {}).get("blind_spot"):
        fails.append(f"{name}: state what the tuned rule can still miss")

with open(logs / "incident_register.csv") as h: reg = list(csv.DictReader(h))
t = lambda s: datetime.strptime(s, "%Y-%m-%d %H:%M")
known = [(t(r["detected"]) - t(r["first_activity"])).total_seconds() / 3600 for r in reg if r["first_activity"]]
m = F.get("metrics", {})
want = {"incidents": len(reg), "onset_known": len(known), "onset_unknown": len(reg) - len(known),
        "median_detect_hours": round(statistics.median(known), 1)}
for k, v in want.items():
    if m.get(k) != v: fails.append(f"metrics: {k} is missing or wrong")
inv = F.get("investment", {})
if not (inv.get("change") and inv.get("behaviours") and inv.get("evidence") and inv.get("proof_of_completion")):
    fails.append("investment: name the change, behaviours, evidence and proof of completion")
for f_ in fails: print("FAIL ", f_)
if fails: print(f"RESULT: FAIL ({len(fails)})"); raise SystemExit(1)
d = hashlib.sha256()
for p in sorted(Path(x.rules).glob("*.yml")) + sorted(logs.iterdir()) + [Path(x.findings)]:
    d.update(p.read_bytes())
print("RESULT: PASS"); print("seal sha256:", d.hexdigest())
