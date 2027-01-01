"""DS-06: FS02 triage pack for Lab 6.1. Synthetic tool OUTPUT, not a memory image.
Times are as FS02 wrote them (its clock is 7 minutes fast), except tool D. Usage: python ds06.py"""
import csv, hashlib, io, json, pathlib

LAB = pathlib.Path(__file__).resolve().parents[2] / "chapter-06" / "lab-01-four-hour-triage"


def table(head, rows, first=""):
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(head)
    w.writerows(rows)
    return (first + b.getvalue()).encode()


EVENTS = [  # recorded UTC time, event id, record, account, detail
    ("15:37:05.110", 4624, 99998, "svc-archive", "LogonType 3 from 10.20.30.40"),
    ("15:44:58.226", 4624, 100001, "svc-backup", "LogonType 3 from 10.20.30.21"),
    ("15:45:02.410", 4698, 100002, "svc-backup", r"Task \Microsoft\Windows\Maintenance\IdxSync created"),
    ("15:51:11.020", 4663, 100003, "svc-backup", r"ReadData D:\Reporting\extract\patients_preprod.bak"),
    ("15:54:00.000", 4719, 100004, "SYSTEM", "File System success auditing removed"),
    ("16:05:00.000", 4719, 100005, "SYSTEM", "File System success auditing added")]


def shift(hms):
    h, m, s = hms.split(":")
    t = int(h) * 60 + int(m) - 7
    return f"{t // 60:02d}:{t % 60:02d}:{s}"


def build(out, tool_b="2.18.3"):
    F = {}
    head = ["TimeCreated", "EventId", "RecordId", "Account", "Detail"]
    for letter, name, version, fn in (("a", "Hayabusa", "4.7.0", str), ("b", "Chainsaw", tool_b, str),
                                      ("c", "EvtxECmd", "1.5.2", str), ("d", "EvtxECmd, saved profile", "1.5.2", shift)):
        rows = [[f"2027-03-07 {fn(t)}", i, r, a, d] for t, i, r, a, d in EVENTS]
        if letter == "b" and tool_b != "2.18.3":      # the newer parser renames one column
            head = ["Timestamp", "EventId", "RecordId", "Account", "Detail"]
        F[f"evtx_tool_{letter}.csv"] = table(head, rows, f"# tool: {name} | version: {version}\n")
        head = ["TimeCreated", "EventId", "RecordId", "Account", "Detail"]
    F["mem_info.txt"] = (b"# tool: Volatility 3 | version: 2.28.2\nImage FS02_mem.raw  Windows Server 2022  "
                         b"capture 2027-03-07 21:22:10 to 21:31:48 UTC (host clock)\n")
    p = ["PID", "PPID", "Name", "CreateTime", "ExitTime"]
    live = [[4, 0, "System", "2027-02-20 11:02:10", ""], [688, 540, "services.exe", "2027-02-20 11:02:31", ""],
            [1204, 688, "svchost.exe", "2027-02-20 11:02:40", ""], [4980, 1204, "powershell.exe", "2027-03-07 15:45:04", ""]]
    gone = [[6124, 4980, "7z.exe", "2027-03-07 15:55:00", "2027-03-07 16:10:31"]]
    v = "# tool: Volatility 3 | version: 2.28.2\n"
    F["mem_pslist.csv"] = table(p, live, v)
    F["mem_psscan.csv"] = table(p, live + gone, v)
    F["mem_cmdline.csv"] = table(["PID", "Name", "Args"], [
        [1204, "svchost.exe", "svchost.exe -k netsvcs -p -s Schedule"],
        [4980, "powershell.exe", r"powershell.exe -NoProfile -File C:\ProgramData\idx.ps1"]], v)
    F["mem_netscan.csv"] = table(["Proto", "LocalAddr", "ForeignAddr", "ForeignPort", "State", "PID", "Created"], [
        ["TCPv4", "10.20.30.12", "10.20.10.10", 389, "ESTABLISHED", 688, "2027-03-07 20:58:12"],
        ["TCPv4", "10.20.30.12", "10.20.10.50", 3128, "CLOSED", 4980, "2027-03-07 16:23:04"]], v)
    F["prefetch.csv"] = table(["Executable", "RunCount", "LastRun"], [
        ["POWERSHELL.EXE", 41, "2027-03-07 15:45:04"], ["7Z.EXE", 1, "2027-03-07 15:55:00"]], "# tool: Dissect | version: 3.22\n")
    F["amcache.csv"] = table(["Path", "FirstSeen", "SHA1"], [
        [r"C:\Program Files\7-Zip\7z.exe", "2026-06-11 02:14:00", "0" * 39 + "1"],
        [r"C:\ProgramData\sync\rclone.exe", "2027-03-07 15:49:40", "0" * 39 + "2"]], "# tool: Dissect | version: 3.22\n")
    F["mft_extract.csv"] = table(["Path", "Size", "Created"], [
        [rf"D:\Reporting\stage\ex.7z.{k + 1:03d}", 800000000,
         f"2027-03-07 {15 + (55 * 60 + 5 + 131 * k) // 3600:02d}:{(55 * 60 + 5 + 131 * k) % 3600 // 60:02d}:{(5 + 131 * k) % 60:02d}"]
        for k in range(8)], "# tool: Dissect | version: 3.22\n")
    F["collection-notes.txt"] = (
        b"FS02 triage pack, case VCHG-2027-014 (synthetic).\n"
        b"Memory captured 08:15 to 08:24 AEDT on 8 March 2027 by the clock on the analyst's phone.\n"
        b"FS02 clock measured 420 seconds fast at 08:20 AEDT. Lab 7.1 tests whether that held overnight.\n"
        b"Process creation auditing (4688) was never enabled on FS02. No disk image has been taken.\n"
        b"evtx_tool_d.csv was produced with an analyst's saved profile.\n")
    out.mkdir(parents=True, exist_ok=True)
    for n, b in F.items():
        (out / n).write_bytes(b)
    return F


if __name__ == "__main__":
    ex = LAB / "starter" / "exhibits"
    build(ex)
    lock = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(ex.iterdir())}
    (LAB / "evidence.lock.json").write_bytes((json.dumps({"dataset": "DS-06", "files": lock}, indent=2) + "\n").encode())
    print(f"DS-06 written: {len(lock)} exhibits")
