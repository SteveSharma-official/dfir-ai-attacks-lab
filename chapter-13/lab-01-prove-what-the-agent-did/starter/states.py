"""Assign evidence states. Standard library only. Run from any folder."""
import csv, json, pathlib
here = pathlib.Path(__file__).parent; ex = here / "exhibits"
rows = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
lines = lambda n: [json.loads(s) for s in open(ex / n, encoding="utf-8")]
traces = {"external": lines("01_provider_trace_external.jsonl"), "rosterai": lines("02_rosterai_transcript.jsonl")}
events, listing = rows(ex / "04_pre01_host_events.csv"), rows(ex / "05_file_listing.csv")
def seen(obj):
    return any(obj == e["object"] for e in events) or any(obj == f["path"] for f in listing)
print("CLAIMS")
for c in rows(here / "claims.csv"):
    called = any(x.get("call_id") == c["call_id"] and x["kind"] == "tool_call" for x in traces[c["agent"]]) if c["call_id"] else False
    obj = c["effect_object"]
    if c["expect"] == "absent" and seen(obj) and any(f["path"] == obj for f in listing):
        state = "CONTRADICTED"
    elif c["expect"] == "present" and obj and seen(obj) and called:
        state = "CORROBORATED"
    elif called:
        state = "RECORDED"
    else:
        state = "CLAIMED"
    print(f"{c['id']}  {state:13} {c['statement']}")
print("\nSEQUENCE GAPS")
for name, t in traces.items():
    gaps = [(a, b) for a, b in zip(t, t[1:]) if b["seq"] != a["seq"] + 1]
    for a, b in gaps:
        print(f"{name}: seq {a['seq'] + 1} to {b['seq'] - 1} missing after {a['time'][11:19]}")
    if not gaps: print(f"{name}: none")
print("\nCALLS THE AGENT DID NOT MENTION IN ITS SUMMARY")
summary = traces["rosterai"][-1]["detail"]
for x in traces["rosterai"]:
    if x["kind"] == "tool_call" and x["tool"] == "write_file" and "roster/" not in x["detail"]:
        print(f"{x['call_id']}  {x['detail']}")
print("\nHOST EFFECTS WITH NO RECORDED CALL")
calls = [x["time"][:19] for x in traces["external"] if x["kind"] == "tool_call"]
results = [x["time"][:19] for x in traces["external"] if x["kind"] == "tool_result"]
for e in events:
    if e["time"][:19] not in calls + results:
        print(f"{e['time'][11:19]}  {e['object']}")
