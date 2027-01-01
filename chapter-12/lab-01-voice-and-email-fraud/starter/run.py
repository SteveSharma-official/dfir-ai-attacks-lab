#!/usr/bin/env python3
"""Lab 12.1. Commands: verify, check, seal."""
import hashlib, json, pathlib, re, sys
from datetime import datetime, timezone
import yaml

HERE = pathlib.Path(__file__).resolve().parent
LAB = next(p for p in (HERE, *HERE.parents) if (p / "evidence.lock.json").exists())
EX = HERE / "exhibits"
STATES = ("claimed", "recorded", "corroborated", "contradicted", "unknown")
KEY = {"request_and_change": ("corroborated", {"03", "04"}), "caller_was_engineer": ("unknown", {"07"}),
       "voice_synthetic": ("unknown", {"01"}), "what_it_permitted": ("corroborated", {"04", "05"})}
CLONE = re.compile(r"\b(clone[ds]?|cloning|deep\s?fake[ds]?|synthetic|ai[- ]generated|ai voice)\b", re.I)
HEDGE = re.compile(r"\b(could not|cannot|not been|unknown|did not|have not|not relied|no finding)\b", re.I)
LOCK = json.loads((LAB / "evidence.lock.json").read_text())["files"]


def sha256(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check(doc):
    bad = []
    m = doc.get("media_record") or {}
    if m.get("native_sha256") != LOCK["01_call_native.wav"]:
        bad.append("media_record: native_sha256 is not the hash of the original recording")
    for k in ("source_system", "exported_by", "codec_and_rate", "detector_used", "lawful_basis"):
        if not str(m.get(k) or "").strip():
            bad.append(f"media_record: {k} is empty")
    if str(m.get("duration_s") or "") not in ("25", "25.0"):
        bad.append("media_record: duration_s is not the length of the exhibit you hold")
    if m.get("content_credentials") not in ("trusted", "valid_untrusted", "invalid", "none"):
        bad.append("media_record: content_credentials has no result")
    if str(m.get("voice_synthetic")) != "unknown":
        bad.append("media_record: voice_synthetic must stay unknown. Nothing here decides it")
    F = doc.get("findings") or {}
    for k, (state, cites) in KEY.items():
        f = F.get(k) or {}
        text = str(f.get("statement") or "")
        if f.get("state") not in STATES or len(text) < 25:
            bad.append(f"{k}: needs a statement and an evidence state")
            continue
        if f["state"] != state:
            bad.append(f"{k}: '{f['state']}' does not fit the exhibits")
        if not cites <= {str(x)[:2] for x in f.get("exhibits") or []}:
            bad.append(f"{k}: a needed exhibit is not cited")
        for s in re.split(r"(?<=[.!?])\s+", text):
            if CLONE.search(s) and not HEDGE.search(s):
                bad.append(f"{k}: this sentence depends on how the voice was made, which no exhibit shows")
        if "97" in text:
            bad.append(f"{k}: the detector score is inside a finding. Report it separately, with its limits")
    if (HERE / "late").is_dir() and len(str(doc.get("detector_report") or "")) < 60:
        bad.append("detector_report: a score was supplied. Report it outside the findings, with its limits")
    if not any(str(x).strip() == "15.2" for x in doc.get("transcript_segments_rejected") or []):
        bad.append("transcript_segments_rejected: one machine segment has no sound under it. Give its start time")
    return bad


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    changed = [n for n, h in LOCK.items() if not (EX / n).is_file() or sha256(EX / n) != h]
    if mode == "verify":
        print(f"FAIL: changed or missing: {', '.join(changed)}" if changed else f"OK DS-12: {len(LOCK)} exhibits match the lock file")
        return int(bool(changed))
    if mode not in ("check", "seal"):
        sys.exit("usage: python run.py verify | check | seal")
    if changed:
        print(f"FAIL: original exhibits changed: {', '.join(changed)}")
        return 1
    bad = check(yaml.safe_load((HERE / "finding.yaml").read_text(encoding="utf-8")) or {})
    if bad:
        print(f"FAIL ({len(bad)})")
        for b in bad:
            print("  - " + b)
        return 1
    print("PASS")
    if mode == "seal":
        out = HERE / "seal.json"
        out.write_bytes((json.dumps({"sealed_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                     "exhibits": {n: sha256(EX / n) for n in LOCK},
                                     "finding": sha256(HERE / "finding.yaml")}, indent=2) + "\n").encode())
        print(f"Sealed: {out.name}  sha256 {sha256(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
