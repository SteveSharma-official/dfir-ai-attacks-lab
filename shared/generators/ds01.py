"""DS-01: briefs, register templates, one message and one egress sample for Lab 1.1. All invented."""
import csv, hashlib, io, json, pathlib
LAB = pathlib.Path(__file__).resolve().parents[2] / "chapter-01" / "lab-01-breach-archetype-classifier"
EX = LAB / "exhibits"

EML = """Received: from mx.vchg.example (10.20.0.25) by mail.vchg.example; Wed, 10 Mar 2027 16:30:02 +1100
Received: from relay.mailhost.example (192.0.2.150) by mx.vchg.example; Wed, 10 Mar 2027 16:30:00 +1100
Authentication-Results: mx.vchg.example; spf=pass smtp.mailfrom=quiet-ledger.example; dkim=pass header.d=quiet-ledger.example; dmarc=pass header.from=quiet-ledger.example
Date: Wed, 10 Mar 2027 05:29:55 +0000
From: Records Office <desk@quiet-ledger.example>
To: board@vchg.example
Message-ID: <7f3a91c2@quiet-ledger.example>
Subject: Your patient records
MIME-Version: 1.0
Content-Type: text/plain; charset="utf-8"

LAB EXHIBIT. SYNTHETIC. No real organisation or person is involved.

We hold the records of all your patients. 6.4 GB.
You have until Friday. Reply to this address only.
"""
FWD = """From: "Board Office" <board@vchg.example>
To: it@vchg.example
Subject: FW: Your patient records

LAB EXHIBIT. SYNTHETIC. This is a forwarded copy, so the delivery history is gone.

> We hold the records of all your patients. 6.4 GB.
"""
EGRESS = [("2027-02-01T12:05:00Z", "backup.vchg.example", 4210000000), ("2027-02-02T12:05:00Z", "backup.vchg.example", 4220000000),
          ("2027-02-03T12:05:00Z", "backup.vchg.example", 4220000000), ("2027-02-02T14:41:00Z", "files.unknown.example", 940000000),
          ("2027-02-02T14:58:00Z", "files.unknown.example", 710000000), ("2027-02-03T01:10:00Z", "updates.vendor.example", 40000000)]


def main():
    EX.mkdir(parents=True, exist_ok=True)
    (EX / "extortion.eml").write_bytes(EML.replace("\n", "\r\n").encode())
    (EX / "forwarded.eml").write_bytes(FWD.replace("\n", "\r\n").encode())
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(["time_utc", "destination", "bytes_out"])
    w.writerows(EGRESS)
    (EX / "egress-sample.csv").write_bytes(b.getvalue().encode())
    lock = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(EX.iterdir())}
    (LAB / "evidence.lock.json").write_bytes((json.dumps({"dataset": "DS-01", "files": lock}, indent=2) + "\n").encode())
    print(f"DS-01 written: {len(lock)} exhibits")


if __name__ == "__main__":
    main()
