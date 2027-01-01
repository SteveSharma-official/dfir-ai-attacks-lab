"""Lab 11.1 checker. Usage: python run.py register.json [exhibit_folder]"""
import hashlib, json, sys
from pathlib import Path
here = Path(__file__).parent
F = json.loads(Path(sys.argv[1]).read_text())
ex = Path(sys.argv[2]) if len(sys.argv) > 2 else here / "starter" / "exhibits"
have = {p.name.split("_")[0] for p in ex.rglob("*.*") if p.suffix in (".csv", ".json", ".md")}
e1 = "E1" in have   # a screenshot is not a queryable exhibit

# state, and the exhibits that must be cited to earn it
KEY = {"A1": ("Claimed", set()), "A2": ("Recorded" if e1 else "Claimed", {"E1"} if e1 else set()),
       "A3": ("Contradicted", {"O1"}), "A4": ("Corroborated", {"E2", "O1"}),
       "A5": ("Contradicted", {"O2", "O6"}), "A6": ("Contradicted", {"E1", "E4"}) if e1 else ("Unknown", {"E4"}),
       "A7": ("Claimed", set())}
fails = []
reg = F.get("assertions", {})
for a, (state, cite) in KEY.items():
    x = reg.get(a, {}); got = set(x.get("exhibits", []))
    if not x.get("state"): fails.append(f"{a}: not graded")
    elif got - have: fails.append(f"{a}: cites {sorted(got - have)}, not available as data")
    elif x["state"] != state: fails.append(f"{a}: '{x['state']}' is not supported by the exhibits")
    elif not cite <= got: fails.append(f"{a}: cite the records that justify this grade")

n = F.get("notice", {})
checks = {"sent_aedt": bool(n.get("sent_aedt")),
    "period_from": n.get("period_from", "9999") <= "2027-01-18",
    "systems": {"gateway", "identity", "workspace", "email", "endpoint"} <= set(n.get("systems", [])),
    "suspend_deletion": n.get("suspend_deletion") is True,
    "format_and_hashes": n.get("native_format") is True and n.get("sha256") is True,
    "time_zone": n.get("state_time_zone") is True,
    "contact_and_deadline": bool(n.get("contact")) and bool(n.get("reply_by_aedt"))}
bad = [k for k, ok in checks.items() if not ok]
if bad: fails.append("notice: incomplete: " + ", ".join(bad))
if F.get("classification") != {"night_sign_in": "suspected intrusion", "offshore_access": "contract breach"}:
    fails.append("classification: separate the 8 March sign-in from the offshore access")
for x in fails: print("FAIL ", x)
if fails: print(f"RESULT: FAIL ({len(fails)})"); sys.exit(1)
d = hashlib.sha256()
for p in sorted(ex.rglob("*")):
    if p.is_file(): d.update(p.read_bytes())
d.update(Path(sys.argv[1]).read_bytes())
print("RESULT: PASS"); print("seal sha256:", d.hexdigest())
