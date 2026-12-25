# TARİHÎ YERLER: "The Year We Looked Up". Özgün beste. Caz valsi, 3/4, 132 vuruş, Re majör, 64 ölçü (1:27), dikişsiz döngü, 4 kök.
# 1960'lar rengi: vibrafon, fırça davul, kontrbas, duvar piyanosu, uzak korno, hafif bant dalgalanması. Aynı dört nota (LA-RE-Mİ-FA#) vals olur.
#   python3 Tools/muzik/altmislar.py
import sys; from duzen import *
D = Duzen(132, 64, ['VIBRAFON', 'ODA', 'BAS', 'RENK'], vur=3, tohum=69)
A = "Dmaj9:3 Bm7:3 Em7:3 A7sus:3 F#m7:3 Bm7:3 Gmaj7:3 A7:3 Dmaj9:3 Am7:3 Gmaj7:3 Gm6:3 F#m7:3 Bm7:3 Em7:3 A7:3"
B = "Gmaj7:3 A6:3 F#m7:3 Bm7:3 Em7:3 A7:3 Dmaj7:3 D7:3 Gmaj7:3 Gm6:3 F#m7:3 Bm7:3 Em7:3 Em7:3 A7sus:3 A7:3"
C = A[:A.rindex("Em7:3 A7:3")] + "Em7/A:3 Dmaj9:3"
AK = D.akor(A + ' ' + A[:A.rindex("Em7:3 A7:3")] + "A7sus:3 Dmaj9:3" + ' ' + B + ' ' + C); assert AK[-1][0] + 3 == 192, AK[-1]
def vibra(k, sn, v):
    """vibrafon: ana ses, dört kat üstü ve kısa çelik tıkı; motorun döndürdüğü kapaklar sesi dalgalandırır"""
    n = int((sn + 1.6) * SR); t = np.arange(n) / SR; f = hz(k)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / 1.5) + .22 * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-t / .35) + .05 * np.sin(2 * np.pi * f * 9.9 * t) * np.exp(-t / .05)
    x += .05 * bant(R.normal(0, 1, n), 1200, 4000) * np.exp(-t / .006); g = .80 + .20 * np.sin(2 * np.pi * 4.6 * t + 1.2)
    return x * g * v * .5 * np.minimum(1, t / .002) * np.clip((sn + 1.4 - t) / 1.4, 0, 1)
def kontrbas(k, sn, v): 
    x = tel(hz(k), sn + .1, .22, .9965, .28); n = len(x); t = np.arange(n) / SR; x = alcak(x, 900) + .5 * np.sin(2 * np.pi * hz(k) * t) * np.exp(-t / .45) + .05 * bant(R.normal(0, 1, n), 700, 2200) * np.exp(-t / .012)
    return x * v * np.minimum(1, t / .004) * np.minimum(1, np.maximum(0, sn + .08 - t) / .08)
sal = lambda q: q + (.10 if abs(q % 1 - .5) < .01 else 0)                 # sallantılı sekizlik
o = None
for i, (t, u, pc, b) in enumerate(AK):
    for g in range(9):
        try: o = ses(pc, o, 54 - g, 71, 4); break
        except TypeError: pass
    q = i // 16; r = b + 24; r += 12 if r < 28 else 0; ns = AK[(i + 1) % 64][3] + 24; ns += 12 if ns < 28 else 0
    besli = r + 7 if (b + 7) % 12 in pc else r + 5
    P = ((0, 2.6, r, 1.),) if i % 4 == 3 and q in (0,) else ((0, 1.8, r, 1.), (2, .8, besli, .7)) if i % 2 == 0 else ((0, .9, r, .95), (1, .9, besli, .7), (2, .8, ns + (1 if ns < r else -1), .7))
    for h, l, k, v in P: D.koy('BAS', kontrbas(k, l * D.v, v), t + h, .8, -.12)
    for h, v in (((1, .30), (2, .22)) if i % 2 == 0 else ((1.5, .30),)):       # piyano: iki ve üçe hafif akor
        for j, k in enumerate(o): D.o('ODA', 'pno', k, t + sal(h) + .01 * j, .8 if i % 2 == 0 else 1.4, v * (1.15 if q == 2 else 1.), .30)
    for h, v, k in ((0, .20, 0), (1, .55, 1), (sal(1.5), .22, 1), (2, .42, 1)):      # fırça
        D.koy('ODA', trampet(1, True), t + h, v * .8, -.25, .004)
    for h, v in ((0, .7), (1, .42), (sal(1.5), .3), (2, .5)):
        if i >= 8: D.koy('ODA', zil(1, h == 0), t + h, v * .34, .4, .004)
    if i % 2 == 0: D.koy('ODA', kik(.5), t, .28, 0)
    if q >= 1: D.koy('RENK', pad(o, 3 * D.v, 1, 480, 500 + 500 * (q == 2), .25, .7), t, .22, 0, 0)
M1 = "A4:1 D5:1 E5:1 | F#5:3 | G5:1.5 F#5:.5 E5:1 | D5:2 B4:1 | A4:1 C#5:1 E5:1 | D5:2 F#5:1 | B5:2 A5:1 | G5:3 | A4:1 D5:1 E5:1 | G5:2 E5:1 | D5:1.5 E5:.5 F#5:1 | Bb5:2 G5:1 | A5:3 | F#5:1 D5:1 B4:1 | "
M2 = "D5:2 B5:1 | C#6:2 A5:1 | A5:1 C#6:1 E6:1 | D6:3 | B5:1.5 A5:.5 G5:1 | E5:2 G5:1 | F#5:3 | F#5:1 A5:1 C6:1 | B5:2 D6:1 | Bb5:2 D6:1 | C#6:1.5 B5:.5 A5:1 | F#5:3 | G5:1 B5:1 D6:1 | G5:1 F#5:1 E5:1 | D5:3 | C#5:2 E5:1"
def caz(y, bas, v=.62, cift=0):
    for t, k, u in D.yaz(y, bas):
        t = bas + sal(t - bas); D.koy('VIBRAFON', vibra(k, u * D.v, v * (1 if u > 1 else .85)), t, .8, -.15, .010)
        if cift and u >= 2: D.koy('VIBRAFON', vibra(k - cift, u * D.v, v * .45), t + .02, .8, .2, .010)
caz(M1 + "G4:1 B4:1 D5:1 | C#5:3", 0); caz(M1 + "E5:1.5 C#5:.5 E5:1 | D5:3", 48, .66, 9); caz(M2, 96, .7, 0); caz(M1 + "B4:1 D5:1 E5:1 | F#5:3", 144, .6, 9)
for t, k, u in D.yaz("D4:6 | E4:3 C#4:3 | C#4:6 | B3:6 | A3:6 | G3:3 Bb3:3 | C#4:3 D4:3 | E4:6", 48): D.o('RENK', 'hn', k, t, u * .98, .24, .3, .15)
for t, k, u in D.yaz("G4:3 E4:3 | A4:3 F#4:3 | G4:3 E4:3 | F#4:6 | G4:6 | A4:3 F#4:3 | E4:6 | D4:3 E4:3", 96): D.o('RENK', 'hn', k, t, u * .98, .34, .3, .12)
for t, k, u in D.yaz("D5:6 | E5:3 D5:3 | G5:6 | A5:3 C6:3 | B5:3 Bb5:3 | A5:6 | G5:6 | F#5:3 E5:3", 96): D.o('RENK', 'fl', k, t, u, .28, -.35)
X = dict(VIBRAFON=oda(D.govde('VIBRAFON'), 1.8, .26, 5200), ODA=oda(D.govde('ODA'), 1.1, .18, 5000, .01), BAS=oda(D.govde('BAS'), .9, .08, 3000, .01), RENK=oda(D.govde('RENK'), 2.2, .32, 4200, .025)); SV = dict(VIBRAFON=-22, ODA=-25.5, BAS=-23.5, RENK=-26)
def bant_(x):
    """makaralı bant: çok hafif dalgalanma ve üst ses kaybı"""
    n = len(x); t = np.arange(n) / SR; k = np.clip(np.arange(n) + SR * (.00022 * np.sin(2 * np.pi * .8 * t) + .00004 * np.sin(2 * np.pi * 6.3 * t)), 0, n - 2); i = k.astype(np.int64); f = (k - i)[:, None]; return alcak(x[i] * (1 - f) + x[i + 1] * f, 9500, 1)
X = {a: bant_(x) for a, x in X.items()}; Z = {a: seviye(D.dongu(x), SV[a]) for a, x in X.items()}; np.savez('/tmp/altmislar.npz', **{a: x.astype('f4') for a, x in Z.items()})
n = int(D.sn * SR); ham = sum(X[a] * 10 ** ((SV[a] - rms(D.dongu(X[a]))) / 20) for a in X)[:n + int(5 * SR)]
ham = tepe(yuksek(ham, 38), 7500, .5, 2.5); ham = sinirla(sikistir(ham, -16, 1.5) * 1.5); ham[-SR * 3:] *= np.linspace(1, 0, SR * 3)[:, None]
Y = '/mnt/user-data/outputs/goster/Aether9_1960lar_v1.mp3'; yazdir(ham, Y); print('süre %.1f' % D.sn, lufs(Y), 'tepe %.2f' % np.abs(sum(Z.values())).max())
