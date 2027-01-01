#!/usr/bin/env python3
"""DS-18: the capstone bundle for Lab 18.1. Reuses DS-02 and DS-08, adds the rest.
Deterministic. Everything is invented. Usage: python ds18.py [--late OUTPUT_DIR]"""
import hashlib, json, pathlib, random, shutil, sys
from datetime import datetime, timedelta

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ds02, ds08, make_ds13  # noqa: E402

LAB = HERE.parents[1] / "chapter-18" / "lab-01-capstone"


def put(path, lines):
    path.write_bytes(("\n".join(lines) + "\n").encode())


def jl(path, rows):
    put(path, [json.dumps(r, separators=(",", ":")) for r in rows])


def build(out):
    out.mkdir(parents=True, exist_ok=True)
    # E01, E02: the PRE01 web log and script bundle, identical to Lab 2.1 log-c
    rng = random.Random(ds02.SEED)
    ds02.script(rng); ds02.person(rng)
    rows, bundle = ds02.agent(rng)
    put(out / "E01-pre01-web.log",
        ["#Software: Microsoft Internet Information Services 10.0", "#Version: 1.0",
         f"#Fields: {ds02.FIELDS}"] + [" ".join(r) for r in sorted(rows, key=lambda r: (r[0], r[1]))])
    (out / "E02-pre01-app.bundle.js").write_bytes(bundle.encode())
    # E03 to E05: Windows events, identical to Lab 8.1
    tmp = out / "_tmp"
    ds08.build(); ds08.write(tmp)
    for n, host in (("E03", "dc01"), ("E04", "pre01"), ("E05", "fs02")):
        shutil.move(tmp / f"{host}-security.jsonl", out / f"{n}-{host}-security.jsonl")
    tmp.rmdir()
    put(out / "E06-servicedesk-ticket.txt", [
        "Ticket INC-40817   Thursday 4 March 2027   (times AEDT)",
        "14:12  Inbound call. Caller states: engineer at Brindlecourt, new phone, cannot approve sign-in.",
        "14:15  Caller quotes an existing ticket number and the engineer's preferred name.",
        "14:19  Officer resets MFA registration for r.singh@brindlecourt.example. No call-back made.",
        "14:24  Closed. Note: 'caller verified'.",
        "Telephony: call from a number not on the supplier's contact record. Duration 6 min 51 s.",
        "Audio: the queue records calls; this recording was kept. No analysis has been commissioned."])
    put(out / "E07-entra-user-signins.csv", [
        "time_utc,user,event,ip,result",
        "2027-03-04T03:21:40Z,r.singh@brindlecourt.example,authentication method registered,203.0.113.77,success",
        "2027-03-07T15:07:14Z,r.singh@brindlecourt.example,sign-in using the method registered 4 March,198.51.100.23,success"])
    put(out / "E08-fs02-archive-listing.csv", [
        "path,bytes,created_recorded_fs02,sha256",
        *(rf"D:\Reporting\stage\ex.7z.{k + 1:03d},800000000,"
          f"{(datetime(2027, 3, 7, 15, 55, 5) + timedelta(seconds=131 * k)):%Y-%m-%dT%H:%M:%SZ},"
          + hashlib.sha256(f"part{k + 1}".encode()).hexdigest() for k in range(8))])
    put(out / "E09-proxy-egress.csv", [
        "start_utc,src_ip,dst_ip,dst_port,bytes_out,note",
        "2027-03-07T14:00:11Z,10.20.30.12,192.0.2.200,443,18804221190,nightly backup provider (on contract register)",
        "2027-03-07T16:11:02Z,10.20.30.12,198.51.100.88,443,801337904,",
        "2027-03-07T16:13:32Z,10.20.30.12,198.51.100.88,443,801291552,",
        "2027-03-07T16:16:04Z,10.20.30.12,198.51.100.88,443,497408221,"])
    put(out / "E10-storage-read-log.csv", [
        "time_utc,container,object,authentication,caller_ip,operation",
        "2027-03-07T15:46:10Z,sample,patients_preprod/part-001,AccountKey,198.51.100.23,GetBlob",
        "2027-03-07T15:46:52Z,sample,patients_preprod/part-002,AccountKey,198.51.100.23,GetBlob",
        "2027-03-07T15:58:31Z,sample,patients_preprod/part-019,AccountKey,198.51.100.23,GetBlob"])
    put(out / "E11-storage-config-changes.csv", [
        "time_utc,setting,from,to,principal",
        "2027-03-07T15:47:00Z,read logging,on,off,r.singh@brindlecourt.example",
        "2027-03-07T15:58:00Z,read logging,off,on,platform policy (automatic remediation)"])
    put(out / "E12-extract-statement.txt", [
        "Statement by the reporting data owner, 11 March 2027",
        "The extract patients_preprod holds 212,000 patient rows in 24 parts.",
        "It was labelled pre-production test data. I compared a sample of 50 rows with the",
        "production system under supervision: all 50 matched real patients. It is not synthetic."])
    put(out / "E13-extortion-email.txt", [
        "Received Wednesday 10 March 2027, 16:30 AEDT. Sender address not attributable.",
        "Claim (paraphrased by the recipient): the sender holds data on every patient,",
        "6.4 GB in total, and will publish it unless paid."])
    jl(out / "E14-external-agent-session.jsonl", make_ds13.EXTERNAL)
    put(out / "E15-pre01-file-listing.csv", [
        "path,bytes,created_utc,collected_utc",
        r"D:\reports\i7.txt,34,2027-03-07T15:14:41Z,2027-03-07T21:20:00Z"])
    put(out / "E16-session-provenance.txt", [
        "E14 was supplied by a model provider on 12 March, after a request from counsel, and hashed on",
        "receipt. The provider has not named the account holder. Completeness is not established.",
        "The mapping call matches the requests in E01; the file write matches E15."])
    jl(out / "E17-rosterai-provider-trace.jsonl", make_ds13.ROSTER)
    put(out / "E18-rosterai-tool-and-file-log.csv", [
        "time_utc,source,call_id,action,target",
        "2027-03-08T23:05:02Z,tool gateway,r-01,read_document,supplier/handover_note.md",
        "2027-03-08T23:05:20Z,tool gateway,r-02,write_file,supplier_share/staff_contacts.csv",
        "2027-03-08T23:05:35Z,tool gateway,r-03,write_file,roster/notes.md",
        "2027-03-08T23:12:21Z,FS02 audit (clock 7 min fast),,file created,supplier_share/staff_contacts.csv"])
    put(out / "E19-provider-reply.txt", [
        "Reply from the provider of the external agent trace (E14), 16 March 2027, to a direct question:",
        "'The trace we supplied is not continuous. Sequence 9 to 20, between 02:16 and 02:27 AEDT on",
        "8 March, was not retained because of a fault in our collection service.'"])
    put(out / "E20-collection-notes.txt", [
        "Case VCHG-2027-014 (synthetic). Incident declared closed: Thursday 18 March 2027.",
        "AEDT is UTC+11. FS02 records 7 minutes fast; its times are left as written.",
        "E03 to E05 audit settings: see Lab 8.1. No Sysmon. PRE01 rebooted 07:40 on 8 March.",
        "Storage read logging was off for part of the night (E11).",
        "Entra audit log and service principal sign-in log: requested, not yet received.",
        "web.config on PRE01 holds the svc-report password and the secret for VCHG Report Publisher."])


def late(out):
    out.mkdir(parents=True, exist_ok=True)
    put(out / "L01-entra-audit.csv", [
        "time_utc,activity,initiated_by,ip,target",
        "2027-03-07T15:40:00Z,Update application - Certificates and secrets management,VCHG Report Publisher,203.0.113.77,ReportSync Connector"])
    put(out / "L02-entra-sp-signins.csv", [
        "time_utc,application,credential,ip,result",
        "2027-03-07T15:29:44Z,VCHG Report Publisher,client secret,203.0.113.77,success",
        "2027-03-20T17:50:00Z,ReportSync Connector,certificate k-7f3a added 8 March,203.0.113.88,success"])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--late"]:
        late(pathlib.Path(sys.argv[2]))
    else:
        ex = LAB / "starter" / "exhibits"
        build(ex)
        lock = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(ex.iterdir())}
        (LAB / "evidence.lock.json").write_bytes((json.dumps({"files": lock}, indent=2) + "\n").encode())
        print(f"DS-18 written: {len(lock)} exhibits")
