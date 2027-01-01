"""Load DS-07 into case.duckdb, export Parquet, verify hashes first."""
import hashlib, json, sys
from pathlib import Path
import duckdb

here = Path(__file__).parent
ex = Path(sys.argv[1]) if len(sys.argv) > 1 else here / "starter" / "exhibits"
lock = json.loads((here / "evidence.lock.json").read_text())
for name, want in lock.items():
    p = ex / name
    if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != want:
        print(f"WARNING  {name}: missing or differs from the lock file")

db = duckdb.connect(str(here / "case.duckdb"))
def q(p): return str(ex / p).replace("'", "''")
db.execute(f"""CREATE OR REPLACE TABLE win AS SELECT * FROM read_csv(
  ['{q('DC01/security.csv')}','{q('FS02/security.csv')}','{q('PRE01/security.csv')}'],
  header=true, types={{'src_port':'INTEGER','logon_id':'VARCHAR'}})""")
for table, path in [("flows", "FW01/flows.csv"), ("proxy", "PXY01/proxy.csv"),
                    ("mft", "FS02/mft.csv")]:
    db.execute(f"CREATE OR REPLACE TABLE {table} AS SELECT * FROM read_csv('{q(path)}', header=true)")
db.execute(f"COPY win TO '{here / 'win.parquet'}' (FORMAT parquet)")
for t in ["win", "flows", "proxy", "mft"]:
    print(f"{t:6} {db.execute(f'SELECT count(*) FROM {t}').fetchone()[0]:>4} rows")
