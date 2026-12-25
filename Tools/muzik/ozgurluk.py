# TEMA A - ÖZGÜRLÜK (Freedom): "New Page". Özgün beste. Re majör, 104 vuruş, 48 ölçü, dikişsiz döngü, 5 kök.
# Çekirdek motif LA-RE-Mİ-FA# (dörtlü sıçrama + iki adım): üç kalıcı tema da bu hücreden doğar.
#   python3 Tools/muzik/ozgurluk.py            -> kökler (oyun) + dinleme karışımı
import sys, time; from duzen import *
T0 = time.time(); D = Duzen(104, 48, ['TEL', 'RITIM', 'BAS', 'GITAR', 'GENIS'])
A = "Dadd9:4 A/C#:4 Bm7:4 Gmaj7:4 Dadd9/F#:4 G6:4 Asus4:4 A:4"; A2 = "Dadd9:4 A/C#:4 Bm7:4 Gmaj7:4 Dadd9/F#:4 G6:4 Asus4:2 A:2 D:4"
B = "Gmaj7:4 A:4 F#m7:4 Bm7:4 Gmaj7:4 D/F#:4 Cadd9:4 Asus4:4"; K = "Dadd9:4 Gmaj7/D:4 Dadd9:4 Gmaj7/D:4"; S = "Bm7:4 Gmaj7:4 Em7:4 Asus4:4"
# ölçü:   0 K | 4 A(giriş, melodisiz yarım) ...
YER = [(0, K), (4, A), (12, A2), (20, B), (28, S), (32, A), (40, "Dadd9:4 A/C#:4 Bm7:4 Gmaj7:4 Em7:4 Asus4:2 A:2 Dadd9:4 Gmaj7/D:4")]
AK = [q for b, y in YER for q in D.akor(y, b * 4)]; assert AK[-1][0] + AK[-1][1] == 192
bolum = lambda t: next(i for i in range(len(YER) - 1, -1, -1) if t >= YER[i][0] * 4)
guc = {0: .50, 1: .66, 2: .86, 3: 1.0, 4: .50, 5: 1.0, 6: .78}

# ---- TEL: akustik gitar parmakla, temiz elektro karşı çizgi
once = None; des = [0, 2, 3, 4, 1, 3, 4, 2]
for t, u, pc, b in AK:
    once = ses(pc, once, 50, 71, 5); bk = b + 36; bk += 12 if bk < 40 else 0
    for i in range(int(u * 2)):
        k = once[des[i % 8]]; g = guc[bolum(t)] * (1.1 if i % 4 == 0 else .82)
        D.koy('TEL', akustik(k, 1.7, 1.), t + i / 2, .5 * g, -.42)
        if i % 4 == 0: D.koy('TEL', akustik(bk if i % 8 == 0 else bk + 7 if (bk + 7) % 12 in pc else bk + 12, 1.9), t + i / 2, .55 * g, -.30)
    if bolum(t) in (2, 3, 5):                                  # tıngırtı: sağda, seyrek, vuruş arasında
        for h, w in ((1.5, .8), (2.5, .55), (3.5, .9)):
            if h < u:
                for j, k in enumerate(once[1:]): D.koy('TEL', temiz_gitar(k + 12 if k < 60 else k, .9, .7), t + h + j * .018, .2 * w, .5, .002)
    if bolum(t) in (0, 1, 4) and u >= 4:                      # üst sesli armonikler: ışık parıltısı
        D.koy('TEL', temiz_gitar(once[-1] + 12, 2.6, .5), t + 3, .16, .45)

# ---- RITIM: tekerlek gibi dönen shaker, yumuşak davul, dolgu
for o in range(48):
    b = bolum(o * 4); t = o * 4
    for i in range(16):
        w = (1., .45, .72, .5)[i % 4] * (.55 if b in (0, 4) else .8)
        if not (b == 0 and o < 1): D.koy('RITIM', def_(1), t + i / 4 + (.02 if i % 2 else 0), .55 * w, .28, .003)
    if b == 1 and o >= 6:
        for h in (0, 2.5): D.koy('RITIM', kik(.8), t + h, .55)
        for h in (1, 3): D.koy('RITIM', trampet(1, True), t + h, .55, -.1)
    if b in (2, 3, 5, 6) and o < 46:
        son = o in (19, 27, 39)
        for h, w in ((0, 1.), (1.5, .5), (2.5, .85)) if o % 2 == 0 else ((0, 1.), (2, .7), (2.75, .5)): D.koy('RITIM', kik(w), t + h, .82)
        for h in (1, 3):
            if not (son and h == 3): D.koy('RITIM', trampet(1.), t + h, .55 if b in (3, 5) else .42, -.06)
        for i in range(8): D.koy('RITIM', zil(1, i == 7 and o % 2 == 1), t + i / 2, (.8, .45)[i % 2] * .7, .35, .003)
        if son:
            for i, k in enumerate((50, 50, 45, 45, 41)): D.koy('RITIM', tom(k, .8), t + 2.75 + i * .25, .55 + .06 * i, (-.35, -.35, 0, 0, .4)[i], .002)
        if o in (20, 32): D.koy('RITIM', crash(1), t, .75, 0)
    if o == 31:
        for i in range(8): D.koy('RITIM', trampet(1, True), t + 2 + i / 4, .25 + .05 * i, 0, .002)

# ---- BAS: elektro bas + analog pad + çok hafif seri ritim
for t, u, pc, b in AK:
    q = bolum(t); r = b + 24; r += 12 if r < 28 else 0
    if q in (0,) and t < 8: pass
    elif q in (0, 4): D.koy('BAS', bas(r, u * D.v * .95), t, .5)
    else:
        P = ((0, 1.4, 0), (1.5, .45, 0), (2, .9, 12), (3, .45, 7), (3.5, .45, 0)) if u == 4 else ((0, .9, 0), (1, .45, 12), (1.5, .45, 0))
        for h, l, i in P:
            z = r + i if (r + i) % 12 in pc or i != 7 else r + 12
            D.koy('BAS', bas(z, l * D.v, 1. if h == 0 else .8), t + h, .62 * guc[q])
c = None
for t, u, pc, b in AK:
    c = ses(pc, c, 55, 74, 4); q = bolum(t); D.koy('BAS', pad(c, u * D.v, 1, 700, 900 + 900 * guc[q], .35, 1.1), t, .24 + .12 * guc[q], 0, 0)
    if q in (1, 2, 3, 5):
        for i in range(int(u * 4)):
            if (i * 3) % 8 < 3: D.koy('BAS', arp(c[(i * 3) % 4] + 12, .1), t + i / 4, .11 * guc[q], .6 * (-1) ** i, .001)

# ---- GITAR: melodi (hatırlanan çizgi) + ikinci ses
A_ = "A4:.5 D5:.5 E5:1 F#5:2 | E5:.5 D5:.5 E5:1 A4:2 | B4:.5 D5:.5 E5:1 F#5:1 A5:1 | G5:1.5 F#5:.5 D5:2 | A4:.5 D5:.5 E5:1 F#5:1.5 G5:.5 | B5:2 A5:1 G5:1 | A5:1 E5:3 | -:1 "
A1 = A_ + "E5:.5 F#5:.5 G5:1 E5:1"; Ab = A_[:A_.index("| A5:1 E5:3")] + "| F#5:1 E5:1 D5:1 C#5:1 | D5:4"
B_ = "B5:2 A5:1 F#5:1 | A5:1.5 E5:.5 E5:2 | A5:1 B5:.5 C#6:.5 A5:1 F#5:1 | D6:2.5 C#6:.5 B5:1 | D6:1 B5:1 A5:1 G5:1 | A5:2 F#5:2 | G5:1 E5:1 D5:1 E5:1 | E5:1.5 D5:.5 E5:2"
C_ = "A4:.5 D5:.5 E5:1 F#5:2 | A5:.5 F#5:.5 E5:1 A5:2 | B5:.5 A5:.5 F#5:1 D5:1 F#5:1 | G5:1.5 A5:.5 B5:2 | D6:1.5 B5:.5 G5:1 B5:1 | A5:1 F#5:1 E5:1 C#5:1 | D5:4 | -:4"
def solo(yazi, bas, v, ikinci=None, ust=0):
    N = D.yaz(yazi, bas); e = None
    for i, (t, k, u) in enumerate(N):
        kay = 1.6 if u >= 1.5 and i % 3 == 0 else (.7 if e and 0 < k - e <= 2 and u >= 1 else 0)
        D.koy('GITAR', gitar_nota(k + ust, u * D.v * (1.02 if u > .5 else .96), kay, .16 if u >= 1 else 0, 1.6), t - .01, v * (1. if u >= 1 else .88), -.05, .007)
        if ikinci is not None:
            pc = next(p for a, l, p, b in AK if a <= t < a + l); al = max(x for x in range(k - 10, k - 2) if x % 12 in pc)
            D.koy('GITAR', gitar_nota(al, u * D.v, 0, .12 if u >= 1 else 0, 1.4), t, v * ikinci, .4, .01)
        e = k
solo("A4:.5 D5:.5 E5:1 F#5:2 | -:4 | B4:.5 D5:.5 E5:1 F#5:2 | -:4 | -:4 | -:4 | E5:1 D5:1 E5:2 | -:4", 16, .62)      # tanıtım: motif, sonra boşluk
solo(Ab, 48, .82); solo(B_, 80, .9, .42); solo(A1, 128, .95, .5); solo(C_, 160, .8)

# ---- GENIS: yaylılar, korno, piyano (manzara açılınca)
w = {2: .20, 3: .36, 4: .26, 5: .38, 6: .24}
for q, v in w.items(): D.yayli('GENIS', [a for a in AK if bolum(a[0]) == q], v, 55, 78, 4, q != 4, .4)
for t, k, u in D.yaz("D4:4 | C#4:4 | A3:4 | D4:4 | G4:4 | F#4:4 | E4:4 | E4:2 A3:2", 80): D.o('GENIS', 'hn', k, t, u, .34, .3)
for t, k, u in D.yaz("F#5:4 | E5:4 | D5:2 F#5:2 | B5:4 | A5:4 | B5:2 D6:2 | E6:4 | C#6:2 E6:2", 128): D.o('GENIS', 'vln', k, t, u * 1.03, .40, -.35)
for t, k, u in D.yaz("D4:2 A4:2 | E4:4 | F#4:4 | B3:4 | A3:2 D4:2 | G4:4 | A4:4 | G4:2 E4:2", 128): D.o('GENIS', 'hn', k, t, u, .36, .3)
for t, k, u in D.yaz("F#5:1.5 E5:.5 D5:2 | D5:1.5 E5:.5 F#5:1 A5:1 | G5:2 F#5:1 E5:1 | E5:4", 112):                      # soluk alma: piyano
    D.o('GENIS', 'pno', k, t, u * 1.5, .62, -.1); D.o('GENIS', 'pno', k - 12, t, u * 1.4, .34, .1)

# ---- etkiler ve kökler
X = {}
X['TEL'] = oda(koro(D.govde('TEL'), .0012, .4, .22), 1.6, .20)
X['RITIM'] = oda(D.govde('RITIM'), 1.0, .13, 5200, .01)
X['BAS'] = D.govde('BAS')
g = D.govde('GITAR'); X['GITAR'] = oda(eko(koro(amfi(g / np.abs(g).max() * .9, 3.4), .0014, .5, .25), .75 * D.v, .38, .24), 2.4, .22)
X['GENIS'] = oda(D.govde('GENIS'), 2.8, .34, 5200, .03)
SV = dict(TEL=-23.5, RITIM=-25.5, BAS=-22.5, GITAR=-21.5, GENIS=-22.5)
HAM = X; X = {a: seviye(D.dongu(x), SV[a]) for a, x in X.items()}
for a, x in X.items(): print(a, 'rms %.1f tepe %.2f' % (rms(x), np.abs(x).max()))
np.savez('/tmp/ozgurluk.npz', **{a: x.astype('f4') for a, x in X.items()}); Z = sum(X.values()); print('toplam tepe %.2f' % np.abs(Z).max(), 'süre %.1f' % D.sn, 'hesap %.0f sn' % (time.time() - T0))
# dinleme: baştan sona bir tur, sonda Re'ye oturan son akor
F = Duzen(104, 4, ['TEL', 'BAS']); 
for i, k in enumerate((38, 45, 50, 57, 62, 66, 69, 76)): F.koy('TEL', akustik(k, 7.5), .06 * i, .6 - .03 * i, -.3 + .09 * i, 0)
F.koy('BAS', bas(26, 6.5), 0, .9, 0, 0); F.koy('BAS', pad((57, 62, 66, 69, 76), 4.5, 1, 700, 900, .3, 3.5), 0, .4, 0, 0)
f_ = oda(F.govde('TEL'), 2.4, .3) * .28 + oda(F.govde('BAS'), 2.8, .3) * .22
n = len(Z); ilk = sum(HAM[a][:n] * 10 ** ((SV[a] - rms(D.dongu(HAM[a]))) / 20) for a in X); son = np.concatenate([ilk, np.zeros((int(9 * SR), 2))]); kes = int(.12 * SR); son[n - kes:n] *= np.linspace(1, 0, kes)[:, None]; son[n:] += f_[:len(son) - n]
son = tepe(tepe(yuksek(son, 32), 300, .8, -1.5), 8500, .5, 4.5); son = sinirla(sikistir(son, -14, 1.6) * 1.35); son[-SR * 3:] *= (np.linspace(1, 0, SR * 3) ** 1.5)[:, None]
Y = '/mnt/user-data/outputs/goster/Aether9_Ozgurluk_v1.mp3'; yazdir(son, Y); print(lufs(Y))
