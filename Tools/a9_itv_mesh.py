# AETHER9 ITV-01 dış gövdesi: sekiz montaj parçası ve tekrar eden küçük parçalar. Tamamı bu projede üretildi (bpy).
#   python3 Tools/a9_itv_mesh.py Kaynak_Varliklar/Itv
# Metre. Orijin ön kenetlenme halkası, gemi -X yönünde 128 m uzanır. Ölçülerin nedeni: Documentation/ITV01_RESEARCH.md
import sys, os
_B = os.path.dirname(os.path.abspath(__file__)); _K = os.path.dirname(_B)
OUTI = os.path.abspath(sys.argv[1]); sys.argv = [sys.argv[0], _K + '/Kaynak_Varliklar/Station']
exec(open(os.path.join(_B, 'a9_is_mesh.py'), encoding='utf-8').read().split('# ================================================= düğüm')[0])
O = OUTI + '/Modeller/'; os.makedirs(O, exist_ok=True); random.seed(1957)
rnd = lambda a, b: a+(b-a)*random.random()
def silindir(r, x0, x1, m='IS_Dis', n=56, dx=2.0): return tup(r, x1, x0, m, (), n, dx, False) if x1 < x0 else tup(r, x0, x1, m, (), n, dx, False)
def koni(r0, r1, x0, x1, m='IS_Dis', n=56): return tup(r1, x1, x0, m, (), n, 1.0, False, r0)
def yuz(x, r0, r1, m, yon=1): return alin(x, r0, r1, m, 56, yon)
def bilezik(x, r, w=.16, h=.07, m='IS_DisAlu'): silindir(r+h, x+w/2, x-w/2, m, 56, 1.); yuz(x+w/2, r-.05, r+h, m, 1); yuz(x-w/2, r-.05, r+h, m, -1)
def uzer(a, x, r): return (x, r*C(a), r*S(a))
def kutu_(a, x, r, s, m, pah=.03): return k(uzer(a, x, r+s[1]/2), s, m, (a, 0, 0), pah)          # s = (uzunluk, yükseklik, genişlik)
def ray(a, x0, x1, r, m='IS_Sari'):                                                                # astronot tutunma rayı
    P0, P1 = Vector(uzer(a, x0, r+.16)), Vector(uzer(a, x1, r+.16)); boru(P0, P1, .022, m, 6)
    n = max(2, int(abs(x1-x0)/1.4)+1)
    for i in range(n): x = x0+(x1-x0)*i/(n-1); boru(uzer(a, x, r-.02), uzer(a, x, r+.16), .016, 'IS_Alu', 5)
def cam(a, x, r, q=.26):
    M = Matrix.Rotation(a, 4, 'X') @ Matrix.Translation((x, r, 0)) @ Matrix.Rotation(-pi/2, 4, 'X')
    for prof, m in (([(q, -.06, 0), (q+.10, -.06, 0), (q+.10, .07, 0), (q+.02, .09, 0), (q, .02, 0)], 'IS_DisAlu'), ([(.0001, .015, 0), (q, .015, 0)], 'IS_Pencere')): o = lathe('cm%d' % random.randrange(9**9), prof, 24, [m]); o.matrix_world = M
def kenet(p, d, r=.80):                                                                             # kenetlenme kapısı: halka, üç kılavuz yaprak, kapak
    q = Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4(); M = Matrix.Translation(p) @ q
    def koy(o): o.matrix_world = M @ o.matrix_world
    koy(lathe('kn%d' % random.randrange(9**9), [(r+.25, -.55, 0), (r+.25, -.10, 0), (r+.10, 0, 0), (r-.06, 0, 0), (r-.10, -.10, 0), (r-.10, -.30, 0), (.0001, -.30, 0)], 40, ['IS_DisAlu']))
    for i in range(3): a = 2*pi*i/3; o = k((0, 0, 0), (.05, .42, .22), 'IS_Alu', (0, -.35, 0), .01); o.matrix_world = M @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((r-.10, 0, .10)) @ o.matrix_world
    koy(lathe('kk%d' % random.randrange(9**9), [(.10, -.29, 0), (.10, -.24, 0), (.0001, -.24, 0)], 16, ['IS_Sari']))
def rcs(a, x, r):                                                                                  # dört memeli küçük itici takımı
    kutu_(a, x, r, (.62, .34, .62), 'IS_DisBeyaz')
    c = Vector(uzer(a, x, r+.20)); t = Vector((0, -S(a), C(a)))
    for d in (Vector((1, 0, 0)), Vector((-1, 0, 0)), t, -t):
        p = c+d*.30; o = lathe('rc%d' % random.randrange(9**9), [(.045, 0, 0), (.060, .06, 0), (.115, .26, 0), (.105, .26, 0), (.05, .06, 0), (.0001, .05, 0)], 14, ['IS_Koyu']); o.matrix_world = Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
import bmesh; exec(open(os.path.join(_B, 'a9_itv_zirh.py'), encoding='utf-8').read())
def isiklik(a, x, r): kutu_(a, x, r, (.16, .12, .16), 'IS_Koyu', .02); kure(uzer(a, x, r+.13), .05, 'IS_Isik', 10)

# ================================================= 1: düğüm ve komuta (0 .. -13)
temizle(); silindir(2.25, -.95, -4.6); koni(1.15, 2.25, -.55, -.95, 'IS_DisBeyaz'); [bilezik(x, 2.25) for x in (-1.1, -4.4)]; kenet((0, 0, 0), (1, 0, 0))
for s in (-1, 1): silindir_y = lathe('ky%d' % s, [(1.25, 1.7, 0), (1.25, 2.75, 0), (1.05, 2.9, 0)], 40, ['IS_Dis']); silindir_y.matrix_world = Matrix.Translation((-2.75, 0, 0)) @ Matrix.Rotation(-s*pi/2, 4, 'X'); kenet((-2.75, s*3.42, 0), (0, s, 0))
koni(2.25, 4.10, -4.6, -6.5, 'IS_DisBeyaz'); silindir(4.10, -6.5, -12.7); [bilezik(x, 4.10, .22) for x in (-6.6, -9.6, -12.6)]
for i in range(9): a = pi/2+(i-4)*.36; cam(a, -7.6, 4.10, .30)                                       # köprü penceresi sırası: yukarı bakan yarım çember
for a in (pi/2-.5, pi/2, pi/2+.5):                                                                    # ileri bakan üç büyük pencere, koni üzerinde
    M = Matrix.Rotation(a, 4, 'X') @ Matrix.Translation((-5.5, 3.18, 0)) @ Matrix.Rotation(-pi/2+.80, 4, 'Z')
    o = k((0, 0, 0), (.95, .10, 1.10), 'IS_DisAlu', pah=.03); o.matrix_world = M; o = k((0, .055, 0), (.75, .02, .90), 'IS_Pencere', pah=0); o.matrix_world = M @ o.matrix_world
for a in (0, pi, -pi/2+.35, -pi/2-.35): ray(a, -6.9, -12.3, 4.10)
for i in range(4): rcs(pi/4+i*pi/2, -11.6, 4.10)
for a, x, s in ((-1.9, -8.4, (1.6, .30, 1.2)), (-1.2, -10.7, (1.1, .24, .9)), (.5, -10.9, (.9, .20, .7)), (2.7, -8.6, (1.2, .26, .8))): kutu_(a, x, 4.10, s, random.choice(['IS_DisBeyaz', 'IS_DisAlu']))
[isiklik(a, -6.95, 4.10) for a in (0.2, pi-.2)]; boru(uzer(pi/2, -9.0, 4.1), uzer(pi/2, -9.0, 7.6), .035, 'IS_DisAlu', 8); kure(uzer(pi/2, -9.0, 7.6), .10, 'IS_Turuncu', 12); 
# --- dış yüz ayrıntısı
random.seed(101); cm1 = [(pi/2+(i-4)*.36, -7.6, .30+.10) for i in range(9)]; ek1 = [(a, x, s[2]/2, s[0]/2) for a, x, s in ((-1.9, -8.4, (1.6, .30, 1.2)), (-1.2, -10.7, (1.1, .24, .9)), (.5, -10.9, (.9, .20, .7)), (2.7, -8.6, (1.2, .26, .8)))]+[(pi/4+i*pi/2, -11.6, .31, .31) for i in range(4)]
yz1 = [(a, -9.6, .75, 2.9) for a in (-.18, pi+.18)]+[(-.42, -7.6, .2, .7)]; zirh(4.10, -6.74, -9.47, 16, 2, cm1, ek1, duz=yz1); zirh(4.10, -9.73, -12.47, 14, 2, (), ek1, duz=yz1); zirh((2.31, 4.06, -4.66, -6.42), -4.66, -6.42, 12, 1, (), [(a, -5.5, .72, .6) for a in (pi/2-.5, pi/2, pi/2+.5)]); zirh((1.24, 2.22, -.59, -.93), -.59, -.93, 8, 1, agir=(1, 0, 0, 0)); zirh(2.25, -1.22, -4.28, 9, 2, (), [(s*pi/2+pi/2, -2.75, 1.32, 1.32) for s in (-1, 1)])
demet(-.62, -6.8, -12.4, 4.10, 5); demet(2.35, -9.8, -12.4, 4.10, 4); [pim(a, x, 4.10) for a, x in ((.95, -11.1), (-2.5, -9.9))]; [ayak(a, x, 4.10) for a, x in ((.12, -8.2), (.12, -10.4), (pi-.12, -8.2), (pi-.12, -11.0), (-1.55, -9.8))]
[far(a, -6.95, 4.10) for a in (.75, pi-.75, -.9)]; [havalik(a, x, 4.10) for a, x in ((-2.2, -11.3), (-.95, -7.4))]
yazi_('ITV-01', -.18, -7.0, 4.168, 1.05); yazi_('ITV-01', pi+.18, -12.2, 4.168, 1.05, yon=-1); serit(4.168, -12.36, .10); serit(4.168, -12.20, .05); yazi_('COMMAND', -.42, -7.05, 4.168, .22, font='barlow-condensed-latin-600-normal')
yaz('SM_ITV_1_Komuta')
# ================================================= 2: yaşam (-13 .. -29)
temizle(); silindir(4.10, -13.0, -28.8); yuz(-13.0, 0, 4.1, 'IS_DisAlu', 1); yuz(-28.8, 0, 4.1, 'IS_DisAlu', -1); [bilezik(x, 4.10, .22) for x in (-13.15, -17, -20.9, -24.8, -28.65)]
for x in (-15.1, -18.9, -22.8, -26.7):
    for a in (.42, pi-.42): cam(a, x, 4.10, .24)
for i in range(6):                                                                                   # yaşam bölümünün kendi küçük radyatörleri: gövdeye 25 cm mesafede
    a = -pi/2+(i-2.5)*.46
    for x in (-15.05, -18.95, -22.85, -26.75): kutu_(a, x, 4.30, (3.3, .05, 1.62), 'IS_Radyator', .01); [boru(uzer(a, x+e, 4.05), uzer(a, x+e, 4.32), .03, 'IS_Alu', 6) for e in (-1.2, 1.2)]
for a in (0.05, pi-.05, pi/2-.55, pi/2+.55): ray(a, -13.6, -28.2, 4.10)
for a, x, s in ((1.2, -16.2, (2.2, .34, 1.4)), (1.9, -19.6, (1.4, .28, 1.0)), (1.3, -23.4, (1.8, .30, 1.1)), (1.95, -26.4, (2.4, .36, 1.2)), (1.55, -21.0, (.8, .5, .8))): kutu_(a, x, 4.10, s, random.choice(['IS_DisBeyaz', 'IS_DisAlu', 'IS_Folyo']))
for s in (-1, 1): yol([uzer(pi/2+s*.18, -13.4, 4.17), uzer(pi/2+s*.18, -20.0, 4.17), uzer(pi/2+s*.24, -20.6, 4.17), uzer(pi/2+s*.24, -28.4, 4.17)], .055, 'IS_Alu', 8)

random.seed(202); cm2 = [(a, x, .24+.10) for x in (-15.1, -18.9, -22.8, -26.7) for a in (.42, pi-.42)]; ek2 = [(a, x, s[2]/2, s[0]/2) for a, x, s in ((1.2, -16.2, (2.2, .34, 1.4)), (1.9, -19.6, (1.4, .28, 1.0)), (1.3, -23.4, (1.8, .30, 1.1)), (1.95, -26.4, (2.4, .36, 1.2)), (1.55, -21.0, (.8, .5, .8)))]
for i, (xa, xb) in enumerate(((-13.29, -16.86), (-17.14, -20.76), (-21.04, -24.66), (-24.94, -28.51))): zirh(4.10, xa, xb, (14, 16, 13, 15)[i], 2 if i % 2 else 3, cm2, ek2+[(-pi/2, (xa+xb)/2, 3.4, 9)], duz=[(.20, -19.2, .45, 1.9), (pi-.20, -18.8, .45, 1.9), (-.28, -14.1, .2, .6)])
demet(.72, -13.4, -28.4, 4.10, 6); demet(pi-.72, -13.4, -28.4, 4.10, 4); [pim(a, x, 4.10) for a, x in ((.98, -18.2), (2.35, -24.0))]; [ayak(a, x, 4.10) for x in (-14.4, -17.8, -21.6, -25.6) for a in (.16, pi-.16)]; [havalik(a, x, 4.10) for a, x in ((.95, -14.2), (2.2, -17.6), (.62, -25.5))]; far(.55, -13.5, 4.10); far(pi-.55, -28.3, 4.10, -1)
yazi_('AETHER', .20, -17.4, 4.168, .62); yazi_('AETHER', pi-.20, -20.6, 4.168, .62, yon=-1); yazi_('HABITAT', -.28, -13.6, 4.168, .22, font='barlow-condensed-latin-600-normal'); [yazi_(str(i+1), .02, x, 4.168, .40) for i, x in enumerate((-13.5, -17.3, -21.2, -25.1))]; serit(4.168, -28.40, .10); serit(4.168, -13.42, .05)
yaz('SM_ITV_2_Yasam')
# ================================================= 3: laboratuvar ve revir (-29 .. -37)
temizle(); koni(4.1, 3.1, -28.95, -30.0, 'IS_DisBeyaz'); silindir(3.1, -30.0, -36.0); koni(3.1, 2.25, -36.0, -36.9, 'IS_DisBeyaz'); [bilezik(x, 3.1, .2) for x in (-30.1, -33, -35.9)]
for a in (.35, pi-.35, pi/2): cam(a, -31.6, 3.1, .30)
o = k((-33.0, 0, 5.3), (2.6, 1.9, .16), 'IS_DisAlu', pah=.03); [boru((-33.0+e*1.0, f*.6, 2.9), (-33.0+e*1.0, f*.7, 5.25), .05, 'IS_DisAlu', 8) for e in (-1, 1) for f in (-1, 1)]   # bilim platformu
for x, y, h, m in ((-32.2, -.5, .9, 'IS_DisBeyaz'), (-33.2, .4, 1.3, 'IS_Folyo'), (-34.0, -.4, .6, 'IS_DisAlu')): k((x, y, 5.38+h/2), (.62, .62, h), m, pah=.03)
o = lathe('tel', [(.34, 0, 0), (.34, 1.5, 0), (.40, 1.5, 0), (.40, 1.7, 0), (.31, 1.7, 0), (.31, .1, 0), (.0001, .1, 0)], 28, ['IS_DisBeyaz']); o.matrix_world = Matrix.Translation((-32.1, .55, 5.45)) @ Matrix.Rotation(.5, 4, 'Y')
for a in (0, pi, -pi/2): ray(a, -30.3, -35.7, 3.1)
kutu_(-1.1, -33.0, 3.1, (2.4, .4, 1.3), 'IS_DisBeyaz'); kutu_(-2.1, -32.2, 3.1, (1.4, .3, 1.0), 'IS_Folyo'); kutu_(2.3, -34.2, 3.1, (1.3, .3, .9), 'IS_DisAlu'); 
random.seed(303); ek3 = [(-1.1, -33.0, .65, 1.2), (-2.1, -32.2, .5, .7), (2.3, -34.2, .45, .65)]+[(pi/2+f*.2, -33+e, .15, .15) for e in (-1, 1) for f in (-1, 1)]
zirh(3.1, -30.24, -32.86, 12, 2, [(a, -31.6, .40) for a in (.35, pi-.35, pi/2)], ek3, duz=[(-.22, -31.4, .25, .9)]); zirh(3.1, -33.14, -35.76, 11, 2, (), ek3); zirh((4.05, 3.15, -29.0, -29.95), -29.0, -29.95, 14, 1); zirh((3.05, 2.30, -36.05, -36.85), -36.05, -36.85, 10, 1); demet(.95, -30.3, -35.7, 3.1, 4); pim(1.15, -34.6, 3.1); [ayak(a, x, 3.1) for a, x in ((.14, -32.6), (pi-.14, -34.4))]; havalik(2.7, -31.0, 3.1); far(1.0, -30.35, 3.1)
yazi_('LABORATORY', -.22, -30.5, 3.168, .30, font='barlow-condensed-latin-600-normal'); serit(3.168, -35.66, .08)
yaz('SM_ITV_3_Lab')
# ================================================= 4: hava kilidi, depo, kol tabanı, çanak (-37 .. -43)
temizle(); silindir(2.25, -36.9, -42.8); yuz(-42.8, 0, 2.25, 'IS_DisAlu', -1); [bilezik(x, 2.25) for x in (-37.1, -39.9, -42.6)]
o = lathe('hk', [(1.0, 1.6, 0), (1.0, 3.4, 0), (.86, 3.5, 0), (.70, 3.5, 0), (.70, 3.42, 0), (.0001, 3.42, 0)], 36, ['IS_DisBeyaz']); o.matrix_world = Matrix.Translation((-38.5, 0, 0)) @ Matrix.Rotation(-pi/2, 4, 'X')   # EVA kapısı +Y
o = torus('ht', .84, .03, 30, 6, ['IS_Sari']); o.matrix_world = Matrix.Translation((-38.5, 3.56, 0)) @ Matrix.Rotation(-pi/2, 4, 'X'); [ray(a, -37.3, -42.4, 2.25) for a in (.9, -.9, pi)]
for i in range(3):                                                                                   # dış raf: bezle sarılı yükler
    x = -37.9-i*1.75
    for a in (-pi/2-.55, -pi/2+.55, pi-.45): kutu_(a, x, 2.62, (1.45, 1.0, 1.25), random.choice(['IS_KumasDis', 'IS_KumasDis', 'IS_DisBeyaz']), .09); [boru(uzer(a, x+e*.8, 2.2), uzer(a, x+e*.8, 3.72), .03, 'IS_DisAlu', 6) for e in (-1, 1)]
boru((-41.6, 0, 2.2), (-41.6, 0, 8.4), .11, 'IS_DisAlu', 12); o = lathe('cnk', [(.05, 0, 0), (.9, .12, 0), (1.6, .40, 0), (2.1, .74, 0), (2.12, .72, 0), (1.6, .36, 0), (.9, .07, 0), (.0001, -.03, 0)], 48, ['IS_DisBeyaz']); M_ = Matrix.Translation((-41.6, .35, 8.5)) @ Matrix.Rotation(-1.05, 4, 'X'); o.matrix_world = M_
for i in range(3): a = 2*pi*i/3; boru(M_ @ Vector((1.5*C(a), 1.5*S(a), .34)), M_ @ Vector((0, 0, 1.65)), .025, 'IS_Alu', 6)
o = kure((0, 0, 0), .16, 'IS_Koyu', 14); o.matrix_world = M_ @ Matrix.Translation((0, 0, 1.65)); boru((-41.6, 0, 8.35), (-41.6, .4, 8.55), .16, 'IS_DisAlu', 12)
for s in (-1, 1): boru((-41.4, s*2.2, .9), (-41.4, s*3.4, .9), .16, 'IS_DisAlu', 14)                    # yedek güneş kanatlarının mili (kanat ayrı model)

random.seed(404); zirh(2.25, -37.24, -39.76, 9, 2, (), [(0, -38.5, 1.1, 1.1), (pi, -38.5, .2, .2)], (.42, .34, .10, .14)); zirh(2.25, -40.04, -42.46, 8, 2, (), [(2.36, -40.4, .4, .4), (pi/2, -41.6, .3, .3)], (.42, .34, .10, .14), duz=[(-.62, -40.7, .2, .7)]); demet(1.25, -37.3, -42.4, 2.25, 3); [ayak(a, x, 2.25) for a, x in ((.62, -37.6), (-.62, -39.4), (.62, -39.4))]; far(.75, -37.4, 2.25); far(-.75, -39.7, 2.25, -1)
yazi_('AIRLOCK', -.62, -39.95, 2.318, .24, font='barlow-condensed-latin-600-normal'); [oturt(0, -38.5, 2.25, torus('hz%d' % i, 1.12+.07*i, .018, 40, 6, ['IS_Sari' if i % 2 else 'IS_Koyu'])) for i in range(3)]
yaz('SM_ITV_4_Kilit')
# robot kol: taban -40.6, üstte; üç uzuv, bakım duruşunda
temizle(); P = [(-40.4, -1.7, 1.75), (-40.4, -2.6, 2.75), (-46.6, -4.4, 5.6), (-53.2, -4.7, 4.4), (-54.0, -4.6, 3.9)]
kutu_(2.36, -40.4, 2.25, (.7, .3, .7), 'IS_DisAlu'); [boru(a, b, r, 'IS_DisBeyaz', 16) for a, b, r in zip(P, P[1:], (.20, .17, .15, .10))]; [kure(p, r, 'IS_DisAlu', 16) for p, r in zip(P[1:4], (.29, .27, .24))]
for t in (.25, .5, .75): p = Vector(P[1]).lerp(Vector(P[2]), t); q = Vector(P[2]).lerp(Vector(P[3]), t); [kure(v, .185, 'IS_Turuncu', 12) for v in (p,)]; kure(q, .165, 'IS_Turuncu', 12)
[boru(P[4], (P[4][0]-.25, P[4][1]+e*.14, P[4][2]-.35), .035, 'IS_Koyu', 8) for e in (-1, 1)]; yaz('SM_ITV_4_Kol')
# ================================================= 5: metan ve oksijen katı (-43 .. -57)
temizle(); silindir(1.05, -42.8, -56.8, 'IS_Dis', 36); [bilezik(x, 1.05, .3, .2) for x in (-43.4, -49.8, -56.3)]
for i in range(4):
    a = pi/4+i*pi/2; y, z = 3.15*C(a), 3.15*S(a); m = 'IS_Folyo' if i % 2 else 'IS_DisBeyaz'               # folyolu: metan, beyaz: oksijen
    o = disk([(.0001, -43.9), (.9, -44.05), (1.55, -44.6), (1.90, -45.6), (1.90, -53.9), (1.55, -54.9), (.9, -55.45), (.0001, -55.6)], 40, m, (0, y, z)); [halka(x, 1.92, .045, 'IS_DisAlu', 40, (y, z)) for x in (-45.7, -49.75, -53.8)]
    for x in (-45.7, -53.8): boru((x, .9*C(a), .9*S(a)), (x, 1.4*C(a), 1.4*S(a)), .09, 'IS_DisAlu', 8); a2 = a+pi/2; boru((x, y+1.35*C(a+pi/2+.4), z+1.35*S(a+pi/2+.4)), (x, 3.15*C(a2)-1.35*C(a+.0-.4+pi/2+.8), 3.15*S(a2)-1.35*S(a+pi/2+.4)), .05, 'IS_DisAlu', 6) if 0 else None
    yol([(-55.2, y*.95, z*.95), (-56.0, y*.8, z*.8), (-56.2, C(a)*1.2, S(a)*1.2)], .09, 'IS_Alu', 10)
for x in (-45.7, -53.8):                                                                             # tankları bağlayan kare çerçeve
    Q = [(x, 5.25*C(pi/4+i*pi/2), 5.25*S(pi/4+i*pi/2)) for i in range(4)]; [boru(a, b, .10, 'IS_DisAlu', 8) for a, b in zip(Q, Q[1:]+Q[:1])]
[boru((-45.7, 5.25*C(pi/4+i*pi/2), 5.25*S(pi/4+i*pi/2)), (-53.8, 5.25*C(pi/4+i*pi/2), 5.25*S(pi/4+i*pi/2)), .08, 'IS_DisAlu', 8) for i in range(4)]
for s in (-1, 1):                                                                                    # yan motorlar: 10 derece dışa dönük, püskürme kafese değmez
    M = Matrix.Translation((-54.6, s*6.0, 0)) @ Matrix.Rotation(s*.17, 4, 'Z') @ Matrix.Rotation(-pi/2, 4, 'Y')
    for prof, m in (([(.30, -.5, 0), (.34, .1, 0), (.20, .45, 0), (.24, .65, 0), (.55, 1.25, 0), (.86, 2.1, 0), (1.02, 3.0, 0), (.99, 3.0, 0), (.83, 2.1, 0), (.52, 1.27, 0), (.19, .66, 0), (.0001, .6, 0)], 'IS_Meme'), ([(.0001, -1.1, 0), (.55, -1.0, 0), (.62, -.7, 0), (.62, -.2, 0), (.36, .0, 0)], 'IS_DisAlu')): o = lathe('mt%d' % random.randrange(9**9), prof, 40, [m]); o.matrix_world = M
    [setattr(torus('mh%d' % random.randrange(9**9), r, .03, 36, 6, ['IS_DisAlu']), 'matrix_world', M @ Matrix.Translation((0, 0, z))) for r, z in ((.60, 1.32), (.80, 1.85), (.93, 2.4))]
    [boru((x, s*3.75, z), (-54.0, s*5.7, z*.18), .085, 'IS_DisAlu', 8) for x in (-52.2, -55.4) for z in (-3.5, 3.5)]; k((-53.4, s*5.55, 0), (1.5, .8, 1.3), 'IS_DisBeyaz', pah=.05); [yol([(-53.0, s*5.2, e*.35), (-52.0, s*4.4, e*1.0), (-52.0, s*3.4, e*1.6)], .07, 'IS_Alu', 8) for e in (-1, 1)]
[rcs(i*pi/2, -44.4, 5.0 if i % 2 else 4.9) if 0 else None for i in range(4)]; 
random.seed(505)
for i in range(4):                                                                                   # beyaz tankların dilimleri, folyolu tankların bantları, vana kutuları, yazılar
    a = pi/4+i*pi/2; oy, oz = 3.15*C(a), 3.15*S(a); once = set(bpy.context.scene.objects)
    if i % 2 == 0: zirh(1.90, -45.95, -49.5, 8, 1, (), (), (.55, .25, .20, 0)); zirh(1.90, -50.0, -53.55, 8, 1, (), (), (.55, .25, .20, 0))
    else: [silindir(1.925, x+.05, x-.05, 'IS_DisAlu', 40, 1.) for x in (-46.7, -47.9, -48.9, -50.8, -51.9, -52.9)]
    demet(a+.55, -45.9, -53.6, 1.90, 3); kutu_(a-.4, -46.6, 1.92, (.6, .22, .5), 'IS_DisBeyaz'); kutu_(a+.2, -53.0, 1.92, (.4, .18, .4), 'IS_Koyu'); far(a, -45.6, 1.95) if i < 2 else pim(a, -51.0, 1.92)
    for o in set(bpy.context.scene.objects)-once: o.matrix_world = Matrix.Translation((0, oy, oz)) @ o.matrix_world
for s in (-1, 1):                                                                                    # motor yatağı: ısı örtüsü ve besleme boruları
    M = Matrix.Translation((-54.6, s*6.0, 0)) @ Matrix.Rotation(s*.17, 4, 'Z') @ Matrix.Rotation(-pi/2, 4, 'Y'); [setattr(o, 'matrix_world', M @ o.matrix_world) for o in [lathe('oy%d' % random.randrange(9**9), [(.70, -1.0, 0), (.80, -.5, 0), (.78, .1, 0), (.60, .30, 0)], 28, ['IS_Folyo'])]]
yaz('SM_ITV_5_Kimya')
# ================================================= kafes bölmesi (5 m, 0 .. -5): on bir kez
temizle(); h = 2.2; K4 = [(h, h), (-h, h), (-h, -h), (h, -h)]
for y, z in K4: boru((0, y, z), (-5, y, z), .085, 'IS_DisAlu', 10); kure((0, y, z), .15, 'IS_DisAlu', 10); k((-.02, y, z), (.12, .34, .34), 'IS_Alu', pah=.02)
for i, ((y, z), (y2, z2)) in enumerate(zip(K4, K4[1:]+K4[:1])): boru((0, y, z), (0, y2, z2), .06, 'IS_DisAlu', 8); a, b = ((0, y, z), (-5, y2, z2)) if i % 2 else ((-5, y, z), (0, y2, z2)); boru(a, b, .045, 'IS_DisAlu', 8)
boru((0, h, h), (0, -h, -h), .04, 'IS_DisAlu', 6); [boru((0, -.35+i*.23, -h+.30), (-5, -.35+i*.23, -h+.30), .05 if i else .075, m, 6) for i, m in enumerate(('IS_Alu', 'IS_Koyu', 'IS_Turuncu', 'IS_Alu'))]   # ısı ve elektrik hatları
[k((x, 0, -h+.28), (.10, 1.3, .16), 'IS_DisAlu', pah=.01) for x in (-1.2, -3.8)]; ray(pi/2, -.3, -4.7, h, 'IS_Sari'); k((-2.5, h+.03, 0), (1.1, .09, .8), 'IS_DisBeyaz', pah=.02); yaz('SM_ITV_6_Kafes')
# ksenon tankı (merkez), r 1.32: sekiz tane, 77 m3
temizle(); kure((0, 0, 0), 1.32, 'IS_Folyo', 32); halka(0, 1.33, .05, 'IS_DisAlu', 36); [boru((e*.2, 0, 1.2), (e*.55, 0, 1.75), .05, 'IS_DisAlu', 8) for e in (-1, 1)]; boru((1.25, 0, 0), (1.55, 0, 0), .08, 'IS_Alu', 10); yaz('SM_ITV_6_Ksenon')
# itici kolu: +Y yönünde 14 m, ucunda 10 iticilik çerçeve (iticiler ayrı model)
temizle(); [boru((x, 2.2, z), (x, 11.2, z), .06, 'IS_DisAlu', 8) for x, z in ((-.6, -.6), (.6, -.6), (0, .6))]
for i in range(7): y = 2.2+i*1.5; T_ = [(-.6, y, -.6), (.6, y, -.6), (0, y, .6)]; [boru(a, b, .04, 'IS_DisAlu', 6) for a, b in zip(T_, T_[1:]+T_[:1])]; [boru(T_[j], (T_[(j+1) % 3][0], y+1.5, T_[(j+1) % 3][2]), .03, 'IS_DisAlu', 6) for j in range(3)] if i < 6 else None
k((.10, 12.9, 0), (.42, 3.6, 2.2), 'IS_DisBeyaz', pah=.05); k((-.16, 12.9, 0), (.10, 3.5, 2.1), 'IS_Koyu', pah=.02); [k((.38, 11.6+i*.85, z), (.30, .60, .7), 'IS_DisAlu', pah=.03) for i in range(4) for z in (-.55, .55)]
yol([(.55, 2.3, 0), (.75, 6.0, 0), (.75, 11.3, 0)], .07, 'IS_Turuncu', 8); isiklik(0, 0, 14.75); yaz('SM_ITV_6_Kol')
# Hall iticisi: çap 0.62, halka kanal, ortada katot; -X yönüne püskürtür
temizle(); disk([(.0001, .12), (.31, .12), (.31, -.14), (.285, -.16), (.255, -.16), (.255, -.02), (.175, -.02), (.175, -.16), (.05, -.16), (.05, -.20), (.0001, -.20)], 36, 'IS_Koyu'); disk([(.253, -.15), (.253, -.025), (.177, -.025), (.177, -.15)], 36, 'IS_Seramik'); yaz('SM_ITV_6_Itici')
temizle(); mesh('p', [(-.15, r*C(2*pi*i/36), r*S(2*pi*i/36)) for i in range(36) for r in (.177, .253)], [(i*2, i*2+1, (i+1) % 36*2+1, (i+1) % 36*2) for i in range(36)], [[(i/36, 0), (i/36, 1), ((i+1)/36, 1), ((i+1)/36, 0)] for i in range(36)], 0, ['IS_Iyon']); yaz('SM_ITV_6_Isi')
# ================================================= radyatör paneli 10 x 2.5 m (merkez alt kenar ortası, +Z yönünde uzar), 64 tane
temizle(); k((0, 0, 1.25), (9.84, .045, 2.40), 'IS_Radyator', pah=.008); [boru((-4.6+i*.92, 0, .02), (-4.6+i*.92, 0, 2.48), .034, 'IS_Radyator', 6) for i in range(11)]; [k((0, 0, z), (9.9, .085, .07), 'IS_DisAlu', pah=.01) for z in (.035, 2.465)]; [k((x, 0, .0), (.22, .16, .16), 'IS_Alu', pah=.02) for x in (-4.4, 0, 4.4)]; yaz('SM_ITV_7_Panel')
# ================================================= 7: üreteçler (-112 .. -122)
temizle(); h = 2.0
for y, z in ((h, h), (-h, h), (-h, -h), (h, -h)): boru((-112, y*1.1, z*1.1), (-121.6, y*.62, z*.62), .09, 'IS_DisAlu', 10)
for x, f in ((-112, 1.1), (-116.8, .86), (-121.6, .62)): Q = [(x, y*f*h, z*f*h) for y, z in ((1, 1), (-1, 1), (-1, -1), (1, -1))]; [boru(a, b, .08, 'IS_DisAlu', 8) for a, b in zip(Q, Q[1:]+Q[:1])]
for i in range(4):
    a = i*pi/2; y, z = 1.15*C(a), 1.15*S(a)
    disk([(.0001, -112.9), (.30, -112.9), (.52, -113.3), (.52, -114.3), (.36, -114.5), (.36, -115.5), (.62, -115.8), (.62, -117.0), (.30, -117.4), (.0001, -117.4)], 28, 'IS_DisAlu', (0, y, z)); [halka(x, .54, .035, 'IS_Alu', 28, (y, z)) for x in (-113.5, -114.1)]
    yol([(-117.2, y, z), (-118.3, y*.9, z*.9), (-119.6, y*.45, z*.45)], .16, 'IS_Folyo', 12); yol([(-113.2, y*1.35, z*1.35), (-112.4, y*1.6, z*1.6), (-111.8, y*1.5, z*1.5)], .12, 'IS_Alu', 10)
disk([(.0001, -118.9), (.75, -119.0), (.85, -119.3), (.85, -121.2), (.75, -121.5), (.0001, -121.6)], 36, 'IS_Folyo'); [halka(x, .87, .05, 'IS_DisAlu', 36) for x in (-119.4, -121.1)]; yaz('SM_ITV_7_Uretec')
# ================================================= 8: gölge kalkanı ve reaktör (-122 .. -128)
temizle(); disk([(.0001, -121.7), (1.62, -121.7), (1.70, -121.8), (1.52, -123.3), (1.42, -123.4), (.0001, -123.4)], 48, 'IS_Kalkan'); [halka(x, r, .04, 'IS_DisAlu', 48) for x, r in ((-122.2, 1.68), (-122.8, 1.61))]
[boru((-121.6, 1.24*C(a), 1.24*S(a)), (-125.0, .80*C(a), .80*S(a)), .05, 'IS_DisAlu', 8) for a in [i*pi/3 for i in range(6)]]
disk([(.0001, -124.4), (.58, -124.5), (.68, -124.8), (.68, -126.7), (.58, -127.1), (.0001, -127.3)], 40, 'IS_Reaktor'); [halka(x, .70, .035, 'IS_DisAlu', 40) for x in (-124.95, -125.75, -126.55)]
for i in range(12): a = i*pi/6; boru((-124.75, .77*C(a), .77*S(a)), (-126.8, .77*C(a), .77*S(a)), .085, 'IS_DisAlu', 10); boru((-123.4, .70*C(a), .70*S(a)), (-124.7, .77*C(a), .77*S(a)), .022, 'IS_Alu', 6)   # 12 denetim tamburu ve milleri
for s in (-1, 1): yol([(-121.5, s*.4, -.3), (-122.5, s*1.75, -.5), (-123.6, s*1.45, -.4), (-124.7, s*.40, -.2)], .10, 'IS_Folyo', 10)
disk([(.30, -127.2), (.30, -127.7), (.12, -128.0), (.0001, -128.0)], 20, 'IS_DisAlu'); yaz('SM_ITV_8_Reaktor')
json.dump(TOPLAM, open(OUTI+'/ucgen.json', 'w'), indent=1); print(TOPLAM)
KAC = {'SM_ITV_6_Kafes': 11, 'SM_ITV_6_Ksenon': 8, 'SM_ITV_6_Kol': 2, 'SM_ITV_6_Itici': 20, 'SM_ITV_6_Isi': 20, 'SM_ITV_7_Panel': 64}; print('toplam yuz', sum(v*KAC.get(q, 1) for q, v in TOPLAM.items()))
