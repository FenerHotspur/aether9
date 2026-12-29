#!/usr/bin/env python3
"""The Notebook, first edition: the owner's dated words as they stand in the project's documents, and the day's work from Git.

  python3 website/tools/book_from_docs.py            writes website/data/book.json (keeps every hand-written entry with "src": "chat")
  python3 website/tools/book_from_docs.py --export conversations.json "Alternatif Uzay"   reads a claude.ai data export and adds both sides of the chat

Private things never enter: see SECRET below. Nothing is invented: an entry without a source is not written.
"""
import json, re, subprocess, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
R = Path(__file__).resolve().parents[2]; OUT = R/'website/data/book.json'; TR = timezone(timedelta(hours=3))
# özel olan, hesap, yol, kişi: bunlardan biri geçen söz kitaba girmez
SECRET = re.compile(r"\bMAY\b|MAY'|baba|father|şifre|sifre|parola|password|token|api[ _-]?key|anahtar[ıi] ?:|@[\w.]+\.\w+|[A-Z]:\\|/home/|/mnt/|\+?\d[\d ()-]{9,}\d|\bIBAN\b|sigorta|vergi|hastal|doktor|ilaç|borç|maaş|sevgili|flört|ilişkimiz|adres|Sefkan|Ar[ıi]kan|LoginId|Epic ?Account", re.I)


# tırnak içinde duran ama sahibin sözü olmayan ya da başlık olan parçalar; kişisel anlamı olanlar da burada
NOT_HIS = ('no mission starts', 'the Huey is the only', 'what works is carried', 'shall I continue', 'word for word', 'Beyond the Infinite', 'in development since', 'Aether9 Master Audio',
           'AUTONOMOUS PROJECT COMPLETION', 'Bu aracın bende bir hik', 'Silahları kar', 'arabalarda demek')


def clean(t): return re.sub(r'\s+', ' ', t.replace('`', '')).strip()


def docs():
    E = []; s = (R/'CLAUDE.md').read_text(encoding='utf-8')
    for m in re.finditer(r'^## (.+?)\n(.*?)(?=^## |\Z)', s, re.S | re.M):
        h, b = m.groups(); d = re.search(r'\((?:owner|sahip)[^)]*?(20\d\d-\d\d-\d\d)([^)]*)\)', h)
        if not d: continue
        ts = re.findall(r'\d\d:\d\d', d[2]); whole = b+'\n'+h
        for q0 in re.finditer(r'"([^"]{12,700})"', whole):
            q = q0[1]; a = re.match(r'\s*\((\d\d:\d\d)', whole[q0.end():q0.end()+12]); f = re.search(r'(\d\d:\d\d)[^"\d]{0,24}$', whole[max(0, q0.start()-34):q0.start()])
            t = a[1] if a else f[1] if f else ts[0] if len(ts) == 1 else ''      # birden çok saatli başlıkta saat bilinmiyorsa boş kalır
            E.append(dict(d=d[1], t=t, s=t or (ts[0] if ts else ''), w='A', x=clean(q), k=re.sub(r'\s*\(.*', '', h)))
    for f in sorted((R/'Documentation').glob('*.md')):
        for m in re.finditer(r'(?:sahip|sahibin)[^"\n]{0,60}?(\d{1,2}) Aralık(?: 2026)?[ ,]*(\d\d:\d\d)?[^"\n]{0,20}"([^"\n]{16,500})"', f.read_text(encoding='utf-8', errors='ignore')):
            E.append(dict(d='2026-12-%02d' % int(m[1]), t=m[2] or '', w='A', x=clean(m[3]), k=''))
    return E


def git():
    L = subprocess.run(['git', '-C', str(R), 'log', '--format=%ad\t%s', '--date=format-local:%Y-%m-%d %H:%M'], capture_output=True, text=True, env={'TZ': 'Europe/Istanbul', 'PATH': '/usr/bin:/bin'}).stdout.split('\n'); D = {}
    for l in L:
        if '\t' not in l: continue
        a, x = l.split('\t', 1); d, t = a.split(' ')
        if re.match(r'State|Merge|Dev log|Update docs|docs?:|DURUM', x) or len(x) < 18 or SECRET.search(x): continue
        D.setdefault(d, []).append((t, clean(x)))
    E = []
    for d, v in D.items():
        v.sort(); n = len(v); keep = v if n <= 16 else [v[round(i*(n-1)/15)] for i in range(16)]; E += [dict(d=d, t=t, w='G', x=x, k='') for t, x in keep]
    return E


def export(path, name):
    """claude.ai dışa aktarması: yalnız adı verilen sohbet; araç çıktıları atılır, iki tarafın yazdığı kalır"""
    E = []
    for c in json.load(open(path, encoding='utf-8')):
        if name.lower() not in (c.get('name') or '').lower(): continue
        for m in c.get('chat_messages', []):
            t = datetime.fromisoformat(m['created_at'].replace('Z', '+00:00')).astimezone(TR); x = m.get('text') or ' '.join(p.get('text', '') for p in m.get('content', []) if p.get('type') == 'text')
            x = clean(re.sub(r'<system-reminder>.*?</system-reminder>|```.*?```', ' ', x, flags=re.S))
            if len(x) > 1: E.append(dict(d=t.strftime('%Y-%m-%d'), t=t.strftime('%H:%M'), w='A' if m.get('sender') == 'human' else 'B', x=x[:1600]+('…' if len(x) > 1600 else ''), k='', src='export'))
    return E


if __name__ == '__main__':
    old = json.loads(OUT.read_text(encoding='utf-8'))['entries'] if OUT.exists() else []; keep = [e for e in old if e.get('src') in ('chat', 'export')]
    new = export(sys.argv[2], sys.argv[3]) if '--export' in sys.argv else []
    full = {e['d'] for e in keep+new if e.get('src') == 'export'}      # dışa aktarmanın kapsadığı günde belgeden alınan söz yinelenmez
    A = [e for e in docs() if e['d'] not in full]+git()+keep+new; seen = set(); E = []; dropped = 0
    for e in sorted(A, key=lambda e: (e['d'], e['t'] or e.get('s') or '00:00')):
        key = (e['d'], re.sub(r'\W', '', e['x'].lower())[:44])
        if key in seen or any(e['x'].startswith(n) for n in NOT_HIS): continue
        if e['w'] == 'A' and any(o['d'] == e['d'] and o['w'] == 'A' and o is not e and len(o['x']) > len(e['x']) and re.sub(r'\W', '', e['x'].lower()) in re.sub(r'\W', '', o['x'].lower()) for o in A): continue
        if SECRET.search(e['x']) or SECRET.search(e['k']): dropped += 1; continue
        seen.add(key); E.append(e)
    OUT.write_text(json.dumps(dict(complete=bool(full), entries=E), ensure_ascii=False, indent=0), encoding='utf-8')
    sys.path.insert(0, str(R/'website')); import pages_book; B = R/'website/content/bible'; B.mkdir(parents=True, exist_ok=True)
    for f, _ in pages_book.BOOKS: (B/(f+'.md')).write_text(''.join(l for l in (R/'Documentation'/(f+'.md')).read_text(encoding='utf-8').splitlines(True) if not pages_book.HIDE.search(l)), encoding='utf-8')
    print(len(E), 'entries,', dropped, 'kept private,', len({e['d'] for e in E}), 'days')
