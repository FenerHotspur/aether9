#!/usr/bin/env python3
"""Build the AETHER9 website from content files.

    python3 website/build.py            -> website/_site/
    python3 website/build.py --check    -> validate only

Python 3.9+ standard library only. Sources:
    data/project.json, data/roadmap.json, data/changelog.json, data/media.json
    content/updates/YYYY-MM-DD-slug.md   (front matter + light Markdown)
Every page is static HTML, so search engines and readers without JavaScript see all content.
"""
import html
import json
import re
import shutil
import sys
from datetime import date, datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
import pages_experience  # noqa: E402  (website/pages_experience.py)
import pages_mission  # noqa: E402  (website/pages_mission.py)
import pages_book

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
CATEGORIES = ["ENGINEERING", "GAMEPLAY", "FLIGHT SYSTEMS", "COCKPIT", "GRAPHICS", "AUDIO", "MISSIONS",
              "ENVIRONMENTS", "PERFORMANCE", "BUG FIXES", "RELEASES",
              "PHYSICS", "CONTROLS", "UI", "OPTIMIZATION"]
sys.path.insert(0, str(Path(__file__).resolve().parent / "tools"))
import audit_commits  # noqa: E402  (commit audit: git history vs dev log)
AUDIT = None
VER_LABEL = audit_commits.VERIFICATION
VER_SHORT = {"editor": "Editor", "packaged": "Packaged build", "simulated-input": "Simulated input", "physical-hardware": "Physical hardware"}
BUILD_SHA = __import__("os").environ.get("GITHUB_SHA", "")[:7] or "local"
STATUSES = ["Planned", "In Progress", "Implemented", "Verified", "Blocked"]
REPO = "https://github.com/FenerHotspur/aether9"
ERRORS = []


def err(msg):
    ERRORS.append(msg)


def e(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- markdown (small, safe subset)
def inline(s):
    s = e(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\((https://[^)\s]+|\.{0,2}/[^)\s]*)\)", r'<a href="\2">\1</a>', s)
    return s


def markdown(text):
    out, para, items = [], [], []

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            items.clear()

    for line in text.splitlines():
        s = line.rstrip()
        if not s.strip():
            flush()
        elif s.startswith("## "):
            flush()
            out.append(f'<h2 id="{slugify(s[3:])}">{inline(s[3:])}</h2>')
        elif s.startswith("- "):
            if para:
                flush()
            items.append(s[2:])
        elif items and line.startswith("  ") and s.strip():
            items[-1] += " " + s.strip()   # wrapped list item
        else:
            if items:
                flush()
            para.append(s.strip())
    flush()
    return "\n".join(out)


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


# ---------------------------------------------------------------- content
def read_updates(media_ids):
    updates = []
    for p in sorted((ROOT / "content" / "updates").glob("*.md")):
        if p.name.startswith("_"):
            continue
        raw = p.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
        if not m:
            err(f"{p.name}: missing front matter")
            continue
        meta = {}
        for line in m[1].splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        for k in ("title", "date", "milestone", "category", "summary"):
            if not meta.get(k):
                err(f"{p.name}: '{k}' is required")
        if meta.get("category") not in CATEGORIES:
            err(f"{p.name}: category '{meta.get('category')}' must be one of {', '.join(CATEGORIES)}")
        try:
            d = date.fromisoformat(meta.get("date", ""))
            if d > date.today():
                err(f"{p.name}: date {d} is in the future")
        except ValueError:
            err(f"{p.name}: date must be YYYY-MM-DD")
            d = date.today()
        media = [x.strip() for x in meta.get("media", "").split(",") if x.strip()]
        for x in media:
            if x not in media_ids:
                err(f"{p.name}: media '{x}' is not in data/media.json")
        if meta.get("commit") and not re.fullmatch(r"[0-9a-f]{7,40}", meta["commit"]):
            err(f"{p.name}: commit must be a git hash")
        slug = p.stem[11:] if re.match(r"\d{4}-\d{2}-\d{2}-", p.stem) else p.stem
        updates.append({**meta, "date": d, "slug": slug, "media": media, "body": markdown(m[2]), "src": p.name})
    updates.sort(key=lambda u: (u["date"], int(u.get("order") or 0), u["src"]), reverse=True)
    if len({u["slug"] for u in updates}) != len(updates):
        err("two updates have the same slug")
    return updates


def validate(project, roadmap, changelog, media):
    ids = {m["id"] for m in media["items"]}
    for s in load("earth_return.json")["stages"]:
        if s["status"] not in STATUSES:
            err(f"earth_return {s['id']}: bad status {s['status']}")
        if s["kind"] == "media" and s["media"] not in ids:
            err(f"earth_return {s['id']}: media '{s['media']}' is not in data/media.json")
        if s["kind"] == "illustration" and s["status"] != "Planned":
            err(f"earth_return {s['id']}: a built stage must show a real capture")
    for ph in roadmap["phases"]:
        if ph["status"] not in STATUSES:
            err(f"roadmap {ph['id']}: bad status {ph['status']}")
        for it in ph["items"]:
            if it["status"] not in STATUSES:
                err(f"roadmap {ph['id']} / {it['task']}: bad status {it['status']}")
    for c in changelog["entries"]:
        date.fromisoformat(c["date"])
        if not re.fullmatch(r"[0-9a-f]{7,40}", c.get("commit", "")):
            err(f"changelog {c['build']}: commit hash missing")
    for m in media["items"]:
        for size in ("800", "l"):
            if not (ROOT / "assets" / "media" / f"{m['id']}-{size}.webp").exists():
                err(f"media {m['id']}: assets/media/{m['id']}-{size}.webp missing")
        if not m.get("alt") or not m.get("caption") or not m.get("kind"):
            err(f"media {m['id']}: alt, caption and kind are required")
        if m.get("ai") and "AI" not in m["kind"]:
            err(f"media {m['id']}: AI artwork must say so in its kind")
        if m["category"] not in media["categories"]:
            err(f"media {m['id']}: unknown category")


# ---------------------------------------------------------------- page shell
NAV = [("project/", "Project"), ("experience/", "Experience"), ("earth-return/", "Earth Return"), ("spacecraft/", "Spacecraft"), ("devlog/", "Dev Log"),
       ("roadmap/", "Roadmap"), ("media/", "Media"), ("technology/", "Technology"), ("book/", "Notebook"), ("design-bible/", "Design Bible")]
NAV_MORE = [("manual/", "Flight Manual"), ("changelog/", "Changelog"), ("press/", "Press")]


def shell(path, title, description, body, project, og_image="assets/brand/og-image.jpg", schema=None, active=""):
    depth = path.count("/")
    up = "../" * depth
    canonical = project["site_url"] + path.replace("index.html", "")
    full_title = title if title.startswith("AETHER9") else f"{title} — AETHER9"
    nav = "".join(f'<li><a href="{up}{href}"{" aria-current=\"page\"" if active == href else ""}>{e(label)}</a></li>' for href, label in NAV)
    more = "".join(f'<li><a href="{up}{href}"{" aria-current=\"page\"" if active == href else ""}>{e(label)}</a></li>' for href, label in NAV_MORE)
    st = project["status"]
    ld = f'\n<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False).replace("</", "<\\/")}</script>' if schema else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{e(canonical)}">
<meta name="theme-color" content="#0b0b0a">
<meta name="a9-build" content="{BUILD_SHA}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="AETHER9">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:image" content="{e(project['site_url'] + og_image)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}assets/brand/icon-184.png">
<link rel="preload" href="{up}assets/fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{up}assets/fonts/ibm-plex-sans-condensed-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}assets/site.css?v={VERSION}">
<link rel="alternate" type="application/atom+xml" title="AETHER9 development log" href="{up}devlog/feed.xml">{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="{up}" aria-label="AETHER9 home"><img src="{up}assets/brand/aether9-logo.webp" width="160" height="50" alt="AETHER9"></a>
    <nav class="nav" aria-label="Main"><ul>{nav}</ul></nav>
    <span class="status-chip" title="{e(st['detail'])}"><span class="dot" aria-hidden="true"></span>{e(st['phase'])} · {e(st['latest_build'])}</span>
    <details class="menu"><summary>Menu</summary><nav aria-label="Main (mobile)"><ul>{nav}{more}</ul></nav></details>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
  <div class="wrap foot-in">
    <div>
      <img src="{up}assets/brand/aether9-logo.webp" width="128" height="40" alt="AETHER9" loading="lazy">
      <p class="mono small">{e(project['engine'])} · {e(project['developer'])} · in development since {e(project['started']).lower()}</p>
    </div>
    <nav aria-label="Footer"><ul>{nav}{more}<li><a href="{up}devlog/feed.xml">Feed</a></li><li><a href="{REPO}">GitHub</a></li></ul></nav>
    <p class="small muted disclaimer">{e(project['disclaimer'])}</p>
  </div>
</footer>
<script src="{up}assets/site.js?v={VERSION}" defer></script>
</body>
</html>
"""


def pill(status):
    return f'<span class="pill pill-{slugify(status)}">{e(status)}</span>'


def picture(m, up, cls="", sizes="(max-width: 800px) 100vw, 50vw", lazy=True, eager_high=False):
    attrs = ' fetchpriority="high"' if eager_high else (' loading="lazy" decoding="async"' if lazy else "")
    return (f'<img class="{cls}" src="{up}assets/media/{m["id"]}-l.webp" srcset="{up}assets/media/{m["id"]}-800.webp 800w, {up}assets/media/{m["id"]}-l.webp 1600w" '
            f'sizes="{sizes}" alt="{e(m["alt"])}" width="1600" height="900"{attrs}>')


def fig(m, up, sizes="(max-width: 800px) 100vw, 33vw"):
    return (f'<figure class="shot"><a href="{up}assets/media/{m["id"]}-l.webp" data-lightbox data-caption="{e(m["caption"])}" data-meta="{e(m["kind"])} · {e(m["build"])} · {e(m["date"])}">'
            f'{picture(m, up, sizes=sizes)}</a><figcaption>{e(m["caption"])} <span class="mono">{e(m["kind"])} · {e(m["date"])}</span></figcaption></figure>')


def fmt(d):
    return d.strftime("%-d %B %Y") if isinstance(d, date) else datetime.fromisoformat(d).strftime("%-d %B %Y")


# ---------------------------------------------------------------- pages
def page_home(p, roadmap, updates, media):
    M = {m["id"]: m for m in media["items"]}
    up = ""
    latest = updates[0]
    st = p["status"]
    shots = "".join(fig(M[i], up) for i in ("workshop", "mars-landing", "moon-cave", "crew-table"))
    eras = "".join(f'<li class="era"><span class="era-year">{e(x["year"])}</span><b>{e(x["name"])}</b><p>{e(x["text"])}</p>{pill(x["status"])}</li>' for x in p["eras"])
    phases = "".join(f'<li><a href="roadmap/#{ph["id"]}"><span>{e(ph["name"])}</span>{pill(ph["status"])}</a></li>' for ph in roadmap["phases"])
    lm = M.get(latest["media"][0]) if latest["media"] else None
    body = f"""
<section class="hero" aria-labelledby="hero-title">
  <img class="hero-img" src="{up}assets/media/lander-render-l.webp" srcset="{up}assets/media/lander-render-800.webp 800w, {up}assets/media/lander-render-l.webp 1600w, {up}assets/media/lander-render-2560.webp 2560w" sizes="(max-width: 700px) 100vw, 170vh" alt="{e(M['lander-render']['alt'])}" width="2560" height="827" fetchpriority="high">
  <div class="hero-shade" aria-hidden="true"></div>
  <div class="wrap hero-in">
    <p class="kicker">Alternate history · 1957–1969 · Unreal Engine 5</p>
    <h1 id="hero-title">Space is not your destination. <span class="h1-accent">It's your responsibility.</span></h1>
    <p class="lead lead-strong">Leave Earth. Explore the unknown. Bring your crew home.</p>
    <p class="hero-sub">{e(p['summary'])}</p>
    <div class="actions"><a class="btn btn-primary" href="project/">Explore the Project</a><a class="btn" href="devlog/">Read the Dev Log</a></div>
    <p class="hero-note mono">Image: Aether-9 lander, editor render — not gameplay</p>
  </div>
</section>

<section class="wrap status-band" aria-labelledby="status-title">
  <div class="terminal">
    <p class="term-head"><span id="status-title">Program status</span><span class="mono">Updated {fmt(st['latest_build_date'])}</span></p>
    <dl class="term-grid">
      <div><dt>Phase</dt><dd>{e(st['phase'])}</dd></div>
      <div><dt>Milestone</dt><dd>{e(st['label'])}</dd></div>
      <div><dt>Latest build</dt><dd>{e(st['latest_build'])} <small>{e(st['latest_build_kind'])}</small></dd></div>
      <div><dt>Measured</dt><dd>56.3 FPS descent · 73.7 FPS Mars <small>RX 560X 4 GB, 1080p, average</small></dd></div>
    </dl>
    <p class="term-foot">{e(st['detail'])}</p>
  </div>
</section>

<section class="wrap split" aria-labelledby="about-title">
  <div>
    <p class="kicker">The game</p>
    <h2 id="about-title">A lunar lander with no floating interface.</h2>
    <p>{e(p['description'])}</p>
    <p><a class="link" href="project/">What is built, and what is planned →</a></p>
  </div>
  <article class="latest" aria-labelledby="latest-title">
    <p class="kicker"><span class="live" aria-hidden="true"></span>Latest update · {fmt(latest['date'])}</p>
    {('<a href="devlog/' + latest['slug'] + '/" tabindex="-1" aria-hidden="true">' + picture(lm, up, sizes='(max-width: 800px) 100vw, 40vw') + '</a>') if lm else ''}
    <h3 id="latest-title"><a href="devlog/{latest['slug']}/">{e(latest['title'])}</a></h3>
    <p class="meta mono">{e(latest['milestone'])} · {e(latest['category'])}</p>
    <p>{e(latest['summary'])}</p>
  </article>
</section>

<section class="wrap" aria-labelledby="exp-title">
  <div class="sec-head"><div><p class="kicker">The experience</p><h2 id="exp-title">Through a curved visor</h2></div><a class="link" href="experience/">The Experience →</a></div>
  <div class="grid-4 exp-home">{"".join(fig(M[i], up) for i in ("helmet-worn", "helmet-shelf", "dust-landing", "canyon"))}</div>
</section>

<section class="er-band" aria-labelledby="erb-title">
  {picture(M["er-plasma-window"], up, cls="er-band-img", sizes="100vw")}
  <div class="wrap er-band-in"><p class="kicker">Mission · Earth Return</p><h2 id="erb-title">Eleven kilometres per second. Heat shield first.</h2>
  <p>Separate, turn, burn, and wait for the parachutes. The mission flies the whole way from 20,000 km out to a helicopter over the sea.</p>
  <div class="actions"><a class="btn btn-primary" href="earth-return/">Follow the mission</a><a class="btn" href="manual/#earth-return">Flight manual</a></div></div>
</section>

<section class="wrap" aria-labelledby="shots-title">
  <div class="sec-head"><div><p class="kicker">From the build</p><h2 id="shots-title">Latest screenshots</h2></div><a class="link" href="media/">Full gallery →</a></div>
  <div class="grid-4">{shots}</div>
</section>

<section class="wrap" aria-labelledby="eras-title">
  <div class="sec-head"><div><p class="kicker">One anthology, four eras</p><h2 id="eras-title">Where the story goes</h2></div></div>
  <ol class="eras">{eras}</ol>
</section>

<section class="wrap" aria-labelledby="road-title">
  <div class="sec-head"><div><p class="kicker">Honest progress</p><h2 id="road-title">Roadmap</h2></div><a class="link" href="roadmap/">Every task and its evidence →</a></div>
  <ul class="road-preview">{phases}</ul>
</section>
"""
    schema = {"@context": "https://schema.org", "@type": "VideoGame", "name": "AETHER9", "description": p["summary"], "url": p["site_url"],
              "gamePlatform": "PC", "applicationCategory": "Game", "genre": ["Simulation"], "author": {"@type": "Person", "name": "FenerHotspur"},
              "image": p["site_url"] + "assets/brand/og-image.jpg"}
    return shell("index.html", "AETHER9 — Space is not your destination. It's your responsibility.", p["summary"] + " In development in Unreal Engine 5.", body, p, schema=schema)


def page_project(p, roadmap):
    up = "../"
    rows = ""
    for ph in roadmap["phases"]:
        rows += f'<h3>{e(ph["name"])} {pill(ph["status"])}</h3><ul class="status-list">' + "".join(
            f'<li>{pill(it["status"])}<span>{e(it["task"])}</span></li>' for it in ph["items"]) + "</ul>"
    body = f"""
<section class="page-head wrap"><p class="kicker">The Project</p><h1>Fly the descent. Trust the instruments.</h1><p class="lead">{e(p['description'])}</p></section>
<section class="wrap prose-grid">
  <article class="prose">
    <h2>An alternate 1957–1969</h2>
    <p>AETHER9 imagines a space age that went its own way. Its agencies, spacecraft and crews are fictional; its engineering is drawn from the real thing — the guarded switches, the guidance computer with verbs and nouns, the attitude ball and the program alarms of the Apollo era.</p>
    <p>The story is an anthology across eras. The current build is the 1969 <strong>Aether-9</strong> landing. A program alarm breaks the descent and the cockpit fades to a 1957 flashback aboard the orbital capsule <strong>Zarya-1</strong> — today a short scene, later a chapter of its own.</p>
    <h2>The lunar landing</h2>
    <p>A flight begins in lunar orbit, 15 km up. You brake, watch the Moon grow until it fills the window, and take over the powered descent. Every landing is judged on contact speed, drift and tilt — soft, hard or failed — and the panel tells you why.</p>
    <h2>Spacecraft systems and the cockpit</h2>
    <p>Everything you need is on the panel. Flip guarded switches, set main buses, type verbs and nouns on the guidance computer and watch analog needles read the simulation: thrust, changing mass, fuel slosh, battery, oxygen and heat. When you move the stick or the triggers, the hand controller and throttle lever in the cockpit move with you.</p>
    <h2>Mission procedures and navigation</h2>
    <p>A message unit under the window and a radio voice can guide a first flight step by step, with the next control lighting up. Turn them off and fly by the instruments alone. The guidance computer shows altitude and rates (noun 60/63) and a landing-area display with safe and unsafe zones (noun 67).</p>
    <h2>The way home</h2>
    <p>The second chapter of the 1969 mission is now playable: <a href="{up}earth-return/">Earth Return</a> runs from the approach to Earth through re-entry, parachutes and splashdown to recovery. Surface operations, ascent from the Moon and the burn for home are <strong>planned, not built</strong>. They will appear here only when they work.</p>
    <h2>Simulation philosophy</h2>
    <p>Easy mode is on by default: the craft levels itself when you let go and lunar gravity is halved. The full simulation uses real lunar gravity, a 45 kN engine with a specific impulse of 311 s, a shifting centre of mass and propellant slosh. Nothing on this site is called finished until the packaged game has proven it.</p>
  </article>
  <aside class="panel">
    <p class="kicker">Built and planned</p>
    <p class="small muted">Status words are strict: <b>Verified</b> means checked by running the packaged game.</p>
    {rows}
  </aside>
</section>"""
    return shell("project/index.html", "The Project", "What AETHER9 is: an alternate-history Apollo-era lunar landing simulation — what is built today and what is planned.", body, p, active="project/")


def update_card(u, M, up):
    m = M.get(u["media"][0]) if u["media"] else None
    thumb = (f'<a class="card-img" href="{up}devlog/{u["slug"]}/" tabindex="-1" aria-hidden="true">{picture(m, up, sizes="(max-width: 800px) 100vw, 300px")}</a>') if m else '<div class="card-img card-img-empty" aria-hidden="true"><span class="mono">NO IMAGE</span></div>'
    text = " ".join([u["title"], u["summary"], u["milestone"], u["category"], re.sub(r"<[^>]+>", " ", u.get("body", ""))]).lower()
    text = re.sub(r"\s+", " ", text)
    return (f'<li class="log-item" data-cat="{e(u["category"])}" data-text="{e(text)}">'
            f'<time class="mono" datetime="{u["date"].isoformat()}">{fmt(u["date"])}</time>'
            f'<article class="log-card">{thumb}<div><p class="meta mono"><span class="cat">{e(u["category"])}</span> · {e(u["milestone"])}</p>'
            f'<h2><a href="{up}devlog/{u["slug"]}/">{e(u["title"])}</a></h2><p>{e(u["summary"])}</p></div></article></li>')


def page_devlog(p, updates, media):
    M = {m["id"]: m for m in media["items"]}
    up = "../"
    used = [c for c in CATEGORIES if any(u["category"] == c for u in updates)]
    chips = '<button type="button" class="chip" aria-pressed="true" data-cat="">All</button>' + "".join(
        f'<button type="button" class="chip" aria-pressed="false" data-cat="{e(c)}">{e(c.title())}</button>' for c in used)
    versions = "".join(f'<li><a href="{up}devlog/{u["slug"]}/"><span class="mono">{e(u["milestone"])}</span> <span class="muted">{fmt(u["date"])}</span></a></li>' for u in updates)
    items = update_card(updates[0], M, up).replace('class="log-item"', 'class="log-item is-latest"', 1) + "".join(update_card(u, M, up) for u in updates[1:])
    body = f"""
<section class="page-head wrap"><p class="kicker">Development Log</p><h1>How AETHER9 is being built.</h1><p class="lead">Every entry is based on the project's Git history and its test and measurement reports. Nothing here is announced before it works.</p></section>
<section class="wrap log-layout">
  <div>
    <div class="log-tools" role="search">
      <label class="sr" for="log-q">Search the log</label>
      <input id="log-q" type="search" placeholder="Search updates…" autocomplete="off">
      <div class="chips" role="group" aria-label="Filter by category">{chips}</div>
      <p class="mono small muted" id="log-count" aria-live="polite">{len(updates)} updates</p>
    </div>
    <ol class="log">{items}</ol>
    <p class="empty" id="log-empty" hidden>No updates match. Try another word or category.</p>
  </div>
  <aside class="panel versions" aria-labelledby="vh"><p class="kicker" id="vh">Version history</p><ol>{versions}</ol><p class="small"><a href="{up}changelog/">Structured changelog →</a></p><p class="small"><a href="{up}devlog/feed.xml">Atom feed</a></p><p class="small"><a href="{up}devlog/commits/">Commit audit →</a> <span class="muted mono">{AUDIT['totals']['covered']}/{AUDIT['totals']['game']} commits covered</span></p></aside>
</section>"""
    return shell("devlog/index.html", "Development Log", "The AETHER9 development log: engineering, cockpit, flight systems, graphics and audio updates, based on the project's Git history.", body, p, active="devlog/")


def badges(vs):
    if not vs:
        return '<span class="vbadge vb-none">No test stated</span>'
    return "".join(f'<span class="vbadge vb-{v}" title="{e(VER_LABEL[v])}">{e(VER_SHORT[v])}</span>' for v in vs)


def verification_panel(u, up):
    rows = [r for r in AUDIT["commits"] if r["update"] == u["slug"]]
    if not rows:
        return ""
    lis = "".join(
        f'<li><p class="vc-head"><a class="mono" href="{REPO}/commit/{e(r["full"])}">{e(r["hash"])}</a> <time class="mono muted" datetime="{r["date"]}">{e(r["date"])}</time> <span class="cat">{e(r["area"] or r["kind"].upper())}</span></p>'
        f'<p>{e(r["summary"])}</p><p class="vc-ver">{badges(r["verification"])}</p>'
        + (f'<p class="small muted"><b>Evidence:</b> {e(r["evidence"])}</p>' if r["evidence"] else "")
        + (f'<p class="small muted"><b>Limits:</b> {e(r["limits"])}</p>' if r["limits"] else "") + "</li>"
        for r in sorted(rows, key=lambda r: r.get("time") or r["date"]))
    return (f'<section class="verify" aria-labelledby="vf"><h2 id="vf">Commits and verification</h2>'
            f'<p class="small muted">Every commit behind this update, how it was checked, and what the check did not cover. '
            f'<a href="{up}devlog/commits/">Full commit audit →</a></p><ol class="vc">{lis}</ol></section>')


def page_commits(p):
    a = AUDIT
    t = a["totals"]
    rows = sorted(a["commits"], key=lambda r: (r["date"], r["hash"]), reverse=True)
    up = "../../"
    trs = []
    for r in rows:
        if r["kind"] == "game":
            where = (f'<a href="{up}devlog/{e(r["update"])}/">In the dev log</a>' if r["update"]
                     else '<span class="pending">Not yet written up</span>')
        else:
            link = f' — <a href="{up}devlog/{e(r["update"])}/">dev log</a>' if r["update"] else ""
            where = f'<span class="muted">{e(r["kind"].capitalize())}</span>{link}'
        text = e(r["summary"]) if r["summary"] else f'<span class="muted">Commit message (original):</span> {e(r["subject"])}'
        review = "" if r["reviewed"] else ' <span class="vbadge vb-auto">Auto-classified</span>'
        trs.append(f'<tr data-cat="{e(r["area"] or r["kind"].upper())}" data-text="{e((r["summary"] + " " + r["subject"] + " " + r["hash"] + " " + " ".join(r["verification"]) + " " + (r["area"] or "")).lower())}">'
                   f'<td class="mono nowrap"><time datetime="{r["date"]}">{r["date"]}</time></td>'
                   f'<td class="mono"><a href="{REPO}/commit/{e(r["full"])}">{e(r["hash"])}</a></td>'
                   f'<td class="mono small">{e(r["area"] or r["kind"])}</td>'
                   f'<td>{text}{review}' + (f'<br><span class="small muted">Limits: {e(r["limits"])}</span>' if r["limits"] else "") + '</td>'
                   f'<td>{badges(r["verification"]) if r["kind"] == "game" else ""}</td><td class="small">{where}</td></tr>')
    legend = "".join(f'<li><span class="vbadge vb-{k}">{e(VER_SHORT[k])}</span> {e(v)}</li>' for k, v in VER_LABEL.items())
    body = f"""
<section class="page-head wrap"><p class="kicker"><a href="{up}devlog/">Development Log</a> / Commit audit</p><h1>Every commit, accounted for.</h1>
<p class="lead">This page is rebuilt from the Git history on every deploy. Each game-development commit is listed with what changed, how it was checked and what that check did not cover — whether or not it has its own dev log entry yet.</p></section>
<section class="wrap">
  <dl class="term-grid audit-stats">
    <div><dt>Game commits</dt><dd>{t['game']}</dd></div>
    <div><dt>In the dev log</dt><dd>{t['covered']}</dd></div>
    <div><dt>Not yet written up</dt><dd>{t['pending']}</dd></div>
    <div><dt>Audited at</dt><dd class="mono">{e(a['head'])}</dd><small>{e(a['generated'])}</small></div>
  </dl>
  <ul class="legend vlegend">{legend}<li><span class="vbadge vb-none">No test stated</span> The commit does not say how it was checked.</li></ul>
  <div class="log-tools" role="search"><label class="sr" for="log-q">Search commits</label><input id="log-q" type="search" placeholder="Search commits…" autocomplete="off"></div>
  <div class="table audit-table"><table><thead><tr><th>Date</th><th>Commit</th><th>Area</th><th>What changed</th><th>Verification</th><th>Dev log</th></tr></thead><tbody class="audit-rows">{"".join(trs)}</tbody></table></div>
  <p class="empty" id="log-empty" hidden>No commits match.</p>
  <p class="small muted">Website-only commits are not listed. "Simulated input" means scripted or injected input — no physical controller was involved. Nothing is marked "Physical hardware" without written evidence.</p>
</section>"""
    return shell("devlog/commits/index.html", "Commit audit", "Every AETHER9 game-development commit with what changed, how it was verified and the limits of each test.", body, p, active="devlog/")


def page_update(p, u, prev_u, next_u, media):
    M = {m["id"]: m for m in media["items"]}
    up = "../../"
    gal = "".join(fig(M[i], up, sizes="(max-width: 800px) 100vw, 50vw") for i in u["media"])
    commit = f'<a class="mono" href="{REPO}/commit/{e(u["commit"])}">commit {e(u["commit"])}</a>' if u.get("commit") else ""
    nav = '<nav class="pager" aria-label="Older and newer updates">'
    nav += f'<a class="pager-old" href="{up}devlog/{prev_u["slug"]}/" rel="prev"><span class="mono">← Older</span>{e(prev_u["title"])}</a>' if prev_u else "<span></span>"
    nav += f'<a class="pager-new" href="{up}devlog/{next_u["slug"]}/" rel="next"><span class="mono">Newer →</span>{e(next_u["title"])}</a>' if next_u else "<span></span>"
    nav += "</nav>"
    body = f"""
<article class="wrap article">
  <header class="page-head">
    <p class="kicker"><a href="{up}devlog/">Development Log</a> / {e(u['category'])}</p>
    <h1>{e(u['title'])}</h1>
    <p class="meta mono"><time datetime="{u['date'].isoformat()}">{fmt(u['date'])}</time> · {e(u['milestone'])} · {commit}</p>
    <p class="lead">{e(u['summary'])}</p>
  </header>
  {('<div class="gallery-2">' + gal + '</div>') if gal else ''}
  <div class="prose">{u['body']}</div>
  {verification_panel(u, up)}
  {nav}
</article>"""
    og = f"assets/media/{u['media'][0]}-l.webp" if u["media"] else "assets/brand/og-image.jpg"
    schema = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": u["title"], "datePublished": u["date"].isoformat(),
              "description": u["summary"], "author": {"@type": "Person", "name": "FenerHotspur"}, "mainEntityOfPage": p["site_url"] + f"devlog/{u['slug']}/"}
    return shell(f"devlog/{u['slug']}/index.html", u["title"], u["summary"], body, p, og_image=og, schema=schema, active="devlog/")


def page_changelog(p, cl):
    def block(label, xs):
        return f'<h3>{label}</h3><ul>' + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>" if xs else ""
    entries = "".join(
        f'<article class="cl" id="{slugify(c["build"])}"><header><h2>{e(c["build"])}</h2><p class="meta mono">{fmt(c["date"])} · <a href="{REPO}/commit/{e(c["commit"])}">{e(c["commit"])}</a></p></header>'
        f'{block("Added", c["added"])}{block("Changed", c["changed"])}{block("Fixed", c["fixed"])}{block("Performance", c["performance"])}{block("Known issues", c["known"])}</article>'
        for c in cl["entries"])
    body = f"""<section class="page-head wrap"><p class="kicker">Changelog</p><h1>What changed, build by build.</h1><p class="lead">{e(cl['note'])}</p></section>
<section class="wrap changelog">{entries}</section>"""
    return shell("changelog/index.html", "Changelog", "AETHER9 changelog: added, changed, fixed and performance notes for every internal development build, with commit references.", body, p)


def page_roadmap(p, rm):
    legend = "".join(f'<li>{pill(k)}<span>{e(v)}</span></li>' for k, v in rm["statuses"].items())
    phases = "".join(
        f'<section class="phase" id="{ph["id"]}" aria-labelledby="h-{ph["id"]}"><header><span class="phase-n mono">{i + 1:02d}</span><h2 id="h-{ph["id"]}">{e(ph["name"])}</h2>{pill(ph["status"])}</header><p class="muted">{e(ph["summary"])}</p>'
        '<ul class="status-list">' + "".join(f'<li>{pill(it["status"])}<span><b>{e(it["task"])}</b>{(" <small>" + e(it["note"]) + "</small>") if it["note"] else ""}</span></li>' for it in ph["items"]) + "</ul></section>"
        for i, ph in enumerate(rm["phases"]))
    body = f"""<section class="page-head wrap"><p class="kicker">Roadmap</p><h1>Nothing is done until it is proven.</h1><p class="lead">A feature is marked Verified only after it has been checked by running the packaged game. Updated {fmt(rm['updated'])}.</p></section>
<section class="wrap"><ul class="legend">{legend}</ul><div class="phases">{phases}</div><p class="small muted">Dates are not promised. AETHER9 is a one-person project.</p></section>"""
    return shell("roadmap/index.html", "Roadmap", "The AETHER9 development roadmap with a truthful status for every task: Planned, In Progress, Implemented, Verified or Blocked.", body, p, active="roadmap/")


def page_media(p, media):
    up = "../"
    chips = '<button type="button" class="chip" aria-pressed="true" data-cat="">All</button>' + "".join(
        f'<button type="button" class="chip" aria-pressed="false" data-cat="{e(c)}">{e(c)}</button>' for c in media["categories"])
    items = "".join(f'<li data-cat="{e(m["category"])}">{fig(m, up, sizes="(max-width: 600px) 100vw, (max-width: 1100px) 50vw, 33vw")}</li>' for m in media["items"])
    body = f"""<section class="page-head wrap"><p class="kicker">Media</p><h1>From the build.</h1><p class="lead">{e(media['note'])} Mission control and surface walks are not in the game yet, so there are no images of them.</p></section>
<section class="wrap"><div class="chips" role="group" aria-label="Filter by category">{chips}</div><ul class="gallery" id="gallery">{items}</ul></section>"""
    return shell("media/index.html", "Media Gallery", "AETHER9 screenshots from development builds: cockpit, guidance computer, instruments and the lunar approach.", body, p, active="media/")


def page_tech(p):
    body = """<section class="page-head wrap"><p class="kicker">Technology &amp; Simulation</p><h1>Engineered for a 4 GB graphics card.</h1><p class="lead">AETHER9 is built in Unreal Engine 5.8 with C++ gameplay code. The reference machine is a laptop with a Radeon RX 560X: every effect has to earn its place.</p></section>
<section class="wrap prose-grid">
<article class="prose">
<h2>Architecture</h2>
<p>A C++ game module holds the simulation: a 6-degree-of-freedom flight component, a ship-systems component for buses, RCS, fuel, battery, oxygen and heat, telemetry, a caution-and-warning system with 14 warnings and a Master Alarm, cockpit gauges and the guidance computer. Input uses Unreal's Enhanced Input, designed controller-first with keyboard and mouse kept.</p>
<h2>Flight model</h2>
<p>Constant lunar gravity of 1.62 m/s² (halved in easy mode). Main engine thrust is throttle × 45 kN with a rate-limited response and a 10 % minimum; propellant flow follows thrust ÷ (Isp × g₀) with Isp 311 s, so the craft gets lighter as it burns. The centre of mass moves with propellant use, the gimbal trims slowly after it, and propellant slosh is modelled as a damped pendulum at 0.35 Hz.</p>
<h2>Re-entry model</h2>
<p>Earth Return uses its own flight code. Air density follows the 1976 US Standard Atmosphere. The capsule is a lifting body with a drag coefficient of 1.29 and a lift-to-drag ratio of 0.30, and rolling it is the only way to steer. Stagnation-point heating uses the Sutton–Graves relation. The equations are solved in steps of 0.02 s, also when time is compressed, and the parachutes enter as growing drag areas with a ten-second reefed stage. Winds aloft and Earth's rotation are not modelled.</p>
<h2>Touchdown verdict</h2>
<div class="table"><table><caption class="sr">Landing verdict limits</caption><thead><tr><th scope="col">Verdict</th><th scope="col">Vertical</th><th scope="col">Horizontal</th><th scope="col">Tilt</th></tr></thead><tbody>
<tr><th scope="row">Success</th><td>≤ 3 m/s</td><td>≤ 1.5 m/s</td><td>≤ 12°</td></tr>
<tr><th scope="row">Hard</th><td>≤ 5 m/s</td><td>≤ 3.5 m/s</td><td>≤ 25°</td></tr>
<tr><th scope="row">Failed</th><td colspan="3">Faster, tip-over beyond 35° after contact, or tanks dry above 30 m</td></tr></tbody></table></div>
<h2>Cockpit instrumentation</h2>
<p>No head-up display. The guidance computer is rendered into the physical screen so a phosphor shader treats it like the rest of the glass; the attitude ball, drum counters, needles and caution lamps all read live simulation values. Focus feedback is a faint glow on the control itself and a short controller pulse.</p>
<h2>Rendering</h2>
<p>On PC, Lumen, Nanite and virtual shadow maps are off. The cockpit uses static and stationary lighting with three sun-shadow cascades, 80 % internal resolution and temporal anti-aliasing. A self-test inside the packaged game checks 67 conditions, including the lighting settings, on every quality level.</p>
<h2>Known limits</h2>
<ul><li>Gravity is constant: right below about 15 km, wrong for real orbits. The orbit is a scripted profile.</li><li>Only one PC has been measured.</li><li>Xbox Series S performance has not been measured; it needs a development kit.</li></ul>
</article>
<aside class="panel">
<p class="kicker">Measured vs target</p>
<p class="small muted">Demo_v16 · packaged Development build · 1920×1080 · 80 % internal resolution · Ryzen 5 2500U, 16 GB, Radeon RX 560X 4 GB</p>
<div class="table"><table><thead><tr><th scope="col">Scene</th><th scope="col">Avg FPS</th><th scope="col">1 % low</th><th scope="col">GPU ms</th></tr></thead><tbody>
<tr><th scope="row">Orbit</th><td>56.4</td><td>53.5</td><td>15.9</td></tr><tr><th scope="row">Descent</th><td>52.1</td><td>48.4</td><td>17.2</td></tr><tr><th scope="row">Re-entry, cabin</th><td>54.0</td><td>50.9</td><td>16.4</td></tr><tr><th scope="row">Re-entry, outside</th><td>93.0</td><td>75.9</td><td>8.9</td></tr><tr><th scope="row">Parachutes</th><td>93.8</td><td>83.6</td><td>8.8</td></tr><tr><th scope="row">Splashdown</th><td>91.3</td><td>82.1</td><td>9.1</td></tr><tr><th scope="row">Menu (capped)</th><td>60.0</td><td>59.9</td><td>1.5</td></tr></tbody></table></div>
<ul class="status-list"><li><span class="pill pill-verified">Measured</span><span>Game video memory 235–264 MB</span></li><li><span class="pill pill-verified">Measured</span><span>Process RAM about 1.0 GB</span></li><li><span class="pill pill-planned">Target</span><span>47–60 FPS and under 450 MB on the RX 560X — met</span></li><li><span class="pill pill-blocked">Target</span><span>60 FPS on Xbox Series S — not measured</span></li></ul>
</aside>
</section>"""
    return shell("technology/index.html", "Technology & Simulation", "How AETHER9 is built: Unreal Engine 5.8, a C++ flight and systems simulation, and measured performance on a Radeon RX 560X 4 GB.", body, p, active="technology/")


def page_press(p, media):
    up = "../"
    M = {m["id"]: m for m in media["items"]}
    shots = "".join(f'<li><a href="{up}assets/media/{i}-l.webp" download>{e(M[i]["caption"])}</a> <span class="mono small muted">{e(M[i]["kind"])}</span></li>' for i in ("er-hero", "er-mains", "er-plasma-window", "er-helicopter", "orbit", "dsky-console", "approach", "breaker-panel", "alarm-1202", "lander-render"))
    st = p["status"]
    body = f"""<section class="page-head wrap"><p class="kicker">Downloads &amp; Press</p><h1>Press kit.</h1><p class="lead">Facts, description and approved material for writing about AETHER9.</p></section>
<section class="wrap prose-grid">
<article class="prose">
<h2>Downloads</h2>
<p><strong>No public build is available yet.</strong> All builds so far are internal development builds. When a demo is released, it will be linked here and announced in the Dev Log.</p>
<h2>Description</h2>
<p><strong>Short:</strong> Land on the Moon by hand in another 1969. Work real switches, read a period guidance computer and fly Aether-9 from lunar orbit to contact light.</p>
<p>{e(p['description'])}</p>
<p>{e(p['disclaimer'])}</p>
<h2>Logo</h2>
<p><a href="{up}assets/brand/aether9-logo.png" download>AETHER9 wordmark (PNG, transparent, 1280 × 401)</a> — draft; final logo not yet chosen.</p>
<h2>Screenshots</h2>
<p>Captures from development builds (1600 px WebP). Store-quality screenshots will be retaken in the Shipping build.</p>
<ul>{shots}</ul>
<h2>Contact</h2>
<p>Questions and press requests: <a href="{e(p['contact'])}">GitHub issues</a>.</p>
</article>
<aside class="panel">
<p class="kicker">Fact sheet</p>
<dl class="facts"><dt>Title</dt><dd>AETHER9</dd><dt>Developer</dt><dd>{e(p['developer'])}</dd><dt>In development since</dt><dd>{e(p['started'])}. The public repository covers only the most recent part of the work.</dd><dt>Engine</dt><dd>{e(p['engine'])}</dd><dt>Platforms</dt><dd>{e(p['platforms'])}</dd><dt>Status</dt><dd>{e(st['phase'])} — {e(st['label'])}</dd><dt>Latest build</dt><dd>{e(st['latest_build'])}, {fmt(st['latest_build_date'])}</dd><dt>Release date</dt><dd>Not announced</dd><dt>Price</dt><dd>Not announced</dd><dt>AI content</dt><dd>Radio voices are synthetic speech. The menu backdrop, the Earth Return surface textures and its mission photographs are AI-generated images. All of this will be declared on any store page.</dd></dl>
</aside>
</section>"""
    return shell("press/index.html", "Downloads & Press", "AETHER9 press kit: fact sheet, description, logo and screenshots. No public build is available yet.", body, p, active="press/")


def page_404(p):
    body = """<section class="wrap page-head notfound"><p class="kicker mono">PROG ALARM 404</p><h1>Signal lost.</h1><p class="lead">This page is not on the panel. It may have moved, or never existed.</p><p><a class="btn btn-primary" href="/aether9/">Return to the home page</a></p></section>"""
    page = shell("404.html", "Page not found", "Page not found.", body, p)
    # 404.html is served for any path, so every internal link must be absolute.
    return re.sub(r'((?:href|src)=")(?!https?:|/|#|mailto:)([^"]*)', r"\1/aether9/\2", page)


def feed(p, updates):
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    entries = "".join(f"""<entry><title>{e(u['title'])}</title><link href="{p['site_url']}devlog/{u['slug']}/"/><id>{p['site_url']}devlog/{u['slug']}/</id><updated>{u['date'].isoformat()}T12:00:00Z</updated><summary>{e(u['summary'])}</summary><category term="{e(u['category'])}"/></entry>""" for u in updates)
    return f'<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom"><title>AETHER9 development log</title><link href="{p["site_url"]}devlog/"/><link rel="self" href="{p["site_url"]}devlog/feed.xml"/><id>{p["site_url"]}devlog/</id><updated>{now}</updated><author><name>FenerHotspur</name></author>{entries}</feed>\n'


VERSION = datetime.now(timezone.utc).strftime("%Y%m%d%H%M")


def check_links(out):
    """Every internal href/src in the built site must point at a file that exists."""
    for page in out.rglob("*.html"):
        s = page.read_text(encoding="utf-8")
        for ref in re.findall(r'(?:href|src)="([^"#?]+)', s):
            if ref.startswith(("http", "mailto:")) or ref.startswith("/aether9/") and page.name == "404.html":
                if ref.startswith("/aether9/"):
                    target = out / ref[len("/aether9/"):]
                    if not (target.exists() or (target / "index.html").exists()):
                        err(f"404.html: broken link {ref}")
                continue
            target = (page.parent / ref).resolve()
            if target.is_dir():
                target = target / "index.html"
            if not target.exists():
                err(f"{page.relative_to(out)}: broken link {ref}")


def main():
    check_only = "--check" in sys.argv
    project, roadmap, changelog, media = (load(n) for n in ("project.json", "roadmap.json", "changelog.json", "media.json"))
    validate(project, roadmap, changelog, media)
    updates = read_updates({m["id"] for m in media["items"]})
    global AUDIT
    try:
        AUDIT = audit_commits.audit()
    except SystemExit as ex:
        err(f"commit audit: {ex}")
        AUDIT = {"commits": [], "totals": {"game": 0, "covered": 0, "pending": 0}, "problems": [], "head": "-", "generated": "-", "pending_groups": {}}
    for pr in AUDIT["problems"]:
        err("commit audit: " + pr)
    # chronological order inside a day: by the time of each update's primary commit
    ctime = {r["hash"]: r.get("time", "") for r in AUDIT["commits"]}
    def tkey(u):
        c = u.get("commit", "")
        return next((t for h, t in ctime.items() if c and (h.startswith(c) or c.startswith(h))), "")
    updates.sort(key=lambda u: (u["date"], tkey(u), int(u.get("order") or 0)), reverse=True)
    if not updates:
        err("no updates in content/updates")
    if ERRORS and check_only:
        print("\n".join("ERROR " + x for x in ERRORS))
        sys.exit(1)
    if ERRORS:
        print("\n".join("ERROR " + x for x in ERRORS))
        sys.exit(1)
    if check_only:
        print(f"OK: {len(updates)} updates, {len(roadmap['phases'])} roadmap phases, {len(changelog['entries'])} changelog entries, {len(media['items'])} media items")
        return
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    H = sys.modules[__name__]
    pages = {
        "index.html": page_home(project, roadmap, updates, media),
        "project/index.html": page_project(project, roadmap),
        "devlog/index.html": page_devlog(project, updates, media),
        "changelog/index.html": page_changelog(project, changelog),
        "roadmap/index.html": page_roadmap(project, roadmap),
        "media/index.html": page_media(project, media),
        "technology/index.html": page_tech(project),
        "press/index.html": page_press(project, media),
        "earth-return/index.html": pages_mission.page_earth_return(H, project, load("earth_return.json"), media, load("reentry_profile.json")),
        "spacecraft/index.html": pages_mission.page_spacecraft(H, project),
        "experience/index.html": pages_experience.page_experience(H, project, media),
        "manual/index.html": pages_mission.page_manual(H, project),
        "book/index.html": pages_book.page_book(H, project, load("book.json")),
        "design-bible/index.html": pages_book.page_bible(H, project),
        "404.html": page_404(project),
        "devlog/commits/index.html": page_commits(project),
    }
    for i, u in enumerate(updates):
        older = updates[i + 1] if i + 1 < len(updates) else None
        newer = updates[i - 1] if i > 0 else None
        pages[f"devlog/{u['slug']}/index.html"] = page_update(project, u, older, newer, media)
    for path, s in pages.items():
        f = OUT / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(s, encoding="utf-8")
    (OUT / "devlog" / "feed.xml").write_text(feed(project, updates), encoding="utf-8")
    urls = [k.replace("index.html", "") for k in pages if k != "404.html"]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{project['site_url']}{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {project['site_url']}sitemap.xml\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    check_links(OUT)
    if ERRORS:
        print("\n".join("ERROR " + x for x in ERRORS))
        sys.exit(1)
    (OUT / "devlog" / "audit.json").write_text(json.dumps({k: AUDIT[k] for k in ("generated", "head", "totals", "pending_groups", "languages", "update_order")} | {"build": BUILD_SHA, "updates": [u["slug"] for u in updates]}, indent=1), encoding="utf-8")
    t = AUDIT["totals"]
    print(f"Audit: {t['game']} game commits, {t['covered']} in the dev log, {t['pending']} not yet written up")
    print(f"Built {len(pages)} pages into {OUT.relative_to(ROOT.parent)} ({len(updates)} updates)")


if __name__ == "__main__":
    main()
