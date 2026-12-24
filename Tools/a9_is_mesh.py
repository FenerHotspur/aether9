# Meridian Istasyonu modelleri: dış gövde, iç mekân bölümleri, kapaklar, paneller, kasalar. Tamamı bu projede üretildi (bpy).
#   python3 Tools/a9_is_mesh.py Kaynak_Varliklar/Station
# Metre. Merkez = düğüm. +X yanaşma kapısı, -X komuta ve yaşam, +Y yakıt, -Y kargo, +Z atölye, -Z Dünya kubbesi. Her bölüm +X yönünde kurulur, sonra döndürülür.
import sys, math, os, json, random
OUT = os.path.abspath(sys.argv[1]); BURA = os.path.dirname(os.path.abspath(__file__)); os.makedirs(OUT + '/Modeller', exist_ok=True)
sys.argv = [sys.argv[0], OUT + '/Modeller/', '-']
import bpy
from mathutils import Matrix, Vector
exec(open(os.path.join(BURA, 'a9_er_mesh_uret.py'), encoding='utf-8').read().split('# ---- Komuta modulu')[0])
C, S = math.cos, math.sin; random.seed(400)
PANO = json.load(open(OUT + '/Dokular/pano.json')); TOPLAM = {}
R0, RD = 2.10, 2.28   # iç duvar ve dış gövde yarıçapı
_yaz = yaz
def yaz(ad): _yaz(ad); TOPLAM[ad] = len(bpy.context.object.data.polygons)
def mat_(n): return bpy.data.materials.get(n) or bpy.data.materials.new(n)
def k(c, s, m, rot=(0, 0, 0), pah=.012, pano=None, yuz=None):
    """kutu: merkez, ölçü, malzeme; UV metre. pano: yuz ('+y' vb) yüzünde atlas hücresi."""
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.data.transform(Matrix.Diagonal((*s, 1)))
    if pah and min(s) > pah*2.5:
        b = o.modifiers.new('b', 'BEVEL'); b.width = pah; b.segments = 1; bpy.ops.object.modifier_apply(modifier='b')
    me = o.data; me.materials.append(mat_(m)); uv = me.uv_layers.active.data if me.uv_layers else me.uv_layers.new(name='UV0').data
    for p in me.polygons:
        p.use_smooth = False; n = p.normal; a = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices: v = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = ((v.y, v.z) if a == 0 else (v.x, v.z) if a == 1 else (v.x, v.y))
    if me.uv_layers: me.uv_layers[0].name = 'UV0'
    o.matrix_world = Matrix.Translation(c) @ __import__('mathutils').Euler(rot).to_matrix().to_4x4(); return o
def levha(c, w, h, ad, rot, kal=.03):
    """atlas hücresi kaplı pano: yerel +Y'ye bakar, genişlik X, yükseklik Z. Arkası koyu kutu."""
    i, g = PANO[ad]; u0, v1 = (i % 8)/8, 1-(i//8)/8; e = .0012; M = Matrix.Translation(c) @ __import__('mathutils').Euler(rot).to_matrix().to_4x4()
    V = [M @ Vector(p) for p in ((w/2, kal/2+.001, -h/2), (-w/2, kal/2+.001, -h/2), (-w/2, kal/2+.001, h/2), (w/2, kal/2+.001, h/2))]
    mesh('pano%d' % random.randrange(9**9), [tuple(v) for v in V], [(0, 1, 2, 3)], [[(u0+e, v1-1/8+e), (u0+g/8-e, v1-1/8+e), (u0+g/8-e, v1-e), (u0+e, v1-e)]], 0, ['IS_Pano'], smooth=False)
    o = k((0, 0, 0), (w+.015, kal, h+.015), 'IS_Koyu', pah=.006); o.matrix_world = M
def boru(p, q, r, m, n=10):
    p, q = Vector(p), Vector(q); d = q-p; L = d.length; bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=L, location=(p+q)/2); o = bpy.context.object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.data.materials.append(mat_(m))
    for f in o.data.polygons: f.use_smooth = len(f.vertices) == 4
    return o
def yol(P, r, m, n=8): [boru(a, b, r, m, n) for a, b in zip(P, P[1:])]; [kure(a, r*1.02, m, 8) for a in P[1:-1]]
def kure(c, r, m, n=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=n, ring_count=max(6, n*5//8), radius=r, location=c); o = bpy.context.object; o.data.materials.append(mat_(m)); [setattr(f, 'use_smooth', True) for f in o.data.polygons]; return o
def donx(o, c=(0, 0, 0)): o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(pi/2, 4, 'Y') @ o.matrix_world; return o   # Z ekseni -> X
def cark(M, R, r=None, kol=5, mil=.10):
    """el çarkı: parmak boğumlu çember, içe çökük beş dökme kol, göbek, somun, mil. Yerel Z dışa bakar. UV.x = aşınma payı (elin tuttuğu yer 1)."""
    r = r or R*.105; n, m = 72, 10; V, F, U = [], [], []
    def ekle(P, sy, sm, kapali, w):
        b = len(V); V.extend(tuple(M @ Vector(q)) for q in P)
        for i in range(sy if kapali else sy-1):
            for j in range(sm): a, e = i, (i+1) % sy; F.append((b+a*sm+j, b+e*sm+j, b+e*sm+(j+1) % sm, b+a*sm+(j+1) % sm)); U.append([(w(q), .5) for q in (a, e, e, a)])
    P = []
    for i in range(n):
        a = 2*pi*i/n; q = C(a*kol*2); rr = r*(1+.16*q); RR = R*(1+.022*q)
        P += [((RR+rr*C(2*pi*j/m))*C(a), (RR+rr*C(2*pi*j/m))*S(a), rr*.86*S(2*pi*j/m)) for j in range(m)]
    ekle(P, n, m, True, lambda i: .72+.28*C(2*pi*i/n*kol*2))
    for h in range(kol):   # kol: çemberden göbeğe incelip içe çöker, kesiti yassı
        a = 2*pi*(h+.25)/kol; P = []; sy = 9
        for i in range(sy):
            t = i/(sy-1); x = R*(1-t*.80); d = -R*.30*S(t*pi/2)**1.6; g = r*(.86+.55*t**2+.5*(1-t)**6); kl = r*(.42+.22*t)
            P += [(x*C(a)-g*C(2*pi*j/8)*S(a), x*S(a)+g*C(2*pi*j/8)*C(a), d+kl*S(2*pi*j/8)) for j in range(8)]
        ekle(P, sy, 8, False, lambda i: .30+.25*(1-i/8))
    def tor(pr, w, sm=24):
        P = [(max(q, 1e-4)*C(2*pi*j/sm), max(q, 1e-4)*S(2*pi*j/sm), z) for q, z in pr for j in range(sm)]; ekle(P, len(pr), sm, False, lambda i: w)
    z0 = -R*.30; tor([(1e-4, z0+r*1.1), (R*.17, z0+r*1.1), (R*.21, z0+r*.7), (R*.24, z0-r*.2), (R*.23, z0-r*1.1), (R*.16, z0-r*1.5), (1e-4, z0-r*1.5)], .45)
    mesh('cark%d' % random.randrange(9**9), V, F, U, 0, ['IS_Vana'])
    o = boru((0, 0, z0+r*.9), (0, 0, z0+r*2.0), R*.115, 'IS_Alu', 6); o.matrix_world = M @ o.matrix_world
    o = boru((0, 0, z0+r*1.8), (0, 0, z0+r*2.7), R*.060, 'IS_Alu', 12); o.matrix_world = M @ o.matrix_world
    o = boru((0, 0, z0-r*1.2), (0, 0, z0-mil), R*.090, 'IS_Alu', 14); o.matrix_world = M @ o.matrix_world
def yonlu(c, d): return Matrix.Translation(c) @ Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()
def halka(x, R, r, m, n=40, c=(0, 0)): o = torus('h%d' % random.randrange(9**9), R, r, n, 8, [m]); return donx(o, (x, c[0], c[1]))
def disk(prof, n, m, c=(0, 0, 0)): return donx(lathe('l%d' % random.randrange(9**9), [(r, x, 0) for r, x in prof], n, [m]), c)
def tup(r, x0, x1, m, delik=(), nseg=48, dx=.25, ice=True, r2=None):
    """X eksenli boru duvarı; delik = [(açı, x, yarıçap)] : pencere yerleri kesilir. UV metre."""
    nx = max(1, round((x1-x0)/dx)); V = []; F = []; U = []; r2 = r2 or r
    for j in range(nx+1):
        x = x0+(x1-x0)*j/nx; rr = r+(r2-r)*j/nx
        for i in range(nseg): a = 2*pi*i/nseg; V.append((x, rr*C(a), rr*S(a)))
    for j in range(nx):
        xm = x0+(x1-x0)*(j+.5)/nx
        for i in range(nseg):
            a = 2*pi*(i+.5)/nseg
            if any(max(abs(((a-q[0]+pi) % (2*pi))-pi)*r, abs(xm-q[1])) < q[2] for q in delik): continue
            i2 = (i+1) % nseg; f = (j*nseg+i, (j+1)*nseg+i, (j+1)*nseg+i2, j*nseg+i2); u = [(x0+(x1-x0)*jj/nx, r*2*pi*ii/nseg) for jj, ii in ((j, i), (j+1, i), (j+1, i+1), (j, i+1))]
            F.append(f if ice else f[::-1]); U.append(u if ice else u[::-1])
    return mesh('t%d' % random.randrange(9**9), V, F, U, 0, [m])
def alin(x, r0, r1, m, nseg=48, yon=1, kare=None):
    """X'e dik halka yüz (kapı boşluğu r0). kare=(y, z): boşluk köşeleri yuvarlatılmış dikdörtgen."""
    V = []; F = []; U = []
    for i in range(nseg):
        a = 2*pi*i/nseg; c, s = C(a), S(a)
        if kare: e = .28; p = (kare[0]*math.copysign(abs(c)**e, c), kare[1]*math.copysign(abs(s)**e, s))
        else: p = (r0*c, r0*s)
        V += [(x, *p), (x, r1*c, r1*s)]
    for i in range(nseg): i2 = (i+1) % nseg; f = (i*2, i*2+1, i2*2+1, i2*2); f = f if yon > 0 else f[::-1]; F.append(f); U.append([(V[q][1], V[q][2]) for q in f])
    return mesh('a%d' % random.randrange(9**9), V, F, U, 0, [m], smooth=False)
def pencere(a, x, r=.30, r_ic=R0, r_dis=RD, cam=True):
    """yuvarlak pencere: iç ve dış plaka, tünel, conta, cam"""
    M = Matrix.Rotation(a, 4, 'X') @ Matrix.Translation((x, 0, 0)); g = r+.22; n = 48
    def koy(o): o.matrix_world = M @ o.matrix_world
    for ry, m, yon in ((r_ic-.02, 'IS_Alu', -1), (r_dis+.03, 'IS_Dis', 1)):
        V = []; F = []
        for i in range(n):
            b = 2*pi*i/n; c, s = C(b), S(b); q = g/max(abs(c), abs(s)); V += [(r*c, ry, r*s), (q*c, ry - (q*s)**2/(2*ry)*.9, q*s)]
        for i in range(n): i2 = (i+1) % n; f = (i*2, i*2+1, i2*2+1, i2*2); F.append(f if yon < 0 else f[::-1])
        koy(mesh('pl%d' % random.randrange(9**9), V, F, [[(V[q][0], V[q][2]) for q in f] for f in F], 0, [m], smooth=False))
    V = []; F = []
    for i in range(n): b = 2*pi*i/n; V += [(r*C(b), r_ic-.02, r*S(b)), (r*C(b), r_dis+.03, r*S(b))]
    koy(mesh('tn%d' % random.randrange(9**9), V, [(i*2, (i+1) % n*2, (i+1) % n*2+1, i*2+1) for i in range(n)], [[(0, 0), (1, 0), (1, 1), (0, 1)]]*n, 0, ['IS_Koyu']))
    for ry, q, m in ((r_ic-.03, .030, 'IS_Alu'), (r_ic+.05, .016, 'IS_Kaucuk')):
        o = torus('hk%d' % random.randrange(9**9), r+(.012 if m == 'IS_Alu' else -.012), q, n, 8, [m]); o.matrix_world = Matrix.Translation((0, ry, 0)) @ Matrix.Rotation(pi/2, 4, 'X'); koy(o)
    for i in range(10): b = 2*pi*i/10; o = kure(((r+.065)*C(b), r_ic-.03, (r+.065)*S(b)), .012, 'IS_Alu', 8); koy(o)
    if cam: V = [(r*C(2*pi*i/n), r_ic+.09, r*S(2*pi*i/n)) for i in range(n)]; koy(mesh('cam%d' % random.randrange(9**9), V, [tuple(range(n))], [[(v[0], v[2]) for v in V]], 0, ['IS_Cam'], smooth=False))
def tutamak(p, q, yonu, r=.016):
    p, q, y = Vector(p), Vector(q), Vector(yonu)*.075; d = (q-p).normalized()*.05; yol([p, p+y+d*.3, q+y-d*.3, q], r, 'IS_Sari'); [k(tuple(a), (.07, .07, .012) if abs(yonu[2]) > .5 else (.07, .012, .07), 'IS_Alu', pah=.003) for a in (p, q)]
def lamba(x, y, z, L=.9, rot=(0, 0, 0)): k((x, y, z+.03), (L+.08, .24, .05), 'IS_Alu', rot); k((x, y, z), (L, .17, .03), 'IS_Isik', rot, pah=.008)
def doseme(x0, x1, z, yar, m, ust, adim=.62):
    n = max(1, round((x1-x0)/adim)); w = (x1-x0)/n
    for i in range(n):
        for s in (-1, 1): k((x0+(i+.5)*w, s*yar/2, z), (w-.012, yar-.012, .05), m, pah=.008)
    [boru((x0, s*yar, z+ust*.02), (x1, s*yar, z+ust*.02), .018, 'IS_Alu', 8) for s in (-1, 1)]
def dolap(x0, x1, s, desen, z0=-1.18, z1=1.18, y=1.22, kat=3, bos=()):
    """yan duvar dolap sırası: s = ±1 yan. desen: atlas adları sırayla."""
    n = max(1, round((x1-x0)/.62)); w = (x1-x0)/n; h = (z1-z0)/kat; q = 0
    k(((x0+x1)/2, s*(y+.30), (z0+z1)/2), (x1-x0, .50, z1-z0), 'IS_Beyaz', pah=0)
    for j in range(kat):
        for i in range(n):
            if (i, j) in bos: continue
            levha((x0+(i+.5)*w, s*(y+.03), z0+(j+.5)*h), w-.03, h-.03, desen[q % len(desen)], (0, 0, pi if s > 0 else 0)); q += 1
    for i in range(n+1): k((x0+i*w, s*(y+.035), (z0+z1)/2), (.022, .06, z1-z0), 'IS_Alu', pah=.004)
def kablo(x0, x1, y, z, m='IS_Koyu', n=3):
    for i in range(n):
        P = [(x0+(x1-x0)*t/6, y+i*.035+.012*S(t*2.1+i), z+.02*S(t*1.7+i*2)) for t in range(7)]; yol(P, .011, m if i else 'IS_Turuncu', 6)
    for t in range(1, 6): k((x0+(x1-x0)*t/6, y+(n-1)*.0175, z), (.03, n*.035+.04, .055), 'IS_Alu', pah=.004)
def gecit(x, L=.45, yy=.48, zz=.60):
    """bölümler arası geçit: iki alın, tünel, conta, tutamak"""
    V = []; n = 48
    for i in range(n): a = 2*pi*i/n; e = .28; c, s = C(a), S(a); p = (yy*math.copysign(abs(c)**e, c), zz*math.copysign(abs(s)**e, s)); V += [(x-L/2, *p), (x+L/2, *p)]
    mesh('gt%d' % random.randrange(9**9), V, [(i*2, i*2+1, (i+1) % n*2+1, (i+1) % n*2) for i in range(n)], [[(0, i/8), (L, i/8), (L, (i+1)/8), (0, (i+1)/8)] for i in range(n)], 0, ['IS_Alu'])
    for sx in (-1, 1):
        P = [Vector((x+sx*L/2, v[1], v[2])) for v in V[::2]]; [boru(a, b, .022, 'IS_Kaucuk', 6) for a, b in zip(P, P[1:]+P[:1])]
        [tutamak((x+sx*(L/2+.005), s*(yy+.10), -.26), (x+sx*(L/2+.005), s*(yy+.10), .26), (sx, 0, 0)) for s in (-1, 1)]
def bolum(ad, yon):
    """kurulan bölümü yönüne döndürüp yazar"""
    M = {'+x': Matrix(), '-x': Matrix.Rotation(pi, 4, 'Z'), '+y': Matrix.Rotation(pi/2, 4, 'Z'), '-y': Matrix.Rotation(-pi/2, 4, 'Z'), '+z': Matrix.Rotation(-pi/2, 4, 'Y'), '-z': Matrix.Rotation(pi/2, 4, 'Y')}[yon]
    for o in bpy.context.scene.objects: o.matrix_world = M @ o.matrix_world
    yaz(ad)
def temizle(): yeni()
def giysi(x, y):
    """askıdaki uzay giysisi: tek parça yumuşak gövde (iskelet + kaplama), eklem halkaları, göğüs kutusu, sırt çantası, altın vizörlü başlık. Yüzü +Y"""
    N = [((0, 0, -.18), .150), ((0, 0, .06), .165), ((0, .01, .28), .175), ((0, .01, .43), .095)]; E = [(0, 1), (1, 2), (2, 3)]
    for s in (-1, 1):
        i = len(N); N += [((s*.19, 0, .33), .098), ((s*.285, .02, .10), .076), ((s*.300, .10, -.12), .066), ((s*.295, .165, -.27), .052)]; E += [(2, i), (i, i+1), (i+1, i+2), (i+2, i+3)]
        i = len(N); N += [((s*.105, .0, -.33), .115), ((s*.12, .035, -.60), .088), ((s*.125, .02, -.83), .080), ((s*.128, .035, -.955), .072), ((s*.130, .125, -.975), .058)]; E += [(0, i), (i, i+1), (i+1, i+2), (i+2, i+3), (i+3, i+4)]
    me = bpy.data.meshes.new('gy'); me.from_pydata([q for q, _ in N], E, []); o = bpy.data.objects.new('gy', me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; [q.select_set(False) for q in bpy.context.selected_objects]; o.select_set(True)
    m = o.modifiers.new('s', 'SKIN'); m.use_smooth_shade = True
    for v, (_, r) in zip(me.skin_vertices[0].data, N): v.radius = (r, r*.86)
    me.skin_vertices[0].data[0].use_root = True; m = o.modifiers.new('u', 'SUBSURF'); m.levels = 2; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = .55
    bpy.ops.object.modifier_apply(modifier='s'); bpy.ops.object.modifier_apply(modifier='u'); bpy.ops.object.modifier_apply(modifier='d'); me = o.data; me.materials.append(mat_('IS_Kumas')); me.materials.append(mat_('IS_Kaucuk')); uv = me.uv_layers.new(name='UV0').data
    for f in me.polygons:
        f.use_smooth = True; c = f.center
        if c.z < -.925 or (abs(c.x) > .22 and c.z < -.195 and c.y > .09): f.material_index = 1   # çizme tabanı ve eldiven
        for li in f.loop_indices: v = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = (v.x+v.y, v.z)
    o.location = (x, y, 0)
    def hal(c, yon, R, r, mm='IS_Alu'): o = torus('hg%d' % random.randrange(9**9), R, r, 22, 7, [mm]); o.matrix_world = Matrix.Translation((x+c[0], y+c[1], c[2])) @ Vector(yon).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    hal((0, .01, .445), (0, 0, 1), .135, .020)
    for s in (-1, 1):
        hal((s*.297, .135, -.20), (0, .40, -.9), .050, .010); [hal((s*(.283+.004*j), .018+.022*j, .125-.030*j), (0, .3, -1), .060, .008, 'IS_Kumas2') for j in range(4)]; [hal((s*.118, .032, -.545-.032*j), (0, 0, 1), .078, .009, 'IS_Kumas2') for j in range(4)]; hal((s*.126, .025, -.86), (0, 0, 1), .080, .010)
    kure((x, y+.01, .605), .170, 'IS_DisBeyaz' if 0 else 'IS_Beyaz', 28); V = []; F = []; nu, nv = 14, 10   # vizör: küre yaması, önde
    for j in range(nv+1):
        for i in range(nu+1): u = (i/nu-.5)*2.15; w = (j/nv-.5)*1.45; V.append((x+.179*S(u)*C(w), y+.012+.179*C(u)*C(w), .610+.179*S(w)))
    F = [(j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]; mesh('vz%d' % random.randrange(9**9), V, F, [[(0, 0)]*4]*len(F), 0, ['IS_Altin']); Kn = [j*(nu+1) for j in range(nv+1)]+[nv*(nu+1)+i for i in range(1, nu+1)]+[j*(nu+1)+nu for j in range(nv-1, -1, -1)]+[i for i in range(nu-1, 0, -1)]
    [boru(V[a], V[b], .0075, 'IS_Alu', 6) for a, b in zip(Kn, Kn[1:]+Kn[:1])]
    k((x, y+.165, .17), (.23, .075, .16), 'IS_Alu', pah=.015); k((x, y+.206, .205), (.19, .008, .05), 'IS_Koyu', pah=0); [boru((x+q*.045, y+.20, .13), (x+q*.045, y+.222, .13), .014, c_, 10) for q, c_ in ((-1.5, 'IS_Mavi'), (-.5, 'IS_Kirmizi'), (.5, 'IS_Mavi'), (1.5, 'IS_Kirmizi'))]
    for s, c_ in ((-1, 'IS_Koyu'), (1, 'IS_Koyu')): yol([(x+s*.10, y+.18, .11), (x+s*.20, y+.19, .02), (x+s*.235, y+.06, .06), (x+s*.20, y-.12, .16)], .014, c_, 8)
    k((x, y-.225, .13), (.44, .19, .66), 'IS_Beyaz', pah=.035); k((x, y-.215, -.24), (.40, .17, .06), 'IS_Alu', pah=.01); k((x, y-.33, .05), (.56, .04, 1.0), 'IS_Alu', pah=.012); [boru((x+s*.17, y-.31, .5), (x+s*.17, y-.31, 1.0 if 0 else .62), .012, 'IS_Alu') for s in (-1, 1)]
    k((x, y+.155, .315), (.10, .012, .045), 'IS_Turuncu', pah=0)
ZE = 1.25
def koridor(x0, x1, zemin='IS_Zemin', tav='IS_Beyaz', isik=True):
    doseme(x0, x1, -ZE-.03, 1.22, zemin, 1); doseme(x0, x1, ZE+.03, 1.22, tav, -1)
    if isik: n = max(1, round((x1-x0)/1.7)); [lamba(x0+(i+.5)*(x1-x0)/n, 0, ZE-.02) for i in range(n)]
# ================================================= düğüm: kare iç, altı geçit
temizle(); W = 1.75
for ax, yon in (((0, 0, 0), '+x'), ((0, 0, pi), '-x'), ((0, 0, pi/2), '+y'), ((0, 0, -pi/2), '-y'), ((0, -pi/2, 0), '+z'), ((0, pi/2, 0), '-z')):
    once = set(bpy.data.objects); M = __import__('mathutils').Euler(ax).to_matrix().to_4x4(); gz = 1.0
    V = []; F = []; n = 48
    for i in range(n): a = 2*pi*i/n; e = .28; c, s = C(a), S(a); q = W/max(abs(c), abs(s)); V += [(W, .48*math.copysign(abs(c)**e, c), .60*math.copysign(abs(s)**e, s)), (W, q*c, q*s)]
    F = [(i*2, (i+1) % n*2, (i+1) % n*2+1, i*2+1) for i in range(n)]; mesh('yz', V, F, [[(V[q][1], V[q][2]) for q in f] for f in F], 0, ['IS_Duvar'], smooth=False)
    ad = {'+x': 't_port', '-x': 't_komuta', '+y': 't_yakit', '-y': 't_kargo', '+z': 't_atolye', '-z': 't_kupola'}[yon]
    levha((W-.02, 1.10, .72), .52, .52, ad, (0, 0, pi/2)); [tutamak((W-.005, s*.62, -.3), (W-.005, s*.62, .3), (-1, 0, 0)) for s in (-1, 1)]
    levha((W-.02, -1.12, .74), .50, .50, {'+x': 'kilit', '-x': 'alarm', '+y': 'vana', '-y': 'izgara', '+z': 'sigorta', '-z': 'saat'}[yon], (0, 0, pi/2)); levha((W-.02, -1.12, -.80), .5, .62, 'izgara', (0, 0, pi/2)); levha((W-.02, 1.12, -.80), .5, .62, 'kapak2' if yon in ('+y', '-y') else 'kapak', (0, 0, pi/2))
    for s in (-1, 1): boru((W-.06, s*1.62, -1.6), (W-.06, s*1.62, 1.6), .05, 'IS_Alu', 10)
    for o in set(bpy.data.objects)-once: o.matrix_world = M @ o.matrix_world
[k((sx*1.60, sy*1.60, 0), (.16, .05, 1.5), 'IS_Isik', (0, 0, sx*sy*-pi/4+pi/2*0+pi/2), pah=.01) for sx in (-1, 1) for sy in (-1, 1)]
yaz('SM_IS_Ic_Dugum')
# ================================================= hava kilidi (+X)
temizle(); x0, x1 = 1.75, 5.7; gecit(1.98); tup(1.25, 2.2, 5.5, 'IS_Duvar', [(0., 3.9, .42)], 40); alin(2.2, 0, 1.25, 'IS_Duvar', 40, -1, (.48, .60)); alin(5.5, .47, 1.25, 'IS_Duvar', 40, 1); pencere(0., 3.9, .28, 1.25, 1.42)
doseme(2.25, 5.45, -.98, .62, 'IS_Zemin', 1); lamba(3.0, 0, 1.10, .7); lamba(4.6, 0, 1.10, .7)
for i, x in enumerate((2.7, 4.95)):   # iki uzay giysisi askıda: gövde, kask, kollar
    giysi(x, -.96)
levha((4.72, 1.13, .10), .46, .46, 'kilit', (0, 0, pi)); levha((2.72, 1.13, .10), .46, .46, 't_acil', (0, 0, pi)); [boru((2.62+i*.16, 1.05, -.62), (2.62+i*.16, 1.05, -.18), .065, 'IS_Yesil', 14) for i in range(2)]
[tutamak((3.1, s*1.02, -.55), (4.6, s*1.02, -.55), (0, -s, 0)) for s in (-1, 1)]; kablo(2.3, 5.4, .55, .98); halka(5.52, .49, .035, 'IS_Kaucuk'); bolum('SM_IS_Ic_Kilit', '+x')
# yanaşma tüneli (kapağın dışında, gemiye doğru)
temizle(); tup(.46, 5.5, 6.55, 'IS_Alu', (), 32, .15); halka(6.0, .455, .02, 'IS_Kaucuk'); [k((6.05, .43*C(a), .43*S(a)), (.5, .02, .05), 'IS_Isik', (a, 0, 0), pah=.004) for a in (.8, 2.35, 3.9, 5.5)]; bolum('SM_IS_Tunel', '+x')
# kapaklar: iç (dikdörtgen) ve dış (yuvarlak). Menteşe kenarda (y = +): merkez menteşededir
temizle(); k((0, -.50, 0), (.07, .98, 1.22), 'IS_Beyaz', pah=.03); k((.045, -.50, 0), (.03, .78, 1.0), 'IS_Zeytin', pah=.01); k((-.045, -.50, 0), (.03, .78, 1.0), 'IS_Zeytin', pah=.01)
for s in (-1, 1): cark(yonlu((s*.135, -.50, 0), (s, 0, 0)), .17, .017, 5, .06)
[boru((0, .0, z-.07), (0, .0, z+.07), .035, 'IS_Alu') for z in (-.4, .4)]; yaz('SM_IS_KapakIc')
temizle(); disk([(.0001, -.05), (.44, -.05), (.47, -.02), (.47, .02), (.44, .05), (.30, .08), (.0001, .10)], 40, 'IS_Beyaz', (0, -.50, 0)); cark(yonlu((-.13, -.50, 0), (-1, 0, 0)), .15, .015, 5, .06); [k((-.05, -.50+.36*C(a), .36*S(a)), (.05, .10, .05), 'IS_Alu', (a, 0, 0)) for a in [pi*i/4 for i in range(8)]]; yaz('SM_IS_KapakDis')
# canlı pano parçaları: +X yönünde uzar, dönme noktası merkezde
temizle(); k((.047, 0, 0), (.150, .003, .0075), 'IS_Beyaz', pah=0); o = k((.128, 0, 0), (.030, .003, .004), 'IS_Beyaz', pah=0); boru((0, -.006, 0), (0, .002, 0), .012, 'IS_Koyu', 14); yaz('SM_IS_Ibre')
temizle(); boru((0, 0, 0), (.052, 0, 0), .0055, 'IS_Alu', 10); bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.0085, location=(.052, 0, 0)); bpy.context.object.data.materials.append(mat_('IS_Alu')); yaz('SM_IS_Kol')
for q_ in range(3):
    temizle(); a_ = 1.9/1024; i_ = PANO['yanik'][0]; u_ = lambda px: ((i_ % 8)*512+px)/4096; v_ = lambda py: 1-((i_//8)*512+py)/4096; W_, H_ = 70*a_, 18*a_; t_ = 20+q_*50
    mesh('lamba', [(-W_, 0, -H_), (W_, 0, -H_), (W_, 0, H_), (-W_, 0, H_)], [(0, 1, 2, 3)], [[(u_(20), v_(t_+36)), (u_(160), v_(t_+36)), (u_(160), v_(t_)), (u_(20), v_(t_))]], 0, ['IS_Pano'], smooth=False); yaz('SM_IS_Lamba%d' % (q_+1))
# ================================================= komuta (-X, 2..9)
temizle(); gecit(1.98); P = [(.25, 4.0), (pi-.25, 4.0), (.25, 6.6), (pi-.25, 6.6)]; tup(R0, 2.2, 8.9, 'IS_Duvar', [(a, x, .44) for a, x in P]); alin(2.2, 0, R0, 'IS_Duvar', 48, -1, (.48, .60)); alin(8.9, 0, R0, 'IS_Duvar', 48, 1, (.48, .60)); [pencere(a, x) for a, x in P]
koridor(2.25, 8.85)
def konsol(x, s, ust, alt, orta, w=1.24):
    y = s*1.42; rz = pi if s > 0 else 0; k((x, s*1.62, -.86), (w, .50, .74), 'IS_Beyaz'); levha((x, s*1.30, -.24), w-.06, .60, orta, (s*-0+(.95 if s < 0 else .95), 0, rz)); levha((x, s*1.36, -.86), w-.06, .60, alt, (0, 0, rz)); levha((x, s*1.42, .98), w-.06, .46, ust, (-.45, 0, rz)); k((x, s*1.68, .96), (w, .40, .50), 'IS_Beyaz')
konsol(3.05, 1, 'komuta', 'kapak2', 'komuta'); konsol(5.3, 1, 'telsiz', 'izgara', 'telsiz', 1.36); konsol(3.05, -1, 'yasam', 'kapak2', 'yasam'); konsol(5.3, -1, 'komuta', 'izgara', 'telsiz', 1.36); konsol(7.95, 1, 'yakit', 'kapak2', 'yakit'); konsol(7.95, -1, 'yasam', 'kapak2', 'komuta')
for x, s, t in ((5.0, 1, 'crt1'), (5.62, 1, 'crt2'), (5.0, -1, 'crt2'), (5.62, -1, 'crt1'), (7.65, 1, 'alarm'), (8.27, 1, 'saat'), (7.65, -1, 'sigorta'), (8.27, -1, 'crt1'), (2.75, 1, 'crt1'), (3.35, 1, 'saat'), (2.75, -1, 'alarm'), (3.35, -1, 'sigorta')): levha((x, s*1.55, .36), .56, .56, t, (0, 0, pi if s > 0 else 0), .10)
for x, s in ((3.05, 1), (5.3, -1), (5.3, 1)):   # ayak tutamağı ve kemerli oturak
    y = s*.80; boru((x-.25, y, -1.02), (x+.25, y, -1.02), .02, 'IS_Sari'); [boru((x+e*.25, y, -1.22), (x+e*.25, y, -1.02), .016, 'IS_Alu') for e in (-1, 1)]; k((x, y+s*.03, -.62), (.38, .30, .07), 'IS_Kumas', pah=.03); boru((x, y+s*.03, -.65), (x, s*1.15, -1.05), .024, 'IS_Alu'); k((x, y-s*.14, -.30), (.38, .06, .34), 'IS_Kumas', pah=.025)
kablo(2.3, 8.8, 1.0, 1.17); kablo(2.3, 8.8, -1.08, 1.17); [tutamak((x, s*1.17, 1.12), (x+1.3, s*1.17, 1.12), (0, -s*.5, -.8)) for x in (2.6, 4.7, 6.9) for s in (-1, 1)]; k((6.55, 1.5, -.62), (.7, .36, .04), 'IS_Alu'); k((6.5, 1.44, -.585), (.21, .29, .012), 'IS_Kagit', (0, 0, .2)); k((6.78, 1.46, -.585), (.18, .25, .02), 'IS_Zeytin', (0, 0, -.3)); bolum('SM_IS_Ic_Komuta', '-x')
# ================================================= yaşam (-X, 9..15)
temizle(); gecit(9.12); P = [(.35, 11.2), (pi-.35, 13.6)]; tup(R0, 9.35, 15.2, 'IS_Duvar', [(a, x, .44) for a, x in P]); alin(9.35, 0, R0, 'IS_Duvar', 48, -1, (.48, .60)); alin(15.2, .0001, R0, 'IS_Duvar', 48, 1); [pencere(a, x) for a, x in P]; koridor(9.4, 15.15, 'IS_Zemin2')
for i, x in enumerate((9.95, 10.95, 11.95)):   # uyku bölmeleri: bir yan
    k((x-.48, -1.55, 0), (.04, .62, 2.3), 'IS_Beyaz'); k((x, -1.80, 0), (.92, .10, 2.3), 'IS_Kumas2'); k((x, -1.64, -.15), (.62, .20, 1.75), 'IS_Kumas', pah=.08); k((x, -1.60, .82), (.46, .13, .26), 'IS_Kumas2', pah=.05); [k((x, -1.525, z), (.66, .012, .06), 'IS_Koyu', pah=.003) for z in (-.65, .15)]; k((x+.30, -1.62, .98), (.14, .10, .05), 'IS_Isik', pah=.01); k((x-.33, -1.70, .45), (.14, .05, .20), 'IS_Kagit')
k((12.43, -1.55, 0), (.04, .62, 2.3), 'IS_Beyaz'); dolap(12.5, 15.1, -1, ['kapak', 'kapak2', 'kapak', 'izgara', 'kapak'])
dolap(9.45, 10.7, 1, ['kapak', 'kapak2', 'izgara']); dolap(11.75, 13.0, 1, ['kapak', 'mutfak', 'yasam' if 0 else 'kapak', 'mutfak', 'kapak2', 'kapak']); k((14.05, 1.30, -.35), (1.35, .55, .05), 'IS_Beyaz', pah=.02); boru((14.05, 1.35, -1.2), (14.05, 1.35, -.38), .035, 'IS_Alu'); [k((x, 1.28, -.31), (.30, .22, .03), 'IS_Alu') for x in (13.75, 14.35)]; [boru((x, 1.42, -.30), (x, 1.42, -.17), .035, 'IS_Turuncu', 14) for x in (13.95, 14.15)]
levha((14.05, 1.78, .55), 1.3, .65, 'yasam', (0, 0, pi)); [tutamak((x, s*1.17, 1.12), (x+1.3, s*1.17, 1.12), (0, -s*.5, -.8)) for x in (9.7, 11.6, 13.4) for s in (-1, 1)]; levha((15.17, 0, .1), .95, .95, 'e_meridian', (0, 0, pi/2)); k((15.10, .95, -.75), (.22, .5, .7), 'IS_Zeytin'); kablo(9.4, 15.1, 1.0, 1.17); bolum('SM_IS_Ic_Yasam', '-x')
# ================================================= yakıt (+Y, 2..7.6)
temizle(); gecit(1.98); P = [(.25, 6.3)]; tup(R0, 2.2, 7.6, 'IS_Duvar', [(a, x, .44) for a, x in P]); alin(2.2, 0, R0, 'IS_Duvar', 48, -1, (.48, .60)); alin(7.6, .0001, R0, 'IS_Duvar', 48, 1); [pencere(a, x) for a, x in P]; koridor(2.25, 7.55, 'IS_Zemin')
for s, m in ((-1, 'IS_Kirmizi'), (1, 'IS_Mavi')):   # iki sıvı hattı: yakıt kırmızı, oksitleyici mavi
    for i in range(2): z = .55-i*.55; yol([(2.6, s*1.55, z), (4.9 if s > 0 else 7.3, s*1.55, z), (4.9 if s > 0 else 7.3, s*1.55, z-.30)], .055, m, 12); [halka(x, .062, .018, 'IS_Alu', 14, (s*1.55, z)) for x in (2.9, 3.7, 4.5)]; cark(yonlu((3.3, s*1.33, z), (0, -s, 0)), .115, .0125, 5, .17); boru((3.3, s*1.50, z), (3.3, s*1.42, z), .034, 'IS_Alu', 14); k((3.3, s*1.55, z), (.18, .15, .15), 'IS_Alu')
    k((3.7, s*1.62, -.85), (2.0, .48, .60), 'IS_Beyaz'); [o for x in (3.1, 4.2) for o in (donx(lathe('mt%d' % random.randrange(9**9), [(.0001, -.32, 0), (.17, -.32, 0), (.19, -.25, 0), (.19, .20, 0), (.12, .30, 0), (.0001, .32, 0)], 20, ['IS_Zeytin']), (x, s*1.30, -.80)),)]
levha((7.57, 0, .15), 1.9, .95, 'yakit2', (0, 0, pi/2)); levha((7.55, -.52, -.72), .80, .62, 'vana', (0, 0, pi/2)); levha((7.55, .52, -.72), .80, .62, 'crt1', (0, 0, pi/2)); boru((7.25, -.45, -1.02), (7.25, .45, -1.02), .02, 'IS_Sari')
levha((5.9, -1.35, .30), .6, .6, 't_yakit', (0, 0, 0)); levha((5.9, -1.35, -.45), .6, .6, 'e_dikkat', (0, 0, 0)); [k((5.9+e*.33, -1.40, -.05), (.03, .08, 1.5), 'IS_Alu') for e in (-1, 1)]; levha((5.35, 1.40, -.70), .6, .6, 'vana', (0, 0, pi)); kablo(2.3, 7.5, -1.08, 1.17); [tutamak((x, s*1.17, 1.12), (x+1.3, s*1.17, 1.12), (0, -s*.5, -.8)) for x in (2.6, 5.0) for s in (-1, 1)]; bolum('SM_IS_Ic_Yakit', '+y')
# ================================================= kargo (-Y, 2..9)
temizle(); gecit(1.98); tup(R0, 2.2, 8.9, 'IS_Duvar'); alin(2.2, 0, R0, 'IS_Duvar', 48, -1, (.48, .60)); alin(8.9, .0001, R0, 'IS_Duvar', 48, 1); koridor(2.25, 8.85, 'IS_Zemin', 'IS_Zeytin')
for s in (-1, 1):   # raylı raf iskeleti; kasalar ayrı modeldir
    for x in [2.6+i*1.18 for i in range(6)]: [boru((x, s*y, -1.2), (x, s*y, 1.2), .022, 'IS_Alu') for y in (1.18, 1.72)]
    for z in (-1.15, -.38, .39, 1.16): [boru((2.6, s*y, z), (8.5, s*y, z), .018, 'IS_Alu') for y in (1.18, 1.72)]
    k((5.55, s*1.21, 1.2), (5.9, .02, .10), 'IS_Beyaz'); [k((3.19+i*1.18, s*1.15, z), (1.1, .008, .05), 'IS_Turuncu', pah=.002) for i in range(5) for z in (-.76, .0, .78)]
levha((8.87, 0, .30), 1.0, 1.0, 't_kargo', (0, 0, pi/2)); levha((8.87, 0, -.70), 1.5, .5, 'serit', (0, 0, pi/2)); [k((5.6, s*.62, -1.215), (6.4, .10, .015), 'IS_Sari', pah=.003) for s in (-1, 1)]; k((5.6, 0, 1.13), (6.2, .10, .10), 'IS_Alu'); k((4.2, 0, 1.02), (.40, .24, .14), 'IS_Sari'); boru((4.2, 0, .95), (4.2, 0, .62), .012, 'IS_Koyu'); k((4.2, 0, .58), (.14, .05, .10), 'IS_Alu')
bolum('SM_IS_Ic_Kargo', '-y')
# ================================================= atölye (+Z, 2..7)
temizle(); gecit(1.98); P = [(0., 5.6)]; tup(R0, 2.2, 7.0, 'IS_Duvar', [(a, x, .44) for a, x in P]); alin(2.2, 0, R0, 'IS_Duvar', 48, -1, (.48, .60)); alin(7.0, .0001, R0, 'IS_Duvar', 48, 1); [pencere(a, x) for a, x in P]; koridor(2.25, 6.95, 'IS_Zemin2')
k((4.3, -1.45, -.40), (3.6, .62, .07), 'IS_Alu', pah=.015); k((4.3, -1.55, -.85), (3.6, .40, .75), 'IS_Zeytin'); [levha((2.85+i*.72, -1.33, -.85), .66, .62, t, (0, 0, 0)) for i, t in enumerate(('kapak2', 'kapak2', 'kapak', 'kapak2', 'kapak2'))]; k((4.3, -1.72, .45), (3.6, .04, 1.25), 'IS_Beyaz'); [boru((2.7+(i % 14)*.25, -1.72, .0+(i//14)*.28), (2.7+(i % 14)*.25, -1.64, .0+(i//14)*.28), .008, 'IS_Alu', 6) for i in range(56)]
dolap(2.4, 4.9, 1, ['kapak', 'e_yuk1', 'kapak2', 'e_yuk2', 'kapak', 'izgara', 'kapak2']); levha((6.97, 0, .2), 1.0, 1.0, 't_atolye', (0, 0, pi/2)); [tutamak((x, s*1.17, 1.12), (x+1.3, s*1.17, 1.12), (0, -s*.5, -.8)) for x in (2.6, 4.8) for s in (-1, 1)]; levha((6.4, -1.40, .3), .6, .6, 'sigorta', (0, 0, 0)); bolum('SM_IS_Ic_Atolye', '+z')
# ================================================= Dünya kubbesi (-Z): +X yönünde kurulur, altı yan pencere + uçta bir büyük pencere
temizle(); gecit(1.98); r1, r2, xa, xb = 1.45, .72, 2.9, 3.75; tup(r1, 2.2, xa, 'IS_Duvar', (), 48); alin(2.2, 0, r1, 'IS_Duvar', 48, -1, (.48, .60))
n = 6; A0 = [2*pi*i/n for i in range(n+1)]; 
for i in range(n):   # yan camlar: yamuk, çerçeveli
    a, b = A0[i], A0[i+1]; q = [Vector((xa, r1*C(a), r1*S(a))), Vector((xa, r1*C(b), r1*S(b))), Vector((xb, r2*C(b), r2*S(b))), Vector((xb, r2*C(a), r2*S(a)))]; m_ = sum(q, Vector())/4; ic = [m_+(v-m_)*.86 for v in q]
    V = [tuple(v) for v in q+ic]; F = [(j, (j+1) % 4, 4+(j+1) % 4, 4+j) for j in range(4)]; mesh('kc%d' % i, V, F, [[(0, 0)]*4]*4, 0, ['IS_Alu'], smooth=False); mesh('kg%d' % i, [tuple(v*1.0+(v-Vector((xa-1, 0, 0))).normalized()*.05) for v in ic], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], 0, ['IS_Cam'], smooth=False)
    [boru(ic[j], ic[(j+1) % 4], .017, 'IS_Kaucuk', 6) for j in range(4)]; boru(q[0], q[3], .040, 'IS_Alu', 8); boru(q[0], q[1], .030, 'IS_Alu', 8)
    s_ = [Vector((xa, r1*C(a+(b-a)*t/8), r1*S(a+(b-a)*t/8))) for t in range(9)]; mesh('ks%d' % i, [tuple(v) for v in s_]+[tuple(q[0].lerp(q[1], t/8)) for t in range(9)], [(t, t+1, 10+t, 9+t) for t in range(8)], [[(0, 0)]*4]*8, 0, ['IS_Alu'], smooth=False)
    k(((xa-.32), 1.36*C((a+b)/2), 1.36*S((a+b)/2)), (.34, .05, .56), 'IS_Beyaz', ((a+b)/2, 0, 0)); levha((xa-.32, 1.31*C((a+b)/2), 1.31*S((a+b)/2)), .30, .30, ('crt1', 'saat', 'alarm', 'crt2', 'vana', 'sigorta')[i], ((a+b)/2+0, 0, 0) if 0 else (0, 0, 0)).__class__ if 0 else None
V = [(xb+.05, .60*C(2*pi*i/36), .60*S(2*pi*i/36)) for i in range(36)]; mesh('kub', V, [tuple(range(36))], [[(v[1], v[2]) for v in V]], 0, ['IS_Cam'], smooth=False); halka(xb, .63, .035, 'IS_Alu'); halka(xb+.02, .60, .018, 'IS_Kaucuk')
Vd = [(xb, r2*C(2*pi*i/6), r2*S(2*pi*i/6)) for i in range(7)]; [mesh('kd%d' % i, [Vd[i], Vd[i+1]]+[(xb, .63*C(2*pi*(i+t/6)/6), .63*S(2*pi*(i+t/6)/6)) for t in range(7)], [(0, 1, *range(8, 1, -1))], [[(0, 0)]*9], 0, ['IS_Alu'], smooth=False) for i in range(6)]
[tutamak((2.45, 1.40*C(a)-.12*S(a), 1.40*S(a)+.12*C(a)), (2.45, 1.40*C(a)+.12*S(a), 1.40*S(a)-.12*C(a)), (0, -C(a), -S(a))) for a in [pi/6+pi*i/3 for i in range(6)]]; k((2.32, 0, 1.30), (.10, .5, .05), 'IS_Isik'); bolum('SM_IS_Ic_Kubbe', '-z')
# ================================================= dış gövde
temizle()
def dis(L0, L1, yon, delik=(), r=RD, uc=True, kub=True):
    once = set(bpy.data.objects); tup(r, L0, L1, 'IS_Dis', delik, 48, .25, False)
    for x in [L0+.02]+[L0+(i+1)*(L1-L0)/max(1, round((L1-L0)/2.2)) for i in range(max(1, round((L1-L0)/2.2)))]: disk([(r-.02, -.07), (r+.055, -.07), (r+.07, -.05), (r+.07, .05), (r+.055, .07), (r-.02, .07)], 48, 'IS_DisAlu', (x, 0, 0))
    if uc: disk([(r, 0), (r*.93, .22), (r*.72, .46), (r*.42, .60), (.0001, .66)], 48, 'IS_Dis', (L1, 0, 0))
    for a in [pi/8+i*pi/4 for i in range(8)]:   # boyuna kablo kanalı ve basamaklar
        if any(abs(((a-q[0]+pi) % (2*pi))-pi) < .3 for q in delik): continue
        if a < pi: o = k(((L0+L1)/2, (r+.03)*C(a), (r+.03)*S(a)), (L1-L0-.3, .06, .12), 'IS_DisAlu', (a, 0, 0), pah=.01)
        else: [boru((x, (r+.09)*C(a)-.16*S(a), (r+.09)*S(a)+.16*C(a)), (x, (r+.09)*C(a)+.16*S(a), (r+.09)*S(a)-.16*C(a)), .014, 'IS_Sari', 6) for x in [L0+.4+i*.55 for i in range(int((L1-L0-.6)/.55)+1)]]
    M = {'+x': Matrix(), '-x': Matrix.Rotation(pi, 4, 'Z'), '+y': Matrix.Rotation(pi/2, 4, 'Z'), '-y': Matrix.Rotation(-pi/2, 4, 'Z'), '+z': Matrix.Rotation(-pi/2, 4, 'Y'), '-z': Matrix.Rotation(pi/2, 4, 'Y')}[yon]
    for o in set(bpy.data.objects)-once: o.matrix_world = M @ o.matrix_world
bpy.ops.mesh.primitive_cube_add(size=4.28); o = bpy.context.object; b = o.modifiers.new('b', 'BEVEL'); b.width = .55; b.segments = 4; bpy.ops.object.modifier_apply(modifier='b'); o.data.materials.append(mat_('IS_Dis'))
import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(abs(v) for v in f.normal) > .9999], context='FACES'); bm.to_mesh(o.data); [setattr(f, 'use_smooth', True) for f in o.data.polygons]   # düğüm: yalnız pahlar, yüzleri bölümler örter
for a in ((0, 0, 0), (0, pi/2, 0)): o = alin(2.13, 0, 2.25, 'IS_Dis', 48, 1, (.48, .60)); o.matrix_world = __import__('mathutils').Euler(a).to_matrix().to_4x4()
dis(2.12, 8.95, '-x', [(a, x, .44) for a, x in ((.25, 4.0), (pi-.25, 4.0), (.25, 6.6), (pi-.25, 6.6))], uc=False); dis(9.0, 15.3, '-x', [(.35, 11.2, .44), (pi-.35, 13.6, .44)]); dis(2.12, 7.7, '+y', [(.25, 6.3, .44)]); dis(2.12, 9.0, '-y'); dis(2.12, 7.1, '+z', [(0., 5.6, .44)]); dis(2.12, 5.45, '+x', [(0., 3.9, .42)], 1.42, uc=False); dis(2.12, 2.95, '-z', (), 1.58, uc=False)
alin(5.52, .47, 1.42, 'IS_Dis', 48, -1)   # yanaşma yüzü
disk([(.47, 0), (.62, 0), (.62, .55), (.60, 1.0), (.47, 1.05)], 40, 'IS_DisAlu', (5.5, 0, 0)); halka(6.55, .54, .045, 'IS_Kaucuk')
for a in (pi/6, 5*pi/6, 3*pi/2): o = k((6.72, .74*C(a), .74*S(a)), (.55, .05, .26), 'IS_DisAlu', (a, 0, 0)); k((5.9, .80*C(a), .80*S(a)), (1.0, .08, .10), 'IS_DisAlu', (a, 0, 0))   # kılavuz yapraklar
[k((5.56, 1.12*C(a), 1.12*S(a)), (.06, .10, .10), 'IS_Isik', (a, 0, 0)) for a in [pi/4+i*pi/2 for i in range(4)]]; levha((5.545, 0, 1.02), .50, .50, 't_port', (0, 0, -pi/2)); k((5.60, 0, -1.02), (.02, .34, .05), 'IS_Kirmizi'); k((5.60, 0, -1.02), (.02, .05, .34), 'IS_Kirmizi')
# yakıt küreleri (+Y modülünün çevresi): iki yakıt, iki oksitleyici
for sx, sz, m in ((1, 1, 'IS_Kirmizi'), (-1, 1, 'IS_Mavi'), (1, -1, 'IS_Mavi'), (-1, -1, 'IS_Kirmizi')):
    c = (sx*2.55, 5.0, sz*2.55); kure(c, 1.22, 'IS_Folyo', 32); o = torus('kb%d%d' % (sx, sz), 1.235, .05, 40, 8, [m]); o.location = c
    [boru((c[0]*.62, c[1]+e, c[2]*.62), (c[0], c[1]+e*1.1, c[2]), .045, 'IS_DisAlu') for e in (-.8, .8)]; yol([(c[0]*.55, 5.0, c[2]*.55), (c[0]*.78, 4.2, c[2]*.55), (c[0]*.78, 3.2, c[2]*.50)], .05, m)
# güneş panelleri direği: yaşam modülünün ucunda ±Y; paneller ayrı modeldir
[boru((-12.4, s*2.25, 0), (-12.4, s*3.4, 0), .11, 'IS_DisAlu', 14) for s in (-1, 1)]
for s in (-1, 1): k((-12.4, s*3.1, 0), (.5, .5, .5), 'IS_DisAlu', pah=.05)
# ısı yayıcı, antenler, seyir lambaları
for i in range(6): k((-5.6, 0, 2.75+i*.0), (.01, .01, .01), 'IS_DisAlu', pah=0) if 0 else None
for s in (-1, 1): k((-5.9, s*.0, s*3.75), (4.4, .05, 2.4), 'IS_DisBeyaz', pah=.01); [boru((-7.6+i*1.7, 0, s*2.3), (-7.6+i*1.7, 0, s*2.6), .06, 'IS_DisAlu') for i in range(3)]; [boru((-8.05, s*.03+e*.04, s*(2.75+i*.4)), (-3.75, s*.03+e*.04, s*(2.75+i*.4)), .012, 'IS_DisAlu', 6) for i in range(6) for e in (-1, 1)]
def canak(c, r, eg): o = lathe('cn%d' % random.randrange(9**9), [(.03, 0, 0), (r*.5, r*.09, 0), (r*.8, r*.22, 0), (r, r*.36, 0), (r*1.01, r*.35, 0), (r*.8, r*.19, 0), (r*.5, r*.05, 0), (.03, -.05, 0)], 32, ['IS_DisBeyaz']); o.matrix_world = Matrix.Translation(c) @ __import__('mathutils').Euler(eg).to_matrix().to_4x4(); M = o.matrix_world; [boru(M @ Vector((r*.9*C(a), r*.9*S(a), r*.3)), M @ Vector((0, 0, r*.8)), .014, 'IS_DisAlu', 6) for a in (0, 2.09, 4.19)]; kure(tuple(M @ Vector((0, 0, r*.8))), r*.08, 'IS_DisAlu', 12)
boru((-14.6, 0, 2.3), (-14.6, 0, 4.6), .06, 'IS_DisAlu'); canak((-14.6, 0, 4.75), 1.15, (.3, .5, 0)); boru((0, 0, 7.7), (0, 0, 10.4), .035, 'IS_DisAlu'); [boru((-.7+i*.0, -.6+i*.4, 8.9), (.7, -.6+i*.4, 8.9), .012, 'IS_DisAlu', 6) for i in range(4)]; boru((0, -.7, 8.9), (0, .7, 8.9), .016, 'IS_DisAlu', 6); boru((1.6, 0, 6.8), (2.9, 0, 7.4), .04, 'IS_DisAlu'); canak((3.0, 0, 7.5), .6, (0, 1.1, 0))
[kure(p, .09, m, 12) for p, m in (((0, -9.75, 0), 'IS_Kirmizi'), ((0, 8.45, 0), 'IS_Yesil'), ((-16.05, 0, 0), 'IS_Isik'), ((0, 0, 7.82), 'IS_Isik'))]
# MLI yamaları ve bakım kutuları
for i in range(26):
    a = random.uniform(0, 2*pi); x = -random.choice([3., 5.2, 7.6, 10., 12.6, 14.4]); 
    if any(abs(((a-q[0]+pi) % (2*pi))-pi) < .5 for q in ((.25, 0), (pi-.25, 0), (-.25, 0), (pi+.25, 0))): continue
    k((x, (RD+.05)*C(a), (RD+.05)*S(a)), (random.uniform(.3, .7), .12, random.uniform(.25, .5)), random.choice(['IS_DisAlu', 'IS_Folyo', 'IS_DisBeyaz']), (a, 0, 0), pah=.02)
yaz('SM_IS_Dis')
# kubbe dışı: iç modeldeki çerçeveler dışarıdan da görünür; burada yalnız yaka ve açık kepenkler
temizle(); [k((-0+(1.78*C(a)), 1.78*S(a), -3.05), (.05, .95, .62), 'IS_DisBeyaz', (0, .5, a) if 0 else (0, 0, a), pah=.015) for a in [pi/6+pi*i/3 for i in range(6)]]; o = torus('yk', 1.50, .07, 48, 8, ['IS_DisAlu'], -2.93); yaz('SM_IS_KubbeDis')
# ek yakıt küresi (genişleme): merkezde
temizle(); kure((0, 0, 0), 1.05, 'IS_Folyo', 32); torus('kx', 1.062, .05, 40, 8, ['IS_DisAlu']); [boru((s*.98, e, 0), (s*.98 - (s*.0), e*1.4, 0), .04, 'IS_DisAlu') for s in (-1, 1) for e in (-.5, .5)]; yaz('SM_IS_Depo')
# güneş paneli kanadı: +Y yönünde uzar, düzlemi XY; merkez mil
temizle(); W, L = 3.0, 12.0; boru((0, .2, 0), (0, L+.4, 0), .05, 'IS_DisAlu')
i, g = PANO['gunes']; u0, v1 = (i % 8)/8, 1-(i//8)/8
for s in (-1, 1):
    for j in range(8):
        a, b = .5+j*L/8, .5+(j+1)*L/8-.06; xs = (s*.12, s*(W/2))
        for z, yon in ((.012, 1), (-.012, -1)):
            V = [(xs[0], a, z), (xs[1], a, z), (xs[1], b, z), (xs[0], b, z)]; f = (0, 1, 2, 3) if s*yon > 0 else (3, 2, 1, 0); q = [(u0+.001, v1-.124), (u0+.124, v1-.124), (u0+.124, v1-.001), (u0+.001, v1-.001)]; mesh('gp', V, [f], [[q[e] for e in f]], 0, ['IS_Gunes' if yon > 0 else 'IS_DisAlu'], smooth=False)
        k((s*(W/4+.03), (a+b)/2, 0), (W/2-.10, b-a+.03, .016), 'IS_DisAlu', pah=0); boru((0, b+.03, 0), (s*W/2, b+.03, 0), .022, 'IS_DisAlu', 6)
yaz('SM_IS_Panel')
# kargo kasaları (raf gözüne sığar: 1.10 x .50 x .66) ve büyük torba
for ad, m, e in (('Kasa1', 'IS_Beyaz', 'e_yuk1'), ('Kasa2', 'IS_Beyaz', 'e_yuk2'), ('Kasa3', 'IS_Beyaz', 'e_yuk3'), ('Kasa4', 'IS_Turuncu', 'e_yuk4'), ('Kasa5', 'IS_Turuncu', 'e_yuk5')):
    temizle(); k((0, 0, 0), (1.04, .48, .64), m, pah=.025); [k((x, .0, 0), (.045, .50, .66), 'IS_Alu', pah=.01) for x in (-.42, .42)]; levha((-.10, .25, .06), .42, .42, e, (0, 0, 0), .012); boru((.16, .28, -.02), (.36, .28, -.02), .012, 'IS_Koyu'); [k((x, .255, .22), (.06, .03, .08), 'IS_Alu', pah=.006) for x in (-.36, .30)]; yaz('SM_IS_'+ad)
json.dump(TOPLAM, open(OUT + '/Modeller/ucgen.json', 'w'), indent=1); print(TOPLAM)
