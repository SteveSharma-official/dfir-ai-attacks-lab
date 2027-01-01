#!/usr/bin/env python3
"""Lab 18.1 capstone.  Commands: verify, index, check, seal."""
import argparse, hashlib, json, pathlib, sys
from datetime import datetime, timezone

import yaml

HERE = pathlib.Path(__file__).resolve().parent
LAB = next(p for p in (HERE, *HERE.parents) if (p / "evidence.lock.json").exists())
STATES = ("claimed", "recorded", "corroborated", "contradicted", "unknown")
# id: (accepted answers, state, exhibits that must all be cited)
TRUTH = {
    "F01": ({"mfa-reset"}, "corroborated", {"E06", "E07"}),
    "F02": ({"not-established"}, "unknown", {"E06"}),
    "F03": ({"A4"}, "corroborated", {"E14", "E01"}),
    "F04": ({"10.20.30.21"}, "corroborated", {"E03"}),
    "F05": ({"6.4"}, "recorded", {"E08"}),
    "F06": ({"2.1"}, "recorded", {"E09"}),
    "F07": ({"212000"}, "corroborated", {"E12"}),
    "F08": ({"unknown"}, "unknown", {"E10", "E11"}),
    "F09": ({"1"}, "contradicted", {"E14", "E15"}),
    "F10": ({"11"}, "unknown", {"E14", "E19"}),
    "F11": ({"yes"}, "corroborated", {"E18"}),
    "F12": ({"not-observed"}, "unknown", {"E04", "E20"}),
    "F13": ({"not-observed"}, "unknown", {"E20"}),
}
AFTER_LATE = {
    "F12": ({"used"}, "corroborated", {"L01", "L02"}),
    "F13": ({"observed"}, "recorded", {"L02"}),
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    lock = json.loads((LAB / "evidence.lock.json").read_text())["files"]
    ex = HERE / "exhibits"
    return len(lock), [n for n, h in lock.items() if not (ex / n).is_file() or sha256(ex / n) != h]


def check(doc, late):
    truth = dict(TRUTH, **(AFTER_LATE if late else {}))
    got = doc.get("findings") or {}
    problems = []
    for fid, (answers, state, needed) in truth.items():
        f = got.get(fid) or {}
        ans, st = str(f.get("answer") or "").strip(), str(f.get("state") or "").strip()
        if not ans or st not in STATES:
            problems.append(f"{fid}: no answer or no valid state")
            continue
        if ans not in answers:
            problems.append(f"{fid}: '{ans}' is not what the exhibits support")
        if st != state:
            problems.append(f"{fid}: state '{st}' does not fit the cited evidence")
        cited = {str(x).split(":")[0] for x in f.get("exhibits") or []}
        if needed - cited:
            problems.append(f"{fid}: a needed exhibit is not cited")
        if len(str(f.get("limits") or "").strip()) < 20:
            problems.append(f"{fid}: 'limits' is empty or too thin")
    if late:
        logged = {str(c.get("finding")) for c in doc.get("corrections") or []
                  if all(str(c.get(k) or "").strip() for k in ("was", "now", "why", "date", "told"))}
        for fid in ("F12", "F13"):
            if fid not in logged:
                problems.append(f"{fid}: changed after a late exhibit, with no complete correction record")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=["verify", "index", "check", "seal"])
    a = ap.parse_args()
    total, bad = verify()
    if a.command == "verify":
        print(f"FAIL: changed or missing: {', '.join(bad)}" if bad
              else f"OK   DS-18: {total} exhibits match the lock file")
        return int(bool(bad))
    late = (HERE / "late").is_dir()
    files = sorted((HERE / "exhibits").iterdir()) + (sorted((HERE / "late").iterdir()) if late else [])
    if a.command == "index":
        for p in files:
            print(f"{p.name:<36}{p.stat().st_size:>9}  {sha256(p)[:16]}")
        return 0
    if bad:
        print(f"FAIL: original exhibits changed: {', '.join(bad)}")
        return 1
    doc = yaml.safe_load((HERE / "findings.yaml").read_text()) or {}
    problems = check(doc, late)
    if late:
        print("Late exhibits present: findings are tested against them.")
    if problems:
        print(f"FAIL ({len(problems)})")
        for p in problems:
            print("  - " + p)
        return 1
    print("PASS")
    if a.command == "seal":
        report = {"sealed_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  "exhibits": {p.name: sha256(p) for p in files},
                  "findings": sha256(HERE / "findings.yaml")}
        out = HERE / "seal.json"
        out.write_bytes((json.dumps(report, indent=2) + "\n").encode())
        print(f"Sealed: {out.name}  sha256 {sha256(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
