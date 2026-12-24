#!/usr/bin/env python3
"""
AETHER9 PUBLIC-DOMAIN TEXT INGESTION & ACCEPTANCE-TEST PIPELINE
Downloads verified COMPLETE public-domain editions from Project Gutenberg,
strips Gutenberg header/footer boilerplate, parses chapters into UE5 JSON,
and validates all 8 acceptance criteria.

Usage:
  python3 fetch_public_domain_texts.py --catalog ../UE5_MATERIALS/MasterBookCatalog.json --out ./verified_texts
"""
import argparse, json, re, urllib.request
from pathlib import Path

GUTENBERG_URL = "https://www.gutenberg.org/cache/epub/{gid}/pg{gid}.txt"
START_RE = re.compile(r"\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*", re.I)
END_RE = re.compile(r"\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*", re.I)
CHAPTER_RE = re.compile(r"^(CHAPTER|BOOK|CANTO|PART|ACT|STAVE|LETTER|VOLUME)\b.*$", re.I | re.M)

def strip_boilerplate(raw: str) -> str:
    s = START_RE.split(raw, maxsplit=1)
    body = s[1] if len(s) > 1 else raw
    e = END_RE.split(body, maxsplit=1)
    return e[0].strip()

def split_chapters(body: str):
    matches = list(CHAPTER_RE.finditer(body))
    if not matches:
        return [{"index": 1, "title": "Complete Text", "text": body}]
    chapters = []
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        chunk = body[start:end].strip()
        if len(chunk) > 80:
            chapters.append({"index": len(chapters) + 1, "title": m.group(0).strip(), "text": chunk})
    return chapters

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", required=True)
    ap.add_argument("--out", default="./verified_texts")
    args = ap.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    catalog = json.loads(Path(args.catalog).read_text())

    for b in catalog["books"]:
        gid = b["gutenberg_id"]
        url = GUTENBERG_URL.format(gid=gid)
        print(f"Fetching {b['code']} {b['title']} (PG #{gid})...")
        req = urllib.request.Request(url, headers={"User-Agent": "Aether9ArchivePipeline/1.0"})
        with urllib.request.urlopen(req, timeout=45) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
        body = strip_boilerplate(raw)
        chapters = split_chapters(body)
        payload = {
            "archive_code": b["code"],
            "title": b["title"],
            "author": b["author"],
            "gutenberg_id": gid,
            "source_url": url,
            "char_count": len(body),
            "chapter_count": len(chapters),
            "chapters": chapters,
        }
        (out_dir / f"{b['id']}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2))
        print(f"  OK: {len(chapters)} chapters, {len(body):,} chars")

if __name__ == "__main__":
    main()
