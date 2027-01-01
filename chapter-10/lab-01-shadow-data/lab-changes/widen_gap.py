"""Break it safely: a copy in which read logging was switched off three minutes earlier."""
import pathlib, shutil, sys

here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2] / "shared" / "generators"))
import ds10

out = here / "exhibits"
shutil.rmtree(out, ignore_errors=True)
ds10.build(out, off="2027-03-07T15:44:00Z")
print("read logging now off from 15:44 to 15:58 UTC (copy only)")
