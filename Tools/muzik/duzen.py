# Ortak düzen yardımcıları: akor dizilişi, kök (stem) kaydı, dikişsiz döngü, son karışım.
import os, sys, subprocess, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'radyo'))
from calgi import *
from beste import ak, ses, m
import ornek
KOK = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')) + '/Kaynak_Varliklar/08_Ses/Dunya_Muzigi/'

class Duzen:
    """zamanı vuruşla yazılan parça; her kök ayrı kanal, sonda aynı uzunlukta döngü olarak yazılır"""
    def __init__(s, bpm, olcu, kokler, vur=4, tohum=7):
        s.v = 60. / bpm; s.vur = vur; s.sn = olcu * vur * s.v; s.k = {a: Kanal(s.sn + 9) for a in kokler}; s.orn = {}; s.r = np.random.default_rng(tohum); s.bpm = bpm
    def t(s, vurus, oyna=.006): return max(0., vurus * s.v + s.r.normal(0, oyna))
    def koy(s, kok, x, vurus, v=1., pan=0., oyna=.006): s.k[kok].ekle(x, s.t(vurus, oyna), v, pan)
    def o(s, kok, ad, k, vurus, uz, v=.5, pan=0., at=None):
        """VSCO örneğiyle nota (kök başına bir örnek kanalı)"""
        if kok not in s.orn: s.orn[kok] = ornek.Parca(s.sn + 1)
        s.orn[kok].nota(ad, k, s.t(vurus, .010), uz * s.v, v * (1 + s.r.normal(0, .05)), pan, at)
    def yaz(s, metin, bas=0.):
        """'A4:.5 D5:1 | -:1' -> (vuruş, midi, uzunluk)"""
        t = bas; o = []
        for w in metin.split():
            if w == '|': continue
            a, u = w.split(':'); u = float(u)
            if a != '-': o.append((t, m(a), u))
            t += u
        return o
    def akor(s, metin, bas=0.):
        t = bas; o = []
        for w in metin.split():
            if w == '|': continue
            a, u = w.split(':'); u = float(u); pc, b = ak(a); o.append((t, u, pc, b)); t += u
        return o
    def yayli(s, kok, akorlar, v=.3, lo=52, hi=76, n=4, bas=True, at=.5):
        once = None; N = ['vc', 'vla', 'vln', 'vln']; P = [.35, .12, -.25, -.45]
        for t, u, pc, b in akorlar:
            for g in range(9):
                try: once = ses(pc, once, lo - g, hi, n); break
                except TypeError: pass
            for i, k in enumerate(once): s.o(kok, 'vla' if N[i] == 'vln' and k < 55 else N[i], k, t, u * 1.03, v, P[i], at)
            if bas: s.o(kok, 'vc', b + 36, t, u * 1.03, v, .35, at)
    def govde(s, kok):
        b = s.k[kok].b
        if kok in s.orn: x = s.orn[kok].b; n = min(len(x), len(b)); b = b.copy(); b[:n] += x[:n]
        return b
    def dongu(s, x):
        """kuyruk başa katlanır: dikiş duyulmaz"""
        n = int(round(s.sn * SR)); y = x[:n].copy(); k = x[n:2 * n]; y[:len(k)] += k; return y

def rms(x):
    e = (x ** 2).mean(1); n = SR // 2; e = e[:len(e) // n * n].reshape(-1, n).mean(1); e = e[e > e.max() * .02]; return 10 * np.log10(e.mean() + 1e-12)
def seviye(x, db): return x * 10 ** ((db - rms(x)) / 20)
def sikistir(x, esik=-18., oran=2.2, atak=.02, birak=.22):
    h = 64; e = np.abs(x).max(1); e = e[:len(e) // h * h].reshape(-1, h).max(1); a, b = np.exp(-h / SR / atak), np.exp(-h / SR / birak); g = np.empty(len(e)); q = 0.
    for i, w in enumerate(e): q = a * q + (1 - a) * w if w > q else b * q + (1 - b) * w; g[i] = q
    d = 20 * np.log10(g + 1e-9); k = -np.maximum(0, d - esik) * (1 - 1 / oran); k = np.interp(np.arange(len(x)), np.arange(len(k)) * h, k); return x * 10 ** (k / 20)[:, None]
def sinirla(x, tavan=.84):
    n = 220; p = np.abs(x).max(1); from scipy.ndimage import maximum_filter1d, uniform_filter1d
    g = np.minimum(1, tavan / np.maximum(maximum_filter1d(p, 2 * n + 1), 1e-9)); return x * uniform_filter1d(g, n)[:, None]
def yazdir(x, yol, q=5):
    os.makedirs(os.path.dirname(yol), exist_ok=True); son = ['-c:a', 'pcm_s16le'] if yol.endswith('.wav') else ['-c:a', 'libmp3lame', '-b:a', '256k'] if yol.endswith('.mp3') else ['-c:a', 'libvorbis', '-q:a', str(q)]
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-'] + son + [yol], input=np.clip(x, -1, 1).astype('<f4').tobytes(), check=True)
def lufs(yol):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', yol, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[-1]
    import re; return {k: float(re.search(d, o)[1]) for k, d in dict(I=r'I:\s+(-?[\d.]+)', LRA=r'LRA:\s+(-?[\d.]+)', tepe=r'Peak:\s+(-?[\d.]+)').items()}
