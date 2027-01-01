"""Lab 7.1 checker. Usage: python run.py findings.json [exhibit_folder]"""
import csv, hashlib, json, sys
from datetime import datetime
from pathlib import Path

here = Path(__file__).parent
fpath = Path(sys.argv[1])
ex = Path(sys.argv[2]) if len(sys.argv) > 2 else here / "starter" / "exhibits"
F = json.loads(fpath.read_text())
STATES = {"Claimed", "Recorded", "Corroborated", "Contradicted", "Unknown"}

def rows(p):
    with open(ex / p, newline="") as h: return list(csv.DictReader(h))
def t(s): return datetime.fromisoformat(s)

# What the proxy exhibit can and cannot support
proxy = rows("PXY01/proxy.csv")
stamps = sorted(t(r["time_closed"]) for r in proxy
                if "2027-03-07 16:00" <= r["time_closed"] < "2027-03-07 16:40")
silence = max((b - a).total_seconds() for a, b in zip(stamps, stamps[1:]))
proxy_gap = silence > 600

fails = []
def need(key, test, why):
    x = F.get(key, {})
    if x.get("state") not in STATES or not x.get("evidence"):
        fails.append(f"{key}: needs an evidence state and at least one exhibit"); return
    if not test(x): fails.append(f"{key}: {why}")

need("fs02_offset_seconds", lambda x: x["value"] is not None and 419 <= x["value"] <= 421
     and {"FS02/security.csv", "FW01/flows.csv"} <= set(x["evidence"]),
     "wrong offset, or not proven from paired records")
need("task_created_aedt", lambda x: x["value"] == "02:38:02",
     "not corrected for the FS02 clock")

def egress(x):
    v, src = x["value"], x["evidence"]
    if v is None or not 2.0 <= v <= 2.2: return False
    return not (proxy_gap and "PXY01/proxy.csv" in src)
need("gb_sent_out", egress, "figure is unsupported: check what left, not what was staged, "
     "and whether the cited log covers the whole window")

need("extract_records_read", lambda x: x["value"] is None and x["state"] == "Unknown",
     "read auditing was off; no exact count is possible")
need("proxy_covers_window",
     lambda x: (x["value"] is False and x["state"] == "Unknown") if proxy_gap else x["value"] is True,
     f"longest proxy silence in the window is {silence:.0f} s")

gaps = {g.get("source") for g in F.get("gaps", [])}
wanted = {"FS02 object access"} | ({"PXY01 proxy"} if proxy_gap else set())
if not wanted <= gaps:
    fails.append("gaps: register is missing " + ", ".join(sorted(wanted - gaps)))

for x in fails: print("FAIL ", x)
if fails:
    print(f"RESULT: FAIL ({len(fails)})"); sys.exit(1)
digest = hashlib.sha256()
for p in sorted(ex.rglob("*")):
    if p.is_file(): digest.update(p.read_bytes())
digest.update(fpath.read_bytes())
print("RESULT: PASS"); print("seal sha256:", digest.hexdigest())
