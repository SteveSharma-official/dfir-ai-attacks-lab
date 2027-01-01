"""Reconcile planned hosts against collection results. Run from the lab folder."""
import collections, csv, pathlib
ex = pathlib.Path(__file__).parent / "exhibits"
def rows(n): return list(csv.DictReader(open(ex / n, encoding="utf-8")))
inventory = rows("01_inventory_cmdb.csv")
results = {r["host"]: r for r in rows("02_collection_results.csv")}
table = collections.defaultdict(collections.Counter)
for h in inventory:
    r = results.get(h["host"])
    state = r["result"] if r else "not_found"
    table[h["priority"]][state] += 1
    table["ALL"][state] += 1
    if r and r["detail"].startswith("PARTIAL"):
        table[h["priority"]]["partial"] += 1
        table["ALL"]["partial"] += 1
print(f"{'tier':5}{'planned':>8}{'collected':>11}{'(partial)':>11}{'failed':>8}{'not found':>11}")
for t in ("P1", "P2", "P3", "ALL"):
    c = table[t]
    planned = c["collected"] + c["failed"] + c["not_found"]
    print(f"{t:5}{planned:8}{c['collected']:11}{c['partial']:11}{c['failed']:8}{c['not_found']:11}")
