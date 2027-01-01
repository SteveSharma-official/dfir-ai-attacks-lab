"""Lab 16.1. Test exit criteria against reset records and sign-ins."""
import argparse, csv, datetime as dt

REQUIRED_DAYS = 14

def load(name):
    return list(csv.DictReader(open(name, encoding="utf-8-sig")))

def when(text):
    return dt.datetime.fromisoformat(text.replace("Z", "+00:00"))

a = argparse.ArgumentParser()
a.add_argument("--days", type=int, default=REQUIRED_DAYS, help="days of logs to review")
args = a.parse_args()

creds, resets = load("credential_map.csv"), load("resets.csv")
apps, signins = load("app_credentials.csv"), load("signins.csv")
done = {r["id"] for r in resets if r["verified"].strip().lower() == "yes"}
start = max(when(r["completed_utc"]) for r in resets)
end = start + dt.timedelta(days=args.days)
fails = []

def check(number, title, problems):
    print(f"{number}. {title}: {'NOT MET' if problems else 'met'}")
    for p in problems:
        print("     " + p)
    if problems:
        fails.append(number)

check(1, "Mapped credentials reset",
      [f"{c['id']} {c['credential']}" for c in creds if c["id"] not in done])

removed = {r["id"] for r in resets if r["verified"].strip().lower() == "yes"}
unknown = [x for x in apps if not x["change_ticket"].strip() and x["key_id"] not in removed]
check(2, "No unexplained application credential",
      [f"{x['app']} {x['key_id']} added {x['added_utc']}" for x in unknown])

bad_keys = {x["key_id"] for x in apps if not x["change_ticket"].strip()}
retired = {c["credential"].split(" (")[0] for c in creds}
seen = [s for s in signins if start < when(s["time_utc"]) <= end]
hits = [s for s in seen if s["result"] == "success"
        and (s["key_id"] in bad_keys or s["principal"] in retired)]
check(3, "No successful use of old or unexplained access",
      [f"{s['time_utc']} {s['principal']} from {s['source_ip']}" for s in hits])

gaps = [f"{c['source']}: logs do not cover the whole window" for c in load("coverage.csv")
        if when(c["from_utc"]) > start or when(c["to_utc"]) < end]
check(4, "Logs cover the watch window", gaps)

short = [f"reviewed {args.days} of {REQUIRED_DAYS} days"] if args.days < REQUIRED_DAYS else []
check(5, "Watch period long enough", short)

print(f"\nWatch window: {start:%Y-%m-%d %H:%M} to {end:%Y-%m-%d %H:%M} UTC")
print("EXIT: NOT MET" if fails else "EXIT: criteria met, ready for risk sign-off")
