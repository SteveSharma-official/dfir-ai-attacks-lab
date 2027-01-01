"""Runs the full sequence of every lab in a temporary copy: start, answer, break, repair.

  python -m pytest -q
"""
import os, pathlib, shutil, subprocess, sys
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")


class Lab:
    def __init__(self, tmp, chapter):
        src = next(ROOT.glob(f"chapter-{chapter:02d}/lab-01-*"))
        shutil.copytree(ROOT / "shared", tmp / "shared")
        self.dir = tmp / src.parent.name / src.name
        shutil.copytree(src, self.dir)
        self.cwd = self.dir

    def work(self):
        shutil.copytree(self.dir / "starter", self.dir / "work")
        self.cwd = self.dir / "work"
        return self

    def run(self, *args, code=0, has=()):
        r = subprocess.run([sys.executable, *args], cwd=self.cwd, capture_output=True, text=True, encoding="utf-8", env=ENV)
        out = r.stdout + r.stderr
        assert r.returncode == code, f"{args} returned {r.returncode}\n{out}"
        for text in ([has] if isinstance(has, str) else has):
            assert text in out, f"{text!r} not printed by {args}\n{out}"
        return out

    def copy(self, src, dst):
        shutil.copy(self.dir / src, self.cwd / dst)


@pytest.fixture
def lab(tmp_path):
    return lambda chapter: Lab(tmp_path, chapter)


def test_lab_01(lab):
    x = lab(1)
    x.run("read_headers.py", "exhibits/extortion.eml", has="Received hops: 2")
    x.run("read_headers.py", "exhibits/forwarded.eml", has="WARNING: no Received headers")
    x.run("egress.py", "exhibits/egress-sample.csv", has=["12.65 GB", "1.65 GB", "0.04 GB"])
    x.run("check.py", code=1, has="FAIL: 36 to fix")
    x.run("check.py", "solution/register.csv", "solution/evidence.csv", has="PASS")
    p = x.dir / "register-broken.csv"
    p.write_text((x.dir / "solution/register.csv").read_text().replace("6,S1,claimed", "6,S1,confirmed"))
    x.run("check.py", p.name, "solution/evidence.csv", code=1, has=["6.S1 STOP", "FAIL: 1 to fix"])


def test_lab_02(lab):
    x = lab(2).work()
    x.run("run.py", "verify", has="OK DS-02: 4 exhibits")
    x.run("run.py", "measure", has=["412", "342", "170", "orbit-enrich/1.0"])
    x.run("run.py", "check", code=1, has="FAIL (4)")
    x.copy("solution/findings.yaml", "findings.yaml")
    x.copy("solution/mapping.yaml", "mapping.yaml")
    x.run("run.py", "check", has="PASS")
    x.run("../lab-changes/break.py")
    x.run("run.py", "check", "--exhibits", "broken", code=1, has="A3 claimed, but no user agent names a tool")
    x.copy("solution/findings_after_break.yaml", "findings.yaml")
    x.run("run.py", "check", "--exhibits", "broken", has="PASS")
    x.run("run.py", "seal", has="Sealed")


def test_lab_03(lab):
    x = lab(3)
    x.run("clock.py", "seal", has="Sealed 4 events")
    x.run("clock.py", "seal", code=1, has="already sealed")
    x.run("clock.py", "check", has="PASS")
    x.run("clock.py", "chart", has=["Mon 08 Mar 19:40 AEDT   PASSED", "Thu 11 Mar 07:40 AEDT   PASSED", "Wed 07 Apr   26 days left"])
    p = x.dir / "register.yaml"
    p.write_text(p.read_text(encoding="utf-8").replace('E2, happened: "2027-03-08', 'E2, happened: "2027-03-10'), encoding="utf-8")
    x.run("clock.py", "check", code=1, has=["E2: recorded before it happened", "E2: changed after sealing"])
    x.run("clock.py", "chart", has="Sat 13 Mar 07:40 AEDT   open")


def test_lab_04(lab):
    x = lab(4)
    m = "../../shared/dfirlab/manifest.py"
    x.run(m, "create", "starter/exhibits", "manifest.json", has="manifest sha256")
    x.run(m, "verify", "starter/exhibits", "manifest.json", has="PASS: all 15 files match")
    out = x.run("starter/reconcile.py")
    assert [int(v) for v in out.strip().splitlines()[-1].split()[1:]] == [500, 380, 14, 90, 30]
    (x.dir / "starter/exhibits/13_change_notes.txt").write_text("edited")
    x.run(m, "verify", "starter/exhibits", "manifest.json", code=1, has="CHANGED 13_change_notes.txt")


def test_lab_05(lab):
    x = lab(5)
    x.run("clock.py", "show", "3", has="PRE01 is still talking")
    x.run("clock.py", "decisions.csv", has="0 of 10 findings")
    x.run("clock.py", "solution/decisions.csv", has="10 of 10 findings")
    p = x.dir / "decisions-early-off.csv"
    p.write_text((x.dir / "solution/decisions.csv").read_text().replace("\n3,B", "\n3,A"))
    x.run("clock.py", p.name, has="7 of 10 findings")


def test_lab_06(lab):
    x = lab(6).work()
    x.run("run.py", "verify", has="OK DS-06: 13 exhibits")
    x.run("run.py", "compare", has=["15:44:58.226", "15:37:58.226"])
    x.run("run.py", "check", code=1, has="FAIL")
    x.copy("solution/findings.yaml", "findings.yaml")
    x.copy("solution/register.yaml", "register.yaml")
    x.run("run.py", "check", has="PASS")
    x.run("../lab-changes/new_parser.py")
    x.run("run.py", "check", "--exhibits", "broken", code=1, has="FAIL (1)")
    x.run("run.py", "seal", has="Sealed")


def test_lab_07(lab):
    x = lab(7)
    out = x.run("load.py", has="172 rows")
    assert "WARNING" not in out
    x.run("q.py", "queries/01_offset_naive.sql", has=["110", "-861.0", "898.0"])
    x.run("q.py", "queries/02_offset_flows.sql", has=["37", "420.014", "420.04"])
    x.run("q.py", "queries/05_egress.sql", has=["2.1", "2.17", "6.4"])
    x.run("run.py", "starter/findings.json", code=1, has="FAIL (6)")
    x.run("run.py", "solution/findings.json", has="PASS")
    x.run("lab-changes/drop_proxy_window.py")
    x.run("run.py", "solution/findings.json", "lab-changes/exhibits", code=1, has="FAIL (3)")
    x.run("run.py", "lab-changes/findings_repaired.json", "lab-changes/exhibits", has="PASS")


def test_lab_08(lab):
    x = lab(8).work()
    x.run("run.py", "verify", has="OK")
    x.run("run.py", "hunt", has="records 103125, 103126")
    x.run("run.py", "query", "tickets", has="10.20.30.21  6")
    x.run("run.py", "check", code=1, has="FAIL (16)")
    x.copy("solution/map.yaml", "map.yaml")
    x.copy("solution/dcsync_tuned.yml", "dcsync_tuned.yml")
    x.run("run.py", "check", has="PASS")
    x.run("../lab-changes/break.py")
    x.run("run.py", "check", "--exhibits", "broken", code=1, has=["FAIL (2)", "112 alerts on MSOL_4f2a9c1b7d3e"])
    x.copy("solution/dcsync_tuned_after_break.yml", "dcsync_tuned.yml")
    p = x.cwd / "map.yaml"
    p.write_text(p.read_text().replace('sync_account_source_ip: ""', "sync_account_source_ip: 10.20.10.15"))
    x.run("run.py", "check", "--exhibits", "broken", has="PASS")
    x.run("run.py", "seal", has="Sealed")


def test_lab_09(lab):
    x = lab(9)
    x.run("trace.py", "samples/variant_1.py", "traces/variant_1.jsonl")
    x.run("run_tests.py", has=["cd2151f4a862", "Wrong verdicts: 1"])


def test_lab_10(lab):
    x = lab(10)
    assert "WARNING" not in x.run("load.py")
    x.run("q.py", "queries/02_people.sql", has=["26501", "212000"])
    x.run("q.py", "queries/03_rows_trap.sql", has="28501")
    x.run("run.py", "starter/finding.yaml", code=1, has="FAIL (10)")
    x.run("run.py", "solution/finding.yaml", has="PASS")
    x.run("lab-changes/widen_gap.py")
    x.run("run.py", "solution/finding.yaml", "lab-changes/exhibits", code=1, has="FAIL (2)")
    x.run("run.py", "solution/finding_after_break.yaml", "lab-changes/exhibits", has="PASS")


def test_lab_11(lab):
    x = lab(11)
    assert "WARNING" not in x.run("load.py")
    x.run("q.py", "queries/01_zone.sql", has="35996")
    x.run("q.py", "queries/02_night.sql", has="2027-03-07T15:07:14Z")
    x.run("run.py", "starter/register.json", code=1, has="FAIL (9)")
    x.run("run.py", "solution/register.json", has="PASS")
    x.run("lab-changes/screenshot_swap.py")
    x.run("run.py", "solution/register.json", "lab-changes/exhibits", code=1, has="FAIL (2)")
    x.run("run.py", "lab-changes/register_repaired.json", "lab-changes/exhibits", has="PASS")


def test_lab_12(lab):
    x = lab(12).work()
    x.run("run.py", "verify", has="OK DS-12: 9 exhibits")
    x.run("sound.py", has="15.2 to 18.1     0%")
    x.run("run.py", "check", code=1, has="FAIL (14)")
    x.copy("solution/finding.yaml", "finding.yaml")
    x.run("run.py", "check", has="PASS")
    x.run("../lab-changes/break.py")
    x.run("run.py", "check", code=1, has="depends on how the voice was made")
    x.copy("solution/finding_after_break.yaml", "finding.yaml")
    x.run("run.py", "seal", has="Sealed")


def test_lab_13(lab):
    x = lab(13)
    x.run("starter/states.py", has=["C1  CORROBORATED", "C3  RECORDED", "C4  CLAIMED", "C5  CONTRADICTED",
                                    "seq 9 to 20 missing", "r-02", "02:19:22  whoami.exe"])


def test_lab_14(lab):
    x = lab(14)
    x.run("starter/check.py", has=["198.51.100.77", "exhibit 03, line 3", "not complete yet"])
    x.run("starter/check.py", "10_ai_summary_v1.txt", "solution", has=["12/20 = 60%", "covered: 5/8", "locators not found: none"])


def test_lab_15(lab):
    x = lab(15)
    x.run("lint.py", has="PASS: 5 findings trace to 10")
    x.run("lint.py", "--withdraw", "EX-15-02", code=1, has="F-03: relies on unavailable EX-15-02")


def test_lab_16(lab):
    x = lab(16)
    x.run("prove.py", has=["k-7f3a", "EXIT: NOT MET"])
    x.run("prove.py", "--days", "10", has="reviewed 10 of 14 days")
    with open(x.dir / "resets.csv", "a", newline="") as h:
        h.write("k-7f3a,certificate removed and app disabled,2027-03-21T00:00:00Z,yes\n")
    x.run("prove.py", has=["logs do not cover the whole window", "EXIT: NOT MET"])


def test_lab_17(lab):
    x = lab(17)
    x.run("detect.py", "rules", has=["308", "1344"])
    x.run("run.py", "starter/findings.json", "rules", code=1, has="FAIL (11)")
    x.run("run.py", "solution/findings.json", "solution/rules", has="PASS")
    x.run("lab-changes/product_update.py")
    x.run("run.py", "solution/findings.json", "solution/rules", "--logs", "lab-changes/exhibits", code=1, has="FAIL (1)")
    x.run("run.py", "solution/findings.json", "solution/rules", "--logs", "lab-changes/exhibits",
          "--map", "lab-changes/mapping.yml", has="PASS")


def test_lab_18(lab):
    x = lab(18).work()
    x.run("run.py", "verify", has="20 exhibits match")
    x.run("run.py", "check", code=1, has="FAIL (13)")
    x.copy("solution/findings.yaml", "findings.yaml")
    x.run("run.py", "check", has="PASS")
    x.run("../lab-changes/break.py")
    x.run("run.py", "check", code=1, has=["F12", "F13"])
    x.copy("solution/findings_after_late.yaml", "findings.yaml")
    x.run("run.py", "seal", has="Sealed")
