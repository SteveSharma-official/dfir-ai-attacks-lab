"""Run from the work folder. Writes ./broken: the same logs with every user agent made ordinary."""
import pathlib, shutil
UA = ("Mozilla/5.0+(Windows+NT+10.0;+Win64;+x64)+AppleWebKit/537.36+"
      "(KHTML,+like+Gecko)+Chrome/142.0.0.0+Safari/537.36")
src, out = pathlib.Path("exhibits"), pathlib.Path("broken")
shutil.rmtree(out, ignore_errors=True)
shutil.copytree(src, out)
for p in out.glob("*.log"):
    rows = [l if l.startswith("#") else " ".join(UA if i == 9 else v for i, v in enumerate(l.split(" ")))
            for l in p.read_text().splitlines()]
    p.write_bytes(("\n".join(rows) + "\n").encode())
print("wrote ./broken (your originals are unchanged)")
