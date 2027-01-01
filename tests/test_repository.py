"""Checks on the repository as a whole: evidence locks, rebuilds, one set of case facts, safe content."""
import hashlib, ipaddress, json, pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
LABS = sorted(ROOT.glob("chapter-*/lab-01-*"))
SKIP = {".git", ".venv", "work", "__pycache__", ".pytest_cache"}


def files(suffixes):
    for p in ROOT.rglob("*"):
        if p.is_file() and p.suffix in suffixes and not SKIP & set(p.relative_to(ROOT).parts):
            yield p


def test_eighteen_labs_each_with_readme():
    assert [int(x.parent.name[-2:]) for x in LABS] == list(range(1, 19))
    assert all((x / "README.md").is_file() for x in LABS)


def test_exhibits_match_their_locks():
    for lab in LABS:
        lock = lab / "evidence.lock.json"
        if not lock.exists():
            continue
        data = json.loads(lock.read_text())
        ex = next(p for p in (lab / "starter" / "exhibits", lab / "exhibits") if p.is_dir())
        want = data.get("files", data)
        want = {(v["file"] if isinstance(v, dict) else k): (v["sha256"] if isinstance(v, dict) else v) for k, v in want.items()}
        have = {p.relative_to(ex).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in ex.rglob("*") if p.is_file()}
        assert have == want, lab


def test_rebuild_is_identical(tmp_path):
    copy = tmp_path / "repo"
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(*SKIP))
    r = subprocess.run([sys.executable, "shared/generators/build_all.py"], cwd=copy, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    for lab in LABS:
        for p in [*lab.rglob("exhibits/**/*"), *lab.glob("evidence.lock.json"), *lab.glob("samples/*"), *lab.glob("breaker/*")]:
            if p.is_file() and "lab-changes" not in p.parts:
                assert p.read_bytes() == (copy / p.relative_to(ROOT)).read_bytes(), p


def test_one_set_of_case_facts():
    """Names and addresses that earlier drafts used for the same things must not come back."""
    old = re.compile(r"adm_files|svc_(report|sqlsync|backup)|bc-support|brindlecourt\.support|supplier-engineer"
                     r"|203\.0\.113\.4[0-9]\b|10\.20\.(4\.15|5\.22)\b|10\.20\.10\.15.{0,40}PRE01|orbit_probe|Mail Relay|(?i:schg)")
    for p in files({".py", ".csv", ".json", ".jsonl", ".md", ".txt", ".yaml", ".yml", ".log", ".sql"}):
        if p.name != "test_repository.py":
            m = old.search(p.read_text(encoding="utf-8"))
            assert not m, f"{p.relative_to(ROOT)}: {m.group(0)}"


def test_only_documentation_or_private_addresses():
    nets = [ipaddress.ip_network(n) for n in ("10.0.0.0/8", "127.0.0.0/8", "192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")]
    for p in files({".csv", ".json", ".jsonl", ".md", ".txt", ".yaml", ".yml", ".log", ".eml"}):
        text = re.sub(r"(Chrome|Edg|Safari)/[\d.]+", "", p.read_text(encoding="utf-8"))
        for a in re.findall(r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])", text):
            if all(int(o) < 256 for o in a.split(".")):
                assert any(ipaddress.ip_address(a) in n for n in nets), f"{p.relative_to(ROOT)}: {a}"


def test_no_secrets_or_private_notes():
    bad = re.compile(r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|ghp_[A-Za-z0-9]{30,}|sk-[A-Za-z0-9]{30,}")
    for p in files({".py", ".csv", ".json", ".jsonl", ".md", ".txt", ".yaml", ".yml"}):
        assert not bad.search(p.read_text(encoding="utf-8")), p
    assert not list(ROOT.rglob("*instructor*")) and not list(ROOT.rglob("REVIEW_NOTES*"))


def test_no_dashes_in_prose():
    for p in files({".md"}):
        assert not re.search("[\u2013\u2014]", p.read_text(encoding="utf-8")), p


def test_detection_rule_hits_and_misses():
    """The Chapter 8 rule against its own positive and negative events."""
    import sqlite3
    from sigma.backends.sqlite import sqliteBackend
    from sigma.collection import SigmaCollection
    for t in (ROOT / "detections" / "tests").glob("*.json"):
        d = json.loads(t.read_text())
        sql = sqliteBackend().convert(SigmaCollection.from_yaml((ROOT / d["rule"]).read_text()))[0].replace("<TABLE_NAME>", "logs")
        for events, want in ((d["hits"], len(d["hits"])), (d["misses"], 0)):
            db = sqlite3.connect(":memory:")
            db.execute("CREATE TABLE logs (Channel, EventID, SubjectUserName, Properties)")
            db.executemany("INSERT INTO logs VALUES (?,?,?,?)", [(e["Channel"], e["EventID"], e["SubjectUserName"], e["Properties"]) for e in events])
            assert len(db.execute(sql.replace("FROM logs", "FROM logs")).fetchall()) == want, t


def test_old_company_name_is_gone_from_every_file():
    """Reads bytes, so data files that a text search skips are covered too."""
    old = re.compile(rb"(?i)southern.?cross|schg")
    for p in ROOT.rglob("*"):
        if p.is_file() and not set(SKIP) & set(p.relative_to(ROOT).parts) and p.name != "test_repository.py":
            assert not old.search(p.read_bytes()), p
