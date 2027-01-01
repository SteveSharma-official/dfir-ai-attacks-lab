"""Seeded generator for DS-04: 500 hosts, synthetic. Output is byte-for-byte repeatable."""
import csv, json, pathlib, random
R = random.Random(2027)
OUT = pathlib.Path(__file__).resolve().parents[2] / "chapter-04/lab-01-defensible-collection/starter/exhibits"
OUT.mkdir(parents=True, exist_ok=True)

def write(name, header, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

def text(name, body):
    (OUT / name).write_bytes(body.encode())

# name, tier, role
p1 = ["DC01","DC02","PRE01","FS02"] + [f"SRV-ID{i:02}" for i in range(1,9)] + [f"SRV-APP{i:02}" for i in range(1,29)]
p2 = [f"SRV-GEN{i:03}" for i in range(1,61)] + [f"WS-ADM{i:03}" for i in range(1,51)]
p3 = [f"WS-{i:04}" for i in range(1,351)]
tiers = {"P1": p1, "P2": p2, "P3": p3}
# tier -> (collected, failed, not found)
plan = {"P1": (36,3,1), "P2": (86,17,7), "P3": (258,70,22)}
status = {}
for t, hosts in tiers.items():
    c,f,m = plan[t]
    fixed = [h for h in hosts if h in ("DC01","DC02","PRE01","FS02")]
    rest = [h for h in hosts if h not in fixed]
    R.shuffle(rest)
    order = fixed + rest
    for i,h in enumerate(order):
        status[h] = (t, "collected" if i < c else "failed" if i < c+f else "not_found")
names = p1+p2+p3
assert len(names) == 500
write("01_inventory_cmdb.csv", ["host","priority","os"],
      [(h, status[h][0], "linux" if h.startswith("SRV-APP") else "windows") for h in names])
collected = [h for h in names if status[h][1]=="collected"]
failed = [h for h in names if status[h][1]=="failed"]
missing = [h for h in names if status[h][1]=="not_found"]
pool = [h for h in collected if h not in ("DC01","DC02","PRE01","FS02")]
partial = set(R.sample(pool, 14))
write("02_collection_results.csv", ["host","result","detail"],
      [(h,"collected","PARTIAL: upload limit reached" if h in partial else "complete") for h in collected] +
      [(h,"failed",R.choice(["timeout","client offline mid-collection","disk full","blocked by endpoint protection"])) for h in failed])
def when(): 
    m = R.randrange(0, 1080); d, mm = divmod(18*60+m, 1440)
    return f"2027-03-{8+d:02}T{mm//60:02}:{mm%60:02}:00+11:00"
no_edr = set(R.sample(missing,21)); no_dir = set(R.sample(missing,9))
write("03_edr_assets.csv", ["host","last_seen"], [(h,when()) for h in names if h not in no_edr])
write("04_directory_computers.csv", ["host","enabled"], [(h,"true") for h in names if h not in no_dir])
write("05_dhcp_leases.csv", ["host","address"], [(h,f"192.0.2.{i%254+1}") for i,h in enumerate(R.sample(collected,200))])
write("06_hunt_log.csv", ["time","event"], [("2027-03-08T18:00:00+11:00","hunt started"),("2027-03-09T18:00:00+11:00","hunt stopped")])
write("07_offline_collector_log.csv", ["host","method"], [(h,"offline collector") for h in sorted(R.sample(collected,25))])
write("08_transfer_log.csv", ["host","bytes"], [(h,R.randrange(10**7,9*10**8)) for h in collected])
write("09_server_access_log.csv", ["time","user","action"], [("2027-03-08T17:52:00+11:00","analyst1","hunt created"),("2027-03-08T17:59:00+11:00","analyst2","hunt reviewed")])
write("10_tool_versions.csv", ["tool","version"], [("velociraptor","0.77.6"),("uac","3.5.0"),("manifest.py","1.0")])
text("11_clock_check.txt", "FS02 clock observed 7 minutes fast against the reference clock.\n")
text("12_authority_to_collect.txt", "SYNTHETIC. Case VCHG-2027-014. Scope: 500 listed hosts. Approver role: CIO.\n")
text("13_change_notes.txt", "PRE01 was rebooted at 07:40 AEDT on 8 March, before collection.\n")
text("14_agent_trace_extract.jsonl", json.dumps({"step":1,"kind":"tool_call","call_id":"c-001","tool":"read_file","model":"synthetic-model","secret_ref":"hmac-only"})+"\n")
text("15_case_readme.txt", "SYNTHETIC DATA. Victorian Cross Health Group is fictional.\n")
print(len(list(OUT.iterdir())), "exhibits written")
