#!/usr/bin/env python3
"""AETHER9 dev log commit audit.

Compares the repository history with the development log and reports game-development
commits that the log does not cover yet. Standard library only; runs locally and in CI.

Sources of truth
  git history (branch dev/aether9-ana)      -> what actually happened
  website/data/commit_ledger.json            -> reviewed record per commit (area, summary,
                                                verification, limits, which update covers it)
  website/content/updates/*.md               -> published dev log entries

Rules this tool enforces
  * Verification is never upgraded automatically. Auto-detection can only find
    editor / packaged / simulated-input evidence in the commit itself; physical-hardware
    is accepted only from a reviewed ledger record that names its evidence.
  * Reviewed ledger records are never overwritten; new commits are added as "auto".
  * Website-only commits are not game development and are left out.

Usage
  python3 website/tools/audit_commits.py            report (exit 0)
  python3 website/tools/audit_commits.py --write    also add new commits to the ledger as "auto"
  python3 website/tools/audit_commits.py --strict   exit 1 if any game commit is unreviewed/uncovered
  python3 website/tools/audit_commits.py --json     print the audit as JSON
"""
import json, os, re, subprocess, sys, unicodedata
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # website/
REPO_ROOT = ROOT.parent
LEDGER = ROOT / "data" / "commit_ledger.json"
UPDATES = ROOT / "content" / "updates"
BRANCH_CANDIDATES = ["origin/dev/aether9-ana", "dev/aether9-ana", "HEAD"]

AREAS = ["GRAPHICS", "COCKPIT", "PHYSICS", "CONTROLS", "AUDIO", "PERFORMANCE", "UI", "OPTIMIZATION", "GAMEPLAY"]
VERIFICATION = {
    "editor": "Editor test (play-in-editor)",
    "packaged": "Packaged build test",
    "simulated-input": "Simulated input (injected, no physical device)",
    "physical-hardware": "Physical hardware test (only with written evidence)",
}
KINDS = ["game", "docs", "tooling", "snapshot", "website"]

AREA_WORDS = {
    "CONTROLS": r"kumanda|gamepad|controller|klavye|keyboard|\binput|\bimc\b|padsync|\bfare\b|mouse|nisan|\baim|odak|focus",
    "COCKPIT": r"kokpit|cockpit|dsky|salter|switch|gosterge|instrument|fdai|panel|lamba|lamp",
    "AUDIO": r"\bses|sound|audio|\.wav|gumburt|rumble|\bbip|radyo|radio|telsiz",
    "GRAPHICS": r"isik|\blight|malzeme|material|doku|texture|render|bloom|plume|tuy|\bcam\b|glass|boya|paint|\bmli\b|blender|golge|shadow|ufuk|horizon|sinematik",
    "PERFORMANCE": r"\bfps\b|olcum|vram|screenpercentage|cozunurluk|resolution|\bms\b|benchmark",
    "OPTIMIZATION": r"optimi|\blod\b|budget|butce|bellek|memory|hafif",
    "UI": r"\bmenu|\bumg\b|widget|\bhud\b|altyazi|caption|ayarlar|settings|ui\b",
    "PHYSICS": r"yercekimi|gravity|itki|thrust|fizik|physic|slosh|temas|contact|\bisp\b|yakit|fuel",
    "GAMEPLAY": r"hikaye|story|gorev|mission|kolay|easy|oynan|gameplay|verdict|sonuc|result|yorunge|orbit|landing|\binis|flashback|kayit|record",
}
RE_EDITOR = re.compile(r"\bpie\b|play.in.editor|editorde|editor test", re.I)
RE_PACKAGED = re.compile(r"paketli|packaged|paket exe|paket olcum|exe olcum|olcum_v\d|\bdemo_v\d+.*(fps|olcum)", re.I)
RE_NO_PACKAGE = re.compile(r"paket yok|no package|paketlenmedi|not packaged", re.I)
RE_SIMULATED = re.compile(r"enjekte|inject|a9\.pad\b|a9_pad_test|simulated input|sanal girdi", re.I)
RE_SNAPSHOT = re.compile(r"^durum kaydi|^snapshot", re.I)


def fold(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().replace("ı", "i")


def git(*args):
    return subprocess.run(["git", "-C", str(REPO_ROOT), *args], capture_output=True, text=True, check=True).stdout


def branch():
    for b in ([os.environ["A9_AUDIT_BRANCH"]] if os.environ.get("A9_AUDIT_BRANCH") else []) + BRANCH_CANDIDATES:
        try:
            git("rev-parse", "--verify", "-q", b)
            return b
        except subprocess.CalledProcessError:
            continue
    raise SystemExit("no git history found (run inside the aether9 repository with full history)")


def commits():
    raw = git("log", branch(), "--date=short", "--name-only",
              "--format=\x1e%h\x1f%H\x1f%ad\x1f%aI\x1f%s\x1f%b")
    out = []
    for rec in raw.split("\x1e")[1:]:
        head, _, files = rec.partition("\n")
        parts = (head + "\n" + files).split("\x1f")
        h, full, d, when, subject = parts[0], parts[1], parts[2], parts[3], parts[4]
        rest = parts[5] if len(parts) > 5 else ""
        body, _, flist = rest.partition("\n\n")
        body_lines = [l for l in rest.splitlines() if l and not l.startswith(("Co-Authored-By", "Claude-Session"))]
        fl = [l for l in rest.splitlines() if "/" in l or re.search(r"\.\w{1,6}$", l)]
        fl = [l for l in fl if not l.startswith(("Co-Authored-By", "Claude-Session", "http"))]
        out.append({"hash": h, "full": full, "date": d, "time": when, "subject": subject.strip(),
                    "body": " ".join(l for l in body_lines if l not in fl).strip(), "files": fl})
    return out


def kind_of(c):
    files = c["files"]
    site = [f for f in files if not ("/" not in f and f.endswith(".md"))]   # root docs (README, CLAUDE.md) ride along
    if site and all(f.startswith("website/") or f == ".github/workflows/website.yml" for f in site):
        return "website"
    if RE_SNAPSHOT.search(c["subject"]):
        return "snapshot"
    if files and all(f.endswith(".md") or f.startswith((".github/", "docs/")) for f in files):
        return "docs"
    return "game"


def detect(c):
    text = c["subject"] + " " + c["body"]
    t = fold(text)
    scores = {a: len(re.findall(w, t)) for a, w in AREA_WORDS.items()}
    ranked = [a for a, n in sorted(scores.items(), key=lambda kv: -kv[1]) if n]
    ver, evidence = [], []
    if RE_EDITOR.search(t):
        ver.append("editor"); evidence.append("commit message mentions an editor (PIE) test")
    measured = any(re.search(r"olcumsonuc", fold(f)) for f in c["files"])
    if (RE_PACKAGED.search(t) or measured) and not RE_NO_PACKAGE.search(t):
        ver.append("packaged"); evidence.append("measurement files committed" if measured else "commit message reports a packaged build test")
    if RE_SIMULATED.search(t):
        ver.append("simulated-input"); evidence.append("commit message mentions injected input")
    limits = []
    if RE_NO_PACKAGE.search(t):
        limits.append("Editor only; no packaged build was made.")
    if "simulated-input" in ver:
        limits.append("Controller input was simulated; no physical controller was used.")
    if not ver:
        limits.append("No test is stated in the commit.")
    return {"area": ranked[0] if ranked else "GAMEPLAY", "areas": ranked[:3], "verification": ver,
            "evidence": "; ".join(evidence), "limits": " ".join(limits)}


def read_updates():
    ups = {}
    for p in sorted(UPDATES.glob("*.md")):
        if p.name.startswith("_"):
            continue
        m = re.match(r"^---\n(.*?)\n---\n", p.read_text(encoding="utf-8"), re.S)
        meta = dict((k.strip(), v.strip()) for k, v in (l.split(":", 1) for l in m[1].splitlines() if ":" in l)) if m else {}
        slug = p.stem[11:] if re.match(r"\d{4}-\d{2}-\d{2}-", p.stem) else p.stem
        ups[slug] = {"date": meta.get("date", ""), "commit": meta.get("commit", ""), "category": meta.get("category", ""), "file": p.name}
    return ups


def translations(ups):
    """Multilingual consistency: content/updates/<lang>/<same file name>."""
    issues, langs = [], []
    for d in sorted(x for x in UPDATES.iterdir() if x.is_dir() and re.fullmatch(r"[a-z]{2}", x.name)):
        langs.append(d.name)
        base = {u["file"]: (s, u) for s, u in ups.items()}
        for p in d.glob("*.md"):
            if p.name.startswith("_"):
                continue
            if p.name not in base:
                issues.append(f"{d.name}/{p.name}: no English original with this file name")
                continue
            m = re.match(r"^---\n(.*?)\n---\n", p.read_text(encoding="utf-8"), re.S)
            meta = dict((k.strip(), v.strip()) for k, v in (l.split(":", 1) for l in (m[1].splitlines() if m else []) if ":" in l))
            _, u = base[p.name]
            for k in ("date", "commit", "category"):
                if meta.get(k, "") != u.get(k, ""):
                    issues.append(f"{d.name}/{p.name}: '{k}' differs from the English original")
        missing = sorted(set(base) - {p.name for p in d.glob("*.md")})
        for f in missing:
            issues.append(f"{d.name}: missing translation of {f}")
    return ["en"] + langs, issues


def load_ledger():
    if LEDGER.exists():
        return json.loads(LEDGER.read_text(encoding="utf-8"))
    return {"version": 1, "commits": {}}


def find(ledger, h):
    for k, v in ledger["commits"].items():
        if h.startswith(k) or k.startswith(h):
            return k, v
    return None, None


def audit(write=False):
    ledger = load_ledger()
    ups = read_updates()
    rows, problems, added = [], [], 0
    for c in commits():
        k = kind_of(c)
        if k == "website":
            continue
        key, rec = find(ledger, c["hash"])
        if rec is None:
            auto = detect(c)
            rec = {"date": c["date"], "kind": k, **auto, "summary": "", "update": None, "reviewed": False}
            if write:
                ledger["commits"][c["hash"]] = rec
                added += 1
        else:
            rec = dict(rec)
        # update coverage: ledger link, or update front matter commit
        upd = rec.get("update")
        if not upd:
            for s, u in ups.items():
                if u["commit"] and (u["commit"].startswith(c["hash"]) or c["hash"].startswith(u["commit"])):
                    upd = s
        if upd and upd not in ups:
            problems.append(f"{c['hash']}: ledger points to unknown update '{upd}'")
            upd = None
        # validation of reviewed records
        for v in rec.get("verification", []):
            if v not in VERIFICATION:
                problems.append(f"{c['hash']}: unknown verification '{v}'")
        if "physical-hardware" in rec.get("verification", []) and not rec.get("evidence"):
            problems.append(f"{c['hash']}: physical-hardware needs written evidence")
        if rec.get("area") and rec.get("area") not in AREAS and rec.get("kind") == "game":
            problems.append(f"{c['hash']}: unknown area '{rec.get('area')}'")
        if upd and ups[upd]["date"] and ups[upd]["date"] < c["date"]:
            problems.append(f"{c['hash']}: covered by '{upd}' dated {ups[upd]['date']}, before the commit ({c['date']})")
        rows.append({"hash": c["hash"], "full": c["full"], "date": c["date"], "time": c["time"], "subject": c["subject"],
                     "kind": rec.get("kind", k), "area": rec.get("area"), "summary": rec.get("summary", ""),
                     "verification": rec.get("verification", []), "evidence": rec.get("evidence", ""),
                     "limits": rec.get("limits", ""), "update": upd, "group": rec.get("group"),
                     "reviewed": bool(rec.get("reviewed"))})
    if write and added:
        LEDGER.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    game = [r for r in rows if r["kind"] == "game"]
    pending = [r for r in game if not r["update"]]
    # group pending work: same day + same area, or an explicit group id
    groups = {}
    for r in sorted(pending, key=lambda r: (r["date"], r["hash"])):
        gid = r["group"] or f"{r['date']}-{(r['area'] or 'GAMEPLAY').lower()}"
        groups.setdefault(gid, []).append(r["hash"])
    langs, tr_issues = translations(ups)
    problems += tr_issues
    order = sorted(ups.items(), key=lambda kv: kv[1]["date"])
    return {
        "generated": date.today().isoformat(),
        "head": git("rev-parse", "--short", branch()).strip(),
        "languages": langs,
        "totals": {"commits": len(rows), "game": len(game), "covered": len(game) - len(pending),
                   "pending": len(pending), "unreviewed": sum(1 for r in game if not r["reviewed"]),
                   "updates": len(ups)},
        "pending_groups": groups,
        "problems": problems,
        "commits": rows,
        "added_to_ledger": added,
        "update_order": [s for s, _ in order],
    }


def report(a):
    t = a["totals"]
    lines = [f"# AETHER9 dev log audit — {a['generated']} (head {a['head']})", "",
             f"- Game commits: **{t['game']}** · covered by the dev log: **{t['covered']}** · not yet written up: **{t['pending']}**",
             f"- Ledger records still auto-classified (need review): **{t['unreviewed']}**",
             f"- Dev log updates: {t['updates']} · languages: {', '.join(a['languages'])}", ""]
    if a["pending_groups"]:
        lines.append("## Not yet in the dev log (grouped)")
        by = {r["hash"]: r for r in a["commits"]}
        for gid, hs in a["pending_groups"].items():
            lines.append(f"- **{gid}** — {len(hs)} commit(s)")
            for h in hs:
                r = by[h]
                v = ", ".join(r["verification"]) or "no test stated"
                lines.append(f"  - `{h}` {r['date']} [{r['area']}] {r['subject'][:110]} — _{v}_")
        lines.append("")
    if a["problems"]:
        lines.append("## Problems")
        lines += [f"- {p}" for p in a["problems"]]
    else:
        lines.append("No consistency problems.")
    return "\n".join(lines)


def main():
    a = audit(write="--write" in sys.argv)
    if "--json" in sys.argv:
        print(json.dumps(a, ensure_ascii=False, indent=2))
    else:
        print(report(a))
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(report(a) + "\n")
        for gid in a["pending_groups"]:
            print(f"::warning title=Dev log gap::{gid} is not in the development log yet")
    if a["problems"]:
        sys.exit(1)
    if "--strict" in sys.argv and (a["totals"]["pending"] or a["totals"]["unreviewed"]):
        sys.exit(1)


if __name__ == "__main__":
    main()
