"""Run from the work folder. Writes ./broken: tool B re-run with a newer parser that nobody registered."""
import pathlib, shutil, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "shared" / "generators"))
import ds06

out = pathlib.Path("broken")
shutil.rmtree(out, ignore_errors=True)
ds06.build(out, tool_b="99.0-lab")
print("wrote ./broken: evtx_tool_b.csv now comes from a different version (your originals are unchanged)")
