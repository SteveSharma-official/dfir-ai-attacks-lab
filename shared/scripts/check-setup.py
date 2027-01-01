#!/usr/bin/env python3
"""Lab 0: check your setup, then verify the evidence before you trust it.

  python shared/scripts/check-setup.py
"""
import hashlib, importlib.util, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ok = True


def line(good, text):
    global ok
    ok = ok and good
    print(f"  {'OK  ' if good else 'FIX '} {text}")


print("Setup")
line(sys.version_info >= (3, 11), f"Python {sys.version.split()[0]} (3.11 or later needed)")
for mod, pkg in (("yaml", "PyYAML"), ("duckdb", "duckdb"), ("sigma", "pySigma"), ("yara_x", "yara-x"), ("pytest", "pytest")):
    line(importlib.util.find_spec(mod) is not None, f"{pkg} installed")
print("Evidence")
for lock in sorted(ROOT.glob("chapter-*/lab-*/evidence.lock.json")):
    data = json.loads(lock.read_text(encoding="utf-8"))
    data = data.get("files", data)
    want = {(v["file"] if isinstance(v, dict) else k): (v["sha256"] if isinstance(v, dict) else v) for k, v in data.items()}
    folder = next((p for p in (lock.parent / "starter" / "exhibits", lock.parent / "exhibits") if p.is_dir()), lock.parent)
    have = {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.rglob("*") if p.is_file()}
    wrong = sorted(k for k in want.keys() | have.keys() if want.get(k) != have.get(k))
    n = int(lock.parent.parent.name[-2:])
    line(not wrong, f"Lab {n}.1: " + (f"{len(want)} exhibits match the lock file" if not wrong else "changed, missing or extra: " + ", ".join(wrong)))
print("Ready. Start with Lab 1.1." if ok else "Fix the lines above, then run this again.")
sys.exit(not ok)
