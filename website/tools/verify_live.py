#!/usr/bin/env python3
"""Verify the published AETHER9 site at its real URL after a deploy.

  python3 website/tools/verify_live.py https://fenerhotspur.github.io/aether9/ <expected-build-sha>

Waits until GitHub Pages serves the expected build (meta a9-build), then checks that
every dev log update, the commit audit and the audit numbers match what was built.
Exit 1 on any mismatch. Standard library only.
"""
import json, re, sys, time, urllib.request, urllib.error

base = sys.argv[1].rstrip("/") + "/"
want = (sys.argv[2] if len(sys.argv) > 2 else "")[:7]
local = json.load(open("website/_site/devlog/audit.json", encoding="utf-8"))


def get(path):
    req = urllib.request.Request(base + path + ("&" if "?" in path else "?") + f"nocache={time.time():.0f}",
                                 headers={"Cache-Control": "no-cache", "User-Agent": "a9-verify"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read().decode("utf-8", "replace")


for attempt in range(20):
    try:
        st, html = get("devlog/commits/")
        live = re.search(r'<meta name="a9-build" content="([^"]*)"', html)
        if st == 200 and live and (not want or live[1] == want):
            break
        print(f"waiting for build {want}: live is {live[1] if live else 'none'}")
    except urllib.error.URLError as ex:
        print(f"waiting: {ex}")
    time.sleep(15)
else:
    sys.exit(f"FAIL: {base} never served build {want}")

fails = []
st, audit_raw = get("devlog/audit.json")
live_audit = json.loads(audit_raw)
if live_audit.get("totals") != local["totals"]:
    fails.append(f"audit totals differ: live {live_audit.get('totals')} vs built {local['totals']}")
if live_audit.get("updates") != local["updates"]:
    fails.append("dev log order or list of updates differs from the build")
_, devlog = get("devlog/")
for slug in local["updates"]:
    try:
        s, page = get(f"devlog/{slug}/")
        if s != 200 or "<h1" not in page:
            fails.append(f"devlog/{slug}/ returned {s}")
    except urllib.error.HTTPError as ex:
        fails.append(f"devlog/{slug}/ returned {ex.code}")
    if f'devlog/{slug}/' not in devlog:
        fails.append(f"{slug} is missing from the dev log index")
t = local["totals"]
if f">{t['game']}<" not in html or f">{t['covered']}<" not in html:
    fails.append("commit audit page does not show the built totals")
if fails:
    print("\n".join("FAIL " + f for f in fails))
    sys.exit(1)
print(f"OK: {base} serves build {want or '(any)'} — {len(local['updates'])} updates, "
      f"{t['covered']}/{t['game']} game commits in the dev log, {t['pending']} pending")
