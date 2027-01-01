"""Lab 5.1. The containment clock. Standard library only."""
import csv, json, sys

case = json.load(open("injects.json", encoding="utf-8"))
if sys.argv[1:2] == ["show"]:
    i = case["injects"][int(sys.argv[2]) - 1]
    print(f"Inject {i['n']}  {i['time']} AEDT\n{i['situation']}")
    for key, opt in i["options"].items():
        print(f"  {key}. {opt['text']}")
    sys.exit()

path = sys.argv[1] if len(sys.argv) > 1 else "decisions.csv"
choices = {r["inject"]: r for r in csv.DictReader(open(path, encoding="utf-8-sig"))}
secured, lost, problems = set(), {}, []

for i in case["injects"]:
    row = choices.get(str(i["n"]), {})
    pick = (row.get("choice") or "").strip().upper()
    if pick not in i["options"]:
        problems.append(f"inject {i['n']}: no valid choice (stopped here)")
        break
    if not (row.get("reason") or "").strip():
        problems.append(f"inject {i['n']}: no reason recorded")
    if i["needs_authority"] and not (row.get("authorised_by") or "").strip():
        problems.append(f"inject {i['n']}: no authoriser recorded")
    opt = i["options"][pick]
    for item in opt["destroys"]:
        if item not in secured:          # a copy already taken survives
            lost.setdefault(item, i["time"])
    secured.update(x for x in opt["secures"] if x not in lost)

supported = 0
for f in case["findings"]:
    ok = all(x in secured for x in f["needs"])
    supported += ok
    why = ""
    if not ok:
        gone = [f"{x} destroyed {lost[x]}" for x in f["needs"] if x in lost]
        why = "  (" + (", ".join(gone) or "never collected") + ")"
    print(f"{'SUPPORTED  ' if ok else 'UNSUPPORTED'} {f['id']:4}{f['text']}{why}")

print(f"\n{supported} of {len(case['findings'])} findings can be supported")
for p in problems:
    print("LOG GAP:", p)
