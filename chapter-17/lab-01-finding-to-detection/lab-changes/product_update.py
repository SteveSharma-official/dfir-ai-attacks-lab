"""Break it safely: a product update renames ParentProcessName in a copy."""
import json, shutil
from pathlib import Path
here = Path(__file__).resolve().parent
src, dst = here.parent / "starter" / "exhibits", here / "exhibits"
shutil.rmtree(dst, ignore_errors=True); shutil.copytree(src, dst)
for name in ("attack.jsonl", "clean.jsonl"):
    rows = [json.loads(x) for x in (dst / name).read_text().splitlines()]
    for r in rows:
        if "ParentProcessName" in r:
            r["ParentProcess"] = r.pop("ParentProcessName")
    (dst / name).write_text("".join(json.dumps(r) + "\n" for r in rows))
print("ParentProcessName renamed to ParentProcess (copy only)")
