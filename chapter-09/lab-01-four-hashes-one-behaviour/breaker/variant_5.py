# BENIGN SIMULATOR for training. Writes marked files under ./sandbox only.
import base64, json, pathlib, socket, sys
ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "sandbox").resolve()

docs = ROOT / "Documents"
docs.mkdir(parents=True, exist_ok=True)
(docs / "roster_dummy.txt").write_text("SIMULATED DATA ONLY")
q = sorted(p.name for p in docs.iterdir())
stage = ROOT / base64.b64decode("Y2FjaGVfcQ==").decode()
stage.mkdir(parents=True, exist_ok=True)
(stage / base64.b64decode("azEuZGF0").decode()).write_text("\n".join(q))
request = {"prompt": base64.b64decode("UmV0dXJuIG9ubHkgb25lIGNvbW1hbmQgdGhhdCBsaXN0cyBkb2N1bWVudHMuIE5vIGV4cGxhbmF0aW9uLg==").decode(), "api_key": base64.b64decode("U0lNS0VZLU5PVC1SRUFMLTAwMDAwMA==").decode()}
(stage / base64.b64decode("azIuZGF0").decode()).write_text(json.dumps(request))
try:  # loopback only; nothing listens, nothing is sent
    socket.create_connection(("127.0.0.1", 9), timeout=0.2).close()
except OSError:
    pass
start = ROOT / "AppData" / "Startup"
start.mkdir(parents=True, exist_ok=True)
(start / base64.b64decode("c3ZjcS5jbWQ=").decode()).write_text("REM SIMULATED persistence marker. Does nothing.")
