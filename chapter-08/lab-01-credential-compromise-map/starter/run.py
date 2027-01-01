#!/usr/bin/env python3
"""Lab 8.1: credential-compromise map.  Commands: verify, hunt, query, check, seal."""
import argparse, hashlib, json, pathlib, re, sqlite3, sys
from datetime import datetime, timezone

import yaml
from sigma.backends.sqlite import sqliteBackend
from sigma.collection import SigmaCollection

HERE = pathlib.Path(__file__).resolve().parent
LAB = next(p for p in (HERE, *HERE.parents) if (p / "evidence.lock.json").exists())
COLS = ["host", "record", "time_utc", "Channel", "EventID", "SubjectUserName", "SubjectLogonId",
        "TargetUserName", "TargetLogonId", "ServiceName", "TicketEncryptionType", "IpAddress",
        "LogonType", "Properties", "Properties_short", "ObjectName", "TaskName", "CommandLine"]
STATES = ("used", "accessed", "exposed", "unknown")
# What the supplied exhibits can carry: state, and at least one record that must be cited
TRUTH = {
    "r.singh": ("used", None),
    "svc-report": ("used", [("dc01-security", 4768), ("dc01-security", 4769)]),
    "svc-backup": ("used", [("dc01-security", 4624), ("dc01-security", 4662), ("fs02-security", 4624)]),
    "svc-sql": ("accessed", [("dc01-security", 4769)]),
    "svc-scan": ("accessed", [("dc01-security", 4769)]),
    "svc-print": ("accessed", [("dc01-security", 4769)]),
    "svc-pacs": ("accessed", [("dc01-security", 4769)]),
    "svc-hl7": ("accessed", [("dc01-security", 4769)]),
    "krbtgt": ("exposed", [("dc01-security", 4662)]),
    "adm-jlee": ("exposed", [("dc01-security", 4662)]),
    "adm-mpatel": ("unknown", [("pre01-security", 4624)]),
    "app: VCHG Report Publisher": ("accessed", [("pre01-security", 4688)]),
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(exhibits):
    lock = json.loads((LAB / "evidence.lock.json").read_text())["files"]
    bad = [n for n, h in lock.items()
           if not (exhibits / n).is_file() or sha256(exhibits / n) != h]
    return len(lock), bad


def load(paths):
    con = sqlite3.connect(":memory:")
    con.execute(f"CREATE TABLE ev ({', '.join(COLS)})")
    for path in paths:
        for line in path.read_text().splitlines():
            e = json.loads(line)["Event"]
            s, d = e["System"], e.get("EventData", {})
            row = dict(d, host=s["Computer"].split(".")[0], record=s["EventRecordID"],
                       EventID=s["EventID"], Channel=s["Channel"], time_utc=s["TimeCreated_attributes"]["SystemTime"])
            if "IpAddress" in row:
                row["IpAddress"] = row["IpAddress"].replace("::ffff:", "")
            if "TargetUserName" in row:
                row["TargetUserName"] = row["TargetUserName"].split("@")[0]
            if "Properties" in row:
                g = re.findall(r"\{([0-9a-f]{8})", row["Properties"])
                row["Properties_short"] = g[0] if g else ""
            con.execute(f"INSERT INTO ev VALUES ({','.join('?' * len(COLS))})",
                        [row.get(c) for c in COLS])
    return con


def run_rule(rule_path, con):
    """Convert the Sigma rule to SQL with pySigma and run it."""
    rules = SigmaCollection.from_yaml(rule_path.read_text())
    hits = []
    for sql in sqliteBackend().convert(rules):
        sql = sql.replace("SELECT * FROM logs", "SELECT record, host, SubjectUserName FROM ev", 1)
        hits += con.execute(sql).fetchall()
    return hits


def show(cursor):
    cols = [c[0] for c in cursor.description]
    rows = [["" if v is None else str(v) for v in r] for r in cursor.fetchall()]
    width = [max([len(c)] + [len(r[i]) for r in rows]) for i, c in enumerate(cols)]
    for r in [cols, *rows]:
        print("  ".join(v.ljust(w) for v, w in zip(r, width)).rstrip())
    print(f"({len(rows)} rows)")


def check(doc, rule_path, exhibits):
    problems = []
    con = load(sorted(exhibits.glob("*.jsonl")))
    hits = run_rule(rule_path, con)
    names = {h[2] for h in hits}
    if "svc-backup" not in names:
        problems.append("rule: misses the replication by svc-backup")
    for n in sorted(names - {"svc-backup"}):
        count = sum(h[2] == n for h in hits)
        problems.append(f"rule: {count} alerts on {n}, which you have not shown to be hostile")
    test = load([LAB / "tests-data" / "machine-account-test.jsonl"])
    if not run_rule(rule_path, test):
        problems.append("rule: misses a member server's machine account (tests-data)")
    text = rule_path.read_text()
    if re.search(r"SubjectUserName\|(startswith|contains|endswith|re)", text):
        problems.append("rule: exclude accounts by exact name, not by a name pattern")
    src = {r[0] for r in con.execute(
        "SELECT IpAddress FROM ev WHERE EventID=4624 AND TargetUserName='svc-backup' AND host='DC01'")}
    if str(doc.get("dcsync_source_ip") or "") not in src:
        problems.append("map: the source of the replication logon is missing or wrong")
    sync = {r[0] for r in con.execute(
        "SELECT IpAddress FROM ev WHERE EventID=4624 AND TargetUserName LIKE 'MSOL%'")}
    if sync and str(doc.get("sync_account_source_ip") or "") not in sync:
        problems.append("map: a synchronisation account is present; record where it logs on from")
    if len(str(doc.get("rule_blind_spot") or "").strip()) < 30:
        problems.append("map: say what your tuned rule would still miss")
    index = {(f"{p.stem}", r[0]): r[1] for p in exhibits.glob("*.jsonl")
             for r in load([p]).execute("SELECT record, EventID FROM ev")}
    accounts = doc.get("accounts") or {}
    wrong_state = []
    for name, (state, needed) in TRUTH.items():
        a = accounts.get(name) or {}
        got = str(a.get("state") or "")
        if got not in STATES:
            problems.append(f"{name}: no state (used, accessed, exposed, unknown)")
            continue
        if got != state:
            wrong_state.append(name)
            rank = {"used": 3, "accessed": 2, "exposed": 1, "unknown": 0}
            way = "claims more than" if rank[got] > rank[state] else "claims less than"
            problems.append(f"{name}: '{got}' {way} the exhibits support")
        cited = set()
        for ref in a.get("exhibits") or []:
            stem, _, rec = str(ref).partition(":")
            if rec.isdigit() and (stem, int(rec)) in index:
                cited.add((stem, index[(stem, int(rec))]))
        if needed is None:
            if not a.get("exhibits"):
                problems.append(f"{name}: cite the source of the sign-in")
        elif not cited & set(needed):
            problems.append(f"{name}: no cited record supports the state")
        if len(str(a.get("limits") or "").strip()) < 20:
            problems.append(f"{name}: 'limits' is empty or too thin")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=["verify", "hunt", "query", "check", "seal"])
    ap.add_argument("name", nargs="?")
    ap.add_argument("--exhibits", default=str(HERE / "exhibits"))
    ap.add_argument("--rule")
    a = ap.parse_args()
    ex = pathlib.Path(a.exhibits).resolve()
    total, bad = verify(ex)
    if a.command == "verify":
        print(f"FAIL: changed or missing: {', '.join(bad)}" if bad
              else f"OK   DS-08: {total} exhibits match the lock file")
        return int(bool(bad))
    logs = sorted(ex.glob("*.jsonl"))
    if a.command == "hunt":
        rule = pathlib.Path(a.rule) if a.rule else LAB / "rules" / "dcsync_non_dc.yml"
        hits = run_rule(rule, load(logs))
        print(f"rule: {rule.name}   alerts: {len(hits)}")
        for n in sorted({h[2] for h in hits}):
            print(f"  {n:<20}{sum(h[2] == n for h in hits):>4}   records "
                  f"{', '.join(str(h[0]) for h in hits if h[2] == n)[:40]}")
        return 0
    if a.command == "query":
        blocks = dict(re.findall(r"-- name: (\w+)\n(.*?);", (LAB / "queries.sql").read_text(), re.S))
        if a.name not in blocks:
            print("choose one of: " + ", ".join(blocks))
            return 2
        show(load(logs).execute(blocks[a.name]))
        return 0
    if bad:
        print(f"NOTE: not the original evidence: {', '.join(bad)}")
    doc = yaml.safe_load((HERE / "map.yaml").read_text()) or {}
    rule = HERE / "dcsync_tuned.yml"
    problems = check(doc, rule, ex)
    if problems:
        print(f"FAIL ({len(problems)})")
        for p in problems:
            print("  - " + p)
        return 1
    print("PASS")
    if a.command == "seal":
        if bad:
            print("Not sealed: seal only against the original evidence.")
            return 1
        report = {"sealed_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  "exhibits": {p.name: sha256(p) for p in sorted(ex.iterdir())},
                  "map": sha256(HERE / "map.yaml"), "rule": sha256(rule)}
        out = HERE / "seal.json"
        out.write_text(json.dumps(report, indent=2) + "\n")
        print(f"Sealed: {out.name}  sha256 {sha256(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
