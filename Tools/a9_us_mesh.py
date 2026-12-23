# Ay üssü modelleri: basılan kabuklar (katman katman), ithal modüller ve iç mekânlar, robotlar, kargo araçları, kasalar. Tamamı bu projede üretildi.
#   python3 Tools/a9_us_mesh.py Kaynak_Varliklar/Moonbase [ad süzgeci]     metre, +Z yukarı, kapı +X yönünde
# Basılan kabuk: UV0.x = katman içindeki yol (0..1), UV0.y = katman + 0.5. M_MB_Baski bu değerle keser; ucun yolu A9BasePaths.inl içine yazılır.
import sys, math, os, random
OUT = os.path.abspath(sys.argv[1]); SUZ = sys.argv[2] if len(sys.argv) > 2 else ''; BURA = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT + '/Modeller', exist_ok=True)
_t = open(os.path.join(BURA, 'a9_yasayan_ay_mesh.py'), encoding='utf-8').read().split('# ---- ay aracı gövdesi')[0].replace("sys.argv = [sys.argv[0], OUT + '/Modeller/', '-']", "sys.argv = [sys.argv[0], OUT + '/Modeller', '-']")
sys.argv = [sys.argv[0], OUT]; exec(_t)
_yaz = yaz
def yaz(ad):
    if SUZ in ad: _yaz(ad)
BA, IC, IS, CM, BI, EK, KO, TU, CA, TE = 'MB_Baski', 'MB_Ic', 'MB_Isik', 'MB_Cam', 'MB_Bitki', 'MB_Ekran', 'EX_Koyu', 'EX_Turuncu', 'EX_Cam', 'EX_Tel'
YOL = {}
def cap(p): return [math.hypot(p[i+1][0]-p[i][0], p[i+1][1]-p[i][1]) for i in range(len(p)-1)]
TEM = 3   # zemin altında kalan temel katmanı (eğimli yerde boşluk kalmasın)
HACIM = {}
def kabuk(ad, duzey, N, h=.2, t=.55, z0=0.):
    if ad != 'LANDING': d0 = duzey; duzey = lambda i: d0(max(0, i-TEM)); N += TEM; z0 = -TEM*h
    HACIM[ad] = sum(sum(sum(cap(p)) for p in duzey(i)) for i in range(N))*h*t
    kabuk_(ad, duzey, N, h, t, z0)
def keskin(o, derece=26.):
    """Yuvarlak duvar yatayda pürüzsüz, kordon kenarları keskin: düz gölgelemede duvar dikey dilimlere bölünüyordu."""
    m = o.data; E = {}
    for f in m.polygons:
        for k_ in f.edge_keys: E.setdefault(k_, []).append(f.normal.copy())
    s = m.attributes.get('sharp_edge') or m.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE')
    for e in m.edges: N_ = E.get(tuple(sorted(e.vertices)), []); s.data[e.index].value = len(N_) != 2 or N_[0].dot(N_[1]) < math.cos(math.radians(derece))
def kabuk_(ad, duzey, N, h, t, z0):
    """duzey(i) -> [(x, y), ...] yolları (kopuk parçalar ayrı liste). Her katman kapalı bir kordondur."""
    yeni(); V = []; F = []; U = []; ornek = []
    for i in range(N):
        yl = duzey(i); top = sum(sum(cap(p)) for p in yl) or 1; gec = 0; z = z0(i) if callable(z0) else z0 + i*h; hh = h; tum = []
        for p in yl:
            kapali = math.dist(p[0], p[-1]) < 1e-6; n = len(p); b = len(V); c = cap(p); s = gec
            for j in range(n):
                q0 = p[j-1] if j else (p[-2] if kapali else p[0]); q1 = p[j+1] if j < n-1 else (p[1] if kapali else p[-1])
                dx, dy = q1[0]-q0[0], q1[1]-q0[1]; L = math.hypot(dx, dy) or 1; nx, ny = dy/L, -dx/L
                w = t*(1 + .035*math.sin(i*2.1 + j*.9))
                for o, dz in ((-.5, .15), (-.5, .85), (-.44, 1), (.44, 1), (.5, .85), (.5, .15), (.44, 0), (-.44, 0)): V.append((p[j][0]+nx*w*o, p[j][1]+ny*w*o, z+dz*hh))
                tum.append((p[j][0], p[j][1], z+hh))
            for j in range(n-1):
                a0, a1 = s/top, (s+c[j])/top; s += c[j]
                for m in range(8): m2 = (m+1) % 8; F.append((b+j*8+m, b+(j+1)*8+m, b+(j+1)*8+m2, b+j*8+m2)); U.append([(a0, i+.5), (a1, i+.5), (a1, i+.5), (a0, i+.5)])
            if not kapali:
                F.append(tuple(b+m for m in range(8))); U.append([(gec/top, i+.5)]*8); F.append(tuple(b+(n-1)*8+m for m in reversed(range(8)))); U.append([(s/top, i+.5)]*8)
            gec = s
        # ucun yolu: katman başına 17 nokta
        d = [0]
        for a, b_ in zip(tum, tum[1:]): d.append(d[-1]+math.dist(a[:2], b_[:2]))
        for q in range(17):
            x = d[-1]*q/16; j = next((e for e in range(len(d)-1) if d[e+1] >= x-1e-9), len(d)-2); f = (x-d[j])/((d[j+1]-d[j]) or 1); ornek.append([round((tum[j][e]*(1-f)+tum[j+1][e]*f)*100) for e in range(3)])
    YOL[ad] = (N, ornek); o = mesh('kabuk', V, F, U, 0, [BA], smooth=True); keskin(o); yaz('SM_MB_%s_Kabuk' % ad)
def daire(r, bos=0., n=44, a0=0., rx=1., ry=1.):
    """bos: kapı boşluğunun yarı genişliği (m); 0 = kapalı halka"""
    if bos <= 0: return [(r*rx*C(2*pi*j/n), r*ry*S(2*pi*j/n)) for j in range(n)] + [(r*rx, 0.)]
    g = math.asin(min(.95, bos/r)); return [(r*rx*C(g+(2*pi-2*g)*j/n), r*ry*S(g+(2*pi-2*g)*j/n)) for j in range(n+1)]
def sirala(p, q, n=8): return [(p[0]+(q[0]-p[0])*i/n, p[1]+(q[1]-p[1])*i/n) for i in range(n+1)]
def kir(*L, n=8):
    o = []
    for a, b in zip(L, L[1:]): o += sirala(a, b, n)[(1 if o else 0):]
    return o
def cokgen(r, k_, bos, a0=0.):
    P = [(r*C(a0+2*pi*i/k_), r*S(a0+2*pi*i/k_)) for i in range(k_)]; x = r*C(pi/k_); return kir((x, bos), *[P[i % k_] for i in range(0, k_)], (x, -bos), n=5)
KAPI = 1.15   # kabuktaki boşluğun yarısı
# ================================================= kabuklar
kabuk('HAB', lambda i: [daire(5.7*math.sqrt(max(.02, 1-((i*.2)/5.0)**2)), KAPI if i < 14 else 0.)], 23)
kabuk('SCI', lambda i: [cokgen(5.6, 8, KAPI, pi/8) if i < 14 else cokgen(5.6, 8, 0.02, pi/8)], 17)
kabuk('POWER', lambda i: [kir((2.0, .9), (2.0, 2.2), (-2.4, 2.2), (-2.4, -2.2), (2.0, -2.2), (2.0, -.9))], 12)
kabuk('ISRU', lambda i: [daire(2.5 - .035*i, 0., 30), kir((4.6, 3.4), (-3.6, 3.4), (-3.6, -3.4), (0., -3.4))] if i < 9 else [daire(2.5 - .035*i, 0., 30)], 17, t=.45)
kabuk('GARAGE', lambda i: [kir(*[(x, s*4.3*math.sqrt(max(.05, 1-((i*.2)/5.4)**2))) for x, s in ((5., 1), (-5., 1), (-5., -1), (5., -1))], n=9)], 23)
kabuk('COMMS', lambda i: [kir((2.0, KAPI), (2.0, 2.0), (-2.0, 2.0), (-2.0, -2.0), (2.0, -2.0), (2.0, -KAPI))] if i < 13 else [kir((2.0, .01), (2.0, 2.0), (-2.0, 2.0), (-2.0, -2.0), (2.0, -2.0), (2.0, -.01))], 14, t=.45)
kabuk('MED', lambda i: [daire(4.6 - .02*i*(i > 12), KAPI if i < 13 else 0., 44, rx=1.18, ry=.86)], 16)
def uzun(L, W, r, bos):
    p = [(L, bos), (L, W-r)] + [(L-r+r*C(a), W-r+r*S(a)) for a in (.5, 1.05)] + [(L-r, W), (-L+r, W)] + [(-L+r-r*S(a), W-r+r*C(a)) for a in (.5, 1.05)] + [(-L, W-r)]
    return kir(*(p + [(x, -y) for x, y in reversed(p)]), n=3)
kabuk('GREEN', lambda i: [uzun(7.6, 3.4, 1.2, KAPI)], 9, t=.75)
kabuk('STORAGE', lambda i: [kir((3.2, 5.4), (-3.2, 5.4), (-3.2, -5.4), (3.2, -5.4)), kir((3.2, 1.8), (-2.9, 1.8), n=6), kir((3.2, -1.8), (-2.9, -1.8), n=6)], 12)
kabuk('LANDING', lambda i: [daire(10.9, 0., 56)] if i < 4 else ([daire(.55+(i-4)*.55, 0., 24+i)] if i < 24 else [daire(14.2, 2.2, 56)]), 36, h=.14, t=.56, z0=lambda i: (i-4)*.14 if i < 4 else (-.02 if i < 24 else (i-28)*.14))
if not SUZ or 'Kabuk' in SUZ:
    AD = ['HAB', 'SCI', 'POWER', 'ISRU', 'GARAGE', 'COMMS', 'MED', 'GREEN', 'STORAGE', 'LANDING']
    with open(os.path.join(BURA, '../Source/Aether9/Private/Moonbase/A9BasePaths.inl'), 'w') as f:
        f.write('// Tools/a9_us_mesh.py üretir: yazıcı ucunun yolu. Katman başına 17 nokta, cm, yapı yerelinde.\n')
        for a in AD: f.write('static const int16 Path%s[] = { %s };\n' % (a, ','.join(str(v) for p in YOL[a][1] for v in p)))
        f.write('struct FPathRow { int32 Layers; float VolumeM3; const int16* P; };\nstatic const FPathRow PathRows[] = { %s };\n' % ', '.join('{ %d, %.1ff, Path%s }' % (YOL[a][0], HACIM[a], a) for a in AD))
# ================================================= iç mekân takımı
ZF = .30
def zemin(pts, ust=ZF, alt=-.7, mat=IC):
    n = len(pts); V = [(x, y, ust) for x, y in pts] + [(x, y, alt) for x, y in pts]; F = [tuple(range(n))] + [(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)]
    return mesh('zemin%d' % random.randrange(9**9), V, F, [[(V[a][0], V[a][1]) for a in f] for f in F], [0]+[1]*n, [mat, KO], smooth=False)
def duvar(pts, z0, z1, mat=IC, kap=True):
    """pts boyunca dik perde (iki yüzlü malzeme)"""
    V = []; F = []; n = len(pts)
    for x, y in pts: V += [(x, y, z0), (x, y, z1)]
    for i in range(n-1): F.append((i*2, i*2+2, i*2+3, i*2+1))
    return mesh('duvar%d' % random.randrange(9**9), V, F, [[(V[a][0]+V[a][1], V[a][2]) for a in f] for f in F], 0, [mat])
def tavan(pts, z, mat=IC): n = len(pts); return mesh('tavan%d' % random.randrange(9**9), [(x, y, z) for x, y in pts], [tuple(range(n))], [[(x, y) for x, y in pts]], 0, [mat], smooth=False)
def lamba(x, y, z, L=1.2, rz=0): k((x, y, z), (L, .12, .05), IS, rz=rz)
def kilit(x0, L=2.3, gen=.95, yuk=2.45):
    """hava kilidi tüneli: x0'dan +X yönünde; dış kapak ayrı modeldir"""
    x1 = x0+L; k(((x0+x1)/2, 0, ZF-.1), (L, gen*2, .2), IC)
    for s in (-1, 1): k(((x0+x1)/2, s*(gen+.05), ZF+yuk/2), (L, .10, yuk), 'EX_Beyaz'); boru((x0+.1, s*(gen-.06), ZF+1.1), (x1-.1, s*(gen-.06), ZF+1.1), .018, TU)
    k(((x0+x1)/2, 0, ZF+yuk+.05), (L, gen*2+.2, .10), 'EX_Beyaz'); lamba((x0+x1)/2, 0, ZF+yuk-.03, .9)
    for x in (x0, x1):   # çerçeve
        for s in (-1, 1): k((x, s*(gen+.12), ZF+yuk/2), (.16, .30, yuk+.3), AL)
        k((x, 0, ZF+yuk+.16), (.16, gen*2+.5, .26), AL)
    for i in range(3): k((x1+.25+i*.42, 0, ZF-.10-i*.12), (.44, 1.5, .08), 'EX_Tel')   # basamak
    k((x1+.10, gen+.33, 1.35), (.10, .26, .36), KO); k((x1+.155, gen+.33, 1.40), (.01, .18, .16), EK)   # dış panel
def ic_daire(r, n=32, rx=1., ry=1., g=.95): return daire(r, g, n, rx=rx, ry=ry)
def masa(x, y, w, d, z=.74, mat=AL): k((x, y, ZF+z), (w, d, .04), mat); [boru((x+a*(w/2-.06), y+b*(d/2-.06), ZF), (x+a*(w/2-.06), y+b*(d/2-.06), ZF+z), .02) for a in (-1, 1) for b in (-1, 1)]
def tabure(x, y): lathe('tab%d' % random.randrange(9**9), [(.0001, .46, 0), (.18, .46, .4), (.18, .41, .6), (.03, .40, .8), (.03, .02, .9), (.2, 0, 1)], 12, [KO], x0=(x, y, ZF))
def konsol(x, y, rz, n=2):
    c, s = C(rz), S(rz); k((x, y, ZF+.42), (.55, .62*n, .84), 'EX_Beyaz', rz=rz)
    for i in range(n): d = (i-(n-1)/2)*.60; k((x+.10*c-d*s, y+.10*s+d*c, ZF+1.16), (.06, .52, .38), KO, rz=rz); k((x+.135*c-d*s, y+.135*s+d*c, ZF+1.16), (.012, .46, .32), EK, rz=rz)
def raf(x, y, rz, w=1.6, kat=4, dolu=1.):
    c, s = C(rz), S(rz)
    for e in (-1, 1):
        for f in (-1, 1): boru((x+f*.2*c-e*w/2*s, y+f*.2*s+e*w/2*c, ZF), (x+f*.2*c-e*w/2*s, y+f*.2*s+e*w/2*c, ZF+2.0), .016)
    for i in range(kat):
        z = ZF+.15+i*.55; k((x, y, z), (.44, w, .02), AL, rz=rz)
        for j in range(4):
            if random.random() < dolu*.8: d = (j-1.5)*w/4.3; hh = random.uniform(.18, .38); k((x-d*s, y+d*c, z+.01+hh/2), (.32, w/4.8, hh), random.choice(['EX_Beyaz', 'EX_Beyaz', AL, TU, KO]), rz=rz)
def ranza(x, y, rz):
    c, s = C(rz), S(rz)
    for z in (.45, 1.45): k((x, y, ZF+z), (.85, 2.0, .10), IC, rz=rz); k((x, y, ZF+z+.10), (.76, 1.9, .10), 'EX_Beyaz', rz=rz); k((x+.0*c-.75*s, y+.0*s+.75*c, ZF+z+.19), (.45, .34, .09), TU, rz=rz)
    for e in (-1, 1): k((x-e*1.02*s, y+e*1.02*c, ZF+1.05), (.87, .04, 2.1), IC, rz=rz)
# ================================================= modüller
def modul_hab():
    yeni(); r = 4.75; p = ic_daire(r); zemin(p); duvar(p, ZF, 2.75)
    lathe('isiklik', [(2.05, 4.35, 0), (2.05, 4.95, .5), (1.6, 5.15, .7)], 24, ['EX_Beyaz']); lathe('fener', [(1.6, 5.15, 0), (1.2, 5.42, .5), (.0001, 5.55, 1)], 24, [CM]); lathe('halka', [(1.62, 4.38, 0), (1.62, 5.15, 1)], 24, [IS])
    k((4.72, 0, 2.77+.0), (.30, 2.3, .20), AL); kilit(4.6)
    ranza(-3.6, -1.6, -.42); ranza(-3.6, 1.6, .42); duvar([(-2.4, -3.9), (-2.4, -1.0)], ZF, ZF+2.1, IC); duvar([(-2.4, 1.0), (-2.4, 3.9)], ZF, ZF+2.1, IC)
    masa(.6, 0, 1.5, 1.0); [tabure(*q) for q in ((.6, .85), (.6, -.85), (-.5, 0), (1.75, .1))]
    k((.75, .15, ZF+.80), (.22, .3, .05), 'EX_Beyaz'); k((.35, -.2, ZF+.83), (.10, .10, .12), TU)
    k((.2, 3.95, ZF+.45), (2.6, .62, .90), 'EX_Beyaz'); k((.2, 3.95, ZF+.92), (2.64, .66, .04), KO); k((.2, 4.2, ZF+1.65), (2.4, .34, .55), 'EX_Beyaz'); k((-.4, 3.63, ZF+.55), (.5, .02, .4), EK)   # mutfak
    raf(1.6, -3.85, pi/2, 1.8); konsol(3.3, -2.6, -.72+pi, 2); k((3.35, 2.7, ZF+1.0), (.5, .9, 2.0), 'EX_Beyaz', rz=.68)   # giysi dolabı
    for a in range(6): b = 2*pi*a/6+.3; lamba(3.0*C(b), 3.0*S(b), 3.92, .8, b+pi/2)
    yaz('SM_MB_HAB_Modul')
def modul_sci():
    yeni(); r = 5.05; p = ic_daire(4.95, 32); zemin(p); duvar(p, ZF, 3.35); lathe('tav', [(4.95, 3.35, 0), (3.0, 3.40, 1)], 32, [IC]); lathe('cati', [(5.9, 3.40, 0), (5.6, 3.62, .3), (3.1, 3.72, 1)], 8, ['EX_Beyaz']).rotation_euler = (0, 0, pi/8)
    lathe('kupola', [(3.0+0, 3.40, 0), (3.0, 3.75, .1), (2.75, 4.7, .4), (1.9, 5.6, .7), (.0001, 6.05, 1)], 24, [CM])
    for i in range(12):
        a = 2*pi*i/12; q = [(3.02, 3.7), (2.77, 4.7), (1.92, 5.6), (.05, 6.07)]
        for (r0, z0), (r1, z1) in zip(q, q[1:]): boru((r0*C(a), r0*S(a), z0), (r1*C(a), r1*S(a), z1), .035)
    torus('hk', 2.77, .035, 24, 6, [AL], 4.7); kilit(4.75)
    boru((0, 0, ZF), (0, 0, ZF+2.6), .12, 'EX_Beyaz', 16); dondur('tele', [(.0001, -1.1, 0), (.30, -1.1, 0), (.30, .9, 1), (.34, .9, 1), (.34, 1.1, 1), (.28, 1.1, 1), (.28, .3, 1), (.0001, .3, 1)], 24, ['EX_Beyaz'], 'x', (0, 0, ZF+3.15)).rotation_euler = (0, .75, .6)
    for a in (1.15, 1.95, 2.75, 3.55, 4.35, 5.15):
        x, y = 4.25*C(a), 4.25*S(a); k((x, y, ZF+.45), (.75, 2.3, .90), 'EX_Beyaz', rz=a); k((x, y, ZF+.92), (.80, 2.34, .04), KO, rz=a)
        for j in range(3): d = (j-1)*.7; hh = random.uniform(.16, .42); k((x-d*S(a), y+d*C(a), ZF+.94+hh/2), (.34, .36, hh), random.choice([AL, 'EX_Beyaz', KO]), rz=a); k((x-.18*C(a)-d*S(a), y-.18*S(a)+d*C(a), ZF+1.0+hh*.4), (.02, .22, hh*.5), EK, rz=a)
    k((1.9, -1.6, ZF+.55), (1.0, .8, 1.1), CA); [lathe('num%d' % i, [(.0001, .0, 0), (.09, 0, 0), (.07, .12, 1), (.0001, .14, 1)], 7, ['EX_Tas_1'], x0=(1.6+i*.3, -1.6, ZF+1.1)) for i in range(3)]
    for a in range(8): b = 2*pi*a/8; lamba(4.0*C(b), 4.0*S(b), 3.33, .9, b+pi/2)
    yaz('SM_MB_SCI_Modul')
def modul_power():
    yeni(); k((-.2, 0, .10), (4.2, 4.2, .12), KO); k((-.2, 0, 2.50), (5.0, 5.0, .14), 'EX_Beyaz'); lamba(-.2, 0, 2.40, 1.6)
    for y in (-1.5, -.5, .5, 1.5):
        k((-1.6, y, 1.05), (.9, .86, 1.75), AL)
        for i in range(4): k((-1.14, y, .42+i*.40), (.03, .70, .30), KO); k((-1.12, y+.24, .42+i*.40), (.01, .08, .05), IS)
    k((.3, 1.75, .95), (1.2, .4, 1.6), 'EX_Beyaz'); k((.3, 1.54, 1.25), (.7, .02, .4), EK)
    for i in range(5): k((-4.0, -2.0+i*1.0, 1.6), (.05, .94, 2.2), 'EX_Beyaz'); boru((-4.0, -2.0+i, 0), (-4.0, -2.0+i, .6), .03)   # ışınım panelleri
    boru((-4.0, -2.4, .55), (-4.0, 2.4, .55), .04); boru((-2.7, 0, .45), (-4.0, 0, .55), .04)
    yaz('SM_MB_POWER_Modul')
    yeni(); boru((0, 0, -.4), (0, 0, 2.0), .07, AL, 12); [boru((.7*C(a), .7*S(a), 0), (0, 0, 1.0), .025) for a in (0, 2.09, 4.19)]
    boru((0, -1.4, 2.0), (0, 1.4, 2.0), .05); boru((0, 0, 2.0), (0, 0, 6.6), .04)
    for s in (-1, 1): k((0, s*.78, 4.35), (.03, 1.42, 4.4), PA); k((-.03, s*.78, 4.35), (.02, 1.46, 4.44), AL)
    yaz('SM_MB_Gunes')
def modul_isru():
    yeni()
    for s in (-1, 1): boru((4.2, s*.35, .35), (.2, s*.35, 4.3), .05); [boru((4.2-4.0*t/8, -.35, .35+3.95*t/8), (4.2-4.0*t/8, .35, .35+3.95*t/8), .025) for t in range(9)] if s > 0 else 0
    k((2.2, 0, 2.40), (5.4, .52, .03), KO, ry=.779); k((4.4, 0, .45), (1.0, 1.3, .7), 'EX_Turuncu'); boru((2.2, -.5, 0), (2.2, -.35, 2.3), .05); boru((2.2, .5, 0), (2.2, .35, 2.3), .05); k((0, 0, 3.55), (1.6, 1.6, .25), AL)
    for x, r, h_ in ((-2.2, .55, 4.6), (-.9, .42, 3.6)): lathe('kolon%d' % h_, [(.0001, .3, 0), (r, .3, 0), (r, h_, 1), (r*.6, h_+.35, 1), (.0001, h_+.42, 1)], 20, ['EX_Folyo'], x0=(x, 2.5+.0, 0)); torus('t%d' % h_, r+.02, .05, 20, 6, [AL], h_*.6, c=(x, 2.5))
    for x in (1.2, 2.9): bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=.78, location=(x, 2.4, 1.35)); bpy.context.object.data.materials.append(bpy.data.materials.get('EX_Beyaz') or bpy.data.materials.new('EX_Beyaz')); bpy.ops.object.shade_smooth(); [boru((x+.5*C(a), 2.4+.5*S(a), 0), (x+.45*C(a), 2.4+.45*S(a), .9), .035) for a in (.8, 2.4, 3.9, 5.5)]
    boru((-2.2, 2.5, 5.0), (-.9, 2.5, 4.0), .05); boru((-.9, 2.5, 1.0), (1.2, 2.4, 1.35), .04); boru((1.2, 2.4, 2.1), (2.9, 2.4, 2.1), .04); boru((-2.2, 2.0, .8), (-1.6, 1.6, .8), .05)
    k((3.6, -2.4, .75), (1.4, .9, 1.4), 'EX_Beyaz'); k((3.6, -2.87, 1.0), (.8, .02, .45), EK); k((-.6, -2.9, .35), (2.6, .8, .5), KO)
    yaz('SM_MB_ISRU_Modul')
def modul_garage():
    yeni(); zemin(kir((5.0, 3.6), (-4.6, 3.6), (-4.6, -3.6), (5.0, -3.6), n=1), .06, -.6, KO); k((0, 0, 4.72), (10.4, 5.0, .16), 'EX_Beyaz')
    for x in (-4, -1.4, 1.4, 4): k((x, 0, 4.55), (.16, 4.6, .16), AL); lamba(x+.5, 0, 4.58, 1.0, pi/2)
    raf(-3.9, 2.0, 0, 2.2); raf(-3.9, -2.0, 0, 2.2); k((-1.5, 3.2, .5), (2.4, .6, .9), 'EX_Turuncu'); k((-1.5, 3.2, .97), (2.5, .66, .05), AL); k((2.6, -3.1, .75), (.8, .5, 1.4), 'EX_Beyaz'); k((2.6, -2.84, 1.05), (.5, .02, .3), EK); boru((2.6, -2.8, .5), (1.5, -2.2, .1), .025, KO)
    boru((-4.4, 0, 4.2), (4.6, 0, 4.2), .06); k((1.0, 0, 4.1), (.5, .3, .25), TU); boru((1.0, 0, 4.0), (1.0, 0, 3.0), .012)   # vinç
    for s in (-1, 1): k((5.05, s*2.2, 4.4), (.12, .5, .5), AL); k((2.4, s*1.35, .075), (5.0, .10, .01), TU)
    yaz('SM_MB_GARAGE_Modul')
def modul_comms():
    yeni(); zemin(kir((1.9, 1.7), (-1.75, 1.7), (-1.75, -1.7), (1.9, -1.7), n=1)); k((0, 0, 2.92), (4.7, 4.7, .16), 'EX_Beyaz'); lamba(0, 0, 2.82, 1.4)
    konsol(-1.35, 0, 0+pi*0, 4); tabure(-.5, .4); tabure(-.5, -.5); k((.8, 1.45, ZF+1.0), (1.2, .4, 1.9), AL); [k((.8, 1.24, ZF+.35+i*.32), (1.0, .02, .22), KO) for i in range(5)]
    for i in range(12):   # 14 m kafes direk
        z = 3.0+i*1.0; g = .42-.02*i
        for a in range(3): b, b2 = 2*pi*a/3, 2*pi*(a+1)/3; boru((-3.4+g*C(b), g*S(b), z if i else 0), (-3.4+(g-.02)*C(b), (g-.02)*S(b), z+1), .03); boru((-3.4+g*C(b), g*S(b), z), (-3.4+(g-.02)*C(b2), (g-.02)*S(b2), z+1), .014)
    boru((-3.4, 0, 14.9), (-3.4, 0, 17.0), .025); k((-3.4, 0, 17.0), (.14, .14, .14), IS)
    for a in range(3): b = 2*pi*a/3+.5; boru((-3.4, 0, 12), (-3.4+5.0*C(b), 5.0*S(b), 0), .008)
    yaz('SM_MB_COMMS_Modul')
    yeni(); lathe('canak', [(.05, 0, 0), (.6, .09, .3), (1.2, .36, .7), (1.6, .66, 1), (1.62, .67, 1), (1.2, .40, .7), (.6, .13, .3), (.05, .03, 0)], 32, ['EX_Beyaz']); [boru((1.5*C(a), 1.5*S(a), .6), (0, 0, 1.6), .018) for a in (0, 2.09, 4.19)]; lathe('bes', [(.0001, 1.5, 0), (.10, 1.5, 0), (.07, 1.75, 1), (.0001, 1.75, 1)], 12, [KO]); boru((0, 0, 0), (0, 0, -.6), .10, AL, 12)
    yaz('SM_MB_Canak')
def modul_med():
    yeni(); p = ic_daire(4.05, 32, 1.18, .84); zemin(p); duvar(p, ZF, 3.1); tavan([(x*1.24, y*1.24) for x, y in daire(4.05, 0, 32, rx=1.18, ry=.84)[:-1]], 3.12); tavan([(x*1.27, y*1.27) for x, y in daire(4.05, 0, 32, rx=1.18, ry=.84)[:-1]], 3.36, 'EX_Beyaz'); lathe('serit', [(5.0, 3.12, 0), (5.0, 3.36, 1)], 32, [TU]).scale = (1.20, .86, 1); kilit(4.65)
    k((-.6, 0, 3.55), (3.0, 1.6, .5), 'EX_Beyaz'); k((-.6, 0, 3.82), (2.4, .9, .06), KO)
    k((.0, 0, ZF+.45), (2.1, .55, .7), AL); k((.0, 0, ZF+.88), (2.2, .75, .14), 'EX_Beyaz'); k((.9, 0, ZF+.99), (.35, .5, .10), TU); boru((-.3, 0, 3.1), (-.3, 0, 2.75), .05); lathe('lm', [(.0001, 2.62, 0), (.42, 2.62, 0), (.36, 2.76, 1), (.0001, 2.78, 1)], 20, ['EX_Beyaz'], x0=(-.3, 0, 0)); lathe('lm2', [(.0001, 2.61, 0), (.36, 2.61, 1)], 20, [IS], x0=(-.3, 0, 0))
    torus('tar', .85, .14, 24, 10, ['EX_Beyaz']).rotation_euler = (0, pi/2, 0); bpy.context.scene.objects['tar'].location = (-2.9, 0, ZF+1.05); k((-2.9, 0, ZF+.12), (.5, 1.6, .24), 'EX_Beyaz')
    raf(1.4, 2.85, pi/2, 1.7); raf(-.8, 2.95, pi/2, 1.7); konsol(-.8, -2.75, pi/2, 3); k((2.4, -2.35, ZF+.45), (1.5, .55, .9), 'EX_Beyaz', rz=.25); k((2.4, -2.35, ZF+.92), (1.55, .6, .04), KO, rz=.25)
    for x in (-3, -1.2, 1.2, 3): lamba(x, 0+1.2, 3.08, 1.1); lamba(x, -1.2, 3.08, 1.1)
    yaz('SM_MB_MED_Modul')
def modul_green():
    yeni(); p = uzun(7.1, 2.9, 1.0, .95); zemin(p); duvar(p, ZF, 1.95); n = 10; V = []; F = []
    for x in (-7.15, 7.15):
        for i in range(n+1): a = pi*i/n; V.append((x, 2.95*C(a), 1.9+2.0*S(a)))
    for i in range(n): F.append((i, i+1, n+1+i+1, n+1+i))
    F += [tuple(range(n+1))]; mesh('cam', V, F, [[(0, 0)]*len(f) for f in F], 0, [CM], smooth=False)
    q = [(7.15, 2.95*C(pi*i/n), 1.9+2.0*S(pi*i/n)) for i in range(n+1)]; Kp = [v for v in q if abs(v[1]) >= .95 or v[2] > 3.0]; mesh('alin', [*q, (7.15, -1.0, 1.9), (7.15, -1.0, 2.9), (7.15, 1.0, 2.9), (7.15, 1.0, 1.9)], [tuple(list(range(n+1))+[11, 12, 13, 14])], [[(0, 0)]*15], 0, [CM], smooth=False)
    for x in [-7.15+i*14.3/8 for i in range(9)]:
        for i in range(n): a, b = pi*i/n, pi*(i+1)/n; boru((x, 2.95*C(a), 1.9+2.0*S(a)), (x, 2.95*C(b), 1.9+2.0*S(b)), .045)
    for a in (.0, .5, 1.05, pi/2, 2.09, 2.64, pi): boru((-7.15, 2.97*C(a), 1.9+2.02*S(a)), (7.15, 2.97*C(a), 1.9+2.02*S(a)), .03)
    kilit(7.0)
    for s in (-1, 1):
        for x in [-5.6+i*2.2 for i in range(6)]:
            for z in (.45, 1.25): k((x, s*1.95, ZF+z), (2.0, .9, .14), 'EX_Beyaz'); k((x, s*1.95, ZF+z+.07), (1.9, .8, .02), KO)
            for z in (.45, 1.25):
                for j in range(9):
                    px, py = x-.85+.21*j, s*(1.95+random.uniform(-.25, .25)); hh = random.uniform(.18, .42)
                    for r_ in (0, 1.2, 2.3): mesh('b%d' % random.randrange(9**9), [(px-.13*C(r_), py-.13*S(r_), ZF+z+.08), (px+.13*C(r_), py+.13*S(r_), ZF+z+.08), (px+.20*C(r_+.3), py+.20*S(r_+.3), ZF+z+.08+hh), (px-.20*C(r_+.3), py-.20*S(r_+.3), ZF+z+.08+hh)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], 0, [BI])
            k((x, s*1.95, ZF+1.13), (1.7, .10, .03), IS); k((x, s*1.95, ZF+2.15), (1.7, .10, .03), IS)
            for e in (-1, 1): boru((x+e*.98, s*2.35, ZF), (x+e*.98, s*2.35, ZF+2.2), .018); boru((x+e*.98, s*1.55, ZF), (x+e*.98, s*1.55, ZF+2.2), .018)
        boru((-6.6, s*2.45, ZF+.3), (6.2, s*2.45, ZF+.3), .03, TU)
    lathe('su', [(.0001, 0, 0), (.5, 0, 0), (.5, 1.5, 1), (.0001, 1.6, 1)], 18, ['EX_Beyaz'], x0=(-6.5, 0, ZF)); yaz('SM_MB_GREEN_Modul')
def modul_storage():
    yeni(); zemin(kir((3.4, 5.0), (-2.9, 5.0), (-2.9, -5.0), (3.4, -5.0), n=1), .05, -.6, KO)
    k((-.1, 0, 2.62), (6.4, 11.6, .10), 'EX_Tel'); [boru((x, -5.6, 2.52), (x, 5.6, 2.52), .06) for x in (-3.0, -.2, 2.8)]
    for y in (-3.6, 0, 3.6): raf(-2.2, y, 0, 2.6, 4, .9); lamba(.4, y, 2.5, 1.0); k((3.45, y-1.1, 1.2), (.05, .4, .3), TU)
    k((3.35, 1.8, 1.45), (.10, .30, .40), KO); k((3.41, 1.8, 1.5), (.01, .22, .2), EK); yaz('SM_MB_STORAGE_Modul')
def modul_landing():
    yeni()
    for i in range(12): a = 2*pi*i/12; x, y = 11.6*C(a), 11.6*S(a); k((x, y, .16), (.34, .34, .14), KO, rz=a); lathe('l%d' % i, [(.12, .23, 0), (.10, .33, .7), (.0001, .36, 1)], 12, [IS], x0=(x, y, 0))
    boru((12.8, 5.2, 0), (12.8, 5.2, 4.0), .06); k((12.8, 5.2, 4.1), (.35, .35, .25), TU); lathe('fn', [(.12, 4.22, 0), (.12, 4.5, .8), (.0001, 4.55, 1)], 12, [IS], x0=(12.8, 5.2, 0)); [k((12.9, 5.2, 2.0+i*.0), (.5, .7, .9), 'EX_Beyaz') for i in range(1)]
    for a in (pi/4, -pi/4): k((0, 0, .127), (7.0, .45, .012), 'EX_Beyaz', rz=a)
    torus('iz', 5.2, .001, 48, 4, ['EX_Beyaz'], .13); lathe('cizgi', [(5.0, .128, 0), (5.35, .128, 1)], 48, ['EX_Beyaz']); yaz('SM_MB_LANDING_Modul')
# ================================================= kapak, robotlar, kasalar, kargo araçları
def modul_lounge():
    """Seyir odası: arkada kapak, önde geniş cam kubbe, iki koltuk, radyo rafı. +X = Dünya yönü."""
    yeni(); R = 2.5; Z0 = .95; X0, X1 = -2.8, 1.0; n = 18
    def yay_(r, x): return [(x, r*C(pi*i/n), Z0+r*S(pi*i/n)) for i in range(n+1)]
    def kemer(r, mat, x0=X0, x1=X1): V = yay_(r, x0)+yay_(r, x1); return mesh('kemer%d' % random.randrange(9**9), V, [(i, i+1, n+2+i, n+1+i) for i in range(n)], [[(V[a][0], a % (n+1)*.4) for a in f] for f in [(i, i+1, n+2+i, n+1+i) for i in range(n)]], 0, [mat])
    kemer(R, 'EX_Folyo'); kemer(R-.12, IC)
    [k(((X0+X1)/2, s*(R-.06), (Z0+.0)/2+.18), (X1-X0, .12, Z0-.30), 'EX_Beyaz') for s in (-1, 1)]
    zemin([(X0, -R+.1), (X1, -R+.1)] + [(X1+(R-.1)*S(pi*i/14), -(R-.1)*C(pi*i/14)) for i in range(15)] + [(X1, R-.1), (X0, R-.1)], alt=.05, mat='MB_Zemin' if 0 else IC)
    k((-.35, 0, ZF+.012), (3.2, 2.5, .02), TU)   # halı
    # ön cam kubbe ve kaburgalar
    m_, q_ = 14, 9; V = []; F = []
    for j in range(q_+1):
        e = pi/2*j/q_
        for i in range(m_+1): a = -pi/2+pi*i/m_; V.append((X1+R*C(e)*C(a), R*C(e)*S(a), Z0+R*S(e)))
    for j in range(q_):
        for i in range(m_): F.append((j*(m_+1)+i, j*(m_+1)+i+1, (j+1)*(m_+1)+i+1, (j+1)*(m_+1)+i))
    mesh('kubbe', V, F, [[(0, 0)]*4 for f in F], 0, [CM])
    for i in (0, 3, 7, 11, 14):
        a = -pi/2+pi*i/m_
        for j in range(q_): e0, e1 = pi/2*j/q_, pi/2*(j+1)/q_; boru((X1+R*C(e0)*C(a), R*C(e0)*S(a), Z0+R*S(e0)), (X1+R*C(e1)*C(a), R*C(e1)*S(a), Z0+R*S(e1)), .032)
    for e in (0., .62):
        for i in range(m_): a0, a1 = -pi/2+pi*i/m_, -pi/2+pi*(i+1)/m_; boru((X1+R*C(e)*C(a0), R*C(e)*S(a0), Z0+R*S(e)), (X1+R*C(e)*C(a1), R*C(e)*S(a1), Z0+R*S(e)), .03 if e else .05)
    duvar([(X1+R*S(pi*i/14), -R*C(pi*i/14)) for i in range(15)], .05, Z0, 'EX_Beyaz')
    # arka duvar, kapak, basamak, ayaklar
    mesh('arka', yay_(R, X0), [tuple(range(n+1))], [[(0, 0)]*(n+1)], 0, ['EX_Beyaz'], smooth=False); mesh('arka2', yay_(R-.12, X0+.1), [tuple(range(n+1))], [[(0, 0)]*(n+1)], 0, [IC], smooth=False); k((X0+.05, 0, .5), (.12, 2*R-.1, .92), 'EX_Beyaz')
    k((X0-.04, 0, ZF+1.05), (.14, 1.16, 2.14), AL); k((X0-.10, 0, ZF+1.05), (.10, .98, 1.96), 'EX_Beyaz'); torus('cark', .16, .018, 20, 8, [TU]).location = (0, 0, 0); bpy.context.object.rotation_euler = (0, pi/2, 0); bpy.context.object.location = (X0-.19, 0, ZF+1.1)
    k((X0+.13, 0, ZF+1.05), (.10, 1.06, 2.04), AL); [k((X0-.35-i*.40, 0, ZF-.06-i*.13), (.42, 1.3, .06), 'EX_Tel') for i in range(2)]; k((X0-.03, .95, 1.5), (.10, .26, .36), KO); k((X0-.085, .95, 1.55), (.01, .18, .16), EK)
    for x in (-2.3, .6):
        for s in (-1, 1): boru((x, s*1.7, .12), (x, s*2.25, -.45), .06, AL, 12); lathe('ayak%d' % random.randrange(9**9), [(.0001, .10, 0), (.30, .06, .5), (.26, 0, 1)], 16, [AL], x0=(x, s*2.25, -.52))
    # koltuklar: alçak, kolçaklı
    for s in (-1, 1):
        x, y = -.15, s*.82
        k((x, y, ZF+.36), (.74, .66, .16), 'EX_Turuncu'); k((x-.40, y, ZF+.78), (.15, .66, .82), 'EX_Turuncu', ry=-.24); k((x-.52, y, ZF+1.24), (.12, .44, .20), 'EX_Turuncu', ry=-.24)
        for e in (-1, 1): k((x-.02, y+e*.39, ZF+.60), (.66, .07, .05), KO); boru((x+.26, y+e*.39, ZF), (x+.26, y+e*.39, ZF+.58), .02); boru((x-.30, y+e*.39, ZF), (x-.36, y+e*.39, ZF+.60), .02)
    lathe('sehpa', [(.0001, .44, 0), (.27, .44, .3), (.27, .41, .5), (.03, .40, .6), (.03, .03, .8), (.18, 0, 1)], 24, ['EX_Beyaz'], x0=(.55, 0, ZF)); lathe('kupa', [(.035, 0, 0), (.04, .09, .5), (.034, .09, .7), (.03, .01, 1)], 14, [KO], x0=(.60, .10, ZF+.44)); k((.48, -.08, ZF+.455), (.20, .14, .025), TU, rz=.3)
    # yan raflar: solda radyo (ayrı model), sağda kitaplar
    for s in (-1, 1): k((-1.15, s*2.02, ZF+.42), (2.1, .50, .84), 'EX_Beyaz'); k((-1.15, s*2.02, ZF+.86), (2.16, .54, .04), KO); [k((-1.85+j*.70, s*1.765, ZF+.42), (.62, .012, .70), IC) for j in range(3)]; [k((-1.85+j*.70, s*1.755, ZF+.66), (.16, .02, .025), AL) for j in range(3)]
    # AETHER9 WORLD RADIO alıcısı
    rx, ry, rz_ = -1.05, 2.02, ZF+.88
    k((rx, ry, rz_+.19), (.74, .32, .34), 'EX_Koyu'); k((rx, ry-.165, rz_+.19), (.70, .012, .30), AL); k((rx-.10, ry-.174, rz_+.265), (.44, .010, .085), EK); k((rx-.10, ry-.180, rz_+.265), (.006, .006, .080), TU)
    k((rx+.235, ry-.174, rz_+.19), (.17, .010, .26), 'EX_Tel'); k((rx, ry, rz_+.372), (.30, .05, .03), KO)
    for i, r_ in ((-.27, .038), (-.14, .026), (-.05, .026), (.06, .038)): o = lathe('dg%d' % int(i*100), [(.0001, .034, 0), (r_, .034, .4), (r_, 0, 1)], 20, [KO], x0=(0, 0, 0)); o.rotation_euler = (pi/2, 0, 0); o.location = (rx+i, ry-.170, rz_+.115)
    for s in (-1, 1): k((rx+s*.30, ry, rz_+.01), (.05, .26, .02), KO)
    x = -1.95
    while x < -.55: w = random.uniform(.03, .06); hh = random.uniform(.20, .29); k((x, -2.08, ZF+.88+hh/2), (w*.92, .20, hh), random.choice([TU, KO, 'EX_Beyaz', AL, IC])); x += w
    boru((-2.25, 1.95, ZF+.88), (-2.25, 1.95, ZF+1.35), .012, AL); lathe('abajur', [(.15, 0, 0), (.09, .22, 1)], 20, [IS], x0=(-2.25, 1.95, ZF+1.28)); lathe('ayakl', [(.0001, .02, 0), (.09, .02, .5), (.09, 0, 1)], 18, [KO], x0=(-2.25, 1.95, ZF+.88))
    [k((-1.6+i*1.3, 0, Z0+R-.20), (.8, .14, .04), IS) for i in range(2)]; [boru((X0+.2, s*1.9, Z0+1.42), (X1, s*1.9, Z0+1.42), .022, TU) for s in (-1, 1)]
    yaz('SM_MB_LOUNGE_Modul')
def parcalar():
    yeni(); k((0, 0, 1.2), (.10, 1.86, 2.42), 'EX_Beyaz'); [k((.06, 0, z), (.03, 1.6, .08), AL) for z in (.35, 1.2, 2.05)]; k((.07, 0, 1.72), (.02, .46, .34), CA); torus('v', .16, .02, 18, 6, [TU]).rotation_euler = (0, pi/2, 0); bpy.context.scene.objects['v'].location = (.12, 0, 1.15); yaz('SM_MB_Kapak')
    # robot şasisi (tekerlek: SM_EX_Arac_Teker, x ±1.14, y ±.92). Ölçüler oyun koduna bağlıdır: tabla z 1.15, tambur (1.95, 0, .42), kasa yatağı z .95
    def civata(P, r=.014, eks='z'):
        for p in P:
            o = lathe('cv%d' % random.randrange(9**9), [(r, 0, 0), (r, r*.8, .6), (.0001, r*.9, 1)], 6, [AL], x0=(0, 0, 0)); o.rotation_euler = {'z': (0, 0, 0), 'y': (-pi/2, 0, 0), '-y': (pi/2, 0, 0), 'x': (0, pi/2, 0), '-x': (0, -pi/2, 0)}[eks]; o.location = p
    def hortum(P, r=.013, m=KO, n=7):   # Catmull-Rom
        Q = [Vector(P[0])]+[Vector(p) for p in P]+[Vector(P[-1])]; L = []
        for i in range(1, len(Q)-2):
            for t in [j/5 for j in range(5)]: a, b_, c, d = Q[i-1:i+3]; L.append(.5*((2*b_)+(c-a)*t+(2*a-5*b_+4*c-d)*t*t+(3*b_-a-3*c+d)*t**3))
        L.append(Q[-1]); [boru(tuple(u), tuple(v), r, m, n) for u, v in zip(L, L[1:])]
    def silindir(p, q, r=.034):   # hidrolik/elektrikli itici: gövde ve parlak mil
        p, q = Vector(p), Vector(q); m_ = p.lerp(q, .56); boru(tuple(p), tuple(m_), r, KO, 12); boru(tuple(m_), tuple(q), r*.5, AL, 10); boru(tuple(p.lerp(q, .53)), tuple(p.lerp(q, .58)), r*1.18, AL, 12); [kure_(tuple(v), r*.9) for v in (p, q)]
    def kure_(c, r, m=AL): bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=r, location=c); o = bpy.context.object; o.data.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m)); return o
    def far(x, y, z, r=.06):
        o = lathe('far%d' % random.randrange(9**9), [(r*.6, -.09, 0), (r, -.04, .3), (r, .015, .6), (r*.86, .018, .7), (r*.84, .0, .8), (.0001, .0, 1)], 16, [KO]); o.rotation_euler = (0, pi/2, 0); o.location = (x, y, z); o = lathe('fc%d' % random.randrange(9**9), [(r*.8, .006, 0), (.0001, .010, 1)], 16, [IS]); o.rotation_euler = (0, pi/2, 0); o.location = (x, y, z)
    def sasi(kutu=True):
        k((0, 0, .72), (2.42, .98, .30), 'EX_Beyaz'); [k((0, s*.52, .60), (2.62, .09, .13), AL) for s in (-1, 1)]; [k((x, 0, .56), (.12, 1.0, .10), AL) for x in (-1.14, -.4, .4, 1.14)]
        for s in (-1, 1):   # yan paneller, kapak çizgileri, cıvatalar, hortumlar
            for i, (x, w) in enumerate(((-.78, .62), (-.08, .70), (.68, .62))): k((x, s*.497, .735), (w, .018, .20), 'EX_Beyaz' if i != 1 else KO); civata([(x+a*(w/2-.03), s*.507, .735+e*.075) for a in (-1, 1) for e in (-1, 1)], eks='-y' if s < 0 else 'y')
            [k((-.08, s*.512, .665+j*.030), (.60, .016, .010), AL) for j in range(6)]; hortum([(-1.02, s*.56, .69), (-.55, s*.585, .645), (.1, s*.57, .68), (.7, s*.59, .64), (1.02, s*.56, .69)]); [k((x, s*.572, .665), (.03, .035, .06), AL) for x in (-.6, 0, .6)]
            for x in (-1.14, 1.14):   # çift salıncak kolu, yay-amortisör, tekerlek motoru
                [boru((x+e*.13, s*.50, z0), (x+e*.035, s*.80, z1), .021, AL, 8) for e in (-1, 1) for z0, z1 in ((.60, .37), (.70, .50))]; k((x, s*.805, .43), (.12, .05, .22), AL); boru((x, s*.77, .42), (x, s*.90, .42), .092, KO, 18); boru((x, s*.79, .42), (x, s*.83, .42), .108, AL, 18); silindir((x, s*.54, .90), (x, s*.77, .53), .026)
                for j in range(6): t = j/6; c = Vector((x, s*.54, .90)).lerp(Vector((x, s*.77, .53)), .12+t*.42); o = torus('yay%d' % random.randrange(9**9), .040, .006, 14, 5, [TU]); o.rotation_euler = (s*-.55, 0, 0); o.location = c
                k((x, s*.50, .92), (.14, .10, .06), AL); hortum([(x*.92, s*.52, .74), (x*.95, s*.66, .68), (x, s*.80, .54)], .010); k((x, s*.94, .885), (.86, .26, .012), 'EX_Beyaz'); [k((x+e*.46, s*.94, .845), (.012, .26, .085), 'EX_Beyaz', ry=e*.35) for e in (-1, 1)]
        # arka: elektronik kutusu folyoda, ısı yayıcı kanatçıkları, stop ışıkları
        if kutu: k((-1.0, 0, 1.0), (.46, .84, .24), FO); k((-1.0, 0, 1.13), (.50, .88, .02), AL); [k((-1.0, -.36+i*.09, 1.165), (.42, .008, .06), AL) for i in range(9)]
        k((-1.23, 0, .72), (.02, .62, .20), KO); [k((-1.243, s*.36, .72), (.012, .10, .05), IS) for s in (-1, 1)]; civata([(-1.243, y, z) for y in (-.28, .28) for z in (.65, .79)], eks='-x')
        # ön: algılayıcı direği, iki gözlü kamera, lambalar, tampon
        boru((.98, .40, .87), (.98, .40, 1.58), .024, AL, 10); boru((.98, .40, .87), (.98, .40, .95), .045, KO, 12); hortum([(.955, .40, .92), (.935, .415, 1.2), (.95, .40, 1.5)], .008); k((.98, .40, 1.62), (.10, .11, .08), KO); k((.99, .40, 1.72), (.15, .34, .13), 'EX_Beyaz'); [far(1.075, .40+e*.105, 1.72, .042) for e in (-1, 1)]; k((1.068, .40, 1.72), (.012, .07, .05), CA); k((.99, .40, 1.79), (.17, .36, .012), AL)
        k((1.235, 0, .72), (.02, .70, .20), KO); [far(1.27, s*.27, .74, .055) for s in (-1, 1)]; k((1.30, 0, .57), (.06, 1.06, .09), TU); [k((1.332, -.45+i*.18, .57), (.006, .07, .088), KO) for i in range(6)]; boru((.98, -.40, .87), (.98, -.40, 1.86), .008, KO, 6); boru((.98, -.40, .87), (.98, -.40, .95), .022, AL, 8)
        [boru((x, s*.44, .87), (x, s*.44, .93), .013, TU, 8) for x in (-.62, .62) for s in (-1, 1)]; [boru((-.62, s*.44, .93), (.62, s*.44, .93), .013, TU, 8) for s in (-1, 1)]
    yeni(); sasi(); lathe('tabla', [(.0001, .87, 0), (.52, .87, .1), (.52, .93, .2), (.46, .94, .3), (.46, 1.06, .6), (.50, 1.07, .7), (.50, 1.15, .9), (.0001, 1.15, 1)], 36, [TU]); civata([(.485*C(a), .485*S(a), 1.15) for a in [2*pi*i/16 for i in range(16)]], .013); lathe('disli', [(.535, .89, 0), (.555, .89, .3), (.555, .925, .6), (.535, .925, 1)], 48, [AL])   # yazıcı: dönen tabla, toprak hunisi, besleme burgusu
    lathe('huni', [(.10, 1.0, 0), (.30, 1.22, .3), (.36, 1.24, .4), (.36, 1.40, .8), (.34, 1.40, .85), (.32, 1.24, .95), (.0001, 1.20, 1)], 24, ['EX_Beyaz'], x0=(-.78, -.02, .10)); k((-.78, -.02, 1.02), (.34, .34, .10), KO); boru((-.62, -.02, 1.06), (-.30, 0, 1.12), .07, AL, 14); [boru((-.60+i*.055, -.02, 1.065+i*.01), (-.585+i*.055, -.02, 1.067+i*.01), .082, KO, 14) for i in range(5)]
    hortum([(-.6, .34, 1.12), (-.42, .42, 1.32), (-.12, .34, 1.30), (0, .2, 1.18)], .024, KO, 9); hortum([(-.7, .30, 1.12), (-.45, .50, 1.25), (-.10, .42, 1.24), (.05, .25, 1.18)], .015, TU, 8); k((-.42, -.40, 1.02), (.34, .20, .26), KO); [k((-.42, -.505, .94+j*.035), (.28, .008, .012), AL) for j in range(5)]; yaz('SM_MB_Yazici')
    yeni(); boru((0, 0, -.3), (0, 0, .95), .018, TU); k((0, .09, .86), (.008, .18, .11), TU); lathe('kt', [(.0001, .95, 0), (.03, .95, 0), (.03, 1.0, 1), (.0001, 1.0, 1)], 10, [IS]); yaz('SM_MB_Kazik')
    yeni(); n = 28; V = [(0, 0, 1.0)]; F = []   # elenmiş toprak yığını: taban yarıçapı 1.62, yükseklik 1 (33 derece)
    for j in range(1, 7):
        r = 1.62*j/6*1.0
        for i in range(n): a = 2*pi*i/n; q = 1+.05*S(a*5+j)+.03*S(a*11+j*2); V.append((r*q*C(a), r*q*S(a), max(-.12, 1-j/6*1.05+.02*S(a*7+j*3))))
    F += [(0, 1+i, 1+(i+1) % n) for i in range(n)]
    for j in range(5): F += [(1+j*n+i, 1+(j+1)*n+i, 1+(j+1)*n+(i+1) % n, 1+j*n+(i+1) % n) for i in range(n)]
    mesh('yigin', V, F, [[(V[a][0], V[a][1]) for a in f] for f in F], 0, ['MB_Toprak']); yaz('SM_MB_Yigin')
    yeni()   # yazıcı kolu: kutu kesitli kafes, mafsal, itici, kablo
    [boru((sx*(.13-.05*(z/5.2)), sy*(.11-.04*(z/5.2)), z), (sx*(.13-.05*((z+.65)/5.2)), sy*(.11-.04*((z+.65)/5.2)), z+.65), .021, 'EX_Turuncu', 8) for sx in (-1, 1) for sy in (-1, 1) for z in [i*.65 for i in range(8)]]
    for i in range(8):
        z = i*.65; f = lambda q: (.13-.05*q/5.2, .11-.04*q/5.2); (a0, b0), (a1, b1) = f(z), f(z+.65)
        for e in (-1, 1): boru((-a0, e*b0, z), (a1, e*b1, z+.65), .010, AL, 6); boru((e*a0, -b0, z), (e*a1, b1, z+.65), .010, AL, 6)
        k((0, 0, z+.65), (a1*2+.03, b1*2+.03, .025), AL)
    dondur('m', [(.0001, -.21, 0), (.15, -.21, 0), (.20, -.17, 0), (.20, .17, 1), (.15, .21, 1), (.0001, .21, 1)], 28, [KO]); dondur('m2', [(.205, -.05, 0), (.225, -.05, 0), (.225, .05, 1), (.205, .05, 1)], 28, [AL]); silindir((.24, 0, .10), (.12, 0, 1.75), .042); hortum([(-.18, .06, .1), (-.17, .09, 1.2), (-.13, .08, 2.6), (-.12, .09, 3.9), (-.10, .06, 5.1)], .018); hortum([(-.18, -.02, .1), (-.16, -.05, 1.3), (-.13, -.03, 2.7), (-.11, -.05, 4.0), (-.10, -.02, 5.1)], .012, TU); yaz('SM_MB_Kol')
    yeni(); boru((0, 0, 0), (0, 0, -.75), .06, KO, 16); lathe('uc', [(.12, -.45, 0), (.17, -.56, .2), (.17, -.74, .5), (.09, -.92, .8), (.07, -1.0, 1), (.0001, -1.0, 1)], 24, ['EX_Folyo']); k((0, 0, -.2), (.38, .28, .28), 'EX_Beyaz'); [k((0, e*.146, -.2), (.30, .012, .20), KO) for e in (-1, 1)]; [lathe('ind%d' % i, [(.178, -.60-i*.045, 0), (.194, -.61-i*.045, .3), (.194, -.625-i*.045, .6), (.178, -.635-i*.045, 1)], 24, [TU]) for i in range(3)]   # ısıtıcı sargıları
    civata([(x, y, -.06) for x in (-.16, .16) for y in (-.11, .11)]); hortum([(.12, .10, -.05), (.24, .14, -.25), (.20, .08, -.55)], .015, TU); hortum([(-.12, .10, -.05), (-.25, .12, -.28), (-.19, .06, -.60)], .015); [far(.20, e*.08, -.27, .03) for e in (-1, 1)]; yaz('SM_MB_Uc')
    yeni(); sasi()   # kazıcı: eğimli toprak kasası, taşıma kolları, iticiler
    H = [(-.88, 1.52), (-.70, .90), (.38, .90), (.62, 1.52)]; Y_ = .64
    for s in (-1, 1): mesh('hy%d' % s, [(x, s*Y_, z) for x, z in H], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], [[(x, z) for x, z in H]], 0, ['EX_Turuncu'], smooth=False); [k((x, s*(Y_+.02), 1.20), (.05, .04, .60), 'EX_Turuncu') for x in (-.62, -.28, .06, .38)]; k((-.13, s*(Y_+.015), 1.52), (1.54, .07, .07), AL)
    for (x0, z0), (x1, z1) in ((H[0], H[1]), (H[2], H[3])): mesh('hx%d' % random.randrange(9**9), [(x0, -Y_, z0), (x1, -Y_, z1), (x1, Y_, z1), (x0, Y_, z0)], [(0, 1, 2, 3)], [[(0, 0), (.6, 0), (.6, 1.3), (0, 1.3)]], 0, ['EX_Turuncu'], smooth=False)
    k((-.13, 0, .91), (1.10, 1.24, .03), KO); [k((x, 0, 1.52), (.07, 1.35, .07), AL) for x in (-.88, .62)]; k((-.13, 0, 1.36), (1.34, 1.24, .03), 'MB_Toprak'); [k((-.13+i*.28, 0, 1.53), (.02, 1.28, .02), AL) for i in (-2, -1, 0, 1, 2)]
    for s in (-1, 1): k((1.52, s*.68, .575), (1.02, .07, .13), 'EX_Turuncu', ry=.386); k((1.08, s*.68, .77), (.16, .12, .18), AL); boru((1.95, s*.60, .42), (1.95, s*.76, .42), .10, KO, 18); boru((1.95, s*.75, .42), (1.95, s*.775, .42), .075, AL, 18); silindir((.92, s*.76, .98), (1.62, s*.76, .60), .036); hortum([(.9, s*.62, .86), (1.25, s*.62, .80), (1.6, s*.625, .62), (1.88, s*.64, .50)], .013)
    yaz('SM_MB_Kazici')
    yeni(); dondur('tambur', [(.0001, -.62, 0), (.33, -.62, 0), (.33, .62, 1), (.0001, .62, 1)], 20, [AL], 'y'); [lathe('yf%d' % 0, [(.0001, 0, 0)]*2, 3, [AL]) for _ in ()]
    for j in range(5):   # helis dizili kepçeler, dişleriyle
        for i in range(6): a = 2*pi*i/6+j*.21; y = -.48+j*.24; k((.365*C(a), y, .365*S(a)), (.11, .21, .035), KO, ry=-a); [k((.43*C(a+.05), y+e*.07, .43*S(a+.05)), (.06, .022, .022), AL, ry=-a-.5) for e in (-1, 0, 1)]
    [dondur('yn%d' % i, [(.12, e*.63, 0), (.30, e*.63, 0), (.30, e*.645, 1), (.12, e*.645, 1)], 24, [KO], 'y') for i, e in enumerate((-1, 1))]; yaz('SM_MB_Tambur')
    yeni(); sasi(False)   # taşıyıcı: ızgara yatak, bağlama halkaları, mafsallı vinç
    [k((-.1, s*.92, .955), (3.0, .09, .09), AL) for s in (-1, 1)]; [k((-1.56+i*.417, 0, .955), (.07, 1.76, .08), AL) for i in range(8)]; [k((-1.40+i*.217, 0, .984), (.17, 1.74, .012), KO if i % 2 else AL) for i in range(13)]; [k((-.1, s*.955, 1.03), (3.0, .03, .10), TU) for s in (-1, 1)]; [k((-1.5+i*.28, s*.972, 1.03), (.10, .006, .098), KO) for i in range(11) for s in (-1, 1)]
    for x in (-1.3, -.6, .1, .8):
        for s in (-1, 1): o = torus('hl%d' % random.randrange(9**9), .045, .009, 14, 6, [AL]); o.rotation_euler = (0, pi/2, 0); o.location = (x, s*.86, 1.02)
    boru((1.30, 0, .92), (1.30, 0, 1.10), .15, KO, 20); civata([(1.30+.125*C(a), .125*S(a), 1.10) for a in [2*pi*i/8 for i in range(8)]]); boru((1.30, 0, 1.10), (1.30, 0, 2.44), .085, TU, 18); k((1.30, 0, 2.47), (.24, .22, .20), KO); boru((1.30, -.13, 2.47), (1.30, .13, 2.47), .06, AL, 16)
    k((.86, 0, 2.535), (.90, .13, .15), TU, ry=.145); k((.10, 0, 2.645), (.86, .085, .10), 'EX_Beyaz', ry=.145); k((-.36, 0, 2.70), (.14, .15, .15), KO); silindir((1.30, .0, 1.75), (.66, 0, 2.48), .045); boru((-.4, 0, 2.66), (-.4, 0, 2.36), .010, KO); lathe('mak', [(.03, 2.30, 0), (.06, 2.33, .5), (.03, 2.38, 1)], 12, [TU], x0=(-.4, 0, 0)); boru((1.42, -.10, 1.32), (1.42, .10, 1.32), .085, AL, 18); hortum([(1.42, 0, 1.40), (1.41, .02, 1.9), (1.36, .02, 2.4), (1.2, .02, 2.58), (.4, .02, 2.70), (-.34, .02, 2.79)], .008); far(1.42, 0, 2.30, .05); yaz('SM_MB_Tasiyici')
    for ad, sx, sy, sz, m in (('S', .9, .7, .6, 'EX_Beyaz'), ('M', 1.7, 1.2, 1.1, 'EX_Beyaz'), ('L', 2.5, 1.8, 1.9, 'EX_Alu')):
        yeni(); k((0, 0, sz/2+.06), (sx, sy, sz), m); [k((x*(sx/2-.02), y*(sy/2-.02), sz/2+.06), (.10, .10, sz+.06), KO) for x in (-1, 1) for y in (-1, 1)]; [k((0, 0, z), (sx+.05, sy+.05, .06), AL) for z in (.06, sz+.06)]; k((sx/2+.012, 0, sz*.55), (.01, sy*.5, sz*.28), TU); k((0, -sy/2-.012, sz*.55), (sx*.4, .01, sz*.3), TU); yaz('SM_MB_Kasa_' + ad)
    # kargo araçları (kurgu): Courier 0,5 t, Hauler 4 t, Percheron 12 t
    for ad, r, h_, bac, nm in (('K', 1.1, 1.1, 1.9, 1), ('O', 2.2, 1.7, 3.6, 3), ('B', 3.4, 2.4, 5.2, 4)):
        yeni(); g = bac*.42; lathe('govde', [(.0001, g, 0), (r*.85, g, 0), (r, g+.25, .2), (r, g+h_, 1), (.0001, g+h_, 1)], 8, ['EX_Folyo']); lathe('tabla', [(.0001, g+h_, 0), (r*1.22, g+h_, 0), (r*1.22, g+h_+.10, 1), (.0001, g+h_+.10, 1)], 8, [AL])
        for i in range(4):
            a = pi/4+i*pi/2; c, s = C(a), S(a); boru((r*.9*c, r*.9*s, g+h_*.8), (bac*c, bac*s, .10), .05*r**.5); [boru((r*.9*C(a+e), r*.9*S(a+e), g+.2), (bac*.86*c, bac*.86*s, .45), .03*r**.5) for e in (-.35, .35)]; lathe('tab%d' % i, [(.0001, .10, 0), (.34*r**.5, .06, .5), (.30*r**.5, 0, 1), (.0001, 0, 1)], 16, [AL], x0=(bac*c, bac*s, 0))
        for i in range(nm): a = 2*pi*i/nm; d = 0 if nm == 1 else r*.42; q = .30*r**.6; lathe('nz%d' % i, [(q*.35, g+.05, 0), (q*.7, g-.28*r**.5, .5), (q, g-.62*r**.5, 1), (q*.95, g-.62*r**.5, 1), (q*.3, g, 0)], 18, [KO], x0=(d*C(a), d*S(a), 0))
        for i in range(4): a = i*pi/2; k((r*1.02*C(a), r*1.02*S(a), g+h_*.5), (.18, .30, .30), 'EX_Beyaz', rz=a); k((r*C(a+.39)*.97, r*S(a+.39)*.97, g+h_*.55), (.04, r*.55, h_*.55), PA, rz=a+.39)
        z = g+h_+.10; boru((-r*.9, 0, z), (-r*.9, 0, z+1.5*r**.4), .05); boru((-r*.9, 0, z+1.5*r**.4), (-r*.2, 0, z+1.8*r**.4), .04); k((r*.8, r*.55, z+.15), (.25, .25, .25), KO); k((r*.8, r*.55, z+.30), (.08, .08, .08), IS)
        for e in (-1, 1): boru((r*1.0, e*.55*r**.3, z-.05), (r*1.0+(z)*1.15, e*.55*r**.3, .05), .05)   # rampa
        k((r*1.0+z*.575, 0, z/2), (z*1.52, 1.1*r**.3, .04), 'EX_Tel', ry=math.atan2(z, z*1.15)); yaz('SM_MB_Kargo_' + ad)
for f_ in (modul_hab, modul_sci, modul_power, modul_isru, modul_garage, modul_comms, modul_med, modul_green, modul_storage, modul_landing, modul_lounge, parcalar): f_()
