#!/usr/bin/env python3
"""Rebuild every exhibit from seeded code and refresh the lock files.

  python shared/generators/build_all.py
"""
import hashlib, json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
GEN = ROOT / "shared" / "generators"


def lock(lab, dataset, files):
    """Labs 4.1, 13.1 and 14.1: their generators leave the lock to this script."""
    out = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    (lab / "evidence.lock.json").write_bytes((json.dumps({"dataset": dataset, "files": out}, indent=2) + "\n").encode())


def main():
    steps = sorted(GEN.glob("make_ds*.py")) + sorted(GEN.glob("ds*.py"))
    steps += sorted(ROOT.glob("chapter-*/lab-*/generate.py")) + sorted(ROOT.glob("chapter-*/lab-*/make_*.py"))
    for s in steps:
        r = subprocess.run([sys.executable, s.name], cwd=s.parent, capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"{s.relative_to(ROOT)} failed\n{r.stdout}{r.stderr}")
        print(f"{s.relative_to(ROOT).as_posix():<70} {r.stdout.strip().splitlines()[-1] if r.stdout.strip() else 'done'}")
    for n in ("04", "13", "14"):
        lab = next(ROOT.glob(f"chapter-{n}/lab-01-*"))
        lock(lab, f"DS-{n}", sorted((lab / "starter" / "exhibits").iterdir()))


if __name__ == "__main__":
    main()
