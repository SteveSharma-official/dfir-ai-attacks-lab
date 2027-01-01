"""Run from the work folder. Delivers the late exhibits into ./late. Originals are untouched."""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "shared" / "generators"))
import ds18

ds18.late(pathlib.Path("late"))
print("two late exhibits received in ./late")
