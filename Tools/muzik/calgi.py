# AETHER9 dünya müziği: sentezlenen çalgılar (numpy/scipy). Hiçbir kayıt ya da hazır döngü kullanılmaz; yaylı, piyano, korno, flüt için
# CC0 VSCO-2-CE örnekleri Tools/radyo/ornek.py üzerinden gelir. Her çalgı bir "gövde"ye (stereo dizi) nota ekler.
import numpy as np
from scipy.signal import lfilter, sosfilt, butter, fftconvolve, resample_poly
SR = 44100
hz = lambda m: 440. * 2 ** ((m - 69) / 12)
R = np.random.default_rng(1969)

def alcak(x, f, o=2): return sosfilt(butter(o, min(f, SR * .45), 'low', fs=SR, output='sos'), x, axis=0)
def yuksek(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
def bant(x, a, b, o=2): return sosfilt(butter(o, (a, b), 'band', fs=SR, output='sos'), x, axis=0)
def tepe(x, f, q, db):
    """tek bantlı ekolayzer"""
    A = 10 ** (db / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q); c = np.cos(w)
    b = np.array([1 + al * A, -2 * c, 1 - al * A]); a = np.array([1 + al / A, -2 * c, 1 - al / A])
    return lfilter(b / a[0], a / a[0], x, axis=0)

class Kanal:
    """bir kök (stem): önce mono/stereo notalar, sonra etki, sonra stereo çıktı"""
    def __init__(s, sn): s.b = np.zeros((int(sn * SR), 2))
    def ekle(s, x, t, v=1., pan=0.):
        i = int(round(t * SR))
        if i < 0: x = x[-i:]; i = 0
        x = x[:max(0, len(s.b) - i)]
        if not len(x): return
        if x.ndim == 1: x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.414
        s.b[i:i + len(x)] += x * v

# ---------------------------------------------------------------- telli
def tel(f, sn, parlak=.55, sonum=.996, vur=.13):
    """Karplus-Strong: gürültü darbesi + kesirli gecikme; sonum tiz kaybı"""
    n = int(sn * SR); P = SR / f; N = int(P - .5); fr = P - .5 - N; g = (1 - fr) / (1 + fr)
    e = np.zeros(n); d = R.uniform(-1, 1, N); d = lfilter([parlak], [1, -(1 - parlak)], d); d -= d.mean()
    k = max(1, int(N * vur)); d = d - np.concatenate([np.zeros(k), d[:-k]]) * .9   # mızrabın yeri
    e[:N] = d
    # y[n]=x[n]+sonum*.5*(z+z^-1)*allpass(g)*z^-N y : tek IIR olarak yazılır
    b = np.array([1., g]); a = np.zeros(N + 3); a[0] = 1; a[1] = g
    c = sonum * np.convolve([.5, .5], [g, 1.]); a[N:N + 3] -= c
    y = lfilter(b, a, e); return y / (np.abs(y).max() + 1e-9)

def gitar_nota(m, sn, kay=0., titre=.0, sus=1.):
    """elektro gitar solo sesi: iki tel katmanı, sıkışmış uzun ses, bükme (kay: yarım ton aşağıdan), titretme"""
    n = int(sn * SR); t = np.arange(n) / SR
    bend = kay * np.exp(-t / .055) * -1.; vib = titre * np.sin(2 * np.pi * 5.4 * np.maximum(0, t - .28)) * np.clip((t - .28) / .5, 0, 1)
    f = hz(m + bend + vib); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.zeros(n)
    for h in range(1, 15):
        if hz(m) * h > 9000: break
        a = np.sin(np.pi * h * .22) / h ** 1.05                       # manyetiğin yeri
        y += a * np.sin(ph * h * (1 + .00004 * h * h) + h * .7) * np.exp(-t * (.35 + .33 * h) / sus)
    p = bant(R.normal(0, 1, min(n, 1500)), 900, 5200) * np.exp(-np.arange(min(n, 1500)) / 260.)
    y[:len(p)] += p * .35                                            # mızrap
    e = np.minimum(1, t / .004) * np.minimum(1, np.maximum(0, (sn - t)) / .06)
    return y * e / 1.3

def amfi(x, kazanc=3., tiz=4200, orta=3.):
    """lambalı amfi + hoparlör kabini; 2x örnekleme ile örtüşme azaltılır"""
    x = yuksek(x, 110); x = tepe(x, 850, .8, orta)
    u = resample_poly(x, 2, 1, axis=0) * kazanc; u = np.tanh(u + .18) - np.tanh(.18); x = resample_poly(u, 1, 2, axis=0)
    x = alcak(x, tiz, 4); x = tepe(x, 2500, 1.1, 3.5); return tepe(yuksek(x, 95), 180, .9, 1.5)

def temiz_gitar(m, sn, v=1.):
    """temiz elektro gitar: gerçek tel modeli, 12 telli his için bir oktav üst tel de hafif duyulur"""
    x = tel(hz(m), sn, .42 + .3 * v, .9972, .16) + .22 * tel(hz(m + 12) * 1.0015, sn, .6, .996, .2)
    n = len(x); x *= np.minimum(1, np.arange(n) / 40.) * np.minimum(1, (n - np.arange(n)) / (.05 * SR)); return x * v
def akustik(m, sn, v=1.):
    x = alcak(tel(hz(m), sn, .55, .9966, .16), 5200, 1) * 1.25; x = x + .5 * bant(x, 90, 240) + .3 * bant(x, 190, 420)
    n = len(x); return x * v * np.minimum(1, np.arange(n) / 90.) * np.minimum(1, (n - np.arange(n)) / (.04 * SR)) * .7

# ---------------------------------------------------------------- bas
def bas(m, sn, v=1.):
    """parmakla çalınan elektro bas"""
    x = tel(hz(m), sn + .05, .30, .9982, .22); n = len(x); t = np.arange(n) / SR
    x = x * .75 + .55 * np.sin(2 * np.pi * hz(m) * t) * np.exp(-t * 1.3)
    x = np.tanh(alcak(x, 1500) * 1.5) / 1.2
    return x * v * np.minimum(1, t / .003) * np.minimum(1, np.maximum(0, sn - t + .04) / .06)

# ---------------------------------------------------------------- analog synth
def testere(f, n, faz=0.):
    f = np.broadcast_to(f, (n,)); dt = f / SR; p = (faz + np.cumsum(dt)) % 1.; y = 2 * p - 1
    a = p < dt; y = y - np.where(a, 2 * p / dt - (p / dt) ** 2 - 1, 0); b = p > 1 - dt; q = (p - 1) / dt
    return y - np.where(b, q * q + 2 * q + 1, 0)
def pad(notalar, sn, v=1., ac=900, parla=1500, atak=.9, birak=1.4):
    """sıcak polifonik yaylı-synth: üç kaymış testere, açılan alçak geçiren filtre"""
    n = int((sn + birak) * SR); t = np.arange(n) / SR; o = np.zeros((n, 2))
    for m in notalar:
        for k, (c, p) in enumerate(((-7, -.8), (0, 0.), (6, .8))):
            f = hz(m + c / 100 + .035 * np.sin(2 * np.pi * (.21 + .07 * k) * t + m)); s = testere(f, n, R.random())
            o += np.stack([s * (1 - p) * .5, s * (1 + p) * .5], 1)
    o /= 3 * max(2, len(notalar)) ** .5
    a, b = alcak(o, ac, 2), alcak(o, ac + parla, 2); w = (np.sin(np.pi * np.clip(t / (sn + birak), 0, 1)) ** 1.)[:, None]
    o = a * (1 - w) + b * w
    return o * v * (np.clip(t / atak, 0, 1) ** 1.3 * np.clip((sn + birak - t) / birak, 0, 1) ** 1.5)[:, None]
def arp(m, sn, v=1., f=2200):
    """kısa, yumuşak analog vuruş (seri devre ritmi)"""
    n = int((sn + .25) * SR); t = np.arange(n) / SR; s = testere(hz(m), n) * .6 + np.sign(np.sin(2 * np.pi * hz(m) * 1.003 * t)) * .25
    a, b = alcak(s, f * 1.6), alcak(s, 420); w = np.exp(-t / .09)
    return (a * w + b * (1 - w)) * np.exp(-t / (.16 + sn * .4)) * np.minimum(1, t / .003) * v * .5
def kursun(m, sn, v=1., kay=None):
    """yumuşak öncü synth (Freedom'da gitarın gölgesi, Wonder'da uzak ses)"""
    n = int((sn + .3) * SR); t = np.arange(n) / SR; k = 0 if kay is None else (kay - m) * np.exp(-t / .05)
    f = hz(m + k + .12 * np.sin(2 * np.pi * 5 * t) * np.clip((t - .3) / .6, 0, 1))
    s = testere(f, n) + testere(f * 1.004, n, .3); return alcak(s, 1500 + 8 * m) * .3 * v * np.minimum(1, t / .05) * np.clip((sn + .3 - t) / .3, 0, 1)

# ---------------------------------------------------------------- davul (1970 tarzı, kuru, yastıklı)
def kik(v=1.):
    t = np.arange(int(.42 * SR)) / SR; f = 47 + 95 * np.exp(-t / .022)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .12) + .28 * bant(R.normal(0, 1, len(t)), 1200, 4200) * np.exp(-t / .006)) * v
def trampet(v=1., firca=False):
    t = np.arange(int(.35 * SR)) / SR; g = R.normal(0, 1, len(t))
    if firca: return bant(g, 1500, 7500) * np.clip(t / .012, 0, 1) * np.exp(-t / .085) * .38 * v
    b = np.sin(2 * np.pi * 186 * t + 2 * np.exp(-t / .01)) * np.exp(-t / .07) + .5 * np.sin(2 * np.pi * 331 * t) * np.exp(-t / .045)
    return (b * .55 + bant(g, 900, 8200) * np.exp(-t / .1) * .42) * v
def zil(v=1., acik=False):
    d = .26 if acik else .035; t = np.arange(int((d * 4 + .02) * SR)) / SR; g = R.normal(0, 1, len(t)) + sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (3170, 4230, 5410, 6350)) * .35
    return yuksek(g, 6800) * np.exp(-t / d) * .16 * v
def crash(v=1.):
    t = np.arange(int(3.2 * SR)) / SR; g = R.normal(0, 1, (len(t), 2)); return (yuksek(g, 3800) * (np.exp(-t / .9) * np.clip(t / .004, 0, 1))[:, None] * .13) * v
def tom(m, v=1.):
    t = np.arange(int(.6 * SR)) / SR; f = hz(m) * (1 + .5 * np.exp(-t / .03)); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .19) + .1 * bant(R.normal(0, 1, len(t)), 500, 3000) * np.exp(-t / .02)) * v
def def_(v=1.):
    t = np.arange(int(.16 * SR)) / SR; return (bant(R.normal(0, 1, len(t)), 5000, 12000) * np.clip(t / .008, 0, 1) * np.exp(-t / .035)) * .22 * v
def yumak(v=1.):
    """yumuşak tokmak, uzaktan büyük davul"""
    t = np.arange(int(1.6 * SR)) / SR; f = 58 + 22 * np.exp(-t / .05); return alcak(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .42) + .3 * alcak(R.normal(0, 1, len(t)), 300) * np.exp(-t / .1), 500) * v

# ---------------------------------------------------------------- etki
def koro(x, derin=.0022, hiz=.55, karis=.45):
    n = len(x); t = np.arange(n); o = x.copy() * (1 - karis * .4)
    for c, fz in ((0, 0.), (1, np.pi / 2)):
        g = (.012 + derin * np.sin(2 * np.pi * hiz * t / SR + fz)) * SR; p = np.clip(t - g, 0, n - 2); i = p.astype(np.int64); f = p - i
        o[:, c] += (x[i, c] * (1 - f) + x[i + 1, c] * f) * karis
    return o
def eko(x, sure, geri=.36, karis=.25, tekrar=5, tiz=3000):
    """bant ekosu: her tekrar daha koyu, sağ/sol yer değiştirir"""
    o = x.copy(); d = x
    for k in range(1, tekrar + 1):
        d = alcak(d, tiz)[:, ::-1] * (geri if k > 1 else 1.); g = int(sure * SR); d = np.concatenate([np.zeros((g, 2)), d[:-g]]); o += d * karis
    return o
_ir = {}
def oda(x, sn=2.2, karis=.25, tiz=4200, on=.02):
    k = (sn, tiz, on)
    if k not in _ir:
        r = np.random.default_rng(57); n = int(sn * SR); t = np.arange(n) / SR; h = r.normal(0, 1, (n, 2)) * np.exp(-6.9 * t / sn)[:, None]; h = yuksek(alcak(h, tiz, 1), 170); g = int(on * SR); h = np.concatenate([np.zeros((g, 2)), h])[:n]; _ir[k] = h / np.sqrt((h ** 2).sum(0))
    return x * (1 - karis * .35) + fftconvolve(x, _ir[k], axes=0)[:len(x)] * karis
