#!/usr/bin/env python3
"""Lab 2.1. Commands: verify, measure, check, seal.  check --exhibits broken reads another folder."""
import argparse, hashlib, json, pathlib, sys
from datetime import datetime, timezone
import duckdb, yaml

HERE = pathlib.Path(__file__).resolve().parent
LAB = next(p for p in (HERE, *HERE.parents) if (p / "evidence.lock.json").exists())
LOGS = ("log-a", "log-b", "log-c")
WORDING = {"none": "Not shown to be automated", "A1": "Consistent with automation",
           "A2": "Consistent with adaptive automation",
           "A3": "Indicates use of the named tool or its derivative",
           "A4": "An agent issued these actions", "A5": "Attributed to the named system"}
LEVELS = list(WORDING)


def sha256(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def verify(ex):
    lock = json.loads((LAB / "evidence.lock.json").read_text())["files"]
    return len(lock), [n for n, h in lock.items() if not (ex / n).is_file() or sha256(ex / n) != h]


def measure(path):
    """Parse one W3C log, run queries/measure.sql, return the measures and odd user agents."""
    rows, n = [], 0
    for line in path.read_text().splitlines():
        if line.startswith("#"):
            continue
        f, n = line.split(" "), n + 1
        rows.append((n, f"{f[0]} {f[1]}", f[3], f[4], f[5], f[9], int(f[11])))
    con = duckdb.connect()
    con.execute("CREATE TABLE w (n INT, ts TIMESTAMP, method TEXT, stem TEXT, query TEXT, ua TEXT, status INT)")
    con.executemany("INSERT INTO w VALUES (?,?,?,?,?,?,?)", rows)
    cur = con.execute((LAB / "queries" / "measure.sql").read_text())
    out = dict(zip([c[0] for c in cur.description], cur.fetchone()))
    return out, sorted({r[5] for r in rows if not r[5].startswith("Mozilla/")})


def ceiling(m, agents):
    """The highest rung this log can carry. Thresholds suit this dataset only."""
    if agents:
        return "A3"
    if m["followed by a changed request"] >= 20 and m["distinct application routes"] >= 100:
        return "A2"
    if m["image and style requests"] == 0 and m["median gap between application requests (s)"] <= 1:
        return "A1"
    return "none"


def floor(m):
    """The lowest rung that does not ignore what the log shows."""
    auto = m["image and style requests"] == 0 and m["median gap between application requests (s)"] <= 1
    return "A1" if auto else "none"


def check(doc, mapping, ex):
    problems = []
    for log in LOGS:
        f = (doc.get("findings") or {}).get(log) or {}
        level = str(f.get("level") or "")
        if level not in LEVELS:
            problems.append(f"{log}: no ladder level (none, A1 to A5)")
            continue
        m, agents = measure(ex / f"{log}.log")
        if level in ("A4", "A5"):
            problems.append(f"{log}: {level} needs a transcript or a provider's confirmation, not a web log")
        elif level == "A3" and not agents:
            problems.append(f"{log}: A3 claimed, but no user agent names a tool")
        elif LEVELS.index(level) > LEVELS.index(ceiling(m, agents)):
            problems.append(f"{log}: {level} claims more than this log can carry")
        elif LEVELS.index(level) < LEVELS.index(floor(m)):
            problems.append(f"{log}: {level} ignores tempo and missing page assets")
        if str(f.get("wording") or "").strip().rstrip(".") != WORDING[level]:
            problems.append(f"{log}: wording does not match the rung")
        if len(f.get("measures") or []) < 3:
            problems.append(f"{log}: give at least three measures")
        for key in ("basis", "alternative_tested", "limits"):
            if len(str(f.get(key) or "").strip()) < 15:
                problems.append(f"{log}: '{key}' is empty or too thin")
    state = {str(x.get("id")): str(x.get("status")) for x in mapping.get("mapping") or []}
    if state.get("T1595") != "observed":
        problems.append("mapping: the scanning behaviour (T1595) is not recorded as observed")
    for k, v in state.items():
        if v == "observed" and k != "T1595":
            problems.append(f"mapping: a web log does not show {k}; mark it hypothesis")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=["verify", "measure", "check", "seal"])
    ap.add_argument("--exhibits", default=str(HERE / "exhibits"))
    a = ap.parse_args()
    ex = pathlib.Path(a.exhibits).resolve()
    total, bad = verify(ex)
    if a.command == "verify":
        print(f"FAIL: changed or missing: {', '.join(bad)}" if bad
              else f"OK DS-02: {total} exhibits match the lock file")
        return int(bool(bad))
    if a.command == "measure":
        got = {log: measure(ex / f"{log}.log") for log in LOGS}
        print(f"{'':46}" + "".join(f"{x:>8}" for x in LOGS))
        for key in got["log-a"][0]:
            print(f"{key:46}" + "".join(f"{got[x][0][key]:>8}" for x in LOGS))
        for x in LOGS:
            print(f"{x}: user agents that are not browsers: {', '.join(got[x][1]) or 'none'}")
        return 0
    if bad:
        print(f"NOTE: not the original evidence: {', '.join(bad)}")
    doc = yaml.safe_load((HERE / "findings.yaml").read_text()) or {}
    mapping = yaml.safe_load((HERE / "mapping.yaml").read_text()) or {}
    problems = check(doc, mapping, ex)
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
                  "findings": sha256(HERE / "findings.yaml"), "mapping": sha256(HERE / "mapping.yaml"),
                  "measures": {x: measure(ex / f"{x}.log")[0] for x in LOGS}}
        out = HERE / "seal.json"
        out.write_bytes((json.dumps(report, indent=2) + "\n").encode())
        print(f"Sealed: {out.name}  sha256 {sha256(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
