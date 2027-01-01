"""Total outbound bytes by destination. 1 GB = 1,000,000,000 bytes. Usage: python egress.py file.csv"""
import collections, csv, sys

total, days = collections.Counter(), collections.defaultdict(set)
with open(sys.argv[1], encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        total[r["destination"]] += int(r["bytes_out"])
        days[r["destination"]].add(r["time_utc"][:10])
seen = sorted(set().union(*days.values()))
print(f"Records cover {seen[0]} to {seen[-1]} ({len(seen)} days with data)")
for dest, n in total.most_common():
    print(f"{n / 1e9:8.2f} GB  {len(days[dest])} day(s)  {dest}")
