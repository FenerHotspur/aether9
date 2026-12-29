"""The Notebook and the Game Design Bible of the AETHER9 site. `H` is the build module."""
import json, re
from pathlib import Path
DOC = Path(__file__).resolve().parent / "content" / "bible"      # copied from Documentation/ by tools/book_from_docs.py
MON = "January February March April May June July August September October November December".split()
BOOKS = [("OYUN_KITABI", "Play"), ("GOREV_KITABI", "Missions"), ("GOREV_KESFI", "Finding missions"), ("ELDEN_ELE", "Hand to hand"), ("ZELDA_KITABI", "Open worlds"),
         ("TIR_KITABI", "Trucks and roads"), ("YASAYAN_DUNYA", "A living world"), ("HAREKET_KITABI", "Movement"), ("SES_DERSI", "Sound"), ("MUZIK_KITABI", "Music"),
         ("ISIK_KITABI", "Light"), ("MATERIAL_AND_LIGHT_GUIDE", "Material"), ("HIZ_KITABI", "Speed"), ("ARAC_KITABI", "Vehicles")]
HIDE = re.compile(r"\bMAY\b|MAY'|Jack|Reed|[A-Z]:\\|/home/|/mnt/|El_Kitaplari", re.I)


def day(d):
    y, m, a = d.split("-")
    return f"{int(a)} {MON[int(m) - 1]} {y}"


def page_book(H, p, data):
    E = data["entries"]; e = H.e; up = "../"; days = {}
    for x in E:
        days.setdefault(x["d"], []).append(x)
    who = {"A": "Alpis", "B": "Ada", "G": "Ada, at work"}
    plain = "".join(f'<section class="bk-day" data-day="{d}" data-label="{day(d)}"><h2>{day(d)}</h2>' + "".join(
        f'<p class="bk-e bk-{x["w"]}" data-w="{x["w"]}"><span class="bk-h">{e(x["t"])}{" · " if x["t"] else ""}{who[x["w"]]}</span>{e(x["x"])}</p>' for x in v) + "</section>" for d, v in days.items())
    opt = "".join(f'<option value="{d}">{day(d)}</option>' for d in days); last = day(max(days))
    note = ("Both sides of the conversation, from the first day." if data.get("complete") else
            "First edition: his words as they were written down in the project's documents, and a selection of each day's finished work from Git. The full conversation, both sides, is added when its export arrives.")
    body = f"""<div class="wrap bk-top"><p class="kicker">The Notebook</p><h1>How this game is talked into being</h1>
<p class="lead">Alpis directs, Ada (an AI, Claude) builds. This is what they wrote. {e(note)} Entries stay in the language they were written in.</p></div>
<div class="bk" id="bk" hidden>
  <div class="bk-bar wrap"><label>Day <select id="bk-day">{opt}</select></label><label>Who <select id="bk-who"><option value="">Everyone</option><option value="A">Alpis</option><option value="BG">Ada</option></select></label>
  <label class="bk-find">Find <input id="bk-q" type="search" placeholder="radio, Moon, bicycle"></label></div>
  <div class="bk-stage" id="bk-stage" tabindex="0" aria-label="Notebook. Use the arrow keys to turn pages.">
    <button class="bk-cover" id="bk-cover"><img src="../assets/book/cover.webp" width="880" height="1240" alt="A worn brown leather notebook tied with a strap, a pencil in its loop"><span>Open the notebook</span></button>
    <div class="bk-spread" id="bk-spread"><div class="bk-pg bk-l" id="bk-l"></div><div class="bk-pg bk-r" id="bk-r"></div><div class="bk-sheet" id="bk-sheet" aria-hidden="true"><div class="bk-f"></div><div class="bk-b"></div></div></div>
  </div>
  <div class="bk-nav wrap"><button class="btn" id="bk-prev">Back</button><span class="mono" id="bk-no" aria-live="polite"></span><button class="btn" id="bk-next">Turn the page</button></div>
</div>
<div class="wrap bk-plain" id="bk-plain">{plain}</div>
<div class="wrap"><p class="small muted">Last entry: {last}. Left out: private life, accounts and passwords. The notebook picture is AI-generated with Google Gemini, directed by Alpis Bayram.</p></div>
<script src="../assets/book.js?v={H.VERSION}" defer></script>"""
    return H.shell("book/index.html", "The Notebook", "The working conversation behind AETHER9, page by page: what its director asked for and what was built.", body, p, active="book/")


def md(H, text):
    out, para, items, rows = [], [], [], []

    def flush():
        if para:
            out.append("<p>" + H.inline(" ".join(para)) + "</p>"); para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{H.inline(i)}</li>" for i in items) + "</ul>"); items.clear()
        if rows:
            r = [[H.inline(c.strip()) for c in x.strip().strip("|").split("|")] for x in rows if not re.fullmatch(r"[|\s:-]+", x)]
            out.append('<div class="bb-t"><table><thead><tr>' + "".join(f"<th>{c}</th>" for c in r[0]) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in x) + "</tr>" for x in r[1:]) + "</tbody></table></div>"); rows.clear()
    for line in text.splitlines():
        s = line.strip()
        if HIDE.search(s):
            continue
        if s.startswith("|"):
            if para or items: flush()
            rows.append(s); continue
        if rows: flush()
        if not s: flush()
        elif s.startswith("#"):
            flush(); out.append(f"<h3>{H.inline(s.lstrip('# '))}</h3>")
        elif re.match(r"(-|\*|\d+\.) ", s):
            if para: flush()
            items.append(re.sub(r"^(-|\*|\d+\.) ", "", s))
        elif items and line.startswith("  "): items[-1] += " " + s
        else:
            if items: flush()
            para.append(s)
    flush()
    return "\n".join(out)


def page_bible(H, p):
    toc, body = "", ""
    for f, t in BOOKS:
        q = DOC / (f + ".md")
        if not q.exists():
            H.err(f"design bible: {q.name} missing"); continue
        s = q.read_text(encoding="utf-8"); k = H.slugify(t); toc += f'<li><a href="#{k}">{H.e(t)}</a></li>'
        body += f'<details class="bb" id="{k}"><summary><span>{H.e(t)}</span></summary><div class="bb-in" lang="{"en" if f.startswith("MATERIAL") else "tr"}">{md(H, re.sub(r"^# .*?\n", "", s, count=1))}</div></details>'
    b = f"""<div class="wrap bk-top"><p class="kicker">Game Design Bible</p><h1>What we read, what we kept, what we refused</h1>
<p class="lead">The working books of AETHER9. Each one starts from a study its director gave the project and says what the game uses, what it does not, and why. They are written for the people building it, mostly in Turkish. The study documents themselves are not published here: they contain other people's pictures.</p>
<ul class="bb-toc">{toc}</ul></div><div class="wrap">{body}</div><script>(function(){{function o(){{var d=document.getElementById(location.hash.slice(1));if(d&&d.tagName==="DETAILS")d.open=true}}addEventListener("hashchange",o);o()}})()</script>"""
    return H.shell("design-bible/index.html", "Game Design Bible", "The design books behind AETHER9: missions, movement, sound, light, open worlds and vehicles.", b, p, active="design-bible/")
