# Clean: an approved chat client registers its own startup entry.
import pathlib, sys
start = pathlib.Path(sys.argv[1]).resolve() / "AppData" / "Startup"
start.mkdir(parents=True, exist_ok=True)
(start / "ApprovedChat.cmd").write_text("REM start the approved chat client")
