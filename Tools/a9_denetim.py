# Tek denetim komutu. Her derlemeden ve paketten sonra çalışır; en kritik kırmızı en üstte yazılır.
# Kullanım: python3 -I Tools/a9_denetim.py [--saved <Saved klasörü>] [--log ad ...] [--surum 42]      Çıkış kodu 0 = temiz.
# Ölçülmeyen şey "geçti" sayılmaz, "DENENMEDI" yazılır. Proje dosyası değiştirmez, yalnız Documentation/RISK_LISTESI.md üretir (--yaz).
import argparse, os, re, subprocess, sys, glob
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument("--saved"); ap.add_argument("--log", nargs="*", default=[]); ap.add_argument("--surum", type=int); ap.add_argument("--yaz", action="store_true")
A = ap.parse_args(); S = []          # (önem 1..4, durum, ad, not)
def ekle(onem, ok, ad, not_=""): S.append((onem, {True: "GECTI", False: "KIRMIZI", None: "DENENMEDI"}[ok], ad, not_))
def oku(p): return open(p, encoding="utf-8-sig", errors="replace").read()
kod = [p for u in ("*.cpp", "*.h", "*.inl") for p in glob.glob(KOK + "/Source/**/" + u, recursive=True)]; M = {p: oku(p) for p in kod}

# Kod: aynı adla iki kez kaydedilen komut birbirini susturur (a9.Gok böyle bulundu).
ad = {}
for p, t in M.items():
    for n in re.findall(r'(?:FAutoConsole\w+|TAutoConsoleVariable<\w+>)\s+\w+\s*[({]\s*TEXT\("([^"]+)"\)', t): ad.setdefault(n.lower(), set()).add(os.path.basename(p))
    # aynı dosyada iki kez
    q = re.findall(r'(?:FAutoConsole\w+|TAutoConsoleVariable<\w+>)\s+\w+\s*[({]\s*TEXT\("([^"]+)"\)', t)
    for n in set(q):
        if q.count(n) > 1: ad[n.lower()].add(os.path.basename(p) + " (iki kez)")
c = ["%s: %s" % (n, ", ".join(sorted(f))) for n, f in sorted(ad.items()) if len(f) > 1]; ekle(2, not c, "komut adları tek (%d)" % len(ad), "; ".join(c[:5]))

# Dil: her satırın üç dilde karşılığı, yer tutucuları aynı.
D = {}
for d in ("tr", "da"):
    p = KOK + "/Content/Data/Language/%s.txt" % d; D[d] = dict(l.split("\t", 1) for l in oku(p).split("\n") if "\t" in l and not l.startswith("//"))
f = sorted(set(D["tr"]) ^ set(D["da"])); ekle(3, not f, "çeviri: Türkçe ve Danca aynı satırlar (%d)" % len(D["tr"]), "; ".join(f[:4]))
yer = lambda x: len(re.findall(r"#|\d+(?:[.,]\d+)*", x)); sec = lambda x: [int(n) if n else 0 for n in re.findall(r"#(\d?)", x)]
# Çeviride istenen sayı İngilizcede yoksa boş kalır; İngilizcede oyundan gelen sayı (#) çeviride hiç yoksa bilgi kaybolur.
b = [d + ": " + k for d in D for k, v in D[d].items() if not k.startswith("# ") or k.count("#") > 1 if max([len(sec(v))] + sec(v)) > yer(k) or ("#" in k and not sec(v))]; ekle(2, not b, "çeviri: sayı yerleri tutuyor", "; ".join(b[:3]))
b = [d + ": " + k for d in D for k, v in D[d].items() if not v.strip()]; ekle(3, not b, "çeviri: boş satır yok", "; ".join(b[:4]))

# Tuşlar.
r = subprocess.run([sys.executable, "-I", KOK + "/Tools/a9_tus_denetim.py"], capture_output=True, text=True, cwd=KOK); m = re.search(r"(\d+) tuş bildirimi, (\d+) uymayan; (\d+) yazı, (\d+) çevirisi eksik", r.stdout)
ekle(1, bool(m) and m.group(2) == "0" and m.group(4) == "0", "tuş yazıları gerçek ayarla aynı", m.group(0) if m else (r.stderr or r.stdout)[-160:])

# Oyun içi test ve günlükler.
if A.saved:
    r = subprocess.run([sys.executable, "-I", KOK + "/Tools/a9_kapi.py", A.saved] + A.log, capture_output=True, text=True)
    for l in r.stdout.splitlines():
        if l.startswith("KIRMIZI"): ekle(1, False, l[9:].strip())
        elif l.startswith("yeşil"): ekle(1, True, l[9:].strip())
    if r.returncode not in (0, 1): ekle(1, False, "çıkış kapısı çalışmadı", r.stderr[-160:])
else: ekle(1, None, "oyunun kendi testi ve günlükleri", "--saved verilmedi")

# Akıcılık ve bellek: önceki sürüme göre gerileme.
def olc(v):
    R = {}
    for p in glob.glob(KOK + "/**/OlcumSonuc_v%d_*.txt" % v, recursive=True):
        t = oku(p); g = lambda q: float(re.search(q, t).group(1).replace(",", ".")) if re.search(q, t) else None
        R[re.sub(r".*_v\d+_|\.txt", "", p)] = dict(fps=g(r"FPS ortalama ([\d.,]+)"), dus=g(r"%1 d\S+ ([\d.,]+)"), uzun=g(r"50 ms üstü (\d+)"), mb=(g(r"akışsız ([\d.,]+)") or 0) + (g(r"akış havuzu ([\d.,]+)") or 0))
    return R
v = A.surum or max([int(x) for p in glob.glob(KOK + "/**/OlcumSonuc_v*", recursive=True) for x in re.findall(r"_v(\d+)_", p)] or [0]); Y, E = olc(v), olc(v - 1)
if not Y: ekle(1, None, "akıcılık ve bellek v%d" % v, "ölçüm yok")
for n, y in sorted(Y.items()):
    e = E.get(n); k = []
    if (y["fps"] or 0) < 47: k.append("ortalama 47'nin altında")
    if y["mb"] > 450: k.append("bellek 450 MB'ın üstünde")
    if y["uzun"]: k.append("%d uzun kare" % y["uzun"])
    if e and e["fps"] and y["fps"] < e["fps"] * .95: k.append("GERILEME: FPS %.1f idi" % e["fps"])
    if e and y["mb"] > e["mb"] + 30: k.append("GERILEME: bellek %.0f idi" % e["mb"])
    ekle(1 if any("47'nin" in q or "GER" in q for q in k) else 2, not k, "v%d %s: %.1f FPS, %%1 düşük %.1f, %.0f MB" % (v, n, y["fps"] or 0, y["dus"] or 0, y["mb"]), "; ".join(k))
for q in ("Xbox Series S'te çalışma", "elde gerçek kumanda", "bir insanın baştan sona oynaması"): ekle(2, None, q, "yalnız kodla denenemez")

S.sort(key=lambda q: ({"KIRMIZI": 0, "DENENMEDI": 1, "GECTI": 2}[q[1]], q[0]))
for o, d, a, n in S: print("%-9s %d | %s%s" % (d, o, a, " | " + n if n else ""))
k = sum(q[1] == "KIRMIZI" for q in S); print("DENETIM: %d kırmızı, %d denenmedi, %d geçti" % (k, sum(q[1] == "DENENMEDI" for q in S), sum(q[1] == "GECTI" for q in S)))
if A.yaz:
    open(KOK + "/Documentation/RISK_LISTESI.md", "w", encoding="utf-8").write("# Risk listesi\n`Tools/a9_denetim.py --yaz` üretir; elle değiştirilmez. Önem 1 en yüksektir. DENENMEDI, geçti demek değildir.\n\n| Durum | Önem | Ne | Not |\n|---|---|---|---|\n" + "".join("| %s | %d | %s | %s |\n" % (d, o, a.replace("|", "/"), n.replace("|", "/")) for o, d, a, n in S if d != "GECTI") + "\nGeçen denetim: %d.\n" % sum(q[1] == "GECTI" for q in S))
sys.exit(1 if k else 0)
