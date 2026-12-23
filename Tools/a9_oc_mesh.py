# Görev merkezi OPS-01, 1. aşama: tonoz kesitli küçük basınçlı oda, tek bilgisayar, tek pano. 2. aşama donanımı ayrı modeldir (SM_OC_Asama2).
#   python3 Tools/a9_oc_mesh.py Kaynak_Varliklar/Operations [taslak]
# Tümü bu projede üretildi. Işık burada pişer: kabuk UV1 -> T_OC_Isik.png, eşya UV1 = (karekök parlaklık, sıcaklık). Metre; +x pano duvarı, +y sol (UE'de -y).
import sys, os, json, math, random
OUT = os.path.abspath(sys.argv[1]); TASLAK = 'taslak' in sys.argv; BURA = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0], OUT+'/Modeller/', '-']
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector, Euler, noise
exec(open(os.path.join(BURA, 'a9_er_mesh_uret.py'), encoding='utf-8').read().split('# ---- Komuta modulu')[0])
_l = open(os.path.join(BURA, 'a9_ln_mesh.py'), encoding='utf-8').read(); exec(_l[_l.index('def mat_(n)'):_l.index('def yay(a)')]); exec(_l[_l.index('def kose('):_l.index('# ---------------------------------------------------------------- kabuk')])
C, S = math.cos, math.sin; random.seed(1969); UST = 4.0; A, B_, ZS, X0, X1 = 2.45, 1.38, 1.12, -2.05, 2.05
def pt(t, d=0.): return ((A-d)*C(t), ZS+(B_-d)*S(t))
def ad(): return 'n%d' % random.randrange(9**9)
def boru(P, r, m, n=8, kapa=True):
    """yol boyunca boru; P: noktalar"""
    P = [Vector(p) for p in P]; V = []; F = []; U = []; up = Vector((0, 0, 1)); L = 0
    for i, p in enumerate(P):
        t = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); s = t.cross(up); s = s.normalized() if s.length > .05 else (up if i else Vector((1, 0, 0))); up = s.cross(t).normalized()
        V += [tuple(p+s*r*C(2*pi*k/n)+up*r*S(2*pi*k/n)) for k in range(n)]
    for i in range(len(P)-1):
        l = (P[i+1]-P[i]).length
        for k in range(n): k2 = (k+1) % n; F.append((i*n+k, i*n+k2, (i+1)*n+k2, (i+1)*n+k)); U.append([(k/n, L), ((k+1)/n, L), ((k+1)/n, L+l), (k/n, L+l)])
        L += l
    if kapa: F += [tuple(range(n))[::-1], tuple((len(P)-1)*n+k for k in range(n))]; U += [[(0, 0)]*n]*2
    return mesh(ad(), V, F, U, 0, [m])
def egri(P, n=8):
    """Catmull-Rom"""
    P = [Vector(p) for p in P]; Q = [P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; R = []
    for i in range(1, len(Q)-2):
        for k in range(n): t = k/n; a, b, c, d = Q[i-1:i+3]; R.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return R+[P[-1]]
def sil(c, r, h, m, ek='Z', n=20, pah=.002):
    o = lathe(ad(), [(.0001, h, 0), (r-pah, h, .3), (r, h-pah, .4), (r, 0, 1)], n, [m]); o.data.set_sharp_from_angle(angle=.8); o.matrix_world = Matrix.Translation(c) @ {'Z': Matrix(), 'X': Matrix.Rotation(-pi/2, 4, 'Y'), 'Y': Matrix.Rotation(pi/2, 4, 'X'), '-X': Matrix.Rotation(-pi/2, 4, 'Y')}[ek]; return o
def etiket(P, hc, m='OE_Etiket'):
    """dört köşe (sol alt, sağ alt, sağ üst, sol üst) + atlas hücresi (px: x, y, w, h)"""
    x, y, w, h = hc; u0, u1, v0, v1 = x/1024, (x+w)/1024, 1-(y+h)/1024, 1-y/1024; return mesh(ad(), [tuple(p) for p in P], [(0, 1, 2, 3)], [[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]], 0, [m], smooth=False)
def percin(L, r=.0085, n=6):
    """perçin başları: yer + yön, tek mesh"""
    V = []; F = []
    for p, d in L:
        p = Vector(p); d = Vector(d).normalized(); s = d.orthogonal().normalized(); q = d.cross(s); b = len(V)
        V += [tuple(p+(s*C(2*pi*k/n)+q*S(2*pi*k/n))*r) for k in range(n)]+[tuple(p+d*r*.55+(s*C(2*pi*k/n)+q*S(2*pi*k/n))*r*.55) for k in range(n)]
        F += [(b+k, b+(k+1) % n, b+n+(k+1) % n, b+n+k) for k in range(n)]+[tuple(b+n+k for k in range(n))]
    return mesh(ad(), V, F, [[(0, 0)]*len(f) for f in F], 0, ['OC_Kaburga'])
def grup(L, M): [setattr(o, 'matrix_world', M @ o.matrix_world) for o in L]
class Topla:
    def __enter__(s): s.o = set(bpy.context.scene.objects); return s
    def __exit__(s, *a): s.L = [o for o in bpy.context.scene.objects if o not in s.o]
yeni(); PERC = []
# ================================================================ kabuk
XR = [X0, -1.03, 0., 1.03, X1]; PX0, PX1, PZ0, PZ1 = .16, .87, .98, 1.62; DZ = 2.0    # kaburgalar; pencere; cep üstü
TW = math.asin((DZ-ZS)/B_)
# zemin levhaları
for i in range(4):
    for j in range(5): k((XR[i]+.51, (j-2)*.98, -.012), (1.006, .966, .03), 'OC_Zemin', pah=.006)
k((0, 0, -.03), (4.1, 4.9, .02), 'OC_Koyu', pah=0)
# alt yan duvarlar (sol 2. bölme pencereli cep)
for i in range(4):
    for s in (-1, 1):
        a, b = XR[i]+.03, XR[i+1]-.03
        if s > 0 and i == 2: continue
        k(((a+b)/2, s*(A+.01), ZS/2), (b-a, .04, ZS), 'OC_Duvar', pah=.006); PERC += [((a+.03+(b-a-.06)*q/9, s*(A-.012), z), (0, -s, 0)) for q in range(10) for z in (.05, ZS-.05)]
        k(((a+b)/2, s*(A-.03), .55), (b-a, .035, .05), 'OC_Kaburga', pah=.006)
# folyo yorgan: kaburgalar arası, düğmeli kabarma ve kırışık
def yorgan(i, t0, t1):
    a, b = XR[i]+.03, XR[i+1]-.03; nx = 34 if TASLAK else 46; nt = int((t1-t0)/(.030 if TASLAK else .022)); V = []; F = []; U = []; L = (t1-t0)*1.9; bn = max(2, round(L/.42))
    for q in range(nt+1):
        for p in range(nx+1):
            u, v = p/nx, q/nt; t = t0+(t1-t0)*v; x = a+(b-a)*u; kx, kv = (u*2) % 1, (v*bn) % 1; kab = (max(0, S(pi*kx))*max(0, S(pi*kv)))**.45; w = Vector((x*5.1, t*9.3, i*3.7))
            kir = .55*abs(noise.noise(w))+.30*abs(noise.noise(w*2.3))+.2*abs(noise.noise(w*5.1)); d = .012+.045*kab-.030*kir*(.35+kab); y, z = pt(t, d); V.append((x, y, z))
    for q in range(nt):
        for p in range(nx): f = (q*(nx+1)+p, q*(nx+1)+p+1, (q+1)*(nx+1)+p+1, (q+1)*(nx+1)+p); F.append(f); U.append([(V[g][0], (g//(nx+1))/nt*L) for g in f])
    mesh(ad(), V, F, U, 0, ['OC_Folyo'])
for i in range(4): yorgan(i, 0, pi) if i != 2 else yorgan(i, TW, pi) if 0 else None
yorgan(2, TW+.02, pi)
# kaburgalar: dik ayak + kemer, geniş başlık
def kaburga(x, w=.055, d=.105, b=.10):
    n = 30; yol = [(A, 0.)]+[(A, ZS*.5)]+[pt(pi*i/n) for i in range(n+1)]+[(-A, ZS*.5), (-A, 0.)]
    def ic(dd): return [(A-dd, 0.), (A-dd, ZS*.5)]+[pt(pi*i/n, dd) for i in range(n+1)]+[(-A+dd, ZS*.5), (-A+dd, 0.)]
    L = [[(x+s, y, z) for y, z in ic(dd)] for s, dd in ((-w/2, -.01), (-w/2, d-.018), (-b/2, d-.018), (-b/2, d), (b/2, d), (b/2, d-.018), (w/2, d-.018), (w/2, -.01))]
    o = serit(L, 'OC_Kaburga', kapali=False); P = ic(d)
    for q in range(1, len(P)-2):
        for m_ in (.25, .75): y = P[q][0]*(1-m_)+P[q+1][0]*m_; z = P[q][1]*(1-m_)+P[q+1][1]*m_; ny, nz = -(P[q+1][1]-P[q][1]), P[q+1][0]-P[q][0]; g = 1 if ny*-y+nz*(1.2-z) > 0 else -1; PERC.extend([((x+s*.035, y, z), (0, ny*g, nz*g)) for s in (-1, 1)])
[kaburga(x) for x in XR]
for t in (.62, 1.18, pi-1.18, pi-.62, pi/2): y, z = pt(t, .045); o = k((0, y, z), (X1-X0, .05, .035), 'OC_Kaburga', rot=(t-pi/2, 0, 0), pah=.005)
# pencere cebi: sol duvar, 2. bölme
ax, bx = XR[2]+.03, XR[3]-.03; xc, zc = (PX0+PX1)/2, (PZ0+PZ1)/2; pw, ph = PX1-PX0, PZ1-PZ0; yw = A-.02
dis = [(ax, 0.), (bx, 0.), (bx, DZ), (ax, DZ)]; ic = kose(pw, ph, .17, 8)
def cevre(w, h, r, y): return [(xc+p, y, zc+q) for p, q in kose(w, h, r, 8)]
def dik(y):   # yuvarlak deliği dikdörtgene bağlayan dış çizgi: aynı nokta sayısı
    R = []
    for p, q in ic:
        a = math.atan2(q/(ph/2), p/(pw/2)); u, v = C(a), S(a); m_ = max(abs(u), abs(v)); u, v = u/m_, v/m_; R.append((xc+(u*(bx-xc) if u > 0 else u*(xc-ax)), y, zc+(v*(DZ-zc) if v > 0 else v*zc)))
    return R
serit([dik(yw), cevre(pw, ph, .17, yw)], 'OC_Duvar', smooth=False)
serit([cevre(pw+.17, ph+.17, .245, yw-.001), cevre(pw+.17, ph+.17, .245, yw-.022), cevre(pw+.145, ph+.145, .235, yw-.034), cevre(pw+.03, ph+.03, .185, yw-.034), cevre(pw, ph, .17, yw-.02), cevre(pw-.03, ph-.03, .16, yw+.05), cevre(pw-.03, ph-.03, .16, yw+.16)], 'OC_Kaburga')
for i, (p, q) in enumerate(kose(pw+.095, ph+.095, .21, 5)): PERC.append(((xc+p, yw-.034, zc+q), (0, -1, 0)))
for f in (0, 1): PERC += [((xc-pw/2+.06+(pw-.12)*q/5, yw-.034, zc+(ph/2+.047)*(1 if f else -1)), (0, -1, 0)) for q in range(6)]
dolu([(xc+p, yw+.085, zc+q) for p, q in kose(pw-.03, ph-.03, .16, 8)], 'MB_Cam')
yt = pt(TW)[0]; k(((ax+bx)/2, (yt+A)/2-.02, DZ+.012), (bx-ax, A-yt+.10, .024), 'OC_Duvar', pah=.004); k(((ax+bx)/2, A-.03, .55), (bx-ax, .035, .05), 'OC_Kaburga', pah=.006)
for x in (ax, bx): mesh(ad(), [(x, A, ZS), (x, A, DZ)]+[(x, *pt(TW*(1-q/8), .0)) for q in range(9)], [tuple(range(11))], [[(0, 0)]*11], 0, ['OC_Duvar'], smooth=False)
# uç duvarlar: düz levha, dik kuşaklar, perçin sıraları
def uc(x, s):
    n = 40; dolu([(x, -A, 0)]+[(x, A, 0)]+[(x, *pt(pi*i/n)) for i in range(n+1)], 'OC_Duvar')
    for y in (-1.98, -1.0, 0., 1.0, 1.98):
        h = ZS+B_*math.sqrt(max(0, 1-(y/A)**2))-.09; k((x+s*.004, y, h/2), (.008, .075, h), 'OC_Duvar', pah=.003); PERC.extend([((x+s*.008, y+q, .06+(h-.12)*i/int(h/.105)), (s, 0, 0)) for q in (-.022, .022) for i in range(int(h/.105)+1)])
    k((x+s*.006, 0, .16), (.012, 4.7, .07), 'OC_Kaburga', pah=.003)
uc(X1, -1); uc(X0, 1)
# arka duvar: kapak
L0 = kose(.92, 1.72, .30, 8); yz = lambda P, x, cz=.98: [(x, y, cz+z) for y, z in P]
serit([yz(kose(1.10, 1.90, .38, 8), X0+.004), yz(kose(1.10, 1.90, .38, 8), X0+.05), yz(kose(1.06, 1.86, .36, 8), X0+.062), yz(kose(.98, 1.78, .33, 8), X0+.062), yz(L0, X0+.05), yz(L0, X0-.05)], 'OC_Kaburga'); dolu(yz(L0, X0+.02), 'OC_Kapak')
[k((X0+.034, 0, .98+z), (.03, .80, .06), 'OC_Kapak', pah=.008) for z in (-.52, .52)]; o = torus(ad(), .16, .014, 28, 8, ['OC_Kirmizi']); o.matrix_world = Matrix.Translation((X0+.10, 0, 1.0)) @ Matrix.Rotation(pi/2, 4, 'Y'); [k((X0+.10, 0, 1.0), (.014, .30, .016), 'OC_Kirmizi', rot=(a, 0, 0), pah=.003) for a in (.3, .3+pi/2)]; sil((X0+.02, 0, 1.0), .03, .09, 'OC_Kaburga', '-X'); etiket([(X0+.022, -.19, 1.24), (X0+.022, .19, 1.24), (X0+.022, .19, 1.335), (X0+.022, -.19, 1.335)], (512, 512, 256, 64), 'OC_Etiket')
percin(PERC)
# ışıklar: floresan armatürler
def tup(c, L, M, dn):
    with Topla() as T:
        k((0, 0, .055), (L, .13, .03), 'OC_Kaburga', pah=.006); [sil((s*(L/2-.035)-.03, 0, .0), .062, .06, 'OC_Kaburga', '-X', 24) for s in (-1, 1)]; o = lathe(ad(), [(.040, -L/2+.05, 0), (.040, L/2-.05, 1)], 20, ['OC_Isik']); o.matrix_world = Matrix.Rotation(pi/2, 4, 'Y'); [k((x, 0, .0), (.012, .112, .112), 'OC_Kaburga', pah=.004) for x in (-L/4, L/4)]
    grup(T.L, Matrix.Translation(c) @ M @ Matrix.Translation((0, 0, -dn)))
R3 = lambda a, e: Matrix.Rotation(a, 4, e)
tup((1.86, -.92, 2.16), 1.35, R3(pi/2, 'Z') @ R3(.62, 'X'), 0); tup((.52, yw-.06, 1.86), .86, R3(1.15, 'X'), 0); tup((-.6, 0, ZS+B_-.13), 1.25, Matrix(), 0)
# kablolar
def kablo(P, r=.011, m='OC_Kablo'): return boru(egri(P, 7), r, m, 7)
for i, (r, m) in enumerate(((.012, 'OC_Kablo'), (.010, 'OC_KabloK'), (.013, 'OC_Kablo'), (.009, 'OC_Kablo'))):
    z = .40+i*.034; kablo([(X1-.03, -2.3, z), (X1-.032, -1.6, z+.012), (X1-.030, -.9, z-.01), (X1-.032, -.1, z+.006), (X1-.03, .2, z-.10), (X1-.03, .45, .05)], r, m)
    t = 1.36+i*.018; kablo([(x, *pt(t+.012*S(x*3+i), .075)) for x in (X0+.03, -1.5, -1.03, -.5, 0, .5, 1.03, 1.5, X1-.03)], r, m)
[k((X1-.03, y, .45), (.05, .03, .19), 'OC_Kaburga', pah=.004) for y in (-2., -1.3, -.5)]
kablo([(.98, yw-.05, 1.86), (1.2, 2.15, 1.98), (1.6, 1.85, 2.0), (X1-.03, 1.75, 1.85), (X1-.03, 1.8, 1.0), (X1-.03, 1.8, .1)], .010); kablo([(X1-.07, -1.6, 2.13), (X1-.05, -1.85, 1.95), (X1-.03, -2.08, 1.6), (X1-.03, -2.12, .9), (X1-.03, -2.1, .4)], .012); kablo([(X1-.05, .18, 1.95), (X1-.04, .17, 1.72), (X1-.03, .16, 1.52)], .010)
# duvar kutuları
def kutu(c, s, m='OC_Kutu'): return k(c, s, m, pah=.012, seg=3)
kutu((X1-.075, .17, 1.36), (.13, .30, .40)); [k((X1-.142, .17, 1.45-i*.022), (.004, .20, .008), 'OC_Koyu', pah=0) for i in range(6)]; etiket([(X1-.143, .26, 1.25), (X1-.143, .08, 1.25), (X1-.143, .08, 1.295), (X1-.143, .26, 1.295)], (768, 512, 256, 64), 'OC_Etiket'); [sil((X1-.14, .22-i*.05, 1.215), .012, .012, 'OC_Kirmizi' if i else 'OC_Yesil', '-X', 14) if 0 else sil((X1-.152, .22-i*.05, 1.215), .012, .014, 'OC_Kirmizi' if i else 'OC_Yesil', 'X', 14) for i in range(2)]
for q in range(2):
    c = (1.62+0*q, 1.02+q*.40, 1.78); kutu((X1-.07, .98+q*.44, 1.60), (.12, .40, .26))
    for g in range(2): y = .98+q*.44+.09-g*.18; etiket([(X1-.132, y+.07, 1.585), (X1-.132, y-.07, 1.585), (X1-.132, y-.07, 1.70), (X1-.132, y+.07, 1.70)], ((q*2+g)*256, 256, 256, 206), 'OC_Etiket'); [k((X1-.134, y, 1.6425+s*.0605), (.010, .152, .008), 'OC_Koyu', pah=.002) for s in (-1, 1)]; [k((X1-.134, y+s*.073, 1.6425), (.010, .008, .125), 'OC_Koyu', pah=.002) for s in (-1, 1)]; k((X1-.136, y+.014, 1.632), (.003, .004, .085), 'OC_Koyu', rot=(.35-.5*g, 0, 0), pah=0); sil((X1-.156, y, 1.535), .016, .022, 'OC_Koyu', 'X', 16)
kutu((-.55, A-.08, 1.32), (.62, .13, .56)); etiket([(-.76, A-.146, 1.50), (-.54, A-.146, 1.50), (-.54, A-.146, 1.555), (-.76, A-.146, 1.555)], (512, 576, 256, 64), 'OC_Etiket')
for g in range(3): sil((-.74+g*.13, A-.145, 1.40), .021, .03, 'OC_Koyu', 'Y', 18); sil((-.74+g*.13, A-.145, 1.28), .010, .018, ('OC_Yesil', 'OC_Kirmizi', 'OC_Isik2')[g], 'Y', 14); k((-.74+g*.13, A-.155, 1.17), (.03, .03, .055), 'OC_Koyu', pah=.004)
[kablo([(-.72+g*.10, A-.09, 1.06), (-.72+g*.10, A-.07, .8), (-.70+g*.09, A-.07, .35), (-.62+g*.08, A-.09, .06)], .013) for g in range(4)]
kutu((-1.5, -A+.09, 1.25), (.55, .15, .75), 'OC_Kapak'); etiket([(-1.28, -A+.168, 1.40), (-1.72, -A+.168, 1.40), (-1.72, -A+.168, 1.51), (-1.28, -A+.168, 1.51)], (512, 576, 256, 64), 'OC_Etiket')
# pano çerçevesi + yüz (yüz: OC_Pano, UV 0-1)
PY, PZ, PW, PH_ = -1.02, 1.50, 1.90, 1.90*576/1024; xb = X1-.050
mesh(ad(), [(xb, PY+PW/2, PZ-PH_/2), (xb, PY-PW/2, PZ-PH_/2), (xb, PY-PW/2, PZ+PH_/2), (xb, PY+PW/2, PZ+PH_/2)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], 0, ['OC_Pano'], smooth=False)
[k((xb-.004, PY, PZ+s*(PH_/2+.014)), (.034, PW+.07, .034), 'OC_Alu', pah=.005) for s in (-1, 1)]; [k((xb-.004, PY+s*(PW/2+.014), PZ), (.034, .034, PH_+.0), 'OC_Alu', pah=.005) for s in (-1, 1)]; [k((xb-.006, PY+a*(PW/2+.012), PZ+b*(PH_/2+.012)), (.042, .06, .06), 'OC_Koyu', pah=.008) for a in (-1, 1) for b in (-1, 1)]
k((xb-.045, PY, PZ-PH_/2-.036), (.07, .80, .010), 'OC_Alu', pah=.003); [sil((xb-.055, PY-.30+i*.17, PZ-PH_/2-.021), .007, .10, ('OC_Koyu', 'OC_Kirmizi', 'OC_Koyu', 'OC_Koyu')[i], 'Y', 10) for i in range(4)]
KABUK = list(bpy.context.scene.objects)
# ================================================================ eşyalar
ZM = .745
# masa: çelik ofis masası, uzun kenar y boyunca, oyuncu -x tarafında
MX, MY = 1.50, 1.02; k((MX, MY, ZM-.018), (.80, 1.78, .036), 'OE_Masa', pah=.012, seg=3); k((MX, MY, ZM-.052), (.72, 1.70, .034), 'OE_MasaK', pah=.004)
for s in (-1, 1):
    y = MY+s*.65; k((MX+.02, y, .39), (.68, .40, .60), 'OE_Masa', pah=.006); k((MX+.02, y, .055), (.62, .34, .11), 'OE_MasaK', pah=0)
    for j, h in enumerate((.13, .13, .28) if s < 0 else (.56,)): z = .675-sum((.13, .13, .28)[:j])-h/2-.005*j; k((MX-.325, y, z), (.02, .375, h-.010), 'OE_Masa', pah=.005); k((MX-.343, y, z+h/2-.045), (.022, .12, .016), 'OE_Alu', pah=.005)
k((MX+.33, MY, .47), (.016, .92, .46), 'OE_Masa', pah=.003)
# bilgisayar: yerel eksende ekran -x'e bakar; sonra odaya döndürülür
with Topla() as PC:
    KS = 'OE_Kasa'
    # alt gövde: eğimli klavye tablası (yan kesit x-z)
    kes = [(-.36, .0), (.30, .0), (.30, .235), (.02, .235), (-.075, .115), (-.36, .055)]; w = .66
    def prizma(P, y0, y1, m, pah=.010): 
        n = len(P); V = [(x, y0, z) for x, z in P]+[(x, y1, z) for x, z in P]; F = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)]
        me = bpy.data.meshes.new(ad()); me.from_pydata(V, [], F); o = bpy.data.objects.new(ad(), me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; [q.select_set(False) for q in bpy.context.selected_objects]; o.select_set(True)
        b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); md = o.modifiers.new('b', 'BEVEL'); md.width = pah; md.segments = 3; md.limit_method = 'ANGLE'; bpy.ops.object.modifier_apply(modifier='b'); me = o.data; me.materials.append(mat_(m)); uv = me.uv_layers.new(name='UV0').data
        for p in me.polygons:
            p.use_smooth = True; nn = p.normal; a = max(range(3), key=lambda i: abs(nn[i]))
            for li in p.loop_indices: v = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = ((v.y, v.z) if a == 0 else (v.x, v.z) if a == 1 else (v.x, v.y))
        me.set_sharp_from_angle(angle=.9); return o
    prizma(kes, -w/2, w/2, KS, .012)
    # tuşlar
    e0 = Vector((-.335, 0, .062)); e1 = Vector((-.085, 0, .1145)); ek = (e1-e0).normalized(); en = Vector((-ek.z, 0, ek.x)); acı = -math.atan2(ek.z, ek.x)
    k(tuple((e0+e1)/2+Vector((0, .045, 0))), (.262, .50, .012), 'OE_Siyah', rot=(0, acı, 0), pah=.004)
    def tus(y, a, no, wy=.0285):
        p = e0+ek*a+en*.012; o = k((0, 0, 0), (.029, wy, .017), 'OE_Tus', pah=.004, seg=2); uv = o.data.uv_layers[0].data; cx, cy = no % 16*64, no//16*64
        for f in o.data.polygons:
            for l in f.loop_indices: v = o.data.vertices[o.data.loops[l].vertex_index].co; g = f.normal.z > .5; uv[l].uv = ((cx+32-v.y/wy*50*(1 if g else .1))/1024, 1-(cy+31-v.x/.029*48*(1 if g else .1))/1024)
        o.matrix_world = Matrix.Translation(p+Vector((0, y, 0))) @ Euler((0, acı, 0)).to_matrix().to_4x4()
    n0 = 0
    for r, (a, y0, adet) in enumerate(((.222, .262, 13), (.186, .252, 13), (.150, .244, 12), (.114, .230, 11))):
        for i in range(adet): tus(y0-i*.0325, a, min(62, n0)); n0 += 1
    tus(.075, .076, 63, .22)
    # eğik yüz: göstergeler, lambalar, yazıcı
    f0 = Vector((-.070, 0, .122)); f1 = Vector((.014, 0, .228)); fk = (f1-f0).normalized(); fn = Vector((-fk.z, 0, fk.x)); fa = -math.atan2(fk.z, fk.x); FM = lambda y, a, d=0.: f0+fk*a+fn*d+Vector((0, y, 0))
    for i in range(3):
        y = .075-i*.105; q = [FM(y+s*.044, a, .009) for s, a in ((1, .030), (-1, .030), (-1, .101), (1, .101))]; k(tuple(FM(y, .0655, .002)), (.084, .100, .012), 'OE_Siyah', rot=(0, fa, 0), pah=.004); etiket(q, (i*256, 256, 256, 206)); o = k(tuple(FM(y+.012*(i-1), .058, .0105)), (.052, .0016, .001), 'OE_Siyah', rot=(0, fa, 0), pah=0)
    def dugme(p, r, m, h=.012, yon=fn): o = lathe(ad(), [(.0001, h, 0), (r*.86, h, .3), (r, h-.003, .5), (r, 0, 1)], 18, [m]); o.data.set_sharp_from_angle(angle=.8); o.matrix_world = Matrix.Translation(p) @ Vector((0, 0, 1)).rotation_difference(yon).to_matrix().to_4x4()
    [(dugme(FM(.275-i*.045, .085, .0), .013, 'OE_Siyah', .004), dugme(FM(.275-i*.045, .085, .002), .009, ('OE_LKirmizi', 'OE_LAmber', 'OE_LYesil')[i], .012)) for i in range(3)]; [(dugme(FM(.275-i*.045, .040), .008, 'OE_Alu', .006), dugme(FM(.275-i*.045, .040), .003, 'OE_Alu', .024)) for i in range(3)]
    k(tuple(FM(-.245, .072, .0)), (.060, .115, .010), 'OE_Siyah', rot=(0, fa, 0), pah=.003)
    # yazıcı şeridi: yarıktan çıkar, tablaya sarkar
    yl = [FM(-.245, .075, .006)]+[Vector(p) for p in ((-.055, -.245, .216), (-.100, -.248, .205), (-.150, -.252, .160), (-.205, -.257, .118), (-.270, -.262, .098), (-.330, -.268, .096), (-.385, -.272, .072), (-.41, -.274, .028))]; yl = egri([tuple(p) for p in yl], 4); V = []; F = []; U = []
    for i, p in enumerate(yl): V += [(p.x, p.y+.043, p.z), (p.x, p.y-.043, p.z)]
    for i in range(len(yl)-1): F.append((2*i, 2*i+1, 2*i+3, 2*i+2)); v = lambda q: 1-(642+(len(yl)-1-q)/(len(yl)-1)*250)/1024; U.append([(514/1024, v(i)), (766/1024, v(i)), (766/1024, v(i+1)), (514/1024, v(i+1))]); 
    mesh(ad(), V, F, U, 0, ['OE_Kagit'])
    [k((.303, -.2+i*.012, .12), (.004, .006, .10), 'OE_Siyah', pah=0) for i in range(20)]; [k((-.10+i*.013, s*(w/2+.001), .13), (.006, .004, .07), 'OE_Siyah', pah=0) for i in range(14) for s in (-1, 1)]
    # ekran kutusu
    zk = .262; k((.10, 0, zk-.013), (.42, .56, .030), 'OE_Siyah', pah=.004); prizma([(-.115, zk), (.32, zk), (.32, zk+.33), (.05, zk+.385), (-.115, zk+.385)], -.32, .32, KS, .016)
    ex, ey, ez, ew, eh = -.146, .075, zk+.192, .400, .300                  # yüz çerçevesi
    def ek_(w_, h_, r, x): return [(x, ey-p, ez+q) for p, q in kose(w_, h_, r, 6)]
    serit([ek_(ew+.075, eh+.075, .052, -.112), ek_(ew+.060, eh+.060, .046, ex-.004), ek_(ew+.055, eh+.055, .045, ex-.012), ek_(ew+.040, eh+.040, .040, ex-.018), ek_(ew+.010, eh+.010, .034, ex-.014), ek_(ew-.022, eh-.022, .030, ex+.022)], 'OE_Siyah')
    # tüp yüzü: bombeli, UV 0-1
    N1 = 16; V = []; F = []; U = []; sw, sh = ew-.018, eh-.018
    for j in range(N1+1):
        for i in range(N1+1): u, v = i/N1, j/N1; a, b = u*2-1, v*2-1; V.append((ex+.004+.016*(a*a*.62+b*b*.38), ey+sw/2-u*sw, ez-sh/2+v*sh))
    for j in range(N1):
        for i in range(N1): f = (j*(N1+1)+i, j*(N1+1)+i+1, (j+1)*(N1+1)+i+1, (j+1)*(N1+1)+i); F.append(f); U.append([((g % (N1+1))/N1, (g//(N1+1))/N1) for g in f])
    EKR = mesh(ad(), V, F, U, 0, ['OE_Ekran'])
    # sağ sütun: düğmeler
    ex = -.116; k((ex-.002, -.228, ez), (.010, .125, .345), 'OE_Alu', pah=.003); mx = Vector((-1, 0, 0))
    for j in range(5):
        for i in range(2): y = -.200-i*.056; z = ez+.135-j*.042; (dugme(Vector((ex-.007, y, z)), .0135, 'OE_Siyah', .018, mx) if (i+j) % 4 != 3 else dugme(Vector((ex-.007, y, z)), .011, 'OE_LAmber', .010, mx))
    for j in range(3):
        for i in range(4): k((ex-.012, -.186-i*.028, ez-.082-j*.030), (.012, .023, .021), ('OE_Kasa', 'OE_LAmber', 'OE_Kasa', 'OE_LKirmizi')[(i+j*3) % 4], pah=.003)
    etiket([(ex-.0015, .275, zk+.006), (ex-.0015, .135, zk+.006), (ex-.0015, .135, zk+.041), (ex-.0015, .275, zk+.041)], (0, 512, 256, 64)); [k((.12+i*.014, s*.321, zk+.10), (.007, .004, .09), 'OE_Siyah', pah=0) for i in range(10) for s in (-1, 1)]
PM = Matrix.Translation((MX+.03, MY+.02, ZM)) @ Matrix.Rotation(-.10, 4, 'Z'); grup(PC.L, PM)
# telefon
with Topla() as T:
    prizma([(-.105, 0), (.105, 0), (.085, .055), (.02, .098), (-.045, .098), (-.105, .045)], -.095, .095, 'OE_Bakalit', .014); o = lathe(ad(), [(.0001, .006, 0), (.056, .006, .5), (.060, 0, 1)], 28, ['OE_Siyah']); M = Matrix.Translation((-.066, 0, .078)) @ Euler((0, -.72, 0)).to_matrix().to_4x4(); o.matrix_world = M
    for i in range(10): a = .6+i*.5; q = lathe(ad(), [(.0001, .002, 0), (.0085, .002, .5), (.0085, 0, 1)], 12, ['OE_Kagit2']); q.matrix_world = M @ Matrix.Translation((.040*C(a), .040*S(a), .006))
    o = lathe(ad(), [(.0001, .010, 0), (.020, .009, .5), (.022, 0, 1)], 18, ['OE_Alu']); o.matrix_world = M
    boru(egri([(.03, -.125, .118), (.03, -.09, .142), (.03, 0, .150), (.03, .09, .142), (.03, .125, .118)], 5), .016, 'OE_Bakalit', 10); [k((.03, s*.112, .116), (.050, .052, .040), 'OE_Bakalit', pah=.014, seg=3) for s in (-1, 1)]; [k((.03, s*.06, .108), (.03, .02, .03), 'OE_Bakalit', pah=.006) for s in (-1, 1)]
    boru([Vector((.03+.012*C(i*.9)-.10*S(i/110*pi)*.6, .135+.012*S(i*.9)+.030*S(i/110*pi), max(.012, .10-i*.0016))) for i in range(110)], .0035, 'OE_Siyah', 5)
grup(T.L, Matrix.Translation((1.32, 1.70, ZM)) @ Matrix.Rotation(-.55, 4, 'Z'))
# lamba: iki kollu
with Topla() as T:
    lathe(ad(), [(.0001, .022, 0), (.070, .020, .4), (.082, .008, .8), (.082, 0, 1)], 28, ['OE_Bej']); a, b, c = Vector((0, 0, .02)), Vector((.13, .02, .36)), Vector((-.14, .05, .56)); [boru([a+Vector((0, s, 0)), b+Vector((0, s, 0))], .006, 'OE_Pirinc', 8) for s in (-.016, .016)]; [boru([b+Vector((0, s, 0)), c+Vector((0, s, 0))], .006, 'OE_Pirinc', 8) for s in (-.016, .016)]; [sil((p.x, p.y-.028, p.z), .016, .056, 'OE_Bej', 'Y', 14) if 0 else sil((p.x, p.y+.028, p.z), .016, .056, 'OE_Bej', 'Y', 14) for p in (b, c)]
    M = Matrix.Translation(c+Vector((-.03, 0, -.03))) @ Euler((0, .55, 0)).to_matrix().to_4x4(); o = lathe(ad(), [(.022, .055, 0), (.030, .05, .1), (.034, .02, .3), (.060, -.012, .5), (.088, -.065, .8), (.092, -.085, 1), (.089, -.085, 1), (.085, -.064, .8), (.056, -.014, .5), (.028, .015, .3)], 30, ['OE_Bej']); o.matrix_world = M; o = lathe(ad(), [(.0001, -.070, 0), (.020, -.060, .3), (.030, -.036, .6), (.020, -.008, .9), (.012, .01, 1)], 18, ['OE_Ampul']); o.matrix_world = M
LM = Matrix.Translation((1.66, .40, ZM)) @ Matrix.Rotation(-.35, 4, 'Z'); grup(T.L, LM); AMPUL = LM @ (c+Vector((-.055, 0, -.075)))
# kitaplar, defter, kalem, kâğıtlar
def kitap(cx, cy, z, no, rz, h=.036, w_=.17, l=.245):
    with Topla() as T:
        k((0, 0, h/2), (w_-.008, l-.010, h-.008), 'OE_Kagit2', pah=0); [k((0, 0, q), (w_, l, .004), 'OE_Kapak%d' % no, pah=.0012) for q in (.002, h-.002)]; k((-w_/2+.002, 0, h/2), (.004, l, h-.001), 'OE_Kapak%d' % no, pah=.0012); etiket([(-w_/2-.0012, l/2-.004, .002), (-w_/2-.0012, -l/2+.004, .002), (-w_/2-.0012, -l/2+.004, h-.002), (-w_/2-.0012, l/2-.004, h-.002)], (768, 640+no*64, 256, 64))
    grup(T.L, Matrix.Translation((cx, cy, z)) @ Matrix.Rotation(rz, 4, 'Z'))
kitap(1.34, .42, ZM, 0, .12); kitap(1.345, .425, ZM+.036, 1, -.05, .030, .16, .235); kitap(1.335, .42, ZM+.066, 2, .22, .026, .155, .225)
with Topla() as T:
    V = []; F = []; U = []; n = 12
    for j in (0, 1):
        for i in range(n+1): u = i/n; z = .004+.010*abs(S(pi*2*u))**.7*(1 if 0 < u < 1 else 0); V.append((-.105+j*.21, .16-u*.32, z))
    for i in range(n): F.append((i, i+1, n+2+i, n+1+i)); U.append([(q/n*.5, 1-(p*0+(896 if p == 0 else 640))/1024) for q, p in ((i, 0), (i+1, 0), (i+1, 1), (i, 1))])
    mesh(ad(), V, F, U, 0, ['OE_Etiket']); k((0, 0, .0015), (.222, .334, .003), 'OE_Kapak2', pah=0); boru([(-.02, .13, .018), (.05, .02, .018)], .0038, 'OE_Kalem', 6); boru([(.05, .02, .018), (.0555, .0114, .018)], .0024, 'OE_Siyah', 6)
grup(T.L, Matrix.Translation((1.245, 1.42, ZM)) @ Matrix.Rotation(-.18, 4, 'Z') ) if 0 else grup(T.L, Matrix.Translation((1.225, .62, ZM)) @ Matrix.Rotation(.16, 4, 'Z'))
# koltuk: çelik kollu ofis koltuğu, kenara çekilmiş
def yastik(c, s, rot, m='OE_Deri'):
    o = k((0, 0, 0), s, m, pah=min(s)*.42, seg=5); o.matrix_world = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4(); return o
with Topla() as T:
    yastik((0, 0, .47), (.47, .48, .085), (0, -.05, 0)); yastik((-.225, 0, .80), (.055, .42, .36), (0, -.16, 0)); k((-.262, 0, .80), (.012, .40, .34), 'OE_Masa', rot=(0, -.16, 0), pah=.005); k((0, 0, .415), (.40, .40, .03), 'OE_Masa', pah=.01)
    for s in (-1, 1): boru(egri([(-.20, s*.255, .42), (-.235, s*.27, .56), (-.22, s*.275, .66), (-.05, s*.28, .69), (.14, s*.28, .685), (.19, s*.275, .62), (.17, s*.265, .50), (.12, s*.25, .42)], 5), .013, 'OE_Alu', 8); yastik((-.03, s*.28, .708), (.27, .052, .026), (0, 0, 0))
    boru([(-.20, s*.0, .43) for s in (0,)]+[(-.235, 0, .56), (-.27, 0, .74)], .018, 'OE_Alu', 8); sil((0, 0, .12), .026, .29, 'OE_Alu', 'Z', 14); sil((0, 0, .10), .045, .05, 'OE_MasaK', 'Z', 16)
    for i in range(4): a = pi/4+i*pi/2; k((.16*C(a), .16*S(a), .105), (.32, .035, .028), 'OE_Alu', rot=(0, .10, a), pah=.008); sil((.31*C(a), .31*S(a)+.012, .034), .033, .024, 'OE_Siyah', 'Y', 14); k((.31*C(a), .31*S(a), .068), (.02, .02, .03), 'OE_Alu', pah=0)
grup(T.L, Matrix.Translation((.46, .10, 0)) @ Matrix.Rotation(.75, 4, 'Z'))
# sandıklar
def sandik(c, s, rz):
    with Topla() as T:
        x, y, z = s; k((0, 0, z*.38), (x, y, z*.74), 'OE_Sandik', pah=.016, seg=3); k((0, 0, z*.87), (x, y, z*.24), 'OE_Sandik', pah=.016, seg=3); [k((q*x*.30, 0, z*.5), (.045, y+.012, z-.012), 'OE_Sandik', pah=.006) for q in (-1, 1)]; [k((q*(x/2), r*(y/2), t), (.05, .05, .05), 'OE_MasaK', pah=.010) for q in (-1, 1) for r in (-1, 1) for t in (.03, z-.03)]
        for q in (-1, 1): k((q*x*.17, -y/2-.008, z*.74), (.045, .016, .085), 'OE_Alu', pah=.004); k((q*x*.17, -y/2-.018, z*.70), (.028, .010, .045), 'OE_MasaK', pah=.003)
        boru(egri([(-.055, -y/2-.004, z*.40), (-.055, -y/2-.030, z*.37), (.055, -y/2-.030, z*.37), (.055, -y/2-.004, z*.40)], 4), .006, 'OE_MasaK', 6); etiket([(-x*.24, -y/2-.0015, z*.10), (x*.24, -y/2-.0015, z*.10), (x*.24, -y/2-.0015, z*.10+x*.12), (-x*.24, -y/2-.0015, z*.10+x*.12)], (0, 896, 512, 128))
    grup(T.L, Matrix.Translation(c) @ Matrix.Rotation(rz, 4, 'Z'))
sandik((1.66, -1.85, 0), (.62, .42, .40), -1.25); sandik((.25, 2.02, 0), (.78, .48, .42), .0); sandik((.17, 2.05, .42), (.52, .38, .30), .10); sandik((-1.45, 1.85, 0), (.70, .5, .45), .15)
# yerdeki kablolar
[boru(egri(P, 8), r, m, 7) for P, r, m in (([(1.75, .95, .05), (1.55, .60, .012), (1.2, .1, .012), (1.35, -.6, .012), (1.8, -1.2, .012), (1.98, -1.3, .04)], .011, 'OE_Siyah'), ([(1.75, 1.0, .05), (1.5, .55, .012), (1.1, .0, .012), (1.25, -.75, .012), (1.75, -1.35, .012), (1.98, -1.5, .04)], .009, 'OE_KabloK'), ([(1.78, 1.1, .5), (1.80, 1.1, .2), (1.6, .9, .014), (1.0, 1.0, .012), (.5, 1.5, .012), (-.1, 2.1, .012), (-.4, 2.38, .05)], .012, 'OE_Siyah'))]
ESYA = [o for o in bpy.context.scene.objects if o not in KABUK]
# ================================================================ 2. aşama donanımı
with Topla() as A2:
    # radar/iz konsolu: sol arka duvar
    with Topla() as T:
        prizma([(-.30, 0), (.30, 0), (.30, 1.18), (.12, 1.30), (-.05, 1.30), (-.17, .82), (-.42, .74), (-.42, .69), (-.30, .66)], -.36, .36, 'OE_Kasa', .012)
        nx = Vector((-.97, 0, .243)).normalized(); mrk = Vector((-.112, 0, 1.06)); M = Matrix.Translation(mrk) @ Vector((0, 0, 1)).rotation_difference(nx).to_matrix().to_4x4(); o = lathe(ad(), [(.150, .004, 0), (.176, .018, .3), (.188, .012, .6), (.190, 0, 1)], 40, ['OE_Siyah']); o.matrix_world = M
        o = lathe(ad(), [(.0001, .012, 0), (.08, .010, .5), (.152, .004, 1)], 40, ['OE_Radar'], uvf=lambda a, p, f: (.5+p[0]/.152*.5*C(2*pi*a), .5+p[0]/.152*.5*S(2*pi*a))); o.matrix_world = M
        for i in range(8): dugme(Vector((-.295, .28-i*.08, .800)), .012, ('OE_Siyah', 'OE_LAmber', 'OE_Siyah', 'OE_LYesil')[i % 4], .014, Vector((-.31, 0, .95)))
        etiket([(-.3015, .20, .50), (-.3015, -.20, .50), (-.3015, -.20, .60), (-.3015, .20, .60)], (0, 512, 256, 64)); [k((-.302, 0, .18+i*.03), (.004, .5, .012), 'OE_Siyah', pah=0) for i in range(9)]
    grup(T.L, Matrix.Translation((-.42, 1.98, 0)) @ Matrix.Rotation(1.95, 4, 'Z'))
    # çizim masası: sağ duvar
    with Topla() as T:
        [boru([(sx*.52, sy*.30, 0), (sx*.50, sy*.27, .78)], .016, 'OE_Alu', 8) for sx in (-1, 1) for sy in (-1, 1)]; k((0, 0, .84), (1.30, .84, .030), 'OE_Masa', rot=(.20, 0, 0), pah=.006); M = Matrix.Translation((0, 0, .84)) @ Euler((.20, 0, 0)).to_matrix().to_4x4()
        q = [M @ Vector(p) for p in ((-.56, -.34, .0165), (.56, -.34, .0165), (.56, .36, .0165), (-.56, .36, .0165))]; mesh(ad(), [tuple(p) for p in q], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], 0, ['OE_Cizim'], smooth=False)
        o = k((0, 0, 0), (1.20, .035, .006), 'OE_Alu', pah=.001); o.matrix_world = M @ Matrix.Translation((0, -.12, .022)); o = k((0, 0, 0), (1.26, .02, .025), 'OE_Alu', pah=.004); o.matrix_world = M @ Matrix.Translation((0, -.42, .016)); boru([M @ Vector((.2, -.395, .036)), M @ Vector((.36, -.40, .036))], .0038, 'OE_Kalem', 6)
    grup(T.L, Matrix.Translation((-.15, -1.72, 0)) @ Matrix.Rotation(pi, 4, 'Z'))
    # haberleşme rafı: sağ arka
    with Topla() as T:
        k((0, 0, .90), (.56, .48, 1.80), 'OE_MasaK', pah=.01)
        for j, h in enumerate((.18, .26, .18, .34, .22, .26)):
            z = 1.76-sum((.18, .26, .18, .34, .22, .26)[:j])-h/2; k((0, -.245, z), (.52, .012, h-.010), ('OE_Kasa', 'OE_Alu', 'OE_Kasa')[j % 3], pah=.003)
            if j in (0, 2): [etiket([(-.22+g*.15, -.2525, z-.055), (-.10+g*.15, -.2525, z-.055), (-.10+g*.15, -.2525, z+.045), (-.22+g*.15, -.2525, z+.045)], (g*256+(256 if j else 0), 256, 256, 206)) for g in range(3)]
            elif j in (1, 5): [dugme(Vector((-.20+g*.10, -.251, z+.03-q*.07)), .018 if q == 0 else .010, 'OE_Siyah' if q == 0 else ('OE_LYesil', 'OE_LAmber', 'OE_LYesil', 'OE_LKirmizi', 'OE_LAmber')[g], .018, Vector((0, -1, 0))) for g in range(5) for q in range(2)]
            else: [k((0, -.253, z-h*.3+q*.02), (.44, .004, .009), 'OE_Siyah', pah=0) for q in range(int(h*.6/.02))]
        [boru(egri([(-.2+i*.1, -.25, .93), (-.19+i*.1, -.31, .80), (-.05+i*.07, -.33, .66), (.02+i*.05, -.25, .55)], 6), .006, ('OE_Siyah', 'OE_KabloK')[i % 2], 6) for i in range(4)]
    grup(T.L, Matrix.Translation((-1.42, -1.55, 0)) @ Matrix.Rotation(pi/2+.35, 4, 'Z') ) if 0 else grup(T.L, Matrix.Translation((-1.48, -1.62, 0)) @ Matrix.Rotation(pi-.55, 4, 'Z'))
bpy.context.view_layer.update()
print('üçgen kabuk %d, eşya %d, aşama2 %d' % tuple(sum(len(p.vertices)-2 for o in L for p in o.data.polygons) for L in (KABUK, ESYA, A2.L)))
if 'yalniz' in os.environ.get('OC',''): bpy.ops.wm.save_as_mainfile(filepath='/tmp/ops0.blend'); sys.exit()
exec(open(os.path.join(BURA, 'a9_oc_pisir.py'), encoding='utf-8').read())
