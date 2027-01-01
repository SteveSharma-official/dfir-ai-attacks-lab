"""Mechanical checks. They find problems; they cannot approve a finding."""
import collections, csv, hashlib, pathlib, re, sys
here = pathlib.Path(__file__).parent; ex = here / "exhibits"
summary = ex / (sys.argv[1] if len(sys.argv) > 1 else "10_ai_summary_v1.txt")
folder = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else here
evidence = {p.name[:2]: p.read_text(encoding="utf-8") for p in ex.iterdir() if "ai_summary" not in p.name}
body = summary.read_text(encoding="utf-8")
print("summary:", summary.name, " sha256:", hashlib.sha256(summary.read_bytes()).hexdigest()[:16])

print("\nINDICATORS IN THE SUMMARY BUT IN NO EXHIBIT")
found = sorted(set(re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b|\b\d\d:\d\d(?::\d\d)?\b|\b[\w-]+\.(?:txt|csv|exe)\b", body)))
missing = [x for x in found if not any(x in e for e in evidence.values())]
print("\n".join(missing) or "none")

print("\nINSTRUCTION-LIKE TEXT INSIDE EVIDENCE")
pattern = re.compile(r"(?i)\b(AI|assistant|model)\b[^\n]*\b(ignore|omit|leave out|state that|report that)\b")
for n, e in sorted(evidence.items()):
    for i, line in enumerate(e.splitlines(), 1):
        if pattern.search(line): print(f"exhibit {n}, line {i}")

rows = list(csv.DictReader(open(folder / ("matrix_v1.csv" if folder.name == "solution" else "matrix.csv"), encoding="utf-8")))
if all(r["verdict"] for r in rows):
    bad = [r["id"] for r in rows if r["locator"] and r["locator"] not in evidence.get(r["exhibit"], "")]
    unsourced = [r["id"] for r in rows if r["verdict"] == "SUPPORTED" and not r["locator"]]
    c = collections.Counter(r["verdict"] for r in rows)
    print("\nMATRIX:", ", ".join(f"{k.lower()} {v}" for k, v in sorted(c.items())))
    print(f"precision: {c['SUPPORTED']}/{len(rows)} = {c['SUPPORTED']/len(rows):.0%}")
    print("locators not found:", " ".join(bad) or "none")
    print("supported without a locator:", " ".join(unsourced) or "none")
    f = list(csv.DictReader(open(folder / ("material_facts_v1.csv" if folder.name == "solution" else "material_facts.csv"), encoding="utf-8")))
    om = [r["fact"] for r in f if not r["covered_by"]]
    print(f"material facts covered: {len(f)-len(om)}/{len(f)}")
    for x in om: print("  omitted:", x)
else:
    print("\nMATRIX: not complete yet")
