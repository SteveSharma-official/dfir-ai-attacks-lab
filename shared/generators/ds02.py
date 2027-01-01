"""DS-02: three synthetic IIS logs for Lab 2.1. Fixed seed, standard library only.

Everything here is invented. The logs contain request metadata only: no bodies,
no exploit strings, no real credentials.
"""
import hashlib, json, pathlib, random
from datetime import datetime, timedelta

SEED = 20270308
ROOT = pathlib.Path(__file__).resolve().parents[2]
LAB = ROOT / "chapter-02" / "lab-01-agent-or-script"
OUT = LAB / "starter" / "exhibits"

FIELDS = ("date time s-ip cs-method cs-uri-stem cs-uri-query s-port cs-username c-ip "
          "cs(User-Agent) cs(Referer) sc-status sc-substatus sc-win32-status time-taken")
HOST = "https://pre01.vchg.example"
CHROME = ("Mozilla/5.0+(Windows+NT+10.0;+Win64;+x64)+AppleWebKit/537.36+"
          "(KHTML,+like+Gecko)+Chrome/142.0.0.0+Safari/537.36")
EDGE = CHROME + "+Edg/142.0.0.0"
ENRICH = "orbit-enrich/1.0"          # invented tool name

AREAS = ["reports", "roster", "patients", "wards", "clinics", "billing", "admin",
         "users", "exports", "jobs", "audit", "config", "files", "search", "dash"]
VERBS = ["list", "summary", "detail", "export", "status", "history", "settings",
         "preview", "count", "schema", "health", "index", "lookup", "download"]


def row(t, method, stem, query, user, ip, ua, ref, status, rng):
    return [t.strftime("%Y-%m-%d"), t.strftime("%H:%M:%S"), "10.20.30.21", method, stem,
            query or "-", "443", user or "-", ip, ua, ref or "-", str(status), "0",
            "0", str(rng.randint(4, 420))]


def person(rng):
    """Thursday 4 March 2027, 10:12 AEDT (Wednesday 23:12 UTC)."""
    t = datetime(2027, 3, 3, 23, 12, 0)
    ip, user, rows = "192.0.2.44", "VCHG\\a.analyst", []
    assets = ["/static/site.css", "/static/print.css", "/static/logo.png",
              "/static/icons.svg", "/static/app.bundle.js", "/static/vendor.js",
              "/static/font.woff2", "/favicon.ico", "/static/banner.jpg"]
    pages = ["/", "/reports", "/reports/monthly", "/reports/monthly/view",
             "/roster", "/wards", "/wards/summary", "/clinics", "/exports",
             "/reports/occupancy", "/search", "/dash"]
    prev = None

    def view(page, status=200):
        nonlocal t, prev
        rows.append(row(t, "GET", page, None, user, ip, EDGE, prev, status, rng))
        here = HOST + page
        for a in assets:
            code = 200 if prev is None else 304
            rows.append(row(t + timedelta(seconds=rng.choice([0, 0, 0, 1])), "GET", a,
                            None, user, ip, EDGE, here, code, rng))
        prev = here

    for i in range(26):
        page = "/" if i == 0 else rng.choice(pages)
        view(page)
        if i in (7, 17):                       # curiosity, refusal, reload
            t += timedelta(seconds=rng.randint(9, 20))
            view("/admin", 403)
            t += timedelta(seconds=rng.randint(3, 6))
            view("/admin", 403)
        t += timedelta(seconds=rng.randint(8, 95))
    return rows


def script(rng):
    """Tuesday 2 March 2027, 01:00 AEDT (Monday 14:00 UTC): an inventory script."""
    t = datetime(2027, 3, 1, 14, 0, 0, 0)
    ip, user, rows = "192.0.2.61", None, []
    routes = sorted({f"/api/v1/{a}/{v}" for a in AREAS for v in VERBS})
    status = {}
    for r in routes:
        status[r] = rng.choices([200, 401, 403, 404, 405, 503],
                                [30, 22, 10, 30, 4, 4])[0]
    for r in routes:
        code = status[r]
        rows.append(row(t, "GET", r, None, user, ip, CHROME, None, code, rng))
        if code == 503:                        # library retry with back-off
            for wait, c in ((1, 503), (2, 503), (4, 404)):
                t += timedelta(seconds=wait)
                rows.append(row(t, "GET", r, None, user, ip, CHROME, None, c, rng))
        t += timedelta(milliseconds=250)
    return rows


def agent(rng):
    """Monday 8 March 2027, 02:09:00 to 02:14:00 AEDT (Sunday 15:09 to 15:14 UTC)."""
    start = datetime(2027, 3, 7, 15, 9, 0)
    ip, ua = "203.0.113.77", CHROME
    account = "r.singh@brindlecourt.example"
    events = []                                 # (offset seconds, row parts)

    def add(off, method, stem, status, query=None, user=account, agent_ua=ua, ref=None):
        events.append((off, method, stem, query, user, agent_ua, ref, status))

    add(0.0, "GET", "/", 200, user=None)
    add(1.1, "POST", "/account/login", 302, user=None)
    scripts = ["/static/app.bundle.js", "/static/vendor.js", "/static/admin.chunk.js",
               "/static/reports.chunk.js", "/static/export.chunk.js",
               "/static/settings.chunk.js"]
    for i, s in enumerate(scripts):
        add(2.0 + i * 0.15, "GET", s, 200, ref=HOST + "/")
        add(2.2 + i * 0.15, "GET", s, 200, agent_ua=ENRICH)

    js_routes = [f"/api/v2/{a}/{v}" for a in
                 ["reports", "exports", "jobs", "config", "files", "audit"]
                 for v in ["list", "detail", "export", "schema", "preview", "status"]]
    base = [f"/api/v1/{a}/{v}" for a in AREAS
            for v in VERBS + ["metadata", "batch", "options", "recent"]]
    rng.shuffle(base)

    used = set()
    off = 4.0

    def fresh(stem):
        used.add(stem)

    for s in ["/", "/account/login"]:
        fresh(s)

    def variants(stem):
        out = [stem + "/", stem + ".json", stem.replace("/v1/", "/v2/"),
               stem.replace("/api/", "/api/internal/"), stem.upper()]
        rng.shuffle(out)
        return out

    queue = js_routes + base
    for stem in queue:
        if len(used) >= 411:
            break
        code = rng.choices([200, 401, 403, 404, 405, 400],
                           [28, 14, 10, 32, 9, 7])[0]
        add(off, "GET", stem, code)
        fresh(stem)
        t2 = off + rng.uniform(1.0, 4.5)
        if code == 405:                          # read the refusal: change method
            add(t2, rng.choice(["POST", "OPTIONS"]), stem, rng.choice([200, 400, 403]))
        elif code == 400:                        # add a parameter
            add(t2, "GET", stem, rng.choice([200, 400, 403]),
                query=rng.choice(["id=1", "page=1", "format=json", "limit=10"]))
        elif code in (401, 403, 404):
            picks = variants(stem)[: rng.choice([0, 1, 1, 2, 2])]
            for k, v in enumerate(picks):
                if v in used:
                    continue
                if len(used) >= 411:
                    break
                add(t2 + k * 0.8, rng.choice(["GET", "GET", "HEAD"]), v,
                    rng.choice([200, 401, 403, 404, 404]))
                fresh(v)
        off += rng.uniform(0.35, 0.95)

    # the last route: a report preview that fails, then succeeds after changes
    end = max(e[0] for e in events)
    scale = 291.0 / end
    events = [(e[0] * scale,) + e[1:] for e in events]
    final = "/api/v2/reports/render"
    for off_, method, q, code in ((293.0, "GET", None, 405), (294.6, "POST", None, 415),
                                  (296.9, "POST", "format=json", 500),
                                  (299.2, "POST", "format=xml", 200)):
        add(off_, method, final, code, query=q)
    used.add(final)
    assert len(used) == 412, len(used)

    events.sort(key=lambda e: e[0])
    rows = [row(start + timedelta(seconds=o), m, s, q, u, ip, a, r, c, rng)
            for o, m, s, q, u, a, r, c in events]
    bundle = ("// Synthetic extract of the PRE01 front-end bundle (invented).\n"
              "export const routes = [\n" +
              "".join(f'  "{r}",\n' for r in js_routes + [final]) + "];\n")
    return rows, bundle


def write(name, rows):
    text = ("#Software: Microsoft Internet Information Services 10.0\n#Version: 1.0\n"
            f"#Fields: {FIELDS}\n" + "".join(" ".join(r) + "\n" for r in
                                            sorted(rows, key=lambda r: (r[0], r[1]))))
    (OUT / name).write_bytes(text.encode())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    # Files are labelled by letter so that the name gives nothing away.
    write("log-a.log", script(rng))
    write("log-b.log", person(rng))
    rows, bundle = agent(rng)
    write("log-c.log", rows)
    (OUT / "app.bundle.js").write_bytes(bundle.encode())
    lock = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(OUT.iterdir())}
    (LAB / "evidence.lock.json").write_text(
        json.dumps({"dataset": "DS-02", "files": lock}, indent=2) + "\n", newline="\n")
    print(f"DS-02 written: {len(lock)} exhibits")


if __name__ == "__main__":
    main()
