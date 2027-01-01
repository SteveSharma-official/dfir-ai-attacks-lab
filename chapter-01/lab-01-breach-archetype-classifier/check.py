"""Lab 1.1 checker. Usage: python check.py [register.csv] [evidence.csv]
It compares your labels with a key. It cannot judge your reasoning."""
import csv, sys

ARCH = {"1": {"data theft with extortion"}, "2": {"service disruption"}, "3": {"exposed data store"},
        "4": {"supplier compromise"}, "5": {"autonomous intrusion"}, "6": {"data theft with extortion"}}
KEY = {"1": "confirmed claimed stated inferred", "2": "confirmed stated inferred claimed",
       "3": "confirmed stated inferred confirmed", "4": "confirmed stated inferred claimed",
       "5": "confirmed stated claimed inferred", "6": "claimed stated confirmed inferred"}
LABELS = {"confirmed", "stated", "claimed", "inferred"}


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


reg = {(r["brief"], r["item"]): r for r in rows(sys.argv[1] if len(sys.argv) > 1 else "register.csv")}
ev = rows(sys.argv[2] if len(sys.argv) > 2 else "evidence.csv")
bad = []
for b in KEY:
    a = reg.get((b, "archetype"), {}).get("answer", "").lower()
    if not a:
        bad.append(f"{b}.archetype no answer")
    elif a not in ARCH[b]:
        bad.append(f"{b}.archetype differs from the key: write down why, then reread section 1.1")
    for n, want in enumerate(KEY[b].split(), 1):
        r = reg.get((b, f"S{n}"), {})
        a = r.get("answer", "").lower()
        if not a:
            bad.append(f"{b}.S{n} no answer")
        elif a not in LABELS:
            bad.append(f"{b}.S{n} use confirmed, stated, claimed or inferred")
        elif want == "claimed" and a == "confirmed":
            bad.append(f"{b}.S{n} STOP: an actor claim is recorded as confirmed")
        elif a != want:
            bad.append(f"{b}.S{n} differs from the key: who is speaking, and what do you hold?")
        elif not (r.get("source") and r.get("date")):
            bad.append(f"{b}.S{n} add the source and the date")
    good = [e for e in ev if e["brief"] == b and e["record"] and e["status"].lower() in ("held", "missing", "not requested")]
    if len(good) < 3:
        bad.append(f"{b}.evidence fewer than three expected records")
for line in bad[:12]:
    print(line)
if len(bad) > 12:
    print(f"... and {len(bad) - 12} more")
print(f"FAIL: {len(bad)} to fix" if bad else "PASS: register and evidence list")
sys.exit(bool(bad))
