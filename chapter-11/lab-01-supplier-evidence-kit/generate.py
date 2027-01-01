"""Build DS-11: a fictional supplier evidence pack for Lab 11.1."""
import csv, hashlib, json
from datetime import datetime, timedelta, date
from pathlib import Path

here = Path(__file__).parent
EX = here / "starter" / "exhibits"
SUP, OURS = EX / "supplier", EX / "vchg"
for d in (SUP, OURS): d.mkdir(parents=True, exist_ok=True)

def write(p, head, rows):
    with open(p, "w", newline="") as h:
        w = csv.writer(h, lineterminator="\n"); w.writerow(head); w.writerows(rows)
def dt(s): return datetime.fromisoformat(s)
def s(t): return t.strftime("%Y-%m-%d %H:%M:%S")

(SUP / "S0_incident_statement.md").write_text("""# Brindlecourt Analytics: Incident Statement
11 March 2027. Prepared for Victorian Cross Health Group. Confidential.

A1. No Brindlecourt system was compromised.
A2. No session passed through our remote access gateway between 00:00 and
    06:00 AEDT on 8 March.
A3. No Brindlecourt account accessed Victorian Cross systems in that period.
A4. Every Brindlecourt sign-in to your portal since 1 March used
    multi-factor authentication.
A5. The Victorian Cross sample data we received was synthetic.
A6. No Victorian Cross data was accessed or transferred outside Australia.
A7. All relevant logs have been preserved.

Exhibits: E1 gateway log. E2 identity sign-ins. E3 endpoint scan summary.
E4 workspace access list.
""", newline="\n")

# E1 gateway log: supplier local time (Queensland, UTC+10) with no zone label
gw, our = [], []
def session(local, user, src, country, action):
    gw.append([s(local), user, src, country, action])
def portal(local_aest, user, ip, mfa="satisfied"):
    our.append([(local_aest - timedelta(hours=10)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                user + "@brindlecourt.example", ip, "VCHG Supplier Portal", 0, mfa])
day = date(2027, 1, 4); n = 0
while day <= date(2027, 3, 9):
    if day.weekday() < 5 and day != date(2027, 3, 8):
        t = datetime(day.year, day.month, day.day, 8, 30) + timedelta(minutes=(n * 7) % 50, seconds=n % 41)
        session(t, "r.singh", "192.0.2.44", "AU", "open VCHG tunnel")
        if day >= date(2027, 3, 1):
            portal(t + timedelta(seconds=4), "r.singh", "192.0.2.44")
        n += 1
    day += timedelta(days=1)
for k, d in enumerate(["2027-01-19", "2027-01-27", "2027-02-03", "2027-02-10", "2027-02-23"]):
    session(dt(d + " 18:40:00") + timedelta(minutes=k * 3), f"qf_analyst{1 + k % 2}",
            "192.0.2.210", "OFFSHORE", "read workspace vchg-reporting")
gw.sort()
write(SUP / "E1_gateway_log.csv", ["time", "user", "source_ip", "geo", "action"], gw)

# E2 supplier identity provider: seven days of retention, exported 9 March
write(SUP / "E2_identity_signins.csv", ["time_utc", "user", "source_ip", "result", "mfa"],
      [[(dt(r[0]) - timedelta(hours=10)).strftime("%Y-%m-%dT%H:%M:%SZ"), r[1], r[2], "success", "yes"]
       for r in gw if r[0] >= "2027-03-02"])
(SUP / "E3_endpoint_scan.json").write_text(json.dumps(
    {"host": "BC-LT-014", "user": "r.singh", "scan_type": "quick", "scanned": "2027-03-10",
     "detections": 0}, indent=1), newline="\n")
write(SUP / "E4_workspace_access.csv", ["workspace", "account", "organisation", "location", "granted"],
      [["vchg-reporting", "r.singh", "Brindlecourt", "AU", "2025-02-03"],
       ["vchg-reporting", "qf_analyst1", "Quillfeather Data", "OFFSHORE", "2027-01-18"],
       ["vchg-reporting", "qf_analyst2", "Quillfeather Data", "OFFSHORE", "2027-01-18"]])
(SUP / "MANIFEST.sha256").write_text("".join(
    f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in sorted(SUP.glob("E*"))), newline="\n")

# Victorian Cross's own records
portal(dt("2027-03-08 01:07:14"), "r.singh", "198.51.100.23")
our.sort()
write(OURS / "O1_entra_signins.csv", ["createdDateTime", "userPrincipalName", "ipAddress",
      "appDisplayName", "errorCode", "mfaResult"], our)
write(OURS / "O2_transfer_log.csv", ["time_utc", "job", "file", "destination", "rows", "bytes"],
      [["2025-03-17T02:10:00Z", "extract-042", "patient_sample.csv", "sftp.brindlecourt.example", 212000, 188416000],
       ["2026-08-04T03:00:00Z", "rpt-monthly", "activity_summary.csv", "sftp.brindlecourt.example", 640, 91000],
       ["2027-02-01T03:00:00Z", "rpt-monthly", "activity_summary.csv", "sftp.brindlecourt.example", 655, 93000]])
write(OURS / "O3_servicedesk.csv", ["time_aedt", "ticket", "subject", "action"],
      [["2027-03-04 14:12:00", "INC-40817", "r.singh@brindlecourt.example", "MFA method re-registered after telephone request"]])
write(OURS / "O4_data_register.csv", ["dataset", "holder", "classification", "last_reviewed"],
      [["patient_sample", "Brindlecourt", "synthetic", "2025-03-20"]])
write(OURS / "O6_sample_match.csv", ["file", "records_tested", "matched_to_production", "method"],
      [["patient_sample.csv", 50, 50, "name, date of birth and record number, by approved officer"]])
(OURS / "O5_contract_extract.md").write_text("""Services agreement (fictional extract)
9.2 Supplier must preserve and provide relevant logs on request.
11.1 Supplier must notify a security incident within 24 hours.
14.3 No access to Customer Data from outside Australia without written approval.
14.4 No subcontracting of Customer Data handling without written approval.
""", newline="\n")
lock = {p.relative_to(EX).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(EX.rglob("*")) if p.is_file()}
(here / "evidence.lock.json").write_text(json.dumps(lock, indent=1), newline="\n")
print(f"DS-11 written: {len(lock)} files")
