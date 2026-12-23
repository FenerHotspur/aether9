# Spor odası (GY): Mars gemisinde ve Ay üssünde aynı oda. a9_iv_mesh.py'nin araçlarıyla. Eski başlık: ITV-01'in içi, birinci dilim: uçuş güvertesi (x 0..4.6), geçit (-1.6..0), yemek ve toplantı odası (-7.2..-1.6). Tamamı bu projede üretildi (bpy).
#   python3 Tools/a9_iv_mesh.py Kaynak_Varliklar/Itv [onizle]
# Metre, +X öne bakar, Z yerel "yukarı" (ağırlıksız ortamda yalnız çizim yönü). Oda kesiti gövdenin 4.1 m yarıçapına sığar; arası depo, boru ve su.
# Nedenler: tutamaklar her geçiş yönünde, ayak bağları her çalışma yerinde, dolaplar numaralı, yuvarlak köşeler (çarpınca yaralanma olmasın), tek sıcak ışık yemek odasında.
import sys, os, math, random
OUT = os.path.abspath(sys.argv[1]); ON = 'onizle' in sys.argv; BURA = os.path.dirname(os.path.abspath(__file__)); os.makedirs(OUT+'/Spor', exist_ok=True)
PH = '/tmp/'; sys.argv = [sys.argv[0], OUT+'/Spor/', '-']
import bpy
from mathutils import Matrix, Vector, Euler
exec(open(os.path.join(BURA, 'a9_er_mesh_uret.py'), encoding='utf-8').read().split('# ---- Komuta modulu')[0])
exec(open(os.path.join(BURA, 'a9_ln_mesh.py'), encoding='utf-8').read().split('yeni()\n', 1)[1].split('# ---------------------------------------------------------------- kabuk')[0].split('def yay(a)')[0])
exec('def kose('+open(os.path.join(BURA, 'a9_ln_mesh.py'), encoding='utf-8').read().split('def kose(')[1].split('# ---------------------------------------------------------------- kabuk')[0])
C, S, pi = math.cos, math.sin, math.pi; random.seed(45); yeni()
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

# ================================================================ spor odası: x -2.7 .. 2.7, kesit 4.2 x 2.6; kapı -x ucunda. Üç alet: direnç (-y), koşu bandı (+x), bisiklet (+y)
# Neden bu üçü: istasyonda kemik için ağır direnç, kondisyon için bant ve bisiklet kullanılır. Ağırlık yoktur: direnç silindirlerin içindeki boşluktan gelir (hava değil, vakum iter).
W2, H2, R2, A, B = 4.2, 2.60, .70, -2.7, 2.7; RG = .60; n = 4; q = (B-A)/n; zb = -H2/2; zf = zb+.095
def cember(x, r, n=28): return [(x, r*C(2*pi*i/n), r*S(2*pi*i/n)) for i in range(n)]
for i in range(n): serit([kesit(W2, H2, R2, A+i*q+.02), kesit(W2, H2, R2, A+(i+1)*q-.02)], KREM)
for i in range(n+1): x = A+i*q; halka(max(A, x-.05), min(B, x+.05), W2+.02, H2+.02, R2, .085, ALU if i in (0, n) else BEYAZ)
serit([kesit(W2+.08, H2+.08, R2, A-.02), kesit(W2+.08, H2+.08, R2, B+.02)], KOYU)
P_ = kose(W2, H2, R2, 6); dolu([(B, y, z) for y, z in P_], KREM)
def enine(x, w, h, r, m):
    P = kose(w, h, r, 6); n = 28; Q = [(RG*C(2*pi*i/n), RG*S(2*pi*i/n)) for i in range(n)]; A_ = [math.atan2(z, y) % (2*pi) for y, z in P]; j = min(range(n), key=lambda i: A_[i]); P = P[j:]+P[:j]
    serit([[(x, y, z) for y, z in P], [(x, y, z) for y, z in Q]], m, smooth=False)
enine(A, W2, H2, R2, KREM); serit([cember(A-.4, RG), cember(A+.02, RG)], KREM); o = lathe('kapak', [(.0001, .05, 0), (.56, .03, .6), (.60, 0, 1)], 32, [BEYAZ]); o.matrix_world = Matrix.Translation((A-.34, 0, 0)) @ Matrix.Rotation(pi/2, 4, 'Y')
serit([cember(A-.02, RG), cember(A+.05, RG-.02), cember(A+.10, RG+.02), cember(A+.10, RG+.15), cember(A+.02, RG+.19)], BEYAZ); o = torus('cark', .17, .014, 24, 8, [KIR]); o.matrix_world = Matrix.Translation((A-.24, 0, 0)) @ Matrix.Rotation(pi/2, 4, 'Y')
k((0, 0, zb+.05), (5.2, 1.9, .05), KOYU, pah=.01); [k((A+.30+i*.40, 0, zb+.082), (.36, 1.76, .018), ALU, pah=.006) for i in range(13)]
for s in (-1, 1): k((0, s*.95, H2/2-.075), (4.4, .16, .03), ISIK, pah=0); k((0, s*.95, H2/2-.045), (4.5, .24, .05), ALU, pah=.012)
for y, m_ in ((-.30, ALU), (.34, TUR)): boru((A+.05, y, H2/2-.12), (B-.05, y, H2/2-.12), .020, m_)
# ---- 1) direnç aleti: iki vakum silindiri, kaldıraç kolları, bar, taban plakası (merkez x -.9, y -1.35)
ax, ay = -.9, -1.30
k((ax, ay, zf+.05), (1.30, .95, .06), ALU, pah=.015); k((ax, ay+.05, zf+.085), (.95, .62, .012), KOYU, pah=.004)
for s in (-1, 1):
    boru((ax+s*.56, ay-.38, zf+.06), (ax+s*.56, ay-.38, zf+1.95), .045, BEYAZ, 16); o = lathe('sil%d' % s, [(.0001, .74, 0), (.085, .74, .1), (.095, .70, .2), (.095, .04, .8), (.085, 0, .9), (.0001, 0, 1)], 28, [ALU]); o.matrix_world = Matrix.Translation((ax+s*.36, ay-.38, zf+.10))
    boru((ax+s*.36, ay-.38, zf+.80), (ax+s*.36, ay-.38, zf+1.06), .018, ALU); boru((ax+s*.56, ay-.38, zf+1.10), (ax+s*.52, ay+.12, zf+1.42), .026, MAVI, 12); kure((ax+s*.56, ay-.38, zf+1.10), .05, KOYU); [torus('sb%d%d' % (s, i), .097, .006, 24, 6, [KOYU]) for i in ()]
k((ax, ay-.38, zf+1.95), (1.24, .09, .09), BEYAZ, pah=.02)
_o = set(bpy.context.scene.objects); boru((ax-.78, ay+.12, zf+1.42), (ax+.78, ay+.12, zf+1.42), .016, ALU, 14); [boru((ax+s*.30-.09, ay+.12, zf+1.42), (ax+s*.30+.09, ay+.12, zf+1.42), .024, KOYU, 14) for s in (-1, 1)]; [k((ax+s*.13, ay+.06, zf+1.40), (.13, .17, .07), KUMAS, pah=.03, seg=3) for s in (-1, 1)]
BAR = [o for o in bpy.context.scene.objects if o not in _o]   # oyunda bar kaldıranla birlikte iner, kalkar
def yuk(M): ekran(M @ T(0, .05), .22, .11); [salter(M @ T(-.09+i*.06, -.08)) for i in range(4)]
pano((ax+.95, ay-.33, .12), .36, .30, (pi/2, 0, pi), yuk)
# ---- 2) koşu bandı: titreşim yalıtkanlı kasa, bant, koşum kayışları, ön pano (merkez x 1.55)
bx = 1.45; k((bx, 0, zf+.07), (1.75, .95, .12), BEYAZ, pah=.025, seg=2); k((bx, 0, zf+.135), (1.55, .56, .014), KOYU, pah=.004); [k((bx-.74+i*.0775, 0, zf+.143), (.006, .55, .003), ALU, pah=0) for i in range(20)]
for s in (-1, 1): [o_ for o_ in [torus('yay%d%d' % (s, i), .045, .009, 16, 6, [ALU]) for i in range(3)] if setattr(o_, 'matrix_world', Matrix.Translation((bx-.55, s*.44, zf+.02)) @ Matrix.Rotation(pi/2, 4, 'X'))]; tutamak((bx+.05, s*.55, zf+1.0), (bx+.75, s*.55, zf+1.0), (0, 0, 1)); [boru((bx+x_, s*.55, zf+.12), (bx+x_, s*.55, zf+1.0), .018, ALU) for x_ in (.05, .75)]; boru((bx-.05, s*.40, zf+.15), (bx-.05, s*.23, zf+.86), .008, TUR, 6); k((bx-.05, s*.40, zf+.16), (.06, .05, .05), ALU, pah=.008)
k((bx-.05, 0, zf+.93), (.16, .50, .12), KUMAS, pah=.035, seg=3); [k((bx-.05, s*.16, zf+1.16), (.05, .06, .42), KUMAS, pah=.018) for s in (-1, 1)]; k((bx+.03, 0, zf+.93), (.02, .08, .07), ALU, pah=.006)
def hiz(M): ekran(M @ T(0, .06), .30, .15); gosterge(M @ T(-.22, .05), .055, .7); gosterge(M @ T(.22, .05), .055, -.5); [salter(M @ T(-.10+i*.05, -.10)) for i in range(5)]
pano((B-.42, 0, .22), .62, .36, (pi/2-.25, 0, -pi/2), hiz); boru((B-.38, 0, .05), (B-.38, 0, zf), .030, ALU)
# ---- 3) bisiklet: selesiz; göğüs yastığı, kolluk, pedal kutusu (merkez x -.7, y +1.25)
cx, cy = -.55, 1.18; k((cx, cy+.10, zf+.05), (.90, .55, .06), ALU, pah=.015); k((cx, cy, zf+.38), (.42, .26, .40), BEYAZ, pah=.05, seg=3); o = lathe('volan', [(.0001, .05, 0), (.19, .045, .4), (.21, 0, .5), (.19, -.045, .6), (.0001, -.05, 1)], 36, [KOYU]); o.matrix_world = Matrix.Translation((cx, cy-.02, zf+.42)) @ Matrix.Rotation(pi/2, 4, 'X')
_o = set(bpy.context.scene.objects)
for s, a in ((-1, .6), (1, .6+pi)):
    p0 = Vector((cx, cy+s*.16, zf+.42)); p1 = p0+Vector((.17*C(a), 0, .17*S(a))); boru(p0, p1, .016, ALU); k(tuple(p1+Vector((0, s*.06, 0))), (.13, .10, .03), KOYU, pah=.008); k(tuple(p1+Vector((0, s*.06, .035))), (.05, .11, .012), KIR, pah=.004)
KRANK = [o for o in bpy.context.scene.objects if o not in _o]   # pedal kolu volan ekseninde döner
boru((cx-.36, cy+.12, zf+.06), (cx-.30, cy+.12, zf+.98), .032, ALU, 14); k((cx-.26, cy, zf+.98), (.10, .34, .20), KUMAS, pah=.04, seg=3); boru((cx+.34, cy+.12, zf+.06), (cx+.40, cy+.12, zf+1.06), .032, ALU, 14); boru((cx+.40, cy-.20, zf+1.06), (cx+.40, cy+.24, zf+1.06), .016, MAVI, 12)
def nabiz(M): ekran(M @ T(0, .03), .20, .12); [salter(M @ T(-.05+i*.05, -.09)) for i in range(3)]
pano((cx+.62, cy+.10, .18), .32, .28, (pi/2-.3, 0, -pi/2), nabiz); boru((cx+.66, cy+.12, .04), (cx+.44, cy+.12, zf+.60), .018, ALU)
# ---- duvarlar: havlu askısı, su torbası, program panosu, hava üfleci (terin ve ısının gitmesi için), dolaplar
yb = -W2/2+.10
k((.75, yb-.01, .42), (.86, .03, .58), AHSAP, pah=.008); random.seed(11)
for i in range(7): w, h = random.choice(((.13, .10), (.10, .13), (.15, .21), (.18, .12))); o = k((0, 0, 0), (w, .003, h), random.choice((KREM, BEYAZ, 'IV_Foto', TUR)), pah=0); o.matrix_world = Matrix.Translation((.75+random.uniform(-.32, .32), yb+.012+i*.0022, .42+random.uniform(-.18, .18))) @ Matrix.Rotation(random.uniform(-.08, .08), 4, 'Y')
dolap((1.0, -W2/2+.24, -.55), (.86, .40, .50), 1, 2); dolap((1.9, -W2/2+.24, -.55), (.80, .40, .50), 1, 4, KREM)
for i in range(3): dolap((.95+i*.62, W2/2-.24, -.55), (.58, .40, .50), -1, i, BEYAZ if i % 2 else KREM)
for i, m_ in enumerate((BEYAZ, TUR, MAVI)): x = 1.05+i*.34; boru((x-.13, W2/2-.12, .46), (x+.13, W2/2-.12, .46), .010, ALU, 8); k((x, W2/2-.115, .22), (.22, .035, .50), KUMAS if i == 0 else m_, pah=.014, seg=3)
o = lathe('su', [(.0001, .16, 0), (.015, .16, .1), (.02, .13, .2), (.05, .10, .4), (.055, .01, .9), (.0001, 0, 1)], 16, [MAVI]); o.matrix_world = Matrix.Translation((ax+.95, ay-.30, -.22))
k((-1.9, W2/2-.10, .55), (.55, .06, .40), ALU, pah=.015); [k((-1.9, W2/2-.135, .40+i*.05), (.46, .02, .012), KOYU, pah=.002) for i in range(7)]
tutamak((A+.35, -W2/2+.10, .78), (A+1.5, -W2/2+.10, .78), (0, 1, 0)); tutamak((A+.5, .02, H2/2-.10), (B-.9, .02, H2/2-.10), (0, 0, -1)); tutamak((.7, W2/2-.10, .80), (2.3, W2/2-.10, .80), (0, -1, 0))
TUM = list(bpy.context.scene.objects); print('parça', len(TUM), 'üçgen', sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in TUM))
if ON:
    RENK = {KREM: (.74, .69, .58), BEYAZ: (.80, .79, .75), ALU: (.50, .50, .49), KOYU: (.030, .030, .032), MAVI: (.035, .10, .26), KUMAS: (.20, .17, .12), EKR: (.01, .05, .02), KIR: (.42, .025, .018), AHSAP: (.33, .17, .075), TUR: (.62, .20, .035), 'IV_Foto': (.16, .16, .17), 'IV_Yaprak': (.07, .20, .05), CAM: (.01, .012, .02)}
    SC = bpy.context.scene; SC.render.engine = 'CYCLES'; SC.cycles.device = 'CPU'; w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    for m in bpy.data.materials:
        m.use_nodes = True; N = m.node_tree; N.nodes.clear(); o = N.nodes.new('ShaderNodeOutputMaterial')
        if m.name in (ISIK, SICAK): b = N.nodes.new('ShaderNodeEmission'); b.inputs[0].default_value = (1., .93, .82, 1) if m.name == ISIK else (1., .62, .30, 1); b.inputs[1].default_value = 5. if m.name == ISIK else 60.
        else:
            b = N.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*RENK.get(m.name, (.5, .5, .5)), 1); b.inputs['Metallic'].default_value = .8 if m.name == ALU else 0; b.inputs['Roughness'].default_value = {ALU: .36, CAM: .06, EKR: .2, KREM: .55, BEYAZ: .42, AHSAP: .38}.get(m.name, .6)
            if m.name == EKR: b.inputs['Emission Color'].default_value = (.15, .9, .35, 1); b.inputs['Emission Strength'].default_value = .25
        N.links.new(b.outputs[0], o.inputs[0])
    SC.cycles.samples = 40; SC.cycles.use_denoising = True; SC.render.resolution_x, SC.render.resolution_y = 1280, 720; SC.view_settings.view_transform = 'AgX'; SC.view_settings.exposure = .4
    for ad, p, h, f in (('a', (-2.3, .3, .45), (1.8, -.1, -.35), 84), ('b', (2.0, .9, .5), (-1.4, -.9, -.35), 80), ('c', (-.2, -.7, .45), (-.4, 1.6, -.4), 80), ('d', (.35, 0, .42), (2.6, 0, .10), 80)):
        c = bpy.data.cameras.new(ad); c.lens_unit = 'FOV'; c.angle = math.radians(f); c.clip_start = .02; o = bpy.data.objects.new(ad, c); bpy.context.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(h)-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); SC.camera = o; SC.render.filepath = '/tmp/gy_'+ad+'.png'; bpy.ops.render.render(write_still=True)

# ================================================================ pişirme ve dışa aktarma (onizle yoksa): kabuk ışık haritası, küçük eşya köşe başına (UV1 = karekök ışık, sıcaklık)
if not ON:   # PISIR
    import time, json, numpy as np, bmesh, cv2
    BOY, UST = 1024, 4.0; SC = bpy.context.scene; SC.render.engine = 'CYCLES'; SC.cycles.device = 'CPU'
    RENK = {KREM: (.74, .69, .58), BEYAZ: (.80, .79, .75), ALU: (.42, .42, .41), KOYU: (.030, .030, .032), MAVI: (.035, .10, .26), KUMAS: (.20, .17, .12), EKR: (.02, .05, .03), KIR: (.42, .025, .018), AHSAP: (.33, .17, .075), TUR: (.62, .20, .035), 'IV_Foto': (.16, .16, .17), 'IV_Yaprak': (.07, .20, .05), CAM: (.01, .012, .02)}
    w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    for m in bpy.data.materials:
        m.use_nodes = True; N = m.node_tree; N.nodes.clear(); o = N.nodes.new('ShaderNodeOutputMaterial')
        if m.name in (ISIK, SICAK): b = N.nodes.new('ShaderNodeEmission'); b.inputs[0].default_value = (1., .93, .82, 1) if m.name == ISIK else (1., .62, .30, 1); b.inputs[1].default_value = 40. if m.name == ISIK else 420.
        else: b = N.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value = (*RENK.get(m.name, (.5, .5, .5)), 1)
        N.links.new(b.outputs[0], o.inputs[0])
    def ad0(o): return o.data.materials[0].name if o.data.materials else ''
    CAMLAR = [o for o in TUM if ad0(o) == CAM]; KAL = [o for o in TUM if o not in CAMLAR]
    BUYUK = [o for o in KAL if max((p.area*o.matrix_world.to_scale()[0]**2 for p in o.data.polygons), default=0) > .02]; BUYUK = [o for o in BUYUK if o not in BAR+KRANK]; KUCUK = [o for o in KAL if o not in BUYUK]
    for o in KUCUK: o.data.attributes.new('par', 'INT', 'FACE').data.foreach_set('value', np.full(len(o.data.polygons), 1 if o in BAR else 2 if o in KRANK else 0, dtype=np.int32))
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
                c = M @ f.calc_center_median(); ic = Vector(o['ic']) if 'ic' in o else Vector((max(-2.1, min(2.1, c.x)), 0, 0)); q += (M.to_3x3() @ f.normal).normalized().dot((ic-c).normalized())*f.calc_area()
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
    [yonlendir(o) for o in KAL]
    kb = birles(BUYUK, 'SM_GY_Kabuk'); es = birles(KUCUK, 'SM_GY_Esya'); cm = None
    assert 'par' in es.data.attributes; print('kabuk', len(kb.data.polygons), 'eşya', len(es.data.vertices)); os.makedirs(OUT+'/Spor/Dokular', exist_ok=True); os.makedirs(OUT+'/Spor/Modeller', exist_ok=True)
    [o.select_set(False) for o in bpy.context.selected_objects]; kb.select_set(True); bpy.context.view_layer.objects.active = kb
    l1 = kb.data.uv_layers.new(name='UV1'); kb.data.uv_layers.active = l1; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.05, island_margin=3/BOY, area_weight=.4, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=3/BOY, rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
    im = bpy.data.images.new('isik', BOY, BOY, float_buffer=True, alpha=False)
    for m in kb.data.materials: n_ = m.node_tree.nodes.new('ShaderNodeTexImage'); n_.image = im; m.node_tree.nodes.active = n_
    SC.cycles.samples = int(os.environ.get('IV_ORNEK', 40)); SC.cycles.use_denoising = False; SC.cycles.max_bounces = 8; SC.cycles.diffuse_bounces = 8; SC.cycles.sample_clamp_indirect = 4
    bk = SC.render.bake; bk.use_pass_direct = True; bk.use_pass_indirect = True; bk.use_pass_color = False; bk.margin = 6; bk.margin_type = 'EXTEND'
    t0 = time.time(); bpy.ops.object.bake(type='DIFFUSE'); print('kabuk pişti %.0f sn' % (time.time()-t0), flush=True)
    A = np.array(im.pixels[:], dtype=np.float32).reshape(BOY, BOY, -1)[..., :3]; exec(open(os.path.join(BURA, 'a9_ln_suz.py'), encoding='utf-8').read()); np.save('/tmp/gy_ham.npy', A)
    # Gürültü: Open Image Denoise (Apache 2.0; pip install oidn tbb, LD_LIBRARY_PATH=libtbb'nin klasörü). LDR kip 1'de keser: karekök uzayda verilir.
    # Önce boş doku kareleri en yakın pişmiş komşuyla dolar (12 kare): ada kenarında siyah çizgi kalmaz.
    import oidn
    from scipy.ndimage import distance_transform_edt as uzak_
    d_, i_ = uzak_(A.sum(2) <= 1e-4, return_indices=True); A = np.where((d_ <= 12)[..., None], A[i_[0], i_[1]], 0).astype(np.float32)
    G1 = np.ascontiguousarray(np.sqrt(np.clip(A, 0, 8)/8).astype(np.float32)); G2 = np.zeros_like(G1); dv = oidn.NewDevice(); oidn.CommitDevice(dv); fl = oidn.NewFilter(dv, 'RT')
    oidn.SetSharedFilterImage(fl, 'color', G1, oidn.FORMAT_FLOAT3, BOY, BOY); oidn.SetSharedFilterImage(fl, 'output', G2, oidn.FORMAT_FLOAT3, BOY, BOY); oidn.CommitFilter(fl); oidn.ExecuteFilter(fl); A = np.where(A.sum(2, keepdims=True) > 1e-5, G2*G2*8, A).astype(np.float32); suz(A, UST, OUT+'/Spor/Dokular/T_GY_Isik.png'); print('ışık ort %.2f, %%99 %.2f' % (A[A.sum(2) > 0].mean(), np.percentile(A, 99)))
    ca = es.data.color_attributes.new('isik', 'FLOAT_COLOR', 'POINT'); es.data.color_attributes.active_color = ca; bk.target = 'VERTEX_COLORS'; SC.cycles.samples = int(os.environ.get('IV_ORNEK', 40))*6
    [o.select_set(False) for o in bpy.context.selected_objects]; es.select_set(True); bpy.context.view_layer.objects.active = es; t0 = time.time(); bpy.ops.object.bake(type='DIFFUSE'); print('eşya pişti %.0f sn' % (time.time()-t0), flush=True)
    q = np.zeros(len(es.data.vertices)*4, dtype=np.float32); ca.data.foreach_get('color', q); q = q.reshape(-1, 4)[:, :3]; L_ = q @ np.array([.3, .59, .11]); sic = np.clip(q[:, 0]/np.maximum(q[:, 2], 1e-4)-1, 0, 2)/2; E1 = np.clip(np.sqrt(L_/UST), 0, 1)
    l1 = es.data.uv_layers.new(name='UV1'); vi = np.zeros(len(es.data.loops), dtype=np.int32); es.data.loops.foreach_get('vertex_index', vi); l1.data.foreach_set('uv', np.stack([E1[vi], sic[vi]], 1).astype(np.float32).ravel()); es.data.color_attributes.remove(ca)
    # eşya malzemeleri ayrı adla: ışığı dokudan değil köşeden okur
    for i, m in enumerate(es.data.materials): y = m.copy(); y.name = m.name.split('.')[0]+'E'; es.data.materials[i] = y
    # hareketli parçalar pişmiş ışıklarıyla ayrılır
    L3 = [kb]
    for n_, ad_ in ((0, 'SM_GY_Esya'), (1, 'SM_GY_Bar'), (2, 'SM_GY_Krank')):
        y = es.copy(); y.data = es.data.copy(); bpy.context.scene.collection.objects.link(y); b = bmesh.new(); b.from_mesh(y.data); lay = b.faces.layers.int['par']
        bmesh.ops.delete(b, geom=[f for f in b.faces if f[lay] != n_], context='FACES'); b.to_mesh(y.data); b.free(); y.name = ad_+'_'; L3.append(y)
    es.name = 'SM_GY_Hepsi'
    for y in L3[1:]: y.name = y.name[:-1]
    for o in L3:
        o.hide_render = False; o.data.uv_layers.active_index = 0; [x.select_set(False) for x in bpy.context.selected_objects]; o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=OUT+'/Spor/Modeller/'+o.name+'.fbx', use_selection=True, mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False); print(o.name, sum(len(p.vertices)-2 for p in o.data.polygons), [m.name for m in o.data.materials])
    bpy.ops.wm.save_as_mainfile(filepath='/tmp/gy.blend')
