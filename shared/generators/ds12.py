"""DS-12: call, email, ticket and audit records for Lab 12.1. Synthetic.
The recording holds TONES, not a voice: each tone marks a turn of speech. Nobody was recorded or cloned.
Usage: python ds12.py"""
import array, csv, hashlib, io, json, pathlib, sys, wave

LAB = pathlib.Path(__file__).resolve().parents[2] / "chapter-12" / "lab-01-voice-and-email-fraud"
RATE = 8000
# start, end, half-period in samples (two pitches, one for each speaker)
TURNS = [(0.5, 3.0, 9), (3.4, 5.0, 6), (5.4, 9.6, 9), (10.0, 12.2, 6), (12.6, 14.8, 9),
         (18.6, 20.2, 6), (20.6, 23.0, 9), (23.3, 24.0, 6)]


def audio():
    s = array.array("h", [0] * (RATE * 25))
    for a, b, half in TURNS:
        for i in range(round(a * RATE), round(b * RATE)):
            s[i] = 5200 if (i // half) % 2 else -5200
    if sys.byteorder == "big":
        s.byteswap()
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(s.tobytes())
    return buf.getvalue()


def table(rows):
    b = io.StringIO()
    csv.writer(b, lineterminator="\n").writerows(rows)
    return b.getvalue().encode()


EML = """Received: from mx.vchg.example (10.20.0.25) by mail.vchg.example; Thu, 4 Mar 2027 13:40:11 +1100
Received: from out7.mailhost.example (192.0.2.171) by mx.vchg.example; Thu, 4 Mar 2027 13:40:09 +1100
Authentication-Results: mx.vchg.example; spf=pass smtp.mailfrom=brindlecourt-reports.example; dkim=pass header.d=brindlecourt-reports.example; dmarc=pass header.from=brindlecourt-reports.example
Date: Thu, 04 Mar 2027 02:40:05 +0000
From: "Brindlecourt Support" <support@brindlecourt-reports.example>
Reply-To: helpdesk.brindlecourt@mailbox.example
To: servicedesk@vchg.example
Message-ID: <b71c0e@brindlecourt-reports.example>
Subject: Engineer phone replacement today, ticket SD-40102
MIME-Version: 1.0
Content-Type: text/plain; charset="utf-8"

LAB EXHIBIT. SYNTHETIC.

Our engineer has a new phone and will ring you this afternoon about ticket SD-40102.
"""


def files():
    T = lambda a, b, t: {"start": a, "end": b, "text": t}
    return {
        "01_call_native.wav": audio(),
        "02_call_record.csv": table([["start_aedt", "duration_s", "number_shown", "queue", "recording"],
                                     ["2027-03-04T14:12:08+11:00", 411, "not on supplier contact record", "service desk", "kept; exhibit 01 is a 25-second extract"]]),
        "03_ticket_history.csv": table([["time_aedt", "user", "change"],
            ["2027-03-04T14:12:30+11:00", "sd.officer4", "created INC-40817: supplier engineer cannot approve sign-in"],
            ["2027-03-04T14:15:02+11:00", "sd.officer4", "note: caller quoted SD-40102"],
            ["2027-03-04T14:24:10+11:00", "sd.officer4", "note: caller verified; closed"],
            ["2027-03-08T10:31:00+11:00", "sd.officer4", "note edited: 'recognised voice, call-back not made'"]]),
        "04_entra_audit.csv": table([["time_utc", "activity", "initiated_by", "ip", "target", "method_id"],
            ["2027-03-04T03:19:02Z", "Admin deleted security info", "sd.officer4@vchg.example", "10.20.40.77", "r.singh@brindlecourt.example", "m-1a90"],
            ["2027-03-04T03:21:40Z", "User registered security info", "r.singh@brindlecourt.example", "203.0.113.77", "r.singh@brindlecourt.example", "m-7c21"]]),
        "05_signins.csv": table([["time_utc", "user", "ip", "mfa_method_id", "result"],
            ["2027-03-03T22:34:31Z", "r.singh@brindlecourt.example", "192.0.2.44", "m-1a90", "success"],
            ["2027-03-07T15:07:14Z", "r.singh@brindlecourt.example", "198.51.100.23", "m-7c21", "success"]]),
        "06_supplier_email.eml": EML.replace("\n", "\r\n").encode(),
        "07_travel_record.txt": (b"SYNTHETIC. Supplied by Brindlecourt Analytics on 11 March 2027.\n"
                                 b"R. Singh, boarded 13:05 AEDT, landed 15:20 AEDT, Thursday 4 March 2027. Onboard wi-fi: offered on this route.\n"),
        "08_desk_procedure.md": (b"# Identity check for authentication resets, version 3 (in force 4 March 2027)\n"
                                 b"1. Take the request and end the call.\n2. Ring back on the number already on the contact record.\n"
                                 b"3. For supplier accounts, obtain a second officer's approval.\n4. Record the call-back time in the ticket.\n"),
        "09_machine_transcript.json": (json.dumps({"model": "speech model, medium (synthetic output)", "segments": [
            T(0.5, 3.0, "Hi, it's the Brindlecourt engineer, I've got a new phone."), T(3.4, 5.0, "No worries, what's the ticket?"),
            T(5.4, 9.6, "S D four zero one zero two. I can't approve the sign-in and the report's due."), T(10.0, 12.2, "Okay, I know you, I'll reset it."),
            T(12.6, 14.8, "Legend. The dog ate the old one."), T(15.2, 18.1, "My date of birth is the ninth of June."),
            T(18.6, 20.2, "That's done, you can register now."), T(20.6, 23.0, "Brilliant, doing it now."), T(23.3, 24.0, "Bye.")]}, indent=1) + "\n").encode(),
    }


if __name__ == "__main__":
    ex = LAB / "starter" / "exhibits"
    ex.mkdir(parents=True, exist_ok=True)
    F = files()
    for n, b in F.items():
        (ex / n).write_bytes(b)
    lock = {n: hashlib.sha256(b).hexdigest() for n, b in sorted(F.items())}
    (LAB / "evidence.lock.json").write_bytes((json.dumps({"dataset": "DS-12", "files": lock}, indent=2) + "\n").encode())
    print(f"DS-12 written: {len(lock)} exhibits")
