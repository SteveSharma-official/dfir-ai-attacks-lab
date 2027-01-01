"""Build DS-17: synthetic attack replay and 14 days of clean logs."""
import csv, hashlib, json, random
from datetime import datetime, timedelta
from pathlib import Path
R = random.Random(17)
here = Path(__file__).parent
EX = here / "starter" / "exhibits"; EX.mkdir(parents=True, exist_ok=True)
W3 = r"C:\Windows\System32\inetsrv\w3wp.exe"
CMD = r"C:\Windows\System32\cmd.exe"
PS = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
GET = "{1131f6aa-9c07-11d1-f79f-00c04fc2dcd2}"
ALL = "{1131f6ad-9c07-11d1-f79f-00c04fc2dcd2}"

def ev(t, host, eid, **k):
    return {"timestamp": t.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3], "host": host, "EventID": eid, **k}
def proc(t, parent, new, cmd):
    return ev(t, "PRE01", 4688, ParentProcessName=parent, NewProcessName=new, CommandLine=cmd)
def tgs(t, user, ip, svc, enc):
    return ev(t, "DC01", 4769, TargetUserName=user, IpAddress=ip, ServiceName=svc, TicketEncryptionType=enc)
def rep(t, who, guid):
    return ev(t, "DC01", 4662, SubjectUserName=who, Properties=guid)

D = lambda s: datetime.fromisoformat("2027-03-07 " + s)
attack = [proc(D("15:14:02.731"), W3, CMD, "cmd.exe /c whoami /all"),
          proc(D("15:14:03.102"), W3, CMD, "cmd.exe /c ipconfig /all"),
          proc(D("15:14:03.488"), W3, CMD, 'cmd.exe /c net group "Domain Admins" /domain'),
          proc(D("15:21:33.240"), W3, CMD, r"cmd.exe /c type C:\inetpub\reports\web.config")]
for i, s in enumerate(["svc-sql", "svc-backup", "svc-scan", "svc-print", "svc-pacs", "svc-hl7"]):
    attack.append(tgs(D("15:26:05.120") + timedelta(milliseconds=71 * i), "svc-report", "10.20.30.21", s, "0x17"))
attack += [rep(D("15:31:08.000"), "svc-backup", GET), rep(D("15:31:08.003"), "svc-backup", ALL)]

clean = []
start = datetime(2027, 2, 1)
for day in range(14):
    d = start + timedelta(days=day)
    at = lambda: d + timedelta(seconds=R.randrange(86400))
    for _ in range(15):
        clean.append(proc(at(), W3, r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe", "csc.exe /noconfig @temp.cmdline"))
    clean.append(proc(d + timedelta(hours=16), W3, CMD, r"cmd.exe /c D:\reports\healthcheck.cmd"))
    for _ in range(120):
        clean.append(tgs(at(), f"user{R.randrange(400):03}", f"10.20.30.{R.randrange(10,200)}",
                         R.choice(["svc-sql", "svc-print", "svc-pacs", "svc-hl7", "FS02$"]), "0x12"))
    for _ in range(22):      # a legacy imaging application still asks for RC4
        clean.append(tgs(at(), "pacs_legacy", "10.20.30.60", "svc-pacs", "0x17"))
    for k in range(48):      # the directory synchronisation account replicates
        t = d + timedelta(minutes=30 * k)
        clean += [rep(t, "MSOL_4f2a9c1b7d3e", GET), rep(t, "MSOL_4f2a9c1b7d3e", ALL)]
    for k in range(24):
        clean.append(rep(d + timedelta(hours=k, minutes=7), "DC02$", ALL))

for name, rows in [("attack.jsonl", attack), ("clean.jsonl", clean)]:
    rows.sort(key=lambda r: r["timestamp"])
    (EX / name).write_text("".join(json.dumps(r) + "\n" for r in rows), newline="\n")
    print(f"{name}: {len(rows)} events")

inc = [("IR-26-02", "2026-04-11 09:00", "2026-04-11 09:40", "2026-04-11 13:00"),
       ("IR-26-03", "", "2026-05-02 11:00", "2026-05-03 16:00"),
       ("IR-26-04", "2026-06-19 22:10", "2026-07-08 08:30", "2026-07-08 19:00"),
       ("IR-26-05", "2026-08-03 14:00", "2026-08-03 14:05", "2026-08-03 15:00"),
       ("IR-26-06", "", "2026-09-27 10:00", ""),
       ("IR-26-07", "2026-11-14 01:00", "2026-11-16 07:00", "2026-11-16 12:30"),
       ("IR-27-01", "", "2027-01-20 09:15", "2027-01-20 17:00"),
       ("VCHG-2027-014", "2027-03-08 02:07", "2027-03-08 03:20", "")]
with open(EX / "incident_register.csv", "w", newline="") as h:
    w = csv.writer(h, lineterminator="\n"); w.writerow(["case", "first_activity", "detected", "contained"]); w.writerows(inc)
lock = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(EX.iterdir())}
(here / "evidence.lock.json").write_text(json.dumps(lock, indent=1), newline="\n")
