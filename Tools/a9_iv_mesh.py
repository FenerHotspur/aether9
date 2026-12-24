# ITV-01'in içi, birinci dilim: uçuş güvertesi (x 0..4.6), geçit (-1.6..0), yemek ve toplantı odası (-7.2..-1.6). Tamamı bu projede üretildi (bpy).
#   python3 Tools/a9_iv_mesh.py Kaynak_Varliklar/Itv [onizle]
# Metre, +X öne bakar, Z yerel "yukarı" (ağırlıksız ortamda yalnız çizim yönü). Oda kesiti gövdenin 4.1 m yarıçapına sığar; arası depo, boru ve su.
# Nedenler: tutamaklar her geçiş yönünde, ayak bağları her çalışma yerinde, dolaplar numaralı, yuvarlak köşeler (çarpınca yaralanma olmasın), tek sıcak ışık yemek odasında.
import sys, os, math, random
OUT = os.path.abspath(sys.argv[1]); ON = 'onizle' in sys.argv; BURA = os.path.dirname(os.path.abspath(__file__)); os.makedirs(OUT+'/Ic', exist_ok=True)
PH = '/tmp/'; sys.argv = [sys.argv[0], OUT+'/Ic/', '-']
import bpy
from mathutils import Matrix, Vector, Euler
exec(open(os.path.join(BURA, 'a9_er_mesh_uret.py'), encoding='utf-8').read().split('# ---- Komuta modulu')[0])
exec(open(os.path.join(BURA, 'a9_ln_mesh.py'), encoding='utf-8').read().split('yeni()\n', 1)[1].split('# ---------------------------------------------------------------- kabuk')[0].split('def yay(a)')[0])
exec('def kose('+open(os.path.join(BURA, 'a9_ln_mesh.py'), encoding='utf-8').read().split('def kose(')[1].split('# ---------------------------------------------------------------- kabuk')[0])
C, S, pi = math.cos, math.sin, math.pi; random.seed(210); yeni()
KREM, BEYAZ, ALU, KOYU, MAVI, KUMAS, ISIK, SICAK, CAM, EKR, KIR, AHSAP, TUR = ['IV_'+n for n in ('Krem', 'Beyaz', 'Alu', 'Koyu', 'Mavi', 'Kumas', 'Isik', 'Sicak', 'Cam', 'Ekran', 'Kirmizi', 'Ahsap', 'Turuncu')]
def boru(p, q, r, m, n=10):
    p, q = Vector(p), Vector(q); d = q-p; bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=d.length, location=(p+q)/2); o = bpy.context.object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.data.materials.append(mat_(m))
    for f in o.data.polygons: f.use_smooth = len(f.vertices) == 4
    return o
def kure(c, r, m, n=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=n, ring_count=n//2+1, radius=r, location=c); o = bpy.context.object; o.data.materials.append(mat_(m)); [setattr(f, 'use_smooth', True) for f in o.data.polygons]; return o
def tutamak(p, q, n, m=MAVI):
    """tutunma rayı: duvardan 5 cm, uçları ayaklı; n = duvar normali"""
    p, q, n = Vector(p), Vector(q), Vector(n); a, b = p+n*.055, q+n*.055; boru(a, b, .015, m); [boru(x, x+n*.055, .013, ALU, 8) for x in (p, q)]; [kure(x, .016, m, 8) for x in (a, b)]
def kesit(w, h, r, x, n=6): return [(x, y, z) for y, z in kose(w, h, r, n)]
def halka(x0, x1, w, h, r, t, m):
    """yuvarlak köşeli çerçeve kaburgası"""
    serit([kesit(w, h, r, x0), kesit(w-2*t, h-2*t, max(.05, r-t), x0), kesit(w-2*t, h-2*t, max(.05, r-t), x1), kesit(w, h, r, x1)], m)
def duvar(x, w, h, r, dw, dh, dr, m):
    """kapı boşluklu enine duvar"""
    serit([kesit(w, h, r, x), kesit(dw, dh, dr, x)], m, smooth=False)
def dolap(c, s, yon, no=0, m=BEYAZ, kol=True):
    """yon: +1/-1 = y yönünde odaya bakan yüz; pahlı kapak, kol, etiket"""
    x, y, z = c; k(c, s, m, pah=.022, seg=3); f = y+yon*(s[1]/2+.004); k((x, f, z), (s[0]-.05, .012, s[2]-.05), m, pah=.005)
    if kol: k((x+s[0]*.32, f+yon*.022, z), (.022, .034, min(.16, s[2]*.5)), ALU, pah=.008)
    k((x-s[0]*.28, f+yon*.008, z+s[2]*.5-.07), (.11, .003, .035), KREM, pah=0); 
    for q in range(1+no % 3): k((x-s[0]*.28-.03+q*.022, f+yon*.0105, z+s[2]*.5-.07), (.011, .002, .018), KOYU, pah=0)
def gosterge(M, r, a):
    """yuvarlak analog gösterge; M: +Z yüze dik"""
    def koy(o): o.matrix_world = M @ o.matrix_world; return o
    koy(lathe('g%d' % random.randrange(9**9), [(r*1.16, 0, 0), (r*1.16, .012, .2), (r*1.02, .018, .4), (r, .008, .6)], 24, [ALU])); koy(lathe('g%d' % random.randrange(9**9), [(r, .008, 0), (.0001, .008, 1)], 24, [KOYU]))
    for i in range(9): t = -2.2+i*.55; o = k((0, 0, 0), (.004, r*.18, .002), KREM, pah=0); o.matrix_world = M @ Matrix.Rotation(-t, 4, 'Z') @ Matrix.Translation((0, r*.82, .0095))
    o = k((0, 0, 0), (.006, r*.80, .002), TUR, pah=0); o.matrix_world = M @ Matrix.Rotation(-a, 4, 'Z') @ Matrix.Translation((0, r*.32, .0115)); koy(lathe('g%d' % random.randrange(9**9), [(.0001, .016, 0), (r*.10, .015, .5), (r*.10, .008, 1)], 12, [ALU]))
def salter(M, ac=1):
    o = lathe('s%d' % random.randrange(9**9), [(.0001, .010, 0), (.011, .010, .4), (.013, 0, 1)], 10, [ALU]); o.matrix_world = M; o = k((0, 0, 0), (.009, .009, .034), ALU, pah=.003); o.matrix_world = M @ Matrix.Rotation(.42*ac, 4, 'X') @ Matrix.Translation((0, 0, .02))
def pano(c, w, h, rot, dolgu, ad=KREM):
    """alet panosu: yerel XY yüzü, +Z odaya. dolgu(M) içine aletleri koyar"""
    M = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4(); o = k((0, 0, 0), (w, h, .05), KOYU, pah=.012); o.matrix_world = M @ Matrix.Translation((0, 0, -.032)); o = k((0, 0, 0), (w-.03, h-.03, .012), ad, pah=.004); o.matrix_world = M @ Matrix.Translation((0, 0, -.004))
    for x in (-1, 1):
        for y in (-1, 1): o = lathe('v%d' % random.randrange(9**9), [(.0001, .006, 0), (.008, .005, .5), (.008, 0, 1)], 8, [ALU]); o.matrix_world = M @ Matrix.Translation((x*(w/2-.03), y*(h/2-.03), .002))
    dolgu(M)
T = lambda x, y, z=.003: Matrix.Translation((x, y, z))
def ekran(M, w, h):
    o = k((0, 0, 0), (w+.05, h+.05, .03), KOYU, pah=.010); o.matrix_world = M @ T(0, 0, .010); o = k((0, 0, 0), (w, h, .004), EKR, pah=0); o.matrix_world = M @ T(0, 0, .027)

# ================================================================ uçuş güvertesi: 0 .. 4.6, kesit 4.4 x 2.7
W1, H1, R1 = 4.4, 2.70, .75
L = 4.6
for i in range(4):                                                                               # duvar panelleri: dört dilim, aralarında kaburga
    x0, x1 = i*L/4+.02, (i+1)*L/4-.02
    serit([kesit(W1, H1, R1, x0), kesit(W1, H1, R1, x1)], KREM)
for i in range(5): x = i*L/4; halka(max(0, x-.05), min(L, x+.05), W1+.02, H1+.02, R1, .085, ALU if i in (0, 4) else BEYAZ)
serit([kesit(W1+.08, H1+.08, R1, -.02), kesit(W1+.08, H1+.08, R1, L+.02)], KOYU)
# zemin: ayak rayları olan ızgara, orta şerit
k((2.2, 0, -H1/2+.05), (4.3, 1.9, .05), KOYU, pah=.01)
for i in range(11): k((.25+i*.40, 0, -H1/2+.082), (.36, 1.76, .018), ALU, pah=.006)
# ön cam duvarı: üç büyük pencere, kalın çerçeveler
def cerceve_cam(cx, cy, cz, w, h, rz=0., ry=0.):
    M = Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y')
    def yz(w_, h_, r_, x): return [tuple(M @ Vector((x, y, z))) for y, z in kose(w_, h_, r_)]
    cr = serit([yz(w+.26, h+.26, .20, .02), yz(w+.26, h+.26, .20, -.05), yz(w+.20, h+.20, .18, -.08), yz(w+.04, h+.04, .13, -.08), yz(w, h, .12, -.03), yz(w, h, .12, .16)], BEYAZ); cr['ic'] = list(M @ Vector((-.6, 0, 0))); mesh('c%d' % random.randrange(9**9), yz(w, h, .12, .10), [tuple(range(28))], [[(0, 0)]*28], 0, [CAM], smooth=False)
    dis = yz(w+.255, h+.255, .20, .0); yk_ = serit([dis, [(L+.01, y, z) for _, y, z in dis]], KREM); yk_['ic'] = [L-.1, cy, cz]; yk_['dis'] = 1      # çerçeveyi duvara bağlayan yanak
    for i in range(8): a = i*pi/4+.39; p = M @ Vector((-.085, (w/2+.075)*max(-1, min(1, 1.35*C(a))), (h/2+.075)*max(-1, min(1, 1.35*S(a))))); kure(p, .011, ALU, 8)
duvar(L, W1, H1, R1, .02, .02, .008, KREM)
cerceve_cam(L-.10, 0, .52, 1.25, .92); [cerceve_cam(L-.22, s*1.44, .50, .86, .80, -s*.34) for s in (-1, 1)]
# konsol: pencerelerin altında at nalı, üç yüzlü, eğik
def konsol(c, w, rz, fn):
    M = Matrix.Translation(c) @ Matrix.Rotation(rz, 4, 'Z'); o = k((0, 0, 0), (.62, w, .60), BEYAZ, pah=.05, seg=4); o.matrix_world = M @ Matrix.Translation((.20, 0, -.42))
    N = M @ Matrix.Translation((-.03, 0, .02)) @ Matrix.Rotation(-pi/2, 4, 'Z') @ Matrix.Rotation(.62, 4, 'X'); o = k((0, 0, 0), (w-.02, .60, .06), KOYU, pah=.014); o.matrix_world = N @ T(0, 0, -.035); o = k((0, 0, 0), (w-.06, .56, .014), KREM, pah=.004); o.matrix_world = N; fn(N)
def orta(M):
    ekran(M @ T(0, .05), .34, .26)
    for i in range(4): gosterge(M @ T(-.62+(i % 2)*.21, .13-(i//2)*.24), .078, -1.2+i*.7); gosterge(M @ T(.41+(i % 2)*.21, .13-(i//2)*.24), .078, 1.4-i*.6)
    [salter(M @ T(-.22+i*.063, -.20), 1 if i % 3 else -1) for i in range(8)]
def yan(M):
    ekran(M @ T(-.20, .06), .26, .20)
    for i in range(3): gosterge(M @ T(.09+i*.15, .13), .055, -.9+i*.8)
    [salter(M @ T(.06+(i % 6)*.058, -.03-(i//6)*.085), 1 if (i*7) % 5 else -1) for i in range(12)]
    [k_ for k_ in [setattr(lathe('d%d' % i, [(.0001, .020, 0), (.020, .018, .4), (.024, 0, 1)], 16, [KOYU]), 'matrix_world', M @ T(-.32+i*.08, -.18)) for i in range(4)]]
if os.environ.get('IV_ESKI') != '1': exec(open(os.path.join(BURA, 'a9_iv_ares.py'), encoding='utf-8').read())      # sahibin ARES parçaları
konsol((3.86, 0, -.18), 1.62, 0, orta); [konsol((3.52, s*1.46, -.18), 1.10, s*.62, yan) for s in (-1, 1)]
# yan duvar panoları: sigortalar ve göstergeler
def sigorta(M):
    for r in range(4):
        k_ = k((0, 0, 0), (.86, .010, .004), KOYU, pah=0); k_.matrix_world = M @ T(0, .245-r*.155+.062)
        for i in range(12): salter(M @ T(-.40+i*.0727, .245-r*.155), -1 if (r*12+i) in (5, 17, 30, 41) else 1)
def akis(M):
    for i in range(6): gosterge(M @ T(-.30+(i % 3)*.30, .16-(i//3)*.32), .105, -1.6+i*.52)
for s in (-1, 1):
    pano((2.85, s*(W1/2-.10), .30), .98, .74, (pi/2, 0, 0) if s > 0 else (pi/2, 0, pi), sigorta if s > 0 else akis); pano((1.72, s*(W1/2-.10), .30), .98, .74, (pi/2, 0, 0) if s > 0 else (pi/2, 0, pi), akis if s > 0 else sigorta)
    for i in range(3): dolap((.62+i*.92, s*(W1/2-.22), -.62), (.88, .36, .60), -s, i)
    tutamak((1.25, s*(W1/2-.085), .78), (3.35, s*(W1/2-.085), .78), (0, -s, 0))
# koltuklar: kanvas ve boru; ağırlıksızda bağlar tutar
def koltuk(x, y):
    zf = -H1/2+.09
    for s in (-1, 1): boru((x-.16, y+s*.23, zf), (x-.16, y+s*.23, zf+.40), .020, ALU); boru((x-.16, y+s*.23, zf+.40), (x+.28, y+s*.23, zf+.44), .020, ALU); boru((x-.20, y+s*.23, zf+.40), (x-.40, y+s*.23, zf+1.16), .020, ALU); boru((x-.16, y+s*.23, zf+.03), (x+.22, y+s*.23, zf+.03), .020, ALU); k((x+.02, y+s*.28, zf+.64), (.34, .055, .035), KOYU, pah=.014)
    o = k((x+.05, y, zf+.47), (.46, .42, .075), KUMAS, (0, -.08, 0), .032, 3); [k((x-.255-i*.062, y, zf+.62+i*.225), (.075, .42, .205), KUMAS, (0, -.26, 0), .032, 3) for i in range(3)]; k((x-.45, y, zf+1.24), (.08, .28, .15), KUMAS, (0, -.26, 0), .032, 3)
    for s in (-1, 1): k((x-.20, y+s*.12, zf+.86), (.012, .045, .56), TUR, (0, -.26, 0), .003); k((x+.06, y+s*.12, zf+.515), (.36, .045, .010), TUR, (0, -.08, 0), .003)
[(koltukA if 'koltukA' in globals() else koltuk)(2.98, s*.62) for s in (-1, 1)]
# uçuş kolları ve orta sehpa
k((3.05, 0, -.92), (.70, .30, .62), BEYAZ, pah=.04, seg=3); k((3.05, 0, -.60), (.66, .26, .03), KOYU, pah=.008)
for i, (dx, m) in enumerate(((-.18, KIR), (0, ALU), (.18, ALU))): boru((3.05+dx, -.05, -.60), (3.05+dx-.03, -.05, -.42), .010, ALU); kure((3.05+dx-.03, -.05, -.41), .026, m)
# tavan: iki uzun ışık, orta tutamak
for s in (-1, 1): k((2.1, s*.62, H1/2-.075), (3.3, .20, .03), ISIK, pah=0); k((2.1, s*.62, H1/2-.045), (3.4, .28, .05), ALU, pah=.012)
tutamak((.7, 0, H1/2-.10), (3.5, 0, H1/2-.10), (0, 0, -1))
for y in (-.18, .18): boru((.10, y+.0, H1/2-.13), (4.3, y, H1/2-.13), .022, ALU if y > 0 else TUR)

# ================================================================ geçit: -1.6 .. 0, iç çap 1.25
RG = .66
def cember(x, r, n=28): return [(x, r*C(2*pi*i/n), r*S(2*pi*i/n)) for i in range(n)]
serit([cember(-1.62, RG), cember(.02, RG)], KREM)
[serit([cember(x-.05, RG+.01), cember(x-.05, RG-.055), cember(x+.05, RG-.055), cember(x+.05, RG+.01)], ALU) for x in (-1.2, -.8, -.4)]
for x, d in ((.0, 1), (-1.6, -1)): serit([cember(x-.06*d, RG+.0), cember(x+.05*d, RG-.02), cember(x+.10*d, RG+.02), cember(x+.10*d, RG+.15), cember(x+.02*d, RG+.19)], BEYAZ); [kure((x+.105*d, (RG+.09)*C(a), (RG+.09)*S(a)), .012, ALU, 8) for a in [i*pi/8 for i in range(16)]]
def enine(x, w, h, r, m):                                                                         # yuvarlak kapılı duvar
    P = kose(w, h, r, 6); n = 28; Q = [(RG*C(2*pi*i/n), RG*S(2*pi*i/n)) for i in range(n)]; A_ = [math.atan2(z, y) % (2*pi) for y, z in P]; j = min(range(n), key=lambda i: A_[i]); P = P[j:]+P[:j]
    serit([[(x, y, z) for y, z in P], [(x, y, z) for y, z in Q]], m, smooth=False)
enine(0, W1, H1, R1, KREM)
for a in (pi/4, 3*pi/4, 5*pi/4, 7*pi/4): n = Vector((0, -C(a), -S(a))); tutamak((-1.40, RG*C(a), RG*S(a)), (-.18, RG*C(a), RG*S(a)), n)
[k((x, 0, RG-.02), (.30, .16, .02), ISIK, pah=0) for x in (-1.0, -.6)]
# kapak: açık durur, güverte tarafında duvara yaslı
o = lathe('kapak', [(.0001, .06, 0), (.50, .055, .4), (.60, .03, .6), (.62, 0, .7), (.60, -.03, .8), (.0001, -.05, 1)], 32, [BEYAZ]); o.matrix_world = Matrix.Translation((.24, 1.42, .05)) @ Matrix.Rotation(pi/2, 4, 'Y'); o = torus('cark', .17, .014, 24, 8, [KIR]); o.matrix_world = Matrix.Translation((.36, 1.42, .05)) @ Matrix.Rotation(pi/2, 4, 'Y'); [boru((.31, 1.42, .05), (.36, 1.42+.17*C(a), .05+.17*S(a)), .009, ALU, 6) for a in (0, 2.1, 4.2)]

# ================================================================ yemek ve toplantı odası: -7.2 .. -1.6, kesit 4.8 x 2.8
W2, H2, R2, A, B = 4.8, 2.80, .80, -7.2, -1.6; n = 5; q = (B-A)/n
for i in range(n): serit([kesit(W2, H2, R2, A+i*q+.02), kesit(W2, H2, R2, A+(i+1)*q-.02)], KREM)
for i in range(n+1): x = A+i*q; halka(max(A, x-.05), min(B, x+.05), W2+.02, H2+.02, R2, .085, ALU if i in (0, n) else BEYAZ)
serit([kesit(W2+.08, H2+.08, R2, A-.02), kesit(W2+.08, H2+.08, R2, B+.02)], KOYU); enine(B, W2, H2, R2, KREM); enine(A, W2, H2, R2, KREM); serit([cember(A-.5, RG), cember(A+.02, RG)], KREM); o = lathe('kapak2', [(.0001, .05, 0), (.60, .03, .6), (.64, 0, 1)], 32, [BEYAZ]); o.matrix_world = Matrix.Translation((A-.42, 0, 0)) @ Matrix.Rotation(pi/2, 4, 'Y')
serit([cember(A-.02, RG), cember(A+.05, RG-.02), cember(A+.10, RG+.02), cember(A+.10, RG+.15), cember(A+.02, RG+.19)], BEYAZ); o = torus('cark2', .17, .014, 24, 8, [KIR]); o.matrix_world = Matrix.Translation((A-.33, 0, 0)) @ Matrix.Rotation(pi/2, 4, 'Y')
zb = -H2/2; k(((A+B)/2, 0, zb+.05), (5.4, 2.1, .05), KOYU, pah=.01); [k((A+.30+i*.40, 0, zb+.082), (.36, 1.96, .018), ALU, pah=.006) for i in range(14)]
# masa: ahşap yüz (yolculuğun tek ahşabı), altında ayak barları, üstünde lastik bantlar ve mıknatıslı tepsiler
mx = -4.4; zt = zb+1.02
o = lathe('masa', [(.0001, .022, 0), (.70, .022, .6), (.735, .010, .7), (.735, -.012, .8), (.70, -.024, .9), (.0001, -.024, 1)], 48, [AHSAP]); o.matrix_world = Matrix.Translation((mx, 0, zt)) @ Matrix.Diagonal((1.28, 1, 1, 1)); boru((mx, 0, zb+.09), (mx, 0, zt-.02), .060, ALU, 20); o = lathe('taban', [(.0001, .03, 0), (.26, .025, .5), (.30, 0, 1)], 28, [ALU]); o.matrix_world = Matrix.Translation((mx, 0, zb+.09))
o = torus('ayakbar', .52, .018, 40, 8, [MAVI]); o.matrix_world = Matrix.Translation((mx, 0, zb+.32)) @ Matrix.Diagonal((1.28, 1, 1, 1)); [boru((mx, 0, zb+.32), (mx+.66*C(a), .52*S(a), zb+.32), .012, ALU, 8) for a in (.785, 2.356, 3.927, 5.498)]
for i, a in enumerate((.60, 2.54, 3.74, 5.68)):
    c = Vector((mx+.62*C(a), .48*S(a), zt+.032)); r = a+pi/2; M = Matrix.Translation(c) @ Matrix.Rotation(r, 4, 'Z')
    for s_, m_, d_ in (((.36, .24, .012), ALU, (0, 0, 0)), ((.13, .09, .035), (BEYAZ, KREM, TUR, BEYAZ)[i], (-.09, .04, .02)), ((.11, .08, .030), KREM, (.06, .05, .02)), ((.20, .016, .006), ALU, (-.02, -.075, .012)), ((.36, .020, .004), KOYU, (0, -.045, .022))): o = k((0, 0, 0), s_, m_, pah=.005); o.matrix_world = M @ Matrix.Translation(d_)
    o = lathe('icecek%d' % i, [(.0001, .10, 0), (.012, .10, .1), (.012, .075, .2), (.030, .070, .4), (.033, .004, .9), (.0001, 0, 1)], 14, [(MAVI, TUR, KREM, KIR)[i]]); o.matrix_world = M @ Matrix.Translation((.13, -.02, .012))
# masa lambası: sıcak
boru((mx, 0, H2/2-.05), (mx, 0, .72), .012, ALU); o = lathe('lamba', [(.05, .16, 0), (.09, .15, .2), (.30, .02, .8), (.31, 0, .9), (.29, .004, .95), (.05, .13, .98), (.05, .16, 1)], 36, [TUR]); o['kapali'] = 1; o.matrix_world = Matrix.Translation((mx, 0, .60)); o = lathe('ampul', [(.0001, .10, 0), (.07, .09, .3), (.085, .04, .6), (.0001, 0, 1)], 20, [SICAK]); o.matrix_world = Matrix.Translation((mx, 0, .62))
# mutfak duvarı (+y): ısıtıcı, su, dolaplar
yk = W2/2-.26
for i in range(5):
    x = A+.62+i*.92
    if i == 2: continue
    dolap((x, yk, .52), (.88, .44, .52), -1, i, KREM if i % 2 else BEYAZ); dolap((x, yk, -.02), (.88, .44, .50), -1, i+1, BEYAZ if i % 2 else KREM); dolap((x, yk, -.58), (.88, .44, .56), -1, i+2)
x = A+.62+2*.92; k((x, yk, .22), (.90, .44, 1.12), ALU, pah=.02, seg=2); k((x, yk-.225, .50), (.70, .02, .36), KOYU, pah=.01); k((x, yk-.24, .50), (.58, .012, .24), CAM, pah=0); k((x, yk-.25, .27), (.66, .03, .030), ALU, pah=.012)
for i in range(3): o = lathe('td%d' % i, [(.0001, .030, 0), (.026, .028, .4), (.030, 0, 1)], 18, [KOYU]); o.matrix_world = Matrix.Translation((x-.22+i*.12, yk-.222, .10)) @ Matrix.Rotation(pi/2, 4, 'X')
gosterge(Matrix.Translation((x+.24, yk-.222, .10)) @ Matrix.Rotation(pi/2, 4, 'X'), .055, .4)
for j, m_ in ((-1, MAVI), (1, KIR)): boru((x+j*.12, yk-.22, -.12), (x+j*.12, yk-.30, -.12), .016, ALU); boru((x+j*.12, yk-.30, -.12), (x+j*.12, yk-.30, -.19), .012, ALU); kure((x+j*.12, yk-.255, -.07), .022, m_)
dolap((x, yk, -.62), (.88, .44, .48), -1, 1)
tutamak((A+.35, yk-.24, .245), (A+1.85, yk-.24, .245), (0, -1, 0)); tutamak((B-1.75, yk-.24, .245), (B-.35, yk-.24, .245), (0, -1, 0))
# karşı duvar (-y): iki yuvarlak pencere, not panosu, kitap rafı, su tankı göstergesi, bitki
def lomboz(x, z, r=.27):
    M = Matrix.Translation((x, -W2/2+.05, z)) @ Matrix.Rotation(-pi/2, 4, 'X'); o = lathe('lb%d' % random.randrange(9**9), [(r+.17, 0, 0), (r+.17, .05, .2), (r+.12, .085, .3), (r+.03, .085, .5), (r, .05, .7), (r, -.10, 1)], 40, [BEYAZ]); o.matrix_world = M; o = lathe('lc%d' % random.randrange(9**9), [(r, -.02, 0), (.0001, -.02, 1)], 40, [CAM]); o.matrix_world = M
    for i in range(10): a = i*pi/5; kure(M @ Vector(((r+.075)*C(a), (r+.075)*S(a), .087)), .012, ALU, 8)
lomboz(-5.55, .35); lomboz(-3.25, .35)
yb = -W2/2+.10
k((-4.40, yb-.02, .38), (1.10, .03, .74), AHSAP, pah=.008); [k((-4.40+s*.555, yb-.005, .38), (.03, .05, .78), ALU, pah=.006) for s in (-1, 1)]; [k((-4.40, yb-.005, .38+s*.375), (1.14, .05, .03), ALU, pah=.006) for s in (-1, 1)]
random.seed(7)
for i in range(13):
    w, h = random.choice(((.13, .10), (.10, .13), (.15, .21), (.09, .09), (.18, .12))); px = -4.40+random.uniform(-.42, .42); pz = .38+random.uniform(-.25, .25); o = k((0, 0, 0), (w, .003, h), random.choice((KREM, BEYAZ, BEYAZ, 'IV_Foto', 'IV_Foto', TUR)), pah=0); o.matrix_world = Matrix.Translation((px, yb+.002+i*.0022, pz)) @ Matrix.Rotation(random.uniform(-.09, .09), 4, 'Y')
k((-4.40, yb+.10, -.28), (1.90, .26, .025), ALU, pah=.008); xx = -5.28
while xx < -4.05:
    w = random.uniform(.022, .050); h = random.uniform(.17, .25); k((xx+w/2, yb+.10, -.265+h/2), (w-.002, .16, h), random.choice((KIR, MAVI, KREM, KOYU, TUR, KREM)), pah=.003); xx += w
boru((-5.32, yb+.215, -.17), (-3.48, yb+.215, -.17), .007, ALU, 6)
o = lathe('saksi', [(.0001, 0, 1), (.075, 0, .9), (.095, .13, .2), (.085, .14, .1), (.0001, .12, 0)], 24, [BEYAZ]); o.matrix_world = Matrix.Translation((-3.68, yb+.11, -.265))
for i in range(34):
    a = random.uniform(0, 2*pi); l_ = random.uniform(.10, .26); e_ = random.uniform(.5, 1.4); P = [Vector((-3.68, yb+.11, -.14))+Vector((C(a)*l_*t*C(e_)*1.2, abs(S(a))*l_*t*C(e_), l_*t*S(e_)-.10*t*t*l_*2)) for t in (0, .5, 1)]; w = .014; d = Vector((-S(a), C(a), 0))*w
    mesh('yp%d' % i, [tuple(p_) for p_ in (P[0], P[1]+d, P[2], P[1]-d)], [(0, 1, 2, 3), (3, 2, 1, 0)], [[(0, 0)]*4]*2, 0, ['IV_Yaprak'], smooth=True)
for i in range(6): dolap((A+.55+i*.90, -W2/2+.24, -.68), (.86, .40, .52), 1, i, BEYAZ if i % 2 else KREM)
tutamak((A+.4, yb+.02, .86), (B-.4, yb+.02, .86), (0, 1, 0))
for s in (-1, 1): k(((A+B)/2, s*1.05, H2/2-.075), (4.4, .16, .03), ISIK, pah=0); k(((A+B)/2, s*1.05, H2/2-.045), (4.5, .24, .05), ALU, pah=.012)
tutamak((A+.6, .35, H2/2-.10), (mx-.5, .35, H2/2-.10), (0, 0, -1)); tutamak((mx+.5, .35, H2/2-.10), (B-.6, .35, H2/2-.10), (0, 0, -1))
for y, m_ in ((-.30, ALU), (-.38, TUR), (.62, ALU)): boru((A+.05, y, H2/2-.12), (B-.05, y, H2/2-.12), .020, m_)
TUM = list(bpy.context.scene.objects); print('parça', len(TUM), 'üçgen', sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in TUM))
if ON:
    RENK = {KREM: (.74, .69, .58), BEYAZ: (.80, .79, .75), ALU: (.50, .50, .49), KOYU: (.030, .030, .032), MAVI: (.035, .10, .26), KUMAS: (.20, .17, .12), EKR: (.01, .05, .02), KIR: (.42, .025, .018), AHSAP: (.33, .17, .075), TUR: (.62, .20, .035), 'IV_Foto': (.16, .16, .17), 'IV_Yaprak': (.07, .20, .05), CAM: (.01, .012, .02), 'IV_Pano': (.075, .088, .100), 'IV_Deri': (.018, .018, .020), 'IV_Celik': (.16, .16, .155), 'IV_Kemer': (.045, .040, .036), 'IV_Canli': (.01, .012, .01), 'IV_Ares': (.075, .088, .100)}
    SC = bpy.context.scene; SC.render.engine = 'CYCLES'; SC.cycles.device = 'CPU'; w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    for m in bpy.data.materials:
        m.use_nodes = True; N = m.node_tree; N.nodes.clear(); o = N.nodes.new('ShaderNodeOutputMaterial')
        if m.name in (ISIK, SICAK): b = N.nodes.new('ShaderNodeEmission'); b.inputs[0].default_value = (1., .93, .82, 1) if m.name == ISIK else (1., .62, .30, 1); b.inputs[1].default_value = 5. if m.name == ISIK else 60.
        else:
            b = N.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*RENK.get(m.name, (.5, .5, .5)), 1); b.inputs['Metallic'].default_value = .8 if m.name == ALU else 0; b.inputs['Roughness'].default_value = {ALU: .36, CAM: .06, EKR: .2, KREM: .55, BEYAZ: .42, AHSAP: .38}.get(m.name, .6)
            if m.name == EKR: b.inputs['Emission Color'].default_value = (.15, .9, .35, 1); b.inputs['Emission Strength'].default_value = .25
            if m.name == 'IV_Ares': i_ = N.nodes.new('ShaderNodeTexImage'); i_.image = bpy.data.images.load(OUT+'/Ic/Dokular/T_IV_Ares.png'); i_.image.alpha_mode = 'CHANNEL_PACKED'; N.links.new(i_.outputs[0], b.inputs['Base Color'])
            if m.name == 'IV_Canli': b.inputs['Emission Color'].default_value = (.12, .7, .3, 1); b.inputs['Emission Strength'].default_value = .5
            if m.name in ('IV_Celik',): b.inputs['Metallic'].default_value = .85; b.inputs['Roughness'].default_value = .38
            if m.name == 'IV_Deri': b.inputs['Roughness'].default_value = .36
        N.links.new(b.outputs[0], o.inputs[0])
    SC.cycles.samples = int(os.environ.get('OR', 40)); SC.cycles.use_denoising = True; SC.render.resolution_x, SC.render.resolution_y = 1280, 720; SC.view_settings.view_transform = 'AgX'; SC.view_settings.exposure = .4
    for ad, p, h, f in [q_ for q_ in (('guverte', (.45, -.35, .32), (4.4, .15, .02), 78), ('yemek', (-1.75, -.55, .48), (-6.2, .10, -.18), 80), ('gecit', (-6.6, .75, .45), (-1.2, -.15, .02), 74), ('koltuk', (3.05, .62, .20), (4.5, .10, .05), 80)) if not os.environ.get('SEC') or q_[0] in os.environ['SEC']]:
        c = bpy.data.cameras.new(ad); c.lens_unit = 'FOV'; c.angle = math.radians(f); c.clip_start = .02; o = bpy.data.objects.new(ad, c); bpy.context.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(h)-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); SC.camera = o; SC.render.filepath = '/tmp/iv_'+ad+'.png'; bpy.ops.render.render(write_still=True)

# ================================================================ pişirme ve dışa aktarma (onizle yoksa): kabuk ışık haritası, küçük eşya köşe başına (UV1 = karekök ışık, sıcaklık)
if not ON:   # PISIR
    import time, json, numpy as np, bmesh, cv2
    BOY, UST = 2048, 4.0; SC = bpy.context.scene; SC.render.engine = 'CYCLES'; SC.cycles.device = 'CPU'
    RENK = {KREM: (.74, .69, .58), BEYAZ: (.80, .79, .75), ALU: (.42, .42, .41), KOYU: (.030, .030, .032), MAVI: (.035, .10, .26), KUMAS: (.20, .17, .12), EKR: (.02, .05, .03), KIR: (.42, .025, .018), AHSAP: (.33, .17, .075), TUR: (.62, .20, .035), 'IV_Foto': (.16, .16, .17), 'IV_Yaprak': (.07, .20, .05), CAM: (.01, .012, .02), 'IV_Pano': (.075, .088, .100), 'IV_Deri': (.018, .018, .020), 'IV_Celik': (.16, .16, .155), 'IV_Kemer': (.045, .040, .036), 'IV_Canli': (.01, .012, .01), 'IV_Ares': (.075, .088, .100)}
    w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    for m in bpy.data.materials:
        m.use_nodes = True; N = m.node_tree; N.nodes.clear(); o = N.nodes.new('ShaderNodeOutputMaterial')
        if m.name in (ISIK, SICAK): b = N.nodes.new('ShaderNodeEmission'); b.inputs[0].default_value = (1., .93, .82, 1) if m.name == ISIK else (1., .62, .30, 1); b.inputs[1].default_value = 40. if m.name == ISIK else 420.
        else: b = N.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value = (*RENK.get(m.name, (.5, .5, .5)), 1)
        N.links.new(b.outputs[0], o.inputs[0])
    def ad0(o): return o.data.materials[0].name if o.data.materials else ''
    CAMLAR = [o for o in TUM if ad0(o) == CAM]; KAL = [o for o in TUM if o not in CAMLAR]
    BUYUK = [o for o in KAL if max((p.area*o.matrix_world.to_scale()[0]**2 for p in o.data.polygons), default=0) > .02]; KUCUK = [o for o in KAL if o not in BUYUK]
    def birles(L, ad):
        for o in L:
            for i, u in enumerate(list(o.data.uv_layers)):
                if i: o.data.uv_layers.remove(u)
            if not o.data.uv_layers: o.data.uv_layers.new(name='UV0')
            o.data.uv_layers[0].name = 'UV0'
        [o.select_set(False) for o in bpy.context.selected_objects]; [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); o = bpy.context.object; o.name = ad; o.data.name = ad; return o
    # Açık levhalar odaya, kapalı cisimler dışa bakar: birleştirmeden önce parça parça düzeltilir.
    def yonlendir(o):
        b = bmesh.new(); b.from_mesh(o.data); 'kapali' in o and bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=1e-4); acik = sum(e.calc_length() for e in b.edges if len(e.link_faces) == 1) > .02; M = o.matrix_world
        if not acik: bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
        else:
            bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); q = 0.
            for f in b.faces:
                c = M @ f.calc_center_median(); ic = Vector(o['ic']) if 'ic' in o else Vector((max(.6, min(4., c.x)) if c.x > -.004 else (max(-1.5, min(-.1, c.x)) if c.x > -1.6 else max(-6.6, min(-2.2, c.x))), 0, 0)); q += (M.to_3x3() @ f.normal).normalized().dot((ic-c).normalized())*f.calc_area()
            if (q < 0) != ('dis' in o): bmesh.ops.reverse_faces(b, faces=b.faces[:])
        b.to_mesh(o.data); b.free()
    # Pencere boşlukları: duvar ve panel, açıklığın kenar düzlemleriyle kesilir, içi silinir (camın arkası uzaydır).
    def delik(o, M, P):
        """M: açıklığın çerçevesi (yerel Z duvardan dışarı), P: yerel XY'de saat yönünün tersine dışbükey çokgen"""
        W = o.matrix_world; b = bmesh.new(); b.from_mesh(o.data); b.transform(W); N3 = M.to_3x3()
        for i in range(len(P)):
            a, c = Vector((*P[i], 0)), Vector((*P[(i+1) % len(P)], 0)); d = c-a; n = Vector((d.y, -d.x, 0)).normalized()
            G_ = [f for f in b.faces if (M.inverted() @ f.calc_center_median()).to_2d().length < 4.0]; E_ = list({e for f in G_ for e in f.edges}); V_ = list({v for f in G_ for v in f.verts})
            bmesh.ops.bisect_plane(b, geom=V_+E_+G_, plane_co=M @ a, plane_no=N3 @ n, dist=1e-5)
        I = M.inverted(); sil = []
        for f in b.faces:
            q = I @ f.calc_center_median(); ic = all((Vector((*P[(i+1) % len(P)], 0))-Vector((*P[i], 0))).cross(Vector((q.x, q.y, 0))-Vector((*P[i], 0))).z > 0 for i in range(len(P)))
            if ic and abs(q.z) < .45: sil.append(f)
        bmesh.ops.delete(b, geom=sil, context='FACES'); b.transform(W.inverted()); b.to_mesh(o.data); b.free(); return len(sil)
    DUVAR = [o for o in KAL if ad0(o) in (KREM, KOYU) and len(o.data.polygons) < 80]
    YX = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))                              # yerel X = dünya Y, yerel Y = dünya Z, yerel Z = dünya X
    KUT = lambda w, h: [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]
    sayi = []
    for o in DUVAR:
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; x0, x1 = min(p.x for p in bb), max(p.x for p in bb); yy = min(p.y for p in bb)
        if x0 > 4.55 and x1 < 4.70:                                                                   # ön duvar
            sayi += [delik(o, Matrix.Translation((4.6, y, z)) @ YX, KUT(w_, h_)) for y, z, w_, h_ in ((0, .52, 1.33, 1.00), (1.40, .50, .90, .88), (-1.40, .50, .90, .88))]
        for lx in (-5.55, -3.25):
            if yy < -2.3 and x0 < lx+.4 and x1 > lx-.4: sayi.append(delik(o, Matrix.Translation((lx, -2.4, .35)) @ Matrix.Rotation(pi/2, 4, 'X'), [(.30*C(2*pi*i/20), .30*S(2*pi*i/20)) for i in range(20)]))
    print('açılan yüzler', sayi)
    [yonlendir(o) for o in KAL]
    kb = birles(BUYUK, 'SM_IV_Kabuk'); es = birles(KUCUK, 'SM_IV_Esya'); cm = birles(CAMLAR, 'SM_IV_Cam')
    bpy.data.objects['SM_IV_Cam'].hide_render = True
    print('kabuk', len(kb.data.polygons), 'eşya', len(es.data.vertices)); os.makedirs(OUT+'/Ic/Dokular', exist_ok=True); os.makedirs(OUT+'/Ic/Modeller', exist_ok=True)
    [o.select_set(False) for o in bpy.context.selected_objects]; kb.select_set(True); bpy.context.view_layer.objects.active = kb
    l1 = kb.data.uv_layers.new(name='UV1'); kb.data.uv_layers.active = l1; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.05, island_margin=3/BOY, area_weight=.4, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=3/BOY, rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
    im = bpy.data.images.new('isik', BOY, BOY, float_buffer=True, alpha=False)
    for m in kb.data.materials: n_ = m.node_tree.nodes.new('ShaderNodeTexImage'); n_.image = im; m.node_tree.nodes.active = n_
    SC.cycles.samples = int(os.environ.get('IV_ORNEK', 40)); SC.cycles.use_denoising = False; SC.cycles.max_bounces = 8; SC.cycles.diffuse_bounces = 8; SC.cycles.sample_clamp_indirect = 4
    bk = SC.render.bake; bk.use_pass_direct = True; bk.use_pass_indirect = True; bk.use_pass_color = False; bk.margin = 6; bk.margin_type = 'EXTEND'
    t0 = time.time(); bpy.ops.object.bake(type='DIFFUSE'); print('kabuk pişti %.0f sn' % (time.time()-t0), flush=True)
    A = np.array(im.pixels[:], dtype=np.float32).reshape(BOY, BOY, -1)[..., :3]; exec(open(os.path.join(BURA, 'a9_ln_suz.py'), encoding='utf-8').read()); np.save('/tmp/iv_ham.npy', A)
    # Gürültü: Open Image Denoise (Apache 2.0; pip install oidn tbb, LD_LIBRARY_PATH=libtbb'nin klasörü). LDR kip 1'de keser: karekök uzayda verilir.
    # Önce boş doku kareleri en yakın pişmiş komşuyla dolar (12 kare): ada kenarında siyah çizgi kalmaz.
    import oidn
    from scipy.ndimage import distance_transform_edt as uzak_
    d_, i_ = uzak_(A.sum(2) <= 1e-4, return_indices=True); A = np.where((d_ <= 12)[..., None], A[i_[0], i_[1]], 0).astype(np.float32)
    G1 = np.ascontiguousarray(np.sqrt(np.clip(A, 0, 8)/8).astype(np.float32)); G2 = np.zeros_like(G1); dv = oidn.NewDevice(); oidn.CommitDevice(dv); fl = oidn.NewFilter(dv, 'RT')
    oidn.SetSharedFilterImage(fl, 'color', G1, oidn.FORMAT_FLOAT3, BOY, BOY); oidn.SetSharedFilterImage(fl, 'output', G2, oidn.FORMAT_FLOAT3, BOY, BOY); oidn.CommitFilter(fl); oidn.ExecuteFilter(fl); A = np.where(A.sum(2, keepdims=True) > 1e-5, G2*G2*8, A).astype(np.float32); suz(A, UST, OUT+'/Ic/Dokular/T_IV_Isik.png'); print('ışık ort %.2f, %%99 %.2f' % (A[A.sum(2) > 0].mean(), np.percentile(A, 99)))
    ca = es.data.color_attributes.new('isik', 'FLOAT_COLOR', 'POINT'); es.data.color_attributes.active_color = ca; bk.target = 'VERTEX_COLORS'; SC.cycles.samples = int(os.environ.get('IV_ORNEK', 40))*6
    [o.select_set(False) for o in bpy.context.selected_objects]; es.select_set(True); bpy.context.view_layer.objects.active = es; t0 = time.time(); bpy.ops.object.bake(type='DIFFUSE'); print('eşya pişti %.0f sn' % (time.time()-t0), flush=True)
    q = np.zeros(len(es.data.vertices)*4, dtype=np.float32); ca.data.foreach_get('color', q); q = q.reshape(-1, 4)[:, :3]; L_ = q @ np.array([.3, .59, .11]); sic = np.clip(q[:, 0]/np.maximum(q[:, 2], 1e-4)-1, 0, 2)/2; E1 = np.clip(np.sqrt(L_/UST), 0, 1)
    l1 = es.data.uv_layers.new(name='UV1'); vi = np.zeros(len(es.data.loops), dtype=np.int32); es.data.loops.foreach_get('vertex_index', vi); l1.data.foreach_set('uv', np.stack([E1[vi], sic[vi]], 1).astype(np.float32).ravel()); es.data.color_attributes.remove(ca)
    # eşya malzemeleri ayrı adla: ışığı dokudan değil köşeden okur
    for i, m in enumerate(es.data.materials): y = m.copy(); y.name = m.name.split('.')[0]+'E'; es.data.materials[i] = y
    for o in (kb, es, cm):
        o.hide_render = False; o.data.uv_layers.active_index = 0; [x.select_set(False) for x in bpy.context.selected_objects]; o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=OUT+'/Ic/Modeller/'+o.name+'.fbx', use_selection=True, mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False); print(o.name, sum(len(p.vertices)-2 for p in o.data.polygons), [m.name for m in o.data.materials])
    bpy.ops.wm.save_as_mainfile(filepath='/tmp/iv.blend')
