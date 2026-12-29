"""The Game Design Bible of the AETHER9 site. `H` is the build module."""
import json, re
from pathlib import Path
DOC = Path(__file__).resolve().parent / "content" / "bible"      # copied from Documentation/; lines with the owner's own words are left out
MON = "January February March April May June July August September October November December".split()
BOOKS = [("OYUN_KITABI", "Play"), ("GOREV_KITABI", "Missions"), ("GOREV_KESFI", "Finding missions"), ("ELDEN_ELE", "Hand to hand"), ("ZELDA_KITABI", "Open worlds"),
         ("TIR_KITABI", "Trucks and roads"), ("YASAYAN_DUNYA", "A living world"), ("HAREKET_KITABI", "Movement"), ("SES_DERSI", "Sound"), ("MUZIK_KITABI", "Music"),
         ("ISIK_KITABI", "Light"), ("MATERIAL_AND_LIGHT_GUIDE", "Material"), ("HIZ_KITABI", "Speed"), ("ARAC_KITABI", "Vehicles")]
HIDE = re.compile(r"\bMAY\b|MAY'|Jack|Reed|[A-Z]:\\|/home/|/mnt/|El_Kitaplari", re.I)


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
