"""Break it safely: copy the exhibits and remove 11 minutes of proxy records."""
import shutil
from pathlib import Path
here = Path(__file__).resolve().parent
src, dst = here.parent / "starter" / "exhibits", here / "exhibits"
shutil.rmtree(dst, ignore_errors=True); shutil.copytree(src, dst)
p = dst / "PXY01" / "proxy.csv"
lines = p.read_text().splitlines(True)
keep = [x for x in lines if not "2027-03-07 16:15:00" <= x[:19] < "2027-03-07 16:26:00"]
p.write_text("".join(keep))
print(f"removed {len(lines) - len(keep)} proxy records (copy only)")
