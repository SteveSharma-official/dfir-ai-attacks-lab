"""Run from the work folder. Writes ./broken: the same logs plus a legitimate synchronisation account."""
import pathlib, shutil, sys

here = pathlib.Path(__file__).resolve()
sys.path.insert(0, str(here.parents[3] / "shared" / "generators"))
import ds08

out = pathlib.Path("broken")
ds08.build(with_sync=True)
ds08.write(out)
shutil.copy("exhibits/collection-notes.txt", out)
print("wrote ./broken (your originals are unchanged)")
