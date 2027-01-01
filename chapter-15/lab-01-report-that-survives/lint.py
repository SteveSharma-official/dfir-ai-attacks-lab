#!/usr/bin/env python3
"""Exhibit linter. Checks traceability and wording. It cannot tell you a finding is true."""
import argparse, csv, hashlib, json, re, sys
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
STATES = {"claimed", "recorded", "corroborated", "contradicted", "unknown"}
LEVELS = {"high", "moderate", "low", "none"}
RISKY = ["confirmed", "definitely", "certainly", "proves", "no data was",
         "deepfake", "ai-generated", "all records"]
FIGURES = re.compile(r"\d[\d,.]*\s?(?:GB|rows|records)")


def load(withdrawn):
    lock = json.loads((HERE / "evidence.lock.json").read_text())
    usable, problems = {}, []
    for ex, item in lock.items():
        path = HERE / "exhibits" / item["file"]
        if ex in withdrawn:
            continue
        if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            problems.append(f"{ex}: file missing or hash changed")
        else:
            usable[ex] = path
    return usable, problems


def check_finding(f, usable):
    out = []
    for key in ("statement", "state", "confidence", "alternative", "limits"):
        if not f.get(key):
            out.append(f"missing {key}")
    if f.get("state") not in STATES:
        out.append("state is not one of the five states")
    if f.get("confidence") not in LEVELS:
        out.append("confidence must be high, moderate, low or none")
    if f.get("state") == "claimed" and f.get("confidence") in ("high", "moderate"):
        out.append("a claim alone cannot carry this confidence")
    if f.get("state") == "unknown" and f.get("confidence") != "none":
        out.append("unknown takes confidence: none")
    gone = [x for x in f.get("exhibits", []) if x not in usable]
    if f.get("state") != "unknown":
        if not f.get("exhibits"):
            out.append("no exhibit")
        if gone:
            out.append(f"relies on unavailable {', '.join(gone)}: re-assess")
    t = f.get("total")
    if t and f.get("state") != "unknown" and t["exhibit"] in usable:
        with open(usable[t["exhibit"]], newline="") as handle:
            got = sum(int(r[t["column"]]) for r in csv.DictReader(handle)) / 1e9
        if round(got, 1) != t["gb"]:
            out.append(f"stated {t['gb']} GB but exhibit totals {got:.1f} GB")
    text = f.get("statement", "").lower()
    out += [f"risky wording: '{w}'" for w in RISKY if w in text]
    if "no evidence" in text and not f.get("coverage"):
        out.append("'no evidence' needs a coverage field: what was searched, what was missing")
    return out


def paragraphs(text):
    blocks = re.split(r"\n\s*\n", text.strip())
    return [b for b in blocks if not b.startswith("#")]


def check_summary(text, findings):
    out = []
    for n, block in enumerate(paragraphs(text), 1):
        where = f"summary paragraph {n}"
        cited = re.findall(r"\[(F-\d+)\]", block)
        if not cited:
            out.append(f"{where}: cites no finding")
        known = " ".join(findings[c]["statement"] for c in cited if c in findings)
        for c in cited:
            if c not in findings:
                out.append(f"{where}: unknown finding {c}")
        for fig in FIGURES.findall(block):
            if fig not in known:
                out.append(f"{where}: '{fig}' is not in any finding it cites")
        out += [f"{where}: risky wording '{w}'" for w in RISKY if w in block.lower()]
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--findings", default=HERE / "findings.yaml", type=Path)
    p.add_argument("--summary", default=HERE / "summary.md", type=Path)
    p.add_argument("--withdraw", action="append", default=[])
    a = p.parse_args()
    usable, problems = load(set(a.withdraw))
    items = yaml.safe_load(a.findings.read_text(encoding="utf-8"))["findings"]
    findings = {f["id"]: f for f in items}
    failed = set()
    for f in items:
        for msg in check_finding(f, usable):
            problems.append(f"{f['id']}: {msg}")
            failed.add(f["id"])
    # anything that depends on a weakened finding must be looked at again
    weak = failed | {f["id"] for f in items
                     if a.withdraw and set(a.withdraw) & set(f.get("exhibits", []))
                     or f["state"] == "unknown"}
    summary = a.summary.read_text(encoding="utf-8")
    problems += check_summary(summary, findings)
    review = []
    if a.withdraw:
        for n, block in enumerate(paragraphs(summary), 1):
            hit = sorted(set(re.findall(r"\[(F-\d+)\]", block)) & weak)
            if hit:
                review.append(f"summary paragraph {n}: re-read, rests on {', '.join(hit)}")
    for line in problems:
        print("FAIL:", line)
    if not problems:
        print(f"PASS: {len(items)} findings trace to {len(usable)} verified exhibits.")
    for line in review:
        print("REVIEW:", line)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
