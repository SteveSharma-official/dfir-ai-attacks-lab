#!/usr/bin/env python3
"""Lab 6.1. Commands: verify, compare, check, seal.  --exhibits reads another folder."""
import argparse, csv, hashlib, json, pathlib, re, sys
from datetime import datetime, timedelta, timezone
import yaml

HERE = pathlib.Path(__file__).resolve().parent
LAB = next(p for p in (HERE, *HERE.parents) if (p / "evidence.lock.json").exists())
STATES = ("corroborated", "recorded", "claimed", "contradicted", "unknown")
# state, one of these sets of exhibits must be cited, recorded time where one is needed
KEY = {"F-06-01": ("recorded", [{"evtx_tool_a", "evtx_tool_b"}, {"evtx_tool_b", "evtx_tool_c"}, {"evtx_tool_a", "evtx_tool_c"}], "2027-03-07T15:44:58"),
       "F-06-02": ("corroborated", [{"mem_pslist", "prefetch"}, {"mem_cmdline", "prefetch"}], "2027-03-07T15:45:04"),
       "F-06-03": ("corroborated", [{"mem_psscan", "prefetch"}], "2027-03-07T15:55:00"),
       "F-06-04": ("recorded", [{"amcache"}], None),
       "F-06-05": ("unknown", [{"mem_netscan"}], None)}
TOO_MUCH = {"F-06-04": r"\b(ran|run|executed|launched|used)\b", "F-06-05": r"\b(sent|stole|exfiltrated|left the network)\b"}


def sha256(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def verify(ex):
    lock = json.loads((LAB / "evidence.lock.json").read_text())["files"]
    return len(lock), [n for n, h in lock.items() if not (ex / n).is_file() or sha256(ex / n) != h]


def header(p):
    m = re.match(r"# tool: (.+?) \| version: (\S+)", p.read_text(encoding="utf-8").splitlines()[0])
    return m.groups() if m else None


def compare(ex):
    print(f"{'file':20}{'tool':28}{'version':10}{'record 100001':>28}")
    for p in sorted(ex.glob("evtx_tool_*.csv")):
        tool, version = header(p)
        rows = list(csv.DictReader(p.read_text(encoding="utf-8").splitlines()[1:]))
        r = next(r for r in rows if r["RecordId"] == "100001")
        print(f"{p.name:20}{tool:28}{version:10}{list(r.values())[0]:>28}   column: {list(r)[0]}")


def check(doc, reg, ex):
    bad = []
    listed = {t.get("output"): t for t in reg.get("tools") or []}
    for p in sorted(ex.glob("*.*")):
        h = header(p) if p.suffix in (".csv", ".txt") and p.read_bytes()[:1] == b"#" else None
        if not h:
            continue
        t = listed.get(p.name)
        if not t:
            bad.append(f"register: {p.name} has no entry")
        elif str(t.get("version")) != h[1]:
            bad.append(f"register: {p.name} was produced by version {h[1]}, register says {t.get('version')}")
        elif not t.get("settings"):
            bad.append(f"register: {p.name} has no settings recorded")
    got = {f.get("finding"): f for f in doc.get("findings") or []}
    for fid, (state, cites, when) in KEY.items():
        f = got.get(fid) or {}
        if f.get("state") not in STATES:
            bad.append(f"{fid}: no evidence state")
            continue
        if f["state"] != state:
            bad.append(f"{fid}: '{f['state']}' does not fit the cited evidence")
        have = {str(x).split(".")[0] for x in f.get("exhibits") or []}
        if not any(c <= have for c in cites):
            bad.append(f"{fid}: the exhibits cited do not carry this state")
        if "evtx_tool_d" in have:
            bad.append(f"{fid}: tool D shifted the time without saying so. Cite a recorded value")
        text = str(f.get("statement") or "")
        if len(text) < 25:
            bad.append(f"{fid}: statement is empty or too thin")
        if fid in TOO_MUCH and re.search(TOO_MUCH[fid], text, re.I) and not re.search(r"\b(not|cannot|no)\b", text, re.I):
            bad.append(f"{fid}: the verb claims more than this artefact can show")
        if when:
            rec, cor = str(f.get("time_recorded_utc") or ""), str(f.get("time_corrected_utc") or "")
            want = (datetime.fromisoformat(when) - timedelta(seconds=420)).isoformat()
            if not rec.startswith(when):
                bad.append(f"{fid}: time_recorded_utc is not what FS02 wrote")
            if not cor.startswith(want):
                bad.append(f"{fid}: time_corrected_utc does not apply the measured offset")
        for k in ("query", "alternative_tested", "limits"):
            if len(str(f.get(k) or "").strip()) < 8:
                bad.append(f"{fid}: '{k}' is empty or too thin")
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=["verify", "compare", "check", "seal"])
    ap.add_argument("--exhibits", default=str(HERE / "exhibits"))
    a = ap.parse_args()
    ex = pathlib.Path(a.exhibits).resolve()
    total, changed = verify(ex)
    if a.command == "verify":
        print(f"FAIL: changed or missing: {', '.join(changed)}" if changed else f"OK DS-06: {total} exhibits match the lock file")
        return int(bool(changed))
    if a.command == "compare":
        compare(ex)
        return 0
    if changed:
        print(f"NOTE: not the original evidence: {', '.join(changed)}")
    doc = yaml.safe_load((HERE / "findings.yaml").read_text(encoding="utf-8")) or {}
    reg = yaml.safe_load((HERE / "register.yaml").read_text(encoding="utf-8")) or {}
    bad = check(doc, reg, ex)
    if bad:
        print(f"FAIL ({len(bad)})")
        for b in bad:
            print("  - " + b)
        return 1
    print("PASS")
    if a.command == "seal":
        if changed:
            print("Not sealed: seal only against the original evidence.")
            return 1
        out = HERE / "seal.json"
        out.write_bytes((json.dumps({"sealed_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                     "exhibits": {p.name: sha256(p) for p in sorted(ex.iterdir())},
                                     "findings": sha256(HERE / "findings.yaml"),
                                     "register": sha256(HERE / "register.yaml")}, indent=2) + "\n").encode())
        print(f"Sealed: {out.name}  sha256 {sha256(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
