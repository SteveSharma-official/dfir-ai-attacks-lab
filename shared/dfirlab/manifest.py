"""Create or verify a SHA-256 evidence manifest (standard library only)."""
import hashlib, json, pathlib, sys
from datetime import datetime, timezone

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()

def listing(root, skip):
    return {p.relative_to(root).as_posix(): sha256(p)
            for p in sorted(root.rglob("*"))
            if p.is_file() and p.resolve() != skip}

mode, root, out = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
if not root.is_dir() or mode not in ("create", "verify"):
    sys.exit("usage: manifest.py create|verify EVIDENCE_DIR MANIFEST")
skip = out.resolve()
if mode == "create":
    if out.exists():
        sys.exit("refusing to overwrite an existing manifest")
    out.write_text(json.dumps({
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "files": listing(root, skip)}, indent=2))
    print("manifest sha256:", sha256(out))   # record this in the custody log
else:
    want, have = json.loads(out.read_text())["files"], listing(root, skip)
    bad = [f"{'MISSING' if k not in have else 'ADDED' if k not in want else 'CHANGED'} {k}"
           for k in sorted(want.keys() | have.keys()) if want.get(k) != have.get(k)]
    print("\n".join(bad) or f"PASS: all {len(want)} files match")
    sys.exit(bool(bad))
