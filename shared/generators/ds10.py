"""DS-10: cloud logs and a data inventory for Lab 10.1. Synthetic. Fixed seed.
Usage: python ds10.py [--wide OUTPUT_DIR]   (--wide builds the damaged copy used by the break step)"""
import csv, hashlib, json, pathlib, random, sys

LAB = pathlib.Path(__file__).resolve().parents[2] / "chapter-10" / "lab-01-shadow-data"
SUP, KEYIP = "r.singh@brindlecourt.example", "198.51.100.23"
ACC = "vchgreporting"


def write(p, head, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", newline="", encoding="utf-8") as h:
        w = csv.writer(h, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def build(out, off="2027-03-07T15:47:00Z"):
    r = random.Random(20270310)
    write(out / "01_signins.csv", ["time_utc", "user", "sign_in_type", "ip", "application", "result"], [
        ["2027-03-01T22:31:04Z", SUP, "interactive", "192.0.2.44", "VCHG Supplier Portal", "success"],
        ["2027-03-03T22:34:31Z", SUP, "interactive", "192.0.2.44", "VCHG Supplier Portal", "success"],
        ["2027-03-07T15:07:14Z", SUP, "interactive", KEYIP, "VCHG Supplier Portal", "success"],
        ["2027-03-07T15:40:52Z", SUP, "non-interactive", KEYIP, "Azure Resource Manager", "success"]])
    write(out / "02_activity_log.csv", ["time_utc", "caller", "ip", "operation", "resource", "status"], [
        ["2027-02-11T01:20:00Z", "cloud.admin@vchg.example", "10.20.50.9", "storageAccounts/diagnosticSettings/write", ACC, "Succeeded"],
        ["2027-03-07T15:41:20Z", SUP, KEYIP, "storageAccounts/listKeys/action", ACC, "Succeeded"],
        [off, SUP, KEYIP, "storageAccounts/diagnosticSettings/delete", ACC, "Succeeded"],
        ["2027-03-07T15:58:00Z", "platform policy", "", "storageAccounts/diagnosticSettings/write", ACC, "Succeeded"]])
    reads = [
        ["2027-03-07T13:10:02Z", "GetBlob", 200, "OAuth", "rpt-nightly", "10.20.30.21", "reports/activity_summary.csv", 93000],
        ["2027-03-07T15:39:58Z", "GetBlob", 403, "OAuth", SUP, KEYIP, "sample/patients_preprod/part-001", 0],
        ["2027-03-07T15:45:31Z", "ListBlobs", 200, "AccountKey", "", KEYIP, "sample", 6120],
        ["2027-03-07T15:45:44Z", "GetBlob", 200, "AccountKey", "", KEYIP, "sample/preview.csv", 212000],
        ["2027-03-07T15:46:10Z", "GetBlob", 200, "AccountKey", "", KEYIP, "sample/patients_preprod/part-001", 7850000],
        ["2027-03-07T15:46:52Z", "GetBlob", 200, "AccountKey", "", KEYIP, "sample/patients_preprod/part-002", 7850000],
        ["2027-03-07T15:58:31Z", "GetBlob", 200, "AccountKey", "", KEYIP, "sample/patients_preprod/part-019", 7850000],
        ["2027-03-07T19:10:02Z", "GetBlob", 200, "OAuth", "rpt-nightly", "10.20.30.21", "reports/activity_summary.csv", 93000]]
    write(out / "03_storage_log.csv", ["time_utc", "operation", "status", "auth_type", "requester", "caller_ip", "object_key", "response_bytes"],
          [x for x in reads if not off <= x[0] < "2027-03-07T15:58:00Z"])
    write(out / "04_m365_audit.csv", ["time_utc", "user", "operation", "item"], [
        ["2027-03-03T22:41:10Z", SUP, "FileAccessed", "Supplier site/report-layout.docx"],
        ["2027-03-09T23:31:00Z", "privacy.officer@vchg.example", "FileAccessed", "Board/extortion-email.eml"]])
    people = r.sample(range(0x100000, 0xFFFFFF), 212000)
    parts = [people[k::24] for k in range(24)]
    inv = [[f"{k + 1:02d}", f"sample/patients_preprod/part-{k + 1:03d}", len(p), "2025-03-18", "patients_preprod export"] for k, p in enumerate(parts)]
    inv += [["25", "sample/preview.csv", 2000, "2025-03-18", "first 2,000 rows of part-001"],
            ["26", "reports/activity_summary.csv", 0, "2027-03-01", "monthly totals, no patient rows"]]
    write(out / "05_inventory.csv", ["obj", "object_key", "people", "version_date", "description"], inv)
    write(out / "06_contents.csv", ["obj", "person"], [[f"{k + 1:02d}", f"{x:06x}"] for k, p in enumerate(parts) for x in p]
          + [["25", f"{x:06x}"] for x in parts[0][:2000]])
    pick = r.sample(people, 50)
    write(out / "07_match_test.csv", ["test_row", "test_id_hash", "production_id_hash"],
          [[n, *[hashlib.sha256(f"lab-key:{x:06x}".encode()).hexdigest()[:16]] * 2] for n, x in enumerate(pick, 1)])
    (out / "08_lineage_notes.txt").write_bytes((
        "Lineage notes (synthetic)\n"
        "Job copy-preprod-sample, run 2025-03-18 by j.okafor (left the organisation in September 2025).\n"
        "Source: production reporting database. Target: storage account vchgreporting, container sample.\n"
        "Transform step 'mask_identifiers' is present in the job file and was disabled in that run.\n"
        "Design document, 2025-03-20: 'sample data is synthetic'. No test is attached.\n"
        "Match test, 2027-03-11: 50 rows compared by keyed hash by the data owner, witnessed by the privacy officer.\n").encode())


if __name__ == "__main__":
    if sys.argv[1:2] == ["--wide"]:
        build(pathlib.Path(sys.argv[2]), off="2027-03-07T15:44:00Z")
    else:
        ex = LAB / "starter" / "exhibits"
        build(ex)
        lock = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(ex.iterdir())}
        (LAB / "evidence.lock.json").write_bytes((json.dumps({"dataset": "DS-10", "files": lock}, indent=2) + "\n").encode())
        print(f"DS-10 written: {len(lock)} exhibits")
