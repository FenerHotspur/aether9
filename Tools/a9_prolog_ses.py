# AETHER9 açılış filmi: anlatıcı (9 cümle öbeği) ve özgün müzik/ses tasarımı.
#   Anlatıcı: Kokoro-82M (Apache-2.0) ile yerelde üretildi; iki hazır sesin stil karışımı (0.5 bm_lewis + 0.5 am_onyx).
#   Gerçek bir kişinin taklidi değildir. Ölçülen temel frekans ~90 Hz (bariton).
#   Müzik: tamamı burada sentezlenir (analog dalga, yaylı benzeri testere yığınları, mekanik darbe, parazit); örnek kayıt yok.
# Kullanım: python a9_prolog_ses.py <kokoro.onnx> <voices.bin> <çıktı>   -> SW_A9_PR_N01..N13.wav, SW_A9_PR_Muzik.wav, zaman.json
import sys, os, json
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, resample_poly
OUT = sys.argv[3]; os.makedirs(OUT, exist_ok=True); SR = 48000; rng = np.random.default_rng(1969)
# (perde, başlangıç sn, metin, perde altı yazı)
N = [(1, 9.0, "In nineteen fifty seven, humanity looked up.", "In 1957, humanity looked up..."),
     (1, 13.6, "For the first time, the silence above our world was broken.", "For the first time, the silence above our world was broken."),
     (2, 22.6, "Nations became rivals.", "Nations became rivals."),
     (2, 25.6, "Science became strategy.", "Science became strategy."),
     (2, 28.8, "And the heavens became the next frontier.", "And the heavens became the next frontier."),
     (3, 37.6, "Every calculation carried a consequence.", "Every calculation carried a consequence."),
     (3, 41.6, "Every launch carried a risk.", "Every launch carried a risk."),
     (3, 45.0, "Every astronaut carried the weight of a world watching.", "Every astronaut carried the weight of a world watching."),
     (4, 55.0, "We learned to navigate the darkness.", "We learned to navigate the darkness."),
     (4, 58.8, "To trust machines, instruments, ... and one another.", "To trust machines, instruments... and one another."),
     (5, 70.4, "The Moon was no longer a distant light in the sky.", "The Moon was no longer a distant light in the sky."),
     (5, 74.8, "It was a place. ... A destination. ... A responsibility.", "It was a place. A destination. A responsibility."),
     (5, 85.0, "But reaching the Moon, ... was only the beginning.", "But reaching the Moon... was only the beginning.")]
PERDE = [0.0, 19.6, 34.6, 51.6, 66.6]; BASLIK = 91.6; SON = 99.0
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, "lowpass", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "highpass", fs=SR, output="sos"), x)
def oda(sn, f, tohum):
    r = np.random.default_rng(tohum); n = int(sn * SR); t = np.arange(n) / SR
    return np.stack([lp(r.standard_normal(n), f) * np.exp(-t * 6.9 / sn) * np.minimum(t / .012, 1) for _ in range(2)], 1)
def rev(x, ir, k):
    y = np.stack([fftconvolve(x[:, c], ir[:, c]) for c in range(2)], 1); return y / np.sqrt((ir ** 2).sum(0).mean()) * k
Z = []
from kokoro_onnx import Kokoro
K = Kokoro(sys.argv[1], sys.argv[2]); ses = K.get_voice_style("bm_lewis") * .5 + K.get_voice_style("am_onyx") * .5
ir = oda(1.1, 3200, 5)
for i, (p, t0, metin, yazi) in enumerate(N):
    par = []
    for j, q in enumerate(metin.split("...")):
        s, sr = K.create(q.strip(" ,") + ("," if j == 0 and "Moon," in q or "instruments," in q else ""), voice=ses, speed=.80 if p in (1, 5) else .84, lang="en-us")
        a = np.where(np.abs(s) > .012)[0]; s = s[max(a[0] - 500, 0):a[-1] + 1800]
        if j: par.append(np.zeros(int(sr * (.62 if p != 5 else (1.05 if i == 12 else .85)))))
        par.append(s)
    s = resample_poly(np.concatenate(par).astype(float), 2, 1); s /= np.abs(s).max()
    s = hp(s, 55); s = s + .45 * lp(s, 190) + .10 * hp(s, 4200); s = np.tanh(1.5 * s) / np.tanh(1.5)
    env = np.sqrt(lp(s * s, 12).clip(1e-9)); s *= np.clip((.16 / (env + .02)) ** .35, .5, 1.7)            # hafif sıkıştırma
    s = lp(s, 11000); g = int(.02 * SR); s[:g] *= np.linspace(0, 1, g); s[-g * 4:] *= np.linspace(1, 0, g * 4)
    st = np.stack([s, s], 1); y = np.zeros((len(s) + int(.9 * SR), 2)); y[:len(s)] = st; w = rev(st, ir, .05); y += w[:len(y)] if len(w) >= len(y) else np.pad(w, ((0, len(y) - len(w)), (0, 0)))
    y *= .80 / np.abs(y).max(); sf.write(os.path.join(OUT, "SW_A9_PR_N%02d.wav" % (i + 1)), y, SR, subtype="PCM_16")
    Z.append(dict(n=i + 1, perde=p, bas=t0, son=round(t0 + len(s) / SR, 2), yazi=yazi))
# ------------------------------------------------------------------ müzik
L = int((SON + 3) * SR); T = np.arange(L) / SR; mix = np.zeros((L, 2)); uzak = np.zeros((L, 2))
def zarf(t0, t1, gir, cik): return np.clip((T - t0) / gir, 0, 1) ** 1.5 * np.clip((t1 - T) / cik, 0, 1) ** 1.5
def ekle(x, k=1., pan=0., r=.0):
    a = (pan + 1) * np.pi / 4; s = np.stack([x * np.cos(a), x * np.sin(a)], 1) * k; mix[:] += s; uzak[:] += s * r
def testere(f, det=0.): ph = np.cumsum(f * (1 + det) * np.ones(L)) / SR + rng.random(); return 2 * (ph % 1) - 1
def ped(notalar, t0, t1, kes, gir=4., cik=4., k=.05, r=.8):
    e = zarf(t0, t1, gir, cik); i0, i1 = max(int(t0 * SR), 0), min(int(t1 * SR), L)
    for f in notalar:
        for d, pan in ((-.0032, -.6), (.0008, .1), (.0037, .6)):
            v = testere(f, d + .0006 * np.sin(2 * np.pi * (.11 + rng.random() * .1) * T))[i0:i1]; x = np.zeros(L); x[i0:i1] = lp(v, kes, 4); ekle(x * e, k / len(notalar), pan, r)
def dip(f, t0, t1, k, gir=3., cik=3.):
    ekle((np.sin(2 * np.pi * f * T) + .35 * np.sin(4 * np.pi * f * T + .4)) * zarf(t0, t1, gir, cik) * (1 + .12 * np.sin(2 * np.pi * .13 * T)), k, 0, .15)
def olay(x, t, k, pan=0., r=.3):
    i = int(t * SR); x = x[:max(L - i, 0)]; y = np.zeros(L); y[i:i + len(x)] = x; ekle(y, k, pan, r)
def vur(f=48, sn=2.4): t = np.arange(int(sn * SR)) / SR; return np.sin(2 * np.pi * (f * t + 14 * (1 - np.exp(-t * 16)) / 16)) * np.exp(-t * 3.0 / sn * 1.6) * np.minimum(t / .004, 1)
def tik(): t = np.arange(int(.07 * SR)) / SR; return bp(rng.standard_normal(len(t)), 1700, 5200) * np.exp(-t * 95) + .5 * np.sin(2 * np.pi * 240 * t) * np.exp(-t * 70)
def role(): t = np.arange(int(.12 * SR)) / SR; return bp(rng.standard_normal(len(t)), 600, 3000) * np.exp(-t * 60)
def can(f, sn=5.): t = np.arange(int(sn * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for m, a, d in ((1, 1, .8), (2.01, .35, 1.4), (3.02, .14, 2.4), (5.4, .05, 5))) * np.minimum(t / .006, 1)
# I  karanlık: uzak parazit, ilk uydu sinyali (iki ton, kurgusal ritim), D minör boşluk
par = bp(rng.standard_normal(L), 500, 2600) * (.5 + .5 * lp(rng.standard_normal(L), 1.2) / .008).clip(.1, 1.6)
ekle(par * zarf(.4, 21, 3, 5), .010, -.3, .4)
for t in np.arange(2.2, 18.6, 1.2):
    n = int(.30 * SR); tt = np.arange(n) / SR; b = np.sin(2 * np.pi * 1005 * tt) * np.minimum(1, np.minimum(tt, .3 - tt) / .01); b = bp(b + .25 * rng.standard_normal(n), 700, 1700)
    olay(b, t, .034 * min((t - 1) / 7, 1) * (1 if t < 16 else .5), .25 * np.sin(t), 1.2)
dip(36.71, 1.5, 21, .10, 6, 4); ped((73.42, 110.0, 146.8), 6, 22, 420, 7, 4, .06)
for t, f in ((8.7, 587.3), (13.4, 440.0), (17.6, 349.2)): olay(can(f), t, .022, .3, 1.5)
# II yarış: mekanik saat ve röleler, yükselen beşliler; kalkışın uzak gürlemesi
dip(43.65, 19.6, 36, .10); ped((87.31, 130.8, 174.6), 19, 29, 620, 2.5, 3, .062); ped((98.0, 146.8, 220.0, 293.7), 27, 36.5, 900, 3, 2.5, .070)
for q, t in enumerate(np.arange(20.2, 34.4, .5)):
    olay(tik(), t, .055 * min((t - 19.6) / 5, 1), .55 if q % 2 else -.55, .25)
    if q % 4 == 0: olay(vur(52, .9), t, .10 * min((t - 19.6) / 6, 1), 0, .2)
for t in (21.1, 23.7, 24.0, 27.3, 30.2): olay(role(), t, .09, rng.uniform(-.7, .7), .4)
gur = lp(rng.standard_normal(L), 95, 4) * 9 + bp(rng.standard_normal(L), 90, 520) * .7 * (.7 + .3 * np.abs(lp(rng.standard_normal(L), 14)) / .02).clip(.4, 1.8)
ekle(gur * zarf(28.6, 36.2, 2.6, 2.2), .050, 0, .5)
# III bedel: ateşleme, alçak uyarı, kalp vuruşu gibi seyrek darbe
dip(34.65, 34.6, 53, .13, 1.2, 4); ekle(gur * (zarf(34.4, 42.5, .5, 4.5)), .085, 0, .4)
ped((69.3, 103.8, 164.8), 35, 47, 560, 3, 4, .062); ped((61.74, 92.5, 146.8, 185.0), 44, 53.5, 700, 3.5, 3, .066)
for t in np.arange(36.2, 50.8, 1.55): olay(vur(44, 1.2), t, .15, 0, .2); olay(vur(40, 1.0), t + .30, .085, 0, .2)
n = int(.5 * SR); tt = np.arange(n) / SR; ut = lp(np.sign(np.sin(2 * np.pi * 415 * tt)), 1500) * np.minimum(1, np.minimum(tt, .5 - tt) / .01)
for t in (46.2, 47.6, 49.0): olay(ut, t, .010, .5, 1.6)
# IV bilinmeyen: neredeyse sessizlik; nefes gibi uğultu, tek çan, uzak telsiz tonu
dip(36.71, 51.8, 68, .075, 3, 4); ped((146.8, 220.0), 53, 67.5, 380, 5, 5, .030, 1.2)
ug = bp(rng.standard_normal(L), 120, 420) * (.6 + .4 * np.sin(2 * np.pi * T / 4.3)); ekle(ug * zarf(52, 68, 3, 3), .022, 0, .3)
for t, f in ((53.2, 440.0), (57.6, 523.3), (62.6, 587.3), (65.2, 659.3)): olay(can(f, 6), t, .026, rng.uniform(-.4, .4), 1.8)
for t, f in ((56.6, 2525), (63.4, 2475)): n = int(.25 * SR); tt = np.arange(n) / SR; olay(np.sin(2 * np.pi * f * tt) * np.minimum(1, np.minimum(tt, .25 - tt) / .008), t, .007, .4, 1.)
for t in (59.4, 59.75, 60.3, 60.62): olay(tik(), t, .040, -.2, .3)
# V sınır: geniş yaylı yığını D majöre açılır, 88. saniyede kesilir; başlıkta tek vuruş ve uzun kuyruk
dip(36.71, 66.4, 88.6, .12, 3, 1.4); ped((73.42, 110.0, 146.8, 220.0), 66, 78.5, 760, 4, 3.5, .078)
ped((61.74, 123.5, 185.0, 293.7), 75, 83.5, 1000, 3.5, 3, .082); ped((55.0, 110.0, 164.8, 277.2, 329.6), 80.5, 89.2, 1250, 3.5, 1.6, .088)
for t, f in ((70.2, 587.3), (76.2, 740.0), (81.4, 880.0)): olay(can(f, 6), t, .024, rng.uniform(-.4, .4), 1.8)
olay(vur(36.7, 5.5), BASLIK, .34, 0, .5); ped((73.42, 110.0, 146.8, 185.0, 293.7), BASLIK - .05, SON + 2.6, 1150, .35, 6.5, .110)
dip(36.71, BASLIK, SON + 2.6, .13, .15, 6)
for f, d in ((587.3, 0), (880.0, .05)): olay(can(f, 7), BASLIK + d, .030, 0, 1.8)
mix += rev(uzak, oda(4.2, 2400, 11), .55)[:L]
# anlatıcının altında müzik çekilir
duck = np.ones(L)
for z in Z: duck *= 1 - .42 * zarf(z["bas"] - .35, z["son"] + .6, .35, .6)
mix *= duck[:, None]; mix = np.tanh(mix * 1.7) ; mix *= .72 / np.abs(mix).max()
mix[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))[:, None]
sf.write(os.path.join(OUT, "SW_A9_PR_Muzik.wav"), mix, SR, subtype="PCM_16")
json.dump(dict(perde=PERDE, baslik=BASLIK, son=SON, satir=Z), open(os.path.join(OUT, "zaman.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for z in Z: print(z)
