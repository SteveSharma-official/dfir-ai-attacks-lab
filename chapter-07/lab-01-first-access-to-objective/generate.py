"""Build DS-07: synthetic logs for Lab 7.1. Fictional data only. Fixed seed."""
import csv, hashlib, json, random, sys
from datetime import datetime, timedelta
from pathlib import Path

R = random.Random(7)
OUT = Path(__file__).parent / "starter" / "exhibits"
FS02_FAST = timedelta(seconds=420)          # planted: FS02 clock is fast
AEDT = timedelta(hours=11)
PRE, DC, FS, PXY = "10.20.30.21", "10.20.10.10", "10.20.30.12", "10.20.10.50"
EXT, SUP, SINK = "203.0.113.77", "198.51.100.23", "198.51.100.88"

def T(s):                                    # true UTC on 7 March 2027
    return datetime.fromisoformat("2027-03-07 " + s)
def ms(n): return timedelta(milliseconds=n)
def f(t): return t.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]

def write(path, header, rows):
    p = OUT / path; p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", newline="") as h:
        w = csv.writer(h, lineterminator="\n"); w.writerow(header); w.writerows(rows)

WIN = ["time_created", "computer", "event_id", "account", "workstation",
       "src_ip", "src_port", "logon_id", "target", "detail"]
win = {"DC01": [], "FS02": [], "PRE01": []}
flows, proxy = [], []

def ev(host, t, eid, account="", workstation="", ip="", port="", lid="", target="", detail=""):
    if host == "FS02": t = t + FS02_FAST
    win[host].append([f(t), host, eid, account, workstation, ip, port, lid, target, detail])

def flow(start, secs, src, sport, dst, dport, out, inn):
    flows.append([f(start), f(start + timedelta(seconds=secs)), src, sport, dst, dport, out, inn, "allow"])

def smb(t, account, ws, ip, secs=4):
    """One NTLM network logon to FS02: DC validation, flow, FS02 logon."""
    port = R.randint(49200, 65000)
    flow(t, secs, ip, port, FS, 445, R.randint(4000, 90000), R.randint(4000, 90000))
    ev("DC01", t + ms(R.randint(3, 9)), 4776, account, ws, detail="NTLM validation, status 0x0")
    ev("FS02", t + ms(R.randint(14, 40)), 4624, account, ws, ip, port,
       hex(R.randint(0x100000, 0xffffff)), detail="LogonType 3, NtLmSsp")

# Ordinary background: backup and scanner accounts through the day
for i in range(36):
    base = T("03:00:00") + timedelta(minutes=23 * i, seconds=R.randint(0, 50))
    who = R.choice([("svc-scan", "SCAN01", "10.20.30.41"), ("svc-archive", "BKP01", "10.20.30.40")])
    smb(base, *who)
    for _ in range(2):     # same account validating for OTHER servers (no FS02 logon)
        ev("DC01", base + timedelta(seconds=R.randint(-600, 600)), 4776, who[0], who[1],
           detail="NTLM validation, status 0x0")

# 02:07 AEDT supplier sign-in (cloud export)
write("CLOUD/entra_signins.csv",
      ["createdDateTime", "userPrincipalName", "ipAddress", "appDisplayName", "errorCode"],
      [["2027-03-07T15:07:14Z", "r.singh@brindlecourt.example", SUP, "VCHG Supplier Portal", 0]])

# 02:09 to 02:14: mapping of the public reporting server
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared" / "generators"))
import ds02                                  # the same PRE01 web log as Lab 2.1
_r = random.Random(ds02.SEED); ds02.script(_r); ds02.person(_r)
iis, pfw = [], []
for r in sorted(ds02.agent(_r)[0], key=lambda r: (r[0], r[1])):
    iis.append([datetime.fromisoformat(f"{r[0]} {r[1]}"), r])
for n in range(0, len(iis), 14):
    x = iis[n][0]
    pfw.append([x - ms(20), "ALLOW", "TCP", EXT, PRE, R.randint(40000, 60000), 443, "RECEIVE"])
    flow(x - ms(25), 3, EXT, pfw[-1][5], PRE, 443, R.randint(900, 4000), R.randint(900, 9000))

p = OUT / "PRE01"; p.mkdir(parents=True, exist_ok=True)
with open(p / "u_ex270307.log", "w", newline="\n") as h:
    h.write("#Software: Microsoft Internet Information Services 10.0\n#Version: 1.0\n"
            f"#Date: 2027-03-07 15:00:00\n#Fields: {ds02.FIELDS}\n")
    for _, r in iis:
        h.write(" ".join(r) + "\n")
with open(p / "pfirewall.log", "w", newline="\n") as h:
    h.write("#Version: 1.5\n#Software: Microsoft Windows Firewall\n#Time Format: Local\n"
            "#Fields: date time action protocol src-ip dst-ip src-port dst-port size tcpflags "
            "tcpsyn tcpack tcpwin icmptype icmpcode info path\n\n")
    for x in pfw:
        lt = x[0] + AEDT
        h.write(f"{lt:%Y-%m-%d %H:%M:%S} {x[1]} {x[2]} {x[3]} {x[4]} {x[5]} {x[6]} 0 - - - - - - - {x[7]}\n")

def proc(t, cmd, parent="cmd.exe", account="svc-report"):
    ev("PRE01", t, 4688, account, target=parent, detail=cmd)

# 02:14 onwards on PRE01
proc(T("15:14:02.731"), "cmd.exe /c whoami /all", "w3wp.exe")
proc(T("15:14:03.102"), "cmd.exe /c ipconfig /all", "w3wp.exe")
proc(T("15:14:03.488"), "cmd.exe /c net group \"Domain Admins\" /domain", "w3wp.exe")
proc(T("15:21:33.240"), "cmd.exe /c type C:\\inetpub\\reports\\web.config", "w3wp.exe")

# 02:26 Kerberoasting burst
for k, spn in enumerate(["svc-sql", "svc-backup", "svc-scan", "svc-print", "svc-pacs", "svc-hl7"]):
    ev("DC01", T("15:26:05.120") + ms(71 * k), 4769, "svc-report", ip=PRE, port=50100 + k,
       target=spn, detail="TicketEncryptionType 0x17")
proc(T("15:26:05.004"), "powershell.exe -NoProfile -File C:\\ProgramData\\q.ps1")
proc(T("15:26:05.390"), "cmd.exe /c nltest /dclist:vchg")

# 02:31 DCSync
ev("DC01", T("15:31:07.000"), 4624, "svc-backup", "PRE01", PRE, 50233, "0x608ec8", detail="LogonType 3")
for k in range(2):
    ev("DC01", T("15:31:08.000") + ms(3 * k), 4662, "svc-backup", lid="0x608ec8",
       target="domainDNS", detail="DS-Replication-Get-Changes" + ["", "-All"][k])

# 02:37 to 02:38 movement to FS02 and the scheduled task
smb(T("15:37:58.195"), "svc-backup", "PRE01", PRE, secs=190)
proc(T("15:38:01.902"), "schtasks.exe /create /s FS02 /tn \\Microsoft\\Windows\\Maintenance\\IdxSync ...",
     account="svc-backup")
ev("FS02", T("15:38:02.410"), 4698, "svc-backup", target="\\Microsoft\\Windows\\Maintenance\\IdxSync",
   detail="Scheduled task created")
proc(T("15:38:02.655"), "cmd.exe /c schtasks /run /s FS02 /tn \\Microsoft\\Windows\\Maintenance\\IdxSync",
     account="svc-backup")

# 02:44 reads, then object-access auditing is off 02:47 to 02:58
EXTRACT = "D:\\Reporting\\extract\\patients_preprod.bak"
for s in ["15:44:11.020", "15:44:11.480", "15:45:02.010", "15:46:40.300"]:
    ev("FS02", T(s), 4663, "svc-backup", target=EXTRACT, detail="ReadData")
ev("FS02", T("15:47:00.000"), 4719, "SYSTEM", target="File System", detail="Success auditing removed")
ev("FS02", T("15:58:00.000"), 4719, "SYSTEM", target="File System", detail="Success auditing added")
for s in ["15:59:14.200", "16:03:51.700"]:
    ev("FS02", T(s), 4663, "svc-backup", target=EXTRACT, detail="ReadData")

# NTFS records from FS02 (all stamps written by the FS02 clock)
mft = []
def rec(path, size, created, modified=None, fn=None):
    c = created + FS02_FAST
    mft.append([path, size, f(c), f(modified or c), f(fn or c)])
rec(EXTRACT, 11200000000, datetime(2027, 2, 2, 3, 15, 40))
rec("D:\\Apps\\Vendor\\report_tool.dll", 482304, datetime(2027, 2, 18, 1, 2, 9),
    modified=datetime(2024, 11, 2, 9, 30, 0))
for k in range(8):
    rec(f"D:\\Reporting\\stage\\ex.7z.{k+1:03d}", 800000000, T("15:48:05.000") + timedelta(seconds=131 * k))
for k in range(3):
    rec(f"D:\\Reporting\\stage\\ldr_v{k+1}.ps1", 2100 + 37 * k, T("15:52:00.300") + ms(850 * k))
write("FS02/mft.csv", ["path", "size", "si_created", "si_modified", "fn_created"], mft)

# 03:11 upload: proxy writes a line when a tunnel CLOSES
for start, end, sport, sent in [("16:11:02.114", "16:13:31.402", 51840, 801337904),
                                ("16:13:32.010", "16:16:03.118", 51877, 801291552),
                                ("16:16:04.230", "16:17:38.905", 51902, 497408221)]:
    s, e = T(start), T(end); secs = (e - s).total_seconds()
    proxy.append([f(e), int(secs * 1000), FS, sport, "CONNECT", "objects.storage-sink.example",
                  SINK, 200, sent, R.randint(30000, 60000)])
    flow(s, secs, FS, sport, PXY, 3128, int(sent * 1.031), R.randint(900000, 2000000))
    flow(s + ms(30), secs, PXY, sport + 1000, SINK, 443, int(sent * 1.033), R.randint(900000, 2000000))
# ordinary proxy traffic
for i in range(120):
    t = T("14:30:00") + timedelta(seconds=R.randint(0, 9000))
    proxy.append([f(t), R.randint(80, 4000), f"10.20.30.{R.randint(10,200)}", R.randint(49200, 65000),
                  "CONNECT", R.choice(["updates.vendor.example", "portal.health.example"]),
                  "192.0.2.10", 200, R.randint(800, 9000), R.randint(2000, 900000)])
proxy.sort()
write("PXY01/proxy.csv", ["time_closed", "duration_ms", "client_ip", "client_port", "method",
      "host", "dst_ip", "status", "bytes_from_client", "bytes_to_client"], proxy)
flows.sort()
write("FW01/flows.csv", ["start_time", "end_time", "src_ip", "src_port", "dst_ip", "dst_port",
      "bytes_sent", "bytes_received", "action"], flows)
for h, rows in win.items():
    write(f"{h}/security.csv", WIN, sorted(rows, key=lambda r: r[0]))

lock = {x.relative_to(OUT).as_posix(): hashlib.sha256(x.read_bytes()).hexdigest()
        for x in sorted(OUT.rglob("*")) if x.is_file()}
(Path(__file__).parent / "evidence.lock.json").write_text(json.dumps(lock, indent=1), newline="\n")
print(f"DS-07 written: {len(lock)} exhibits")
