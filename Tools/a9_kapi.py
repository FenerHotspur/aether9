# Çıkış kapısı: bir sürüm ya da deneme "hazır" denmeden önce kayıtları tarar. Tek bir kırmızı satır varsa çıkış yoktur.
# Kullanım: python -I a9_kapi.py <Saved klasörü> [log adı parçaları...]     Çıkış kodu 0 = temiz.
import sys, os, re, json, glob, time
K = sys.argv[1]; AD = sys.argv[2:]; kirmizi = []; yesil = []
def ekle(ok, ad, not_=""): (yesil if ok else kirmizi).append(ad + (": " + not_ if not_ else ""))
for f in sorted(glob.glob(os.path.join(K, "A9_*_Kur.json"))):
    if time.time() - os.path.getmtime(f) > 6 * 3600: continue
    d = json.load(open(f, encoding="utf-8")); H = []
    for q in (d.values() if all(isinstance(v, dict) for v in d.values()) else [d]): H += q.get("hata", []) if isinstance(q.get("hata"), list) else [q.get("hata")] if q.get("hata") else []
    ekle(not H, "kurulum " + os.path.basename(f), str(H[0])[:160].replace("\n", " ") if H else "")
Y = {"malzeme derlenmedi": r"Failed to compile Material\s.*?(M_\w+)", "eksik varlık": r"EKSIK \w+: ?(\S+)", "gölgelendirici hatası": r"error X\d+: (.{0,80})", "çökme": r"(Fatal error|Assertion failed|Unhandled Exception).{0,80}", "bulunamayan nesne": r"Failed to find object '(\S*Aether9\S*)"}
for f in sorted(glob.glob(os.path.join(K, "Logs", "*.log"))):
    b = os.path.basename(f)
    if AD and not any(a in b for a in AD): continue
    t = open(f, encoding="utf-8", errors="replace").read(); kotu = False
    for ad, r in Y.items():
        m = sorted(set(x if isinstance(x, str) else x[0] for x in re.findall(r, t)))
        if m: kotu = True; ekle(False, "%s | %s" % (b, ad), ", ".join(m[:5]))
    v = [(float(a.replace(",", ".")), float(c.replace(",", "."))) for a, c in re.findall(r"FPS ortalama ([\d.,]+) \| %1 d\S+ ([\d.,]+)", t)]
    for a, c in v:
        if a < 47: kotu = True; ekle(False, b + " | akıcılık", "ortalama %.1f" % a)
    if not kotu: ekle(True, b, " / ".join("%.0f FPS" % a for a, _ in v))
o = os.path.join(K, "A9_OzTest.txt")
if os.path.exists(o):
    m = re.search(r"GECTI (\d+) \| KALDI (\d+)", open(o, encoding="utf-8", errors="replace").read()); ekle(bool(m) and m.group(2) == "0", "öz test", m.group(0) if m else "sonuç yok")
o = os.path.join(K, "A9_Nobet.txt")          # oyun içindeki nöbetçi (UA9Watch)
if os.path.exists(o):
    t = open(o, encoding="utf-8-sig", errors="replace").read().splitlines(); h = [q for q in t if q.startswith("HATA")]; u = [q for q in t if q.startswith("UYARI")]
    ekle(not h, "nöbetçi", " // ".join(q.split(" | ", 3)[-1][:110] for q in h[:4]) if h else (t[0][7:] if t else "boş") + (" | %d uyarı" % len(u) if u else ""))
print("\n".join("KIRMIZI  " + q for q in kirmizi)); print("\n".join("yeşil    " + q for q in yesil)); print("KAPI", "KAPALI (%d)" % len(kirmizi) if kirmizi else "AÇIK"); sys.exit(1 if kirmizi else 0)
