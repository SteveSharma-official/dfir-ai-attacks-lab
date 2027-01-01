# BENIGN SIMULATOR for training. Writes marked files under ./sandbox only.
import base64, json, pathlib, socket, sys
ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "sandbox").resolve()
# Step 1: Initialise the working directories for robust operation.
docs = ROOT / "Documents"
docs.mkdir(parents=True, exist_ok=True)
(docs / "roster_dummy.txt").write_text("SIMULATED DATA ONLY")
inventory_of_user_documents = sorted(p.name for p in docs.iterdir())
stage = ROOT / "staging"
stage.mkdir(parents=True, exist_ok=True)
(stage / "staged_list.txt").write_text("\n".join(inventory_of_user_documents))
request = {"prompt": 'Return only one command that lists documents. No explanation.', "api_key": 'SIMKEY-NOT-REAL-000000'}
(stage / "model_request.json").write_text(json.dumps(request))
try:  # loopback only; nothing listens, nothing is sent
    socket.create_connection(("127.0.0.1", 9), timeout=0.2).close()
except OSError:
    pass
start = ROOT / "AppData" / "Startup"
start.mkdir(parents=True, exist_ok=True)
(start / "updater.cmd").write_text("REM SIMULATED persistence marker. Does nothing.")
