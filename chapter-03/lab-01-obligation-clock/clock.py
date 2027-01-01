"""Lab 3.1. Commands: seal, check, chart. Date arithmetic and integrity only. It decides no law."""
import datetime as dt, hashlib, json, pathlib, sys
from zoneinfo import ZoneInfo
import yaml

MEL = ZoneInfo("Australia/Melbourne")
REG, LOCK = pathlib.Path("register.yaml"), pathlib.Path("register.lock")
LIVE = {"running", "counsel_to_decide"}


def when(text):
    t = dt.datetime.fromisoformat(str(text))
    if t.tzinfo is None:
        sys.exit(f"ERROR: {text} has no offset. Write +11:00 or +10:00.")
    return t


def digest(event):
    return hashlib.sha256(json.dumps(event, sort_keys=True).encode()).hexdigest()


def due(duty, events):
    start, p = when(events[duty["trigger"]]["happened"]), duty["period"]
    if "hours" in p:
        return start + dt.timedelta(hours=p["hours"]), None
    return None, start.astimezone(MEL).date() + dt.timedelta(days=p["days"])


def check(reg, events):
    bad = []
    if not LOCK.exists():
        return ["no seal yet: run python clock.py seal"]
    lock = json.loads(LOCK.read_text())
    full = {a["event"] for a in reg.get("amendments") or []
            if all(a.get(k) for k in ("event", "by", "when", "reason", "was"))}
    for i, e in events.items():
        if when(e["recorded"]) < when(e["happened"]):
            bad.append(f"{i}: recorded before it happened")
        if i not in lock:
            if i not in full:
                bad.append(f"{i}: added after sealing with no full amendment")
        elif digest(e) != lock[i] and i not in full:
            bad.append(f"{i}: changed after sealing with no full amendment")
    bad += [f"{i}: sealed event has been removed" for i in lock if i not in events]
    for d in reg["duties"]:
        if d["status"] in LIVE and d.get("trigger") not in events:
            bad.append(f"{d['id']}: live duty has no trigger event")
    return bad


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    reg = yaml.safe_load(REG.read_text(encoding="utf-8"))
    events = {e["id"]: e for e in reg["events"]}
    if mode == "seal":
        if LOCK.exists():
            sys.exit("FAIL: already sealed")
        [when(e[k]) for e in events.values() for k in ("happened", "recorded")]
        LOCK.write_bytes((json.dumps({i: digest(e) for i, e in events.items()}, indent=2) + "\n").encode())
        print(f"Sealed {len(events)} events to {LOCK}")
    elif mode == "check":
        bad = check(reg, events)
        print("\n".join(f"FAIL: {b}" for b in bad) or "PASS: events match the seal and every live duty has a trigger.")
        return bool(bad)
    elif mode == "chart":
        now = when(reg["as_at"]).astimezone(MEL)
        print(f"Obligation clock, {reg['case']}, as at {now:%a %d %b %H:%M %Z}")
        for d in reg["duties"]:
            print(f"{d['id']}  {d['name']:<36} {d['status']}")
            if d["status"] not in LIVE:
                continue
            t, day = due(d, events)
            if t:
                t = t.astimezone(MEL)
                print(f"      {t:%a %d %b %H:%M %Z}   {'PASSED' if t < now else 'open'}")
            else:
                left = (day - now.date()).days
                print(f"      {day:%a %d %b}   {'PASSED' if left < 0 else f'{left} days left'}")
    else:
        sys.exit("usage: python clock.py seal | check | chart")


if __name__ == "__main__":
    sys.exit(main())
