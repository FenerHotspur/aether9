# Matematik gözü: bir karenin gerçek fotoğraf gibi durup durmadığını sayılarla ölçer. Güzelliği kanıtlamaz; ucuz duran yeri bulur ve önce/sonra farkını gösterir.
#  zifiri   : ayrıntısı kaybolmuş siyah alan %            patlak : ayrıntısı kaybolmuş beyaz alan %
#  egim     : ayrıntı tayfının eğimi. Doğal fotoğrafta yaklaşık -2 (güç ~ 1/f^2). -3 ve altı bulanık ve düz, -1.4 ve üstü cızırtılı
#  duz      : hiç dokusu olmayan ama karanlık da olmayan alan % (plastik yüzey)
#  tekrar   : aynı dokunun yan yana dizilmesi, 0-1 (0.35 üstü göze batar)
#  renk     : renk çeşitliliği (Hasler-Süsstrunk); kabin için 8-35 olağan
# Kullanım: python a9_goz.py kare.png [kare2.png ...] | --kiyas once sonra
import sys, cv2, numpy as np
def olc(p):
    a = cv2.imread(p); a = cv2.resize(a, (1280, 720), interpolation=cv2.INTER_AREA) if a.shape[1] != 1280 else a; g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32); f = a.astype(np.float32)
    kont = cv2.blur((g - cv2.blur(g, (9, 9))) ** 2, (17, 17)) ** .5; ort = cv2.blur(g, (17, 17))
    zif = ((ort < 6) & (kont < .8)).mean() * 100; pat = ((ort > 249) & (kont < 1.)).mean() * 100; canli = ort > 18
    duz = ((kont < 1.0) & canli & (ort < 245)).sum() / max(canli.sum(), 1) * 100
    k = g[8:712, 288:992]; w = np.hanning(704)[:, None] * np.hanning(704)[None]; F = np.abs(np.fft.fftshift(np.fft.fft2((k - k.mean()) * w))) ** 2; y, x = np.indices(F.shape); r = np.hypot(y - 352, x - 352).astype(int); P = np.bincount(r.ravel(), F.ravel()) / np.maximum(np.bincount(r.ravel()), 1); s = np.arange(6, 220); eg = np.polyfit(np.log(s), np.log(P[s] + 1e-6), 1)[0]
    T = []
    for yy in range(60, 500, 150):
        for xx in range(60, 1000, 180):
            q = g[yy:yy + 160, xx:xx + 220]; q = q - cv2.GaussianBlur(q, (0, 0), 12)
            if q.std() < 2: continue
            C = np.fft.ifft2(np.abs(np.fft.fft2(q)) ** 2).real; C /= C[0, 0]; C[:14, :14] = C[-14:, :14] = C[:14, -14:] = C[-14:, -14:] = 0; T.append(C.max())
    rg = f[..., 2] - f[..., 1]; yb = (f[..., 2] + f[..., 1]) / 2 - f[..., 0]; renk = np.hypot(rg.std(), yb.std()) + .3 * np.hypot(rg.mean(), yb.mean())
    return dict(zifiri=zif, patlak=pat, egim=eg, duz=duz, tekrar=float(np.median(T)) if T else 0., renk=renk)
def puan(m):   # 0-100: her kusur kendi payını düşürür
    e = [min(max(m["zifiri"] - 12, 0) * .8, 30), min(m["patlak"] * 3, 15), min(max(abs(m["egim"] + 2.2) - .35, 0) * 40, 25), min(max(m["duz"] - 6, 0) * .8, 25), min(max(m["tekrar"] - .35, 0) * 60, 15)]; return 100 - sum(e)
def yaz(p):
    m = olc(p); print("%-34s puan %5.1f | " % (p[-34:], puan(m)) + "  ".join("%s %.2f" % (k, v) for k, v in m.items())); return m
if __name__ == "__main__":
    A = sys.argv[1:]
    if A[0] == "--kiyas": a, b = yaz(A[1]), yaz(A[2]); print("fark", {k: round(b[k] - a[k], 2) for k in a})
    else: [yaz(p) for p in A]
