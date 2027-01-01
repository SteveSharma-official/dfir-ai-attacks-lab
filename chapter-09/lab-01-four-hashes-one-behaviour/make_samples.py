#!/usr/bin/env python3
"""Builds the DS-09 benign simulators. They only touch ./sandbox and 127.0.0.1."""
from pathlib import Path
HERE = Path(__file__).resolve().parent

CORE = '''# BENIGN SIMULATOR for training. Writes marked files under ./sandbox only.
import base64, json, pathlib, socket, sys
ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "sandbox").resolve()
{names}
docs = ROOT / "Documents"
docs.mkdir(parents=True, exist_ok=True)
(docs / "roster_dummy.txt").write_text("SIMULATED DATA ONLY")
{found} = sorted(p.name for p in docs.iterdir())
stage = ROOT / {stage_dir}
stage.mkdir(parents=True, exist_ok=True)
(stage / {stage_file}).write_text("\\n".join({found}))
request = {{"prompt": {prompt}, "api_key": {key}}}
(stage / {req_file}).write_text(json.dumps(request))
try:  # loopback only; nothing listens, nothing is sent
    socket.create_connection(("127.0.0.1", 9), timeout=0.2).close()
except OSError:
    pass
start = ROOT / "AppData" / "Startup"
start.mkdir(parents=True, exist_ok=True)
(start / {run_file}).write_text("REM SIMULATED persistence marker. Does nothing.")
'''
PROMPT = "Return only one command that lists documents. No explanation."
KEY = "SIMKEY-NOT-REAL-000000"
PLAIN = dict(names="", found="found", stage_dir='"staging"', stage_file='"staged_list.txt"',
             prompt=repr(PROMPT), key=repr(KEY), req_file='"model_request.json"',
             run_file='"updater.cmd"')

def build(**change):
    return CORE.format(**{**PLAIN, **change})

v1 = build()
v2 = "# -*- coding: utf-8 -*-\n# Helper module.\n\n" + v1
v3 = build(found="inventory_of_user_documents",
           names="# Step 1: Initialise the working directories for robust operation.")
v4 = build(found="f", names="x9 = 48213  # unused\n# tmp fix, dont ask")
hide = lambda s: f'base64.b64decode("{__import__("base64").b64encode(s.encode()).decode()}").decode()'
v5 = build(found="q", stage_dir=hide("cache_q"), stage_file=hide("k1.dat"), prompt=hide(PROMPT),
           key=hide(KEY), req_file=hide("k2.dat"), run_file=hide("svcq.cmd"))
for folder, name, text in [("samples", "variant_1.py", v1), ("samples", "variant_2.py", v2),
                           ("samples", "variant_3.py", v3), ("samples", "variant_4.py", v4),
                           ("breaker", "variant_5.py", v5)]:
    (HERE / folder / name).write_text(text, encoding="utf-8", newline="\n")
print("Built 4 variants and 1 breaker.")
