#!/usr/bin/env python3
"""DS-08: synthetic Windows Security events for Lab 8.1. Deterministic. No real data.
Usage: python ds08.py [output_directory]"""
import hashlib, json, pathlib, random, sys
from datetime import datetime, timedelta, timezone

LAB = pathlib.Path(__file__).resolve().parents[2] / "chapter-08" / "lab-01-credential-compromise-map"
UTC = timezone.utc
R = random.Random(20270308)
DOMAIN, FQ = "VCHG", "VCHG.EXAMPLE"
PRE01, FS02, SYNC01, DC02 = "10.20.30.21", "10.20.30.12", "10.20.10.15", "10.20.10.11"
REPL = "%%7688\r\n\t\t{1131f6aa-9c07-11d1-f79f-00c04fc2dcd2}\r\n\t{19195a5b-6da0-11d0-afd3-00c04fd930c9}"
REPL_ALL = "%%7688\r\n\t\t{1131f6ad-9c07-11d1-f79f-00c04fc2dcd2}\r\n\t{19195a5b-6da0-11d0-afd3-00c04fd930c9}"
logs = {}


def t(day, h, m, s=0, ms=0):
    """A time on 2027-03-<day>, given in UTC."""
    return datetime(2027, 3, day, h, m, s, ms * 1000, tzinfo=UTC)


def ev(host, when, eid, **data):
    logs.setdefault(host, []).append((when, eid, data))


def logon(host, when, user, ip, ltype, lid):
    ev(host, when, 4624, TargetUserName=user, TargetDomainName=DOMAIN, TargetLogonId=lid,
       LogonType=str(ltype), IpAddress=ip)


def tgs(when, who, service, ip, etype="0x12"):
    ev("DC01", when, 4769, TargetUserName=f"{who}@{FQ}", TargetDomainName=FQ, ServiceName=service,
       TicketEncryptionType=etype, TicketOptions="0x40810000", IpAddress=f"::ffff:{ip}", Status="0x0")


def tgt(when, who, ip):
    ev("DC01", when, 4768, TargetUserName=who, TargetDomainName=FQ, ServiceName="krbtgt",
       TicketEncryptionType="0x12", PreAuthType="2", IpAddress=f"::ffff:{ip}", Status="0x0")


def replicate(when, user, lid, both=True, host="DC01"):
    for k, props in enumerate([REPL, REPL_ALL] if both else [REPL]):
        ev(host, when + timedelta(milliseconds=3 * k), 4662, SubjectUserName=user,
           SubjectDomainName=DOMAIN, SubjectLogonId=lid, ObjectServer="DS",
           ObjectType="%{19195a5b-6da0-11d0-afd3-00c04fd930c9}",
           ObjectName="%{8c1f3a52-6d0e-4f7b-9a51-2b7d1f0c4e90}",
           OperationType="Object Access", AccessMask="0x00000100", Properties=props)


def build(with_sync=False):
    logs.clear()
    R.seed(20270308)
    lid = iter(range(0x5A0000, 0x6FFFFF, 0x1A7))
    nl = lambda: f"0x{next(lid):016x}"
    users = [f"user{n:02d}" for n in range(1, 25)]
    services = ["FS02$", "WEB01$", "PRINT01$", "svc-sql", "krbtgt"]
    # Ordinary week: 1 to 7 March (UTC)
    for day in range(1, 8):
        for _ in range(140):
            h, m, s = R.randrange(0, 15), R.randrange(60), R.randrange(60)
            u = R.choice(users)
            ip = f"10.20.40.{10 + users.index(u)}"
            when = t(day, h, m, s, R.randrange(999))
            tgt(when, u, ip)
            tgs(when + timedelta(seconds=1), u, R.choice(services[:3]), ip)
            logon("DC01", when + timedelta(seconds=2), u, ip, 3, nl())
        for h in range(0, 15, 3):
            tgs(t(day, h, 5, 12), "svc-report", "svc-sql", PRE01)        # PRE01 talks to its database
            tgs(t(day, h, 20, 40), "PRINT01$", "svc-print", "10.20.30.40", "0x17")  # legacy printer path
            replicate(t(day, h, 30, 2), "DC02$", nl())
            logon("DC01", t(day, h, 30, 1), "DC02$", DC02, 3, "0x0")
    # Friday 5 March AEDT: an administrator used Remote Desktop to PRE01
    logon("PRE01", t(5, 3, 12, 44), "adm-mpatel", "10.20.50.7", 10, nl())
    # Night of the case (7 March UTC; AEDT is UTC+11)
    ev("PRE01", t(7, 15, 21, 33, 240), 4688, SubjectUserName="svc-report", SubjectDomainName=DOMAIN,
       SubjectLogonId="0x00000000000a11f3", NewProcessName=r"C:\Windows\System32\cmd.exe",
       ParentProcessName=r"C:\Windows\System32\inetsrv\w3wp.exe",
       CommandLine=r"cmd.exe /c type C:\inetpub\reports\web.config")
    tgt(t(7, 15, 25, 51), "svc-report", PRE01)
    for k, svc in enumerate(["svc-sql", "svc-backup", "svc-scan", "svc-print", "svc-pacs", "svc-hl7"]):
        tgs(t(7, 15, 26, 5, 120 + 71 * k), "svc-report", svc, PRE01, "0x17")
    a = nl()
    tgt(t(7, 15, 31, 6), "svc-backup", PRE01)
    logon("DC01", t(7, 15, 31, 7), "svc-backup", PRE01, 3, a)
    replicate(t(7, 15, 31, 8), "svc-backup", a)
    b = nl()
    ev("DC01", t(7, 15, 37, 58, 200), 4776, TargetUserName="svc-backup", Workstation="PRE01", Status="0x0")
    logon("FS02", t(7, 15, 37, 58, 226), "svc-backup", PRE01, 3, b)
    ev("FS02", t(7, 15, 38, 2, 410), 4698, SubjectUserName="svc-backup", SubjectDomainName=DOMAIN,
       SubjectLogonId=b, TaskName=r"\Microsoft\Windows\Maintenance\IdxSync")
    ev("FS02", t(7, 15, 44, 11, 20), 4663, SubjectUserName="svc-backup", SubjectDomainName=DOMAIN,
       SubjectLogonId=b, ObjectName=r"D:\Reporting\extract\patients_preprod.bak", AccessMask="0x1")
    # An on-call administrator working normally in the same hour
    logon("DC01", t(7, 15, 33, 40), "adm-jlee", "10.20.50.9", 3, nl())
    if with_sync:
        for day in range(1, 8):
            for h in range(0, 16, 2):
                s = nl()
                logon("DC01-SYNC", t(day, h, 41, 4), "MSOL_4f2a9c1b7d3e", SYNC01, 3, s)
                replicate(t(day, h, 41, 5), "MSOL_4f2a9c1b7d3e", s, host="DC01-SYNC")


def write(out):
    out.mkdir(parents=True, exist_ok=True)
    for host, rows in logs.items():
        if host == "FS02":  # FS02's clock runs seven minutes fast
            rows = [(when + timedelta(minutes=7), eid, data) for when, eid, data in rows]
        rows.sort(key=lambda r: (r[0], r[1]))
        with open(out / f"{host.lower()}-security.jsonl", "w", newline="\n") as fh:
            for n, (when, eid, data) in enumerate(rows, 500001 if host.endswith("SYNC") else 100001):
                fh.write(json.dumps({"Event": {"System": {
                    "Provider_attributes": {"Name": "Microsoft-Windows-Security-Auditing"},
                    "EventID": eid, "Channel": "Security", "Computer": f"{host.split('-')[0]}.vchg.example",
                    "EventRecordID": n,
                    "TimeCreated_attributes": {"SystemTime": when.strftime("%Y-%m-%dT%H:%M:%S.%fZ")}},
                    "EventData": data}}, separators=(",", ":")) + "\n")


NOTES = """Collection notes for case VCHG-2027-014 (synthetic)

Audit policy in force on the night, as recorded by the system owner:
  DC01   Directory Service Access: Success (SACL on the domain object)
         Kerberos Authentication Service: Success
         Kerberos Service Ticket Operations: Success
         Logon: Success
  PRE01  Process Creation: Success, with command line
         Logon: Success
  FS02   Logon, Other Object Access, File System (SACL on D:\\Reporting): Success
Not in place: Sysmon on any host. No auditing of access to LSASS.
Clock: FS02 runs 7 minutes fast (see Chapter 7). Its records are left as written.
PRE01 was rebooted at 07:40 AEDT on 8 March before memory was captured.

Inside C:\\inetpub\\reports\\web.config (values withheld):
  the password of VCHG\\svc-report
  a client secret for the Entra application "VCHG Report Publisher"
Entra service principal sign-in logs: not yet exported.
Sign-in of the supplier account r.singh at 02:07 AEDT: see the Entra export in Labs 7.1 and 11.1.
"""

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else LAB / "starter" / "exhibits"
    build()
    write(out)
    (out / "collection-notes.txt").write_text(NOTES, newline="\n")
    lock = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir())}
    if len(sys.argv) == 1:
        (LAB / "evidence.lock.json").write_text(json.dumps({"files": lock}, indent=2) + "\n", newline="\n")
    print(f"wrote {len(lock)} exhibits to {out.name}")
