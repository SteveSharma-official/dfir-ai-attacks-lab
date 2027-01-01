#!/usr/bin/env python3
"""Runs ONE known-benign lab script and records what it does. NOT A SANDBOX."""
import json, runpy, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALLOWED = [HERE / "samples", HERE / "breaker", HERE / "clean"]

def main(script, out):
    script = Path(script).resolve()
    if script.parent not in ALLOWED:
        sys.exit("Refused: this tracer only runs the lab's own files.")
    box = (HERE / "sandbox" / script.stem).resolve()
    events = []

    def rel(p):
        try:
            return "/sim/" + Path(p).resolve().relative_to(box).as_posix()
        except (ValueError, TypeError):
            return None

    def hook(name, args):
        if name == "open" and args[1] and "w" in args[1] and rel(args[0]):
            events.append({"category": "file_event", "TargetFilename": rel(args[0])})
        elif name in ("os.listdir", "os.scandir") and rel(args[0]):
            events.append({"category": "dir_list", "TargetFilename": rel(args[0])})
        elif name == "socket.connect":
            events.append({"category": "network_connection",
                           "DestinationIp": args[1][0], "DestinationPort": args[1][1]})

    sys.argv = [str(script), str(box)]
    sys.addaudithook(hook)
    runpy.run_path(str(script), run_name="__main__")
    seen = list(events)
    for e in seen:
        e["Image"] = "python"
        e["Script"] = script.name
    Path(out).parent.mkdir(exist_ok=True)
    Path(out).write_text("".join(json.dumps(e) + "\n" for e in seen), encoding="utf-8", newline="\n")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
