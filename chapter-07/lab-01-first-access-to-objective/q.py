"""Run one query file against case.duckdb and print each result."""
import sys, duckdb
from pathlib import Path
db = duckdb.connect(str(Path(__file__).parent / "case.duckdb"))
for f in sys.argv[1:]:
    for s in duckdb.extract_statements(Path(f).read_text()):
        r = db.execute(s)
        if s.type.name == "SELECT":
            cols = [d[0] for d in r.description]
            rows = [["" if v is None else str(v) for v in x] for x in r.fetchall()]
            w = [max([len(c)] + [len(x[i]) for x in rows]) for i, c in enumerate(cols)]
            for line in [cols] + rows:
                print("  ".join(v.ljust(w[i]) for i, v in enumerate(line)).rstrip())
            print()
