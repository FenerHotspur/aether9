# TEMA B - HAYRET (Wonder): "First Light"   ve   TEMA C - İNSANLIK (Humanity): "All of Us". Özgün besteler.
# İkisi aynı hızda (72), aynı tonda (Re) ve aynı akor yürüyüşündedir: büyük keşifte üst üste çalınabilir. Çekirdek hücre LA-RE-Mİ-FA#.
#   python3 Tools/muzik/hayret_insanlik.py
import sys; from duzen import *
H = "Dadd9:8 G/D:8 Dadd9:4 D/F#:4 Gmaj7:4 Asus4:4 Bm7:4 F#m7:4 Gmaj9:4 Asus4:4 Gmaj7:4 A/G:4 F#m7:4 Bm7:4 Em7:4 D/F#:4 C:4 A:4 Dadd9:4 G6/D:4 Dadd9:8"
def egri(t): return np.interp(t, (0, 16, 32, 48, 64, 76, 80, 96), (.35, .5, .62, .8, 1., 1., .9, .45))
def SES(pc, o, a, b, n=4):
    for g in range(0, 9):                                             # yarım ses çakışması çıkarsa aralık biraz genişler
        try: return ses(pc, o, a - g, b, n)
        except TypeError: pass
    raise ValueError(pc)

def hayret():
    D = Duzen(72, 24, ['GOK', 'YAYLI', 'PARLA', 'ZIRVE']); AK = D.akor(H); assert AK[-1][0] + AK[-1][1] == 96; o = p = None
    for t, u, pc, b in AK:                                            # gök: açılan pad + seyrek piyano
        o = SES(pc, o, 57, 76); g = egri(t); D.koy('GOK', pad(o, u * D.v, 1, 620, 700 + 1500 * g, 1.1, 2.2), t, .5, 0, 0)
        D.koy('GOK', pad([b + 36], u * D.v, 1, 260, 240, .8, 1.8), t, .55, 0, 0)
        p = SES(pc, p, 62, 83, 4)
        for h in range(0, int(u), 4):
            for i, (q, s) in enumerate(((0, 0), (1.5, 2), (2., 3), (3.5, 1))): D.o('GOK', 'pno', p[s] + (12 if i == 2 else 0), t + h + q, 3.2, (.50, .34, .42, .28)[i] * (.7 + .3 * g), (-.3, .1, .35, -.1)[i])
            D.o('GOK', 'pno', b + 36, t + h, 4, .42 * (.6 + .4 * g), -.25)
    o = None
    for t, u, pc, b in AK:                                            # yaylılar 16. vuruşta girer, 48'de açılır
        if t < 16: continue
        g = egri(t); q = [(t, u, pc, b)]; D.yayli('YAYLI', q, .20 + .24 * g, 55, 78 if t < 48 else 83, 4, True, .9)
    M = "A4:1 D5:1 E5:2 | A5:3 F#5:1 | B5:2 A5:1 F#5:1 | E5:4 | D5:1 E5:1 F#5:2 | C#6:2 A5:2 | B5:3 A5:1 | E5:4"; B = "B5:2 D6:2 | C#6:2 E6:2 | A5:2 C#6:2 | D6:4 | G5:1 B5:1 D6:2 | F#6:2 D6:2 | E6:4 | C#6:2 E6:2"; C = "F#6:4 | D6:2 B5:2 | A5:8"
    for t, k, u in D.yaz(M, 16): D.o('PARLA', 'fl', k, t, u * 1.02, .42, .12)
    for t, k, u in D.yaz(B + ' ' + C, 48): D.o('YAYLI', 'vln', k, t, u * 1.04, .36 * (.7 + .3 * egri(t)), -.35, .16); D.o('YAYLI', 'vln', k - 12, t, u * 1.04, .26 * egri(t), -.15, .16)
    e = None
    for t, k, u in D.yaz("A4:1 D5:1 E5:6", 4) + D.yaz(B, 48): D.koy('PARLA', kursun(k, u * D.v, 1, e if u >= 2 else None), t, .34 if t > 40 else .22, .3); e = k
    p = None; r = np.random.default_rng(3)
    for t, u, pc, b in AK:                                            # ışık parıltısı: arp ve glockenspiel
        p = SES(pc, p, 62, 84, 5)
        if 32 <= t < 80:
            for i in range(int(u * 2)): D.o('PARLA', 'hrp', p[(0, 2, 4, 3, 1, 3, 4, 2)[i % 8]], t + i / 2, 2.4, .30 * egri(t), .45 - .1 * (i % 8))
        for q in (0, 2.5) if t >= 48 else (3,): D.o('PARLA', 'glk', p[int(r.integers(2, 5))] + 12, t + q, 3, .16, -.4 + .8 * r.random())
    o = None
    for t, u, pc, b in AK:                                            # zirve: korno, derin davul, yükselen kabarma
        if not 48 <= t < 88: continue
        o = SES(pc, o, 50, 66, 3); g = max(0, egri(t) - .55) / .45
        for i, k in enumerate(o): D.o('ZIRVE', 'hn', k, t, u * 1.02, .20 + .26 * g, .15 + .2 * i, .5)
        if t in (48, 64, 80): D.koy('ZIRVE', yumak(1), t, .42 + .2 * (t == 64)); D.koy('ZIRVE', crash(1), t, .5 if t > 48 else .25)
    for t0, uz in ((44, 4), (60, 4), (76, 4)):
        n = int(uz * D.v * SR); q = np.linspace(0, 1, n); D.koy('ZIRVE', (yuksek(R.normal(0, 1, (n, 2)), 3000) * (q ** 3)[:, None]) * .10, t0, .8, 0, 0)
    return D, dict(GOK=(3.6, .36), YAYLI=(3.2, .38), PARLA=(3.8, .42), ZIRVE=(3.4, .38)), dict(GOK=-23, YAYLI=-21.5, PARLA=-24.5, ZIRVE=-22.5), 'Hayret'

def insanlik():
    D = Duzen(72, 24, ['YOL', 'VURMA', 'YAYLI', 'KORNO'], tohum=11); AK = D.akor(H); p = None
    for t, u, pc, b in AK:                                            # yol: piyano adımları + dönem elektroniği (teleks gibi seri ses)
        p = SES(pc, p, 55, 74, 4); g = egri(t)
        for i in range(int(u * 2)):
            D.o('YOL', 'pno', p[(0, 2, 1, 3)[i % 4]], t + i / 2, .9, (.42 if i % 2 == 0 else .30) * (.7 + .4 * g), -.15)
            if i % 4 == 0: D.o('YOL', 'pno', b + 36, t + i / 2, 1.9, .44 * (.7 + .3 * g), -.3)
        for i in range(int(u * 4)):
            if (i * 5) % 16 < 6: D.koy('YOL', arp(p[(i * 5) % 4] + 12, .07, 1, 1500 + 1200 * g), t + i / 4, .10 + .08 * g, .5 * (-1) ** i, .001)
        D.koy('YOL', pad(p, u * D.v, 1, 520, 500 + 700 * g, .5, 1.6), t, .22, 0, 0)
    for o in range(24):                                               # vurma: katman katman büyüyen yürüyüş
        t = o * 4; g = egri(t)
        if o >= 4:
            D.koy('VURMA', yumak(1), t, .55 + .35 * g)
            if o >= 8: D.koy('VURMA', yumak(.8), t + 2.5, .35 + .25 * g)
        if 8 <= o < 22:
            for i, w in enumerate((1, .3, .5, .35, .8, .3, .55, .5)): D.koy('VURMA', tom((45, 50, 50, 45, 41, 50, 45, 50)[i], w), t + i / 2, .30 * g, (-.4, .3, .1, -.2, .4, -.3, .2, 0)[i], .004)
        if 12 <= o < 21:
            for q, w in ((1, 1), (3, 1), (3.5, .35), (3.75, .5)): D.koy('VURMA', trampet(w), t + q, .34 * g, .08, .003)
        if 4 <= o < 22:
            for i in range(8): D.koy('VURMA', def_(1), t + i / 2 + .01, (.45, .28)[i % 2] * (.5 + .5 * g), .3, .003)
        if o in (12, 16, 20): D.koy('VURMA', crash(1), t, .5)
    for t, u, pc, b in AK:
        if t >= 16: D.yayli('YAYLI', [(t, u, pc, b)], .16 + .22 * egri(t), 52, 74, 4, True, .5)
    M = "A3:1.5 D4:.5 E4:2 | F#4:2 E4:1 D4:1 | B3:2 D4:1 G4:1 | E4:4 | B3:1 D4:1 F#4:2 | A4:2 F#4:1 E4:1 | D4:2 B3:1 D4:1 | E4:4"; B = "D4:2 G4:2 | E4:1 C#4:1 E4:1 A4:1 | A4:2 F#4:2 | F#4:3 D4:1 | E4:2 G4:2 | A4:3 F#4:1 | G4:2 E4:2 | E4:2 C#4:2"; C = "D4:1.5 E4:.5 F#4:2 | B4:2 G4:2 | A4:8"
    for t, k, u in D.yaz(M, 16): D.o('YAYLI', 'vc', k, t, u * 1.03, .52, .25, .10)                 # önce tek ses: çello
    for t, k, u in D.yaz(B + ' ' + C, 48):
        D.o('KORNO', 'hn', k, t, u * 1.02, .62 * (.75 + .25 * egri(t)), .2, .07); D.o('KORNO', 'hn', k - 12 if k - 12 >= 45 else k, t, u * 1.02, .30, .35, .09)
        D.o('YAYLI', 'vln', k + 12, t, u * 1.03, .34 * egri(t), -.35, .12)
    for t, k, u in D.yaz("A3:2 D4:2 E4:4 | -:4 F#4:1 E4:1 D4:2", 0): D.o('KORNO', 'hn', k, t, u * 1.05, .34, .3, .2)   # uzaktan çağrı
    return D, dict(YOL=(1.8, .22), VURMA=(2.6, .24), YAYLI=(2.8, .32), KORNO=(3., .34)), dict(YOL=-23.5, VURMA=-22.5, YAYLI=-22, KORNO=-22), 'Insanlik'

if __name__ == '__main__':
    for f in (hayret, insanlik):
        D, E, SV, ad = f(); H_ = {}
        for a, (sn, w) in E.items():
            x = D.govde(a); x = koro(x, .0014, .35, .25) if a in ('GOK', 'YOL') else x
            if a == 'PARLA': x = eko(x, .75 * D.v, .34, .2, 4, 3600)
            tt = np.arange(len(x)) / SR / D.v; x = x * np.interp(tt, (0, 14, 30, 47, 49, 64, 80, 88, 96), (.34, .45, .60, .78, .95, 1., .95, .62, .30))[:, None]      # nefes: baş ve son hafif, zirve bir kez
            H_[a] = oda(x, sn, w, 5600, .03)
        X = {a: seviye(D.dongu(x), SV[a]) for a, x in H_.items()}; np.savez('/tmp/%s.npz' % ad.lower(), **{a: x.astype('f4') for a, x in X.items()})
        for a, x in X.items(): print(ad, a, 'rms %.1f tepe %.2f' % (rms(x), np.abs(x).max()))
        n = int(D.sn * SR); ham = sum(H_[a] * 10 ** ((SV[a] - rms(D.dongu(H_[a]))) / 20) for a in X)[:n + int(7 * SR)]          # dinleme: başta temiz giriş, sonda doğal kuyruk
        ham = tepe(tepe(yuksek(ham, 30), 300, .8, -1.5), 7500, .45, 5.); ham = sinirla(sikistir(ham, -15, 1.5) * 1.35); ham[-SR * 4:] *= (np.linspace(1, 0, SR * 4) ** 1.4)[:, None]
        Y = '/mnt/user-data/outputs/goster/Aether9_%s_v1.mp3' % ad; yazdir(ham, Y); print(ad, 'süre %.1f' % D.sn, lufs(Y))
