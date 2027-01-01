"""Lab 10.1 checker. Usage: python run.py finding.yaml [exhibit_folder]"""
import csv, hashlib, sys
from pathlib import Path
import yaml

here = Path(__file__).resolve().parent
path = Path(sys.argv[1])
ex = Path(sys.argv[2]) if len(sys.argv) > 2 else here / "starter" / "exhibits"
F = yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def rows(n):
    with open(ex / n, newline="", encoding="utf-8") as h:
        return list(csv.DictReader(h))


keys = {r["object_key"] for r in rows("03_storage_log.csv")
        if r["operation"] == "GetBlob" and r["status"] in ("200", "206") and r["caller_ip"] == "198.51.100.23"}
objs = {r["obj"] for r in rows("05_inventory.csv") if r["object_key"] in keys}
content = rows("06_contents.csv")
floor = len({r["person"] for r in content if r["obj"] in objs})
ceiling = len({r["person"] for r in content})
ops = [(r["time_utc"], r["operation"]) for r in rows("02_activity_log.csv") if "diagnosticSettings" in r["operation"]]
start = next(t for t, o in ops if o.endswith("delete"))
end = next(t for t, o in ops if o.endswith("write") and t > start)

fails = []
if F.get("people_confirmed") != floor:
    fails.append("people_confirmed: not the number of distinct people in objects with a logged, successful read")
if F.get("people_possible") != ceiling:
    fails.append("people_possible: not the number of distinct people reachable while reads were not logged")
gaps = [[str(x) for x in g] for g in F.get("logging_gaps_utc") or []]
if [start, end] not in gaps:
    fails.append("logging_gaps_utc: the period with read logging off is missing or wrong")
if F.get("data_is_real") != "confirmed":
    fails.append("data_is_real: the match test supports 'confirmed', with its limits")
if "08" not in str(F.get("exhibits")) or "07" not in str(F.get("exhibits")):
    fails.append("exhibits: cite the match test (07) and the lineage notes (08)")
for key, n in (("statement", 40), ("identity", 5), ("confirmed_by", 10)):
    if len(str(F.get(key) or "").strip()) < n:
        fails.append(f"{key}: empty or too thin")
if not F.get("unknowns"):
    fails.append("unknowns: say what could not be determined, and why")
if "key" not in str(F.get("identity", "")).lower() + str(F.get("unknowns", "")).lower():
    fails.append("identity: the reads used a shared key. Say that the link to the account is by inference")
for f in fails:
    print("FAIL ", f)
if fails:
    print(f"RESULT: FAIL ({len(fails)})")
    sys.exit(1)
d = hashlib.sha256()
for p in sorted(ex.iterdir()):
    d.update(p.read_bytes())
d.update(path.read_bytes())
print("RESULT: PASS")
print("seal sha256:", d.hexdigest())
