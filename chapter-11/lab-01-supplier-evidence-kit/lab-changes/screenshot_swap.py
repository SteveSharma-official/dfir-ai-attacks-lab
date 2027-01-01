"""Break it safely: in a copy, replace exhibit E1 with a picture of it."""
import shutil, struct, zlib
from pathlib import Path
here = Path(__file__).resolve().parent
src, dst = here.parent / "starter" / "exhibits", here / "exhibits"
shutil.rmtree(dst, ignore_errors=True); shutil.copytree(src, dst)
(dst / "supplier" / "E1_gateway_log.csv").unlink()
def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 200, 60, 8, 0, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress((b"\x00" + b"\xdd" * 200) * 60)) + chunk(b"IEND", b""))
(dst / "supplier" / "E1_gateway_log_screenshot.png").write_bytes(png)
print("E1 replaced by a screenshot (copy only)")
