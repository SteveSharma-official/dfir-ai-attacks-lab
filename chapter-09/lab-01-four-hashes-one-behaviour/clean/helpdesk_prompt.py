# Clean: a support helper that keeps its prompt in the code.
import json, pathlib, sys
out = pathlib.Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
(out / "draft.json").write_text(json.dumps({"prompt": "Summarise this ticket politely."}))
