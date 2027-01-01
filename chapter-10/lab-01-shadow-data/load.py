"""Verify DS-10 and load it into case.duckdb. Usage: python load.py [exhibit_folder]"""
import hashlib, json, sys
from pathlib import Path
import duckdb

here = Path(__file__).resolve().parent
ex = Path(sys.argv[1]) if len(sys.argv) > 1 else here / "starter" / "exhibits"
for name, want in json.loads((here / "evidence.lock.json").read_text())["files"].items():
    p = ex / name
    if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != want:
        print("WARNING: missing or changed:", name)
db = here / "case.duckdb"
db.unlink(missing_ok=True)
con = duckdb.connect(str(db))
for table, name in (("signins", "01_signins"), ("activity", "02_activity_log"), ("reads", "03_storage_log"),
                    ("m365", "04_m365_audit"), ("inventory", "05_inventory"), ("contents", "06_contents"), ("match_test", "07_match_test")):
    con.execute(f"CREATE TABLE {table} AS SELECT * FROM read_csv('{(ex / (name + '.csv')).as_posix()}', header=true, all_varchar=true)")
    print(f"{table:<11}{con.execute(f'SELECT count(*) FROM {table}').fetchone()[0]:>7} rows")
