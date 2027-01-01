"""Load every CSV in DS-11 into case.duckdb."""
import sys
from pathlib import Path
import duckdb
here = Path(__file__).parent
ex = Path(sys.argv[1]) if len(sys.argv) > 1 else here / "starter" / "exhibits"
db = duckdb.connect(str(here / "case.duckdb"))
for table, f in [("gateway", "supplier/E1_gateway_log.csv"), ("supplier_idp", "supplier/E2_identity_signins.csv"),
                 ("access_list", "supplier/E4_workspace_access.csv"), ("entra", "vchg/O1_entra_signins.csv"),
                 ("transfers", "vchg/O2_transfer_log.csv"), ("register", "vchg/O4_data_register.csv")]:
    p = ex / f
    db.execute(f"DROP TABLE IF EXISTS {table}")
    if not p.exists():
        print(f"MISSING  {f}: table {table} not loaded"); continue
    db.execute(f"CREATE TABLE {table} AS SELECT * FROM read_csv('{p}', header=true, all_varchar=true)")
    print(f"{table:13}{db.execute(f'SELECT count(*) FROM {table}').fetchone()[0]:>4} rows")
