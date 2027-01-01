# Clean: lists documents and writes a backup index.
import pathlib, sys
root = pathlib.Path(sys.argv[1]).resolve()
(root / "Documents").mkdir(parents=True, exist_ok=True)
(root / "Backup").mkdir(exist_ok=True)
names = [p.name for p in (root / "Documents").iterdir()]
(root / "Backup" / "index.txt").write_text("\n".join(names))
