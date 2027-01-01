#!/usr/bin/env python3
"""Hashes, traces and rule test matrix. Supports only the Sigma features this lab uses."""
import hashlib, json, subprocess, sys
from pathlib import Path
import yaml, yara_x
from sigma.rule import SigmaRule

HERE = Path(__file__).resolve().parent
MALICIOUS = sorted((HERE / "samples").glob("*.py")) + sorted((HERE / "breaker").glob("*.py"))
CLEAN = sorted((HERE / "clean").glob("*.py"))

def matches(selection, event):
    for key, wanted in selection.items():
        field, _, how = key.partition("|")
        value = str(event.get(field, ""))
        options = wanted if isinstance(wanted, list) else [wanted]
        test = {"contains": lambda w: w in value, "endswith": value.endswith,
                "": lambda w: value == w}[how]
        if not any(test(str(w)) for w in options):
            return False
    return True

def sigma_hit(rule, events):
    d = rule["detection"]
    for e in events:
        if e["category"] != rule["logsource"]["category"] or not matches(d["selection"], e):
            continue
        if "filter_approved" in d and "not filter_approved" in d["condition"]:
            if matches(d["filter_approved"], e):
                continue
        return True
    return False

def main():
    if not MALICIOUS:
        sys.exit("No samples. Run: python make_samples.py")
    text = (HERE / "rules/sim_startup_write.yml").read_text()
    SigmaRule.from_yaml(text)                      # syntax check by pySigma
    sigma = yaml.safe_load(text)
    scanner = yara_x.Scanner(yara_x.compile((HERE / "rules/sim_strings.yar").read_text()))
    print(f"{'file':<20}{'sha256 (first 12)':<19}{'truth':<8}{'YARA-X':<8}Sigma")
    errors = 0
    for path in MALICIOUS + CLEAN:
        out = HERE / "traces" / (path.stem + ".jsonl")
        subprocess.run([sys.executable, str(HERE / "trace.py"), str(path), str(out)], check=True)
        events = [json.loads(x) for x in out.read_text().splitlines()]
        data = path.read_bytes()
        y = bool(scanner.scan(data).matching_rules)
        s = sigma_hit(sigma, events)
        truth = path not in CLEAN
        errors += (y != truth) + (s != truth)
        print(f"{path.name:<20}{hashlib.sha256(data).hexdigest()[:12]:<19}"
              f"{'SIM' if truth else 'clean':<8}{'hit' if y else '-':<8}{'hit' if s else '-'}")
    print(f"Wrong verdicts: {errors}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
