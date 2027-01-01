"""Convert Sigma rules with pySigma and replay them over JSON-lines logs in SQLite.
Usage: python detect.py [rules_folder] [--map mapping.yml] [--logs folder]"""
import argparse, json, sqlite3
from pathlib import Path
from sigma.backends.sqlite import sqliteBackend
from sigma.collection import SigmaCollection
from sigma.processing.pipeline import ProcessingPipeline

here = Path(__file__).parent
FIELDS = ["timestamp", "host", "EventID", "TargetUserName", "SubjectUserName", "IpAddress",
          "ServiceName", "TicketEncryptionType", "ParentProcessName", "NewProcessName",
          "CommandLine", "Properties"]

def load(path):
    rows = [json.loads(x) for x in path.read_text().splitlines()]
    cols = FIELDS + sorted({k for r in rows for k in r} - set(FIELDS))
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE logs (" + ", ".join(f'"{c}"' for c in cols) + ")")
    db.executemany(f"INSERT INTO logs VALUES ({','.join('?' * len(cols))})",
                   [[r.get(c) for c in cols] for r in rows])
    return db

def run(rules, logs=None, mapping=None):
    """Return {rule title: (alerts on attack, alerts on clean)}."""
    logs = Path(logs or here / "starter" / "exhibits")
    data = [load(logs / "attack.jsonl"), load(logs / "clean.jsonl")]
    out = {}
    for path in sorted(Path(rules).glob("*.yml")):
        pipe = ProcessingPipeline.from_yaml(Path(mapping).read_text()) if mapping else None
        rule = SigmaCollection.from_yaml(path.read_text())
        queries = sqliteBackend(pipe).convert(rule)
        sql = queries[-1].replace("<TABLE_NAME>", "logs")
        out[path.stem] = tuple(len(db.execute(sql).fetchall()) for db in data)
    return out

if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("rules", nargs="?", default=str(here / "rules"))
    a.add_argument("--map"); a.add_argument("--logs")
    x = a.parse_args()
    print(f"{'rule':24}{'attack':>8}{'clean (14 days)':>18}")
    for name, (hit, fp) in run(x.rules, x.logs, x.map).items():
        print(f"{name:24}{hit:>8}{fp:>18}")
