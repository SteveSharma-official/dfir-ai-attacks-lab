"""Run from the work folder. Delivers a detector report, and a tempting finding that leans on it."""
import pathlib, shutil

here = pathlib.Path(__file__).resolve().parent
pathlib.Path("late").mkdir(exist_ok=True)
pathlib.Path("late/10_detector_report.txt").write_bytes(
    b"SYNTHETIC. Voice detector, commercial, version not stated. Input: a copy of the call, format not stated.\n"
    b"Score: 97 per cent synthetic. Error rate on telephone audio: not supplied.\n")
shutil.copy("finding.yaml", "finding_before_break.yaml")
shutil.copy(here / "finding_cloned.yaml", "finding.yaml")
print("late/10_detector_report.txt received. finding.yaml now says the voice was cloned.")
