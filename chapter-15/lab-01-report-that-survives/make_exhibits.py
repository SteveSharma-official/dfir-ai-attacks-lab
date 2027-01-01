#!/usr/bin/env python3
"""Builds DS-15, the invented exhibit pack, and its hash lock."""
import hashlib, json
from pathlib import Path
EX = Path(__file__).resolve().parent / "exhibits"
EX.mkdir(exist_ok=True)

def csv(*rows):
    return "".join(",".join(map(str, r)) + "\n" for r in rows)

FILES = {
 "EX-15-01.csv": csv(("path", "bytes"), *((f"D:/Reporting/stage/ex.7z.{n:03d}", 800000000) for n in range(1, 9))),
 "EX-15-02.csv": csv(("time_aedt", "destination", "bytes_out"),
                     ("2027-03-08 03:13:31", "198.51.100.88", 801337904),
                     ("2027-03-08 03:16:03", "198.51.100.88", 801291552),
                     ("2027-03-08 03:17:38", "198.51.100.88", 497408221)),
 "EX-15-03.txt": "PRE01 extract profile. Rows: 212000. Random sample of 50 rows "
                 "compared with production: 50 matched real patients.\n",
 "EX-15-04.txt": "Storage audit setting history (AEDT, 8 March 2027). Read logging "
                 "disabled 02:47. Enabled 02:58.\n",
 "EX-15-05.csv": csv(("time_aedt", "call", "target"), ("02:14:41", "write", "i7.txt"),
                     ("02:15:50", "text", "write access confirmed"),
                     ("02:27:10", "text", "will look for the extract")),
 "EX-15-06.txt": "Provider reply to our written question: trace records between "
                 "02:16 and 02:27 AEDT are missing.\n",
 "EX-15-07.txt": "External agent's report: 'I have deleted my test files.'\n",
 "EX-15-08.csv": csv(("host", "file", "present_at_collection"), ("PRE01", "i7.txt", "yes")),
 "EX-15-09.txt": "Service desk ticket, 4 March 2027 14:12: caller presenting as the "
                 "supplier engineer; MFA re-registered. Identity log, 8 March 02:07: "
                 "supplier account signs in using the newly registered method.\n",
 "EX-15-10.txt": "Audio examination of the 4 March call: compression and short duration. "
                 "Cannot determine whether the voice is synthetic.\n",
}
for name, text in FILES.items():
    (EX / name).write_text(text, encoding="utf-8", newline="\n")
lock = {n.split(".")[0]: {"file": n, "sha256": hashlib.sha256((EX / n).read_bytes()).hexdigest()}
        for n in FILES}
(EX.parent / "evidence.lock.json").write_text(json.dumps(lock, indent=2) + "\n", newline="\n")
print(f"Built {len(FILES)} exhibits and evidence.lock.json")
