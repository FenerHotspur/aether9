# Mürettebat: eklemli uzay giysisi parçaları. Her parçanın sıfırı üst eklemindedir, parça -Z yönünde uzar (gövde ve kask +Z). Yüzü +X. Metre.
#   python3 Tools/a9_mr_mesh.py Kaynak_Varliklar/Crew
# Özgün tasarım; gerçek amblem ve bayrak yoktur. Kumaş, körük, bağlantı ve cep düzeni sahibin giysi resminden (Paketler_2412/apollo_a7l/temiz/02_giysi.jpg); vizör biçimi korunur.
import sys, os, math, random
OUT = os.path.abspath(sys.argv[1]); os.makedirs(OUT+'/Modeller', exist_ok=True)
import bpy, bmesh
from mathutils import Matrix, Vector, noise
pi = math.pi; C, S = math.cos, math.sin; random.seed(29); T = {}
def temizle(): bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n): return bpy.data.materials.get(n) or bpy.data.materials.new(n)
def ag(V, F, m, duz=True):
    me = bpy.data.meshes.new('p'); me.from_pydata(V, [], F); me.materials.append(mat(m)); o = bpy.data.objects.new('p', me); bpy.context.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = duz
    return o
def kes(t, L):
    """profil: (z, rx, ry, x kayması) düğümleri arasında yumuşak geçiş"""
    for a, b in zip(L, L[1:]):
        if a[0] <= t <= b[0]: k = (t-a[0])/max(b[0]-a[0], 1e-6); k = k*k*(3-2*k); return [a[i]+(b[i]-a[i])*k for i in range(1, 4)]
    return list(L[-1][1:])
def hortum(L, m='MR_Kumas', n=36, h=44, kiris=.004, korug=(), tohum=0., us=2.3, yon=-1, kapak=True, renk=(), kir=.006):
    """kumaş kaplı uzuv. L uzunluk boyunca profil (t 0..1 değil metre), korug: (merkez, yarı boy, derinlik, adet) körük bölgeleri"""
    z0, z1 = L[0][0], L[-1][0]; V = []; F = []
    for j in range(h+1):
        z = z0+(z1-z0)*j/h; rx, ry, dx = kes(z, L)
        k = 0.; ic = 0.
        for c, y, d, a in korug:
            q = abs(z-c)/y
            if q < 1: w = 1-q*q; k += d*w*C((z-c)/y*pi*a); ic += w
        for i in range(n):
            a = 2*pi*i/n; ca, sa = C(a), S(a); e = 2/us; x, y_ = math.copysign(abs(ca)**e, ca)*rx, math.copysign(abs(sa)**e, sa)*ry
            p = Vector((ca*1.4, sa*1.4, z*9+tohum)); w = noise.noise(p*1.5)*.55+noise.noise(Vector((ca*1.1, sa*1.1, z*34+tohum*3)))*.8*(1-min(ic, 1)*.6); q_ = noise.noise(Vector((ca*1.6+tohum, sa*1.6, z*(16+10*min(ic, 1))+tohum*2))); w2 = (1-min(abs(q_)*2.6, 1))**2*(.45+.8*min(ic, 1)); r = 1+(k+kiris*w-kir*w2*.8)/max((rx+ry)/2, .01)
            V.append((x*r+dx, y_*r, yon*z))
    for j in range(h):
        for i in range(n): a, b = j*n+i, j*n+(i+1) % n; q = (a, b, b+n, a+n); F.append(q if yon < 0 else q[::-1])
    if kapak:
        for j, s in ((0, 1), (h, -1)): c = len(V); z = z0 if j == 0 else z1; V.append((kes(z, L)[2], 0, yon*z)); F += [((c, j*n+(i+1) % n, j*n+i) if (s > 0) == (yon < 0) else (c, j*n+i, j*n+(i+1) % n)) for i in range(n)]
    o = ag(V, F, m)
    for a_, b_, r_ in renk:                                       # renkli kuşak (körük bölgesi) ve iki kenarında dikiş
        if r_ not in [x.name for x in o.data.materials]: o.data.materials.append(mat(r_))
        ix = [x.name for x in o.data.materials].index(r_)
        for p in o.data.polygons:
            if a_ <= yon*p.center.z <= b_: p.material_index = ix
        for z in (a_, b_):
            if z0 < z < z1: rx, ry, dx = kes(z, L); halka((dx, 0, yon*z), rx*1.012, .0034, m, oy=ry/rx, n=n, k=6)
    return o
def kapak_cep(c, s, eks, yan, m='MR_Kumas'):
    """kapaklı cep: gövde, kapak, kapak şeridi, iki çıtçıt. eks 'Y': yanda; 'X': önde. yan: +1/-1 dışa bakış"""
    en, ka, bo = s
    def b(dz, e, k, h, mm, o_, ph): kutu((c[0]+(o_*yan if eks == 'X' else 0), c[1]+(o_*yan if eks == 'Y' else 0), c[2]+dz), (k, e, h) if eks == 'X' else (e, k, h), mm, ph)
    b(0, en, ka, bo, m, 0, .012); b(bo*.33, en*1.05, ka*.35, bo*.40, m, ka*.5, .006); b(bo*.17, en*.30, ka*.22, bo*.09, 'MR_Kayis', ka*.68, .002)
    for q in (-1, 1):
        d = en*.36*q; kure((c[0]+(ka*.70*yan if eks == 'X' else d), c[1]+(d if eks == 'X' else ka*.70*yan), c[2]+bo*.20), .0052, 'MR_Alu', (1, 1, 1), 10)
def serit(P, en, m='MR_Kayis', kal=.004):
    """yüzeyde yatan düz kayış: P (nokta, dış yön)"""
    V = []; F = []
    for i, (p, d) in enumerate(P):
        p, d = Vector(p), Vector(d).normalized(); a = Vector(P[max(i-1, 0)][0]); b = Vector(P[min(i+1, len(P)-1)][0]); y = (b-a).normalized().cross(d).normalized()
        V += [p-y*en/2, p-y*en/2+d*kal, p+y*en/2+d*kal, p+y*en/2]
    for i in range(len(P)-1): F += [(i*4+k, i*4+(k+1) % 4, i*4+4+(k+1) % 4, i*4+4+k) for k in range(4)]
    o = ag(V, F, m, False); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False); return o
def on(y, z):
    """gövdenin ön yüzü: x"""
    rx, ry, dx = kes(z, GOVDE); return rx*max(1-(abs(y)/ry)**2.5, 0)**.4+dx
def yan_yon(y, z): return Vector((1., (on(y-.01, z)-on(y+.01, z))/.02, 0)).normalized()
def baglanti(y, z, m, hor=False):
    """giysi bağlantısı: flanş, altı cıvata, gövde, koyu ağız"""
    x = on(y, z); d = yan_yon(y, z); Q = Vector((1, 0, 0)).rotation_difference(d).to_matrix().to_4x4(); M = Matrix.Translation((x, y, z)) @ Q
    def sil(x0, x1, r_, mm, n=22):
        bpy.ops.mesh.primitive_cylinder_add(radius=r_, depth=x1-x0, vertices=n); o = bpy.context.object; b = o.modifiers.new('b', 'BEVEL'); b.width = .0016; b.segments = 1; b.limit_method = 'ANGLE'; bpy.ops.object.modifier_apply(modifier='b')
        o.data.transform(M @ Matrix.Translation(((x0+x1)/2, 0, 0)) @ Matrix.Rotation(pi/2, 4, 'Y')); o.data.materials.append(mat(mm)); [setattr(p, 'use_smooth', len(p.vertices) == 4) for p in o.data.polygons]
    sil(-.012, .005, .0285, m); sil(.003, .016, .0205, m); sil(.012, .020, .0165, 'MR_Alu'); sil(.015, .0208, .0125, 'MR_Koyu')
    for i in range(6): a = 2*pi*i/6; o = kure((0, 0, 0), .0028, 'MR_Alu', n=6); o.data.transform(M @ Matrix.Translation((.0055, .0243*C(a), .0243*S(a))))
def halka(c, r, t, m, eks='Z', oy=1., n=40, k=10):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=t, major_segments=n, minor_segments=k, location=(0, 0, 0)); o = bpy.context.object; o.data.materials.append(mat(m))
    if eks == 'X': o.data.transform(Matrix.Rotation(pi/2, 4, 'Y'))
    o.data.transform(Matrix.Diagonal((1, oy, 1, 1))); o.data.transform(Matrix.Translation(c)); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return o
def kutu(c, s, m, pah=.012, rot=None, seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.data.transform(Matrix.Diagonal((*s, 1))); b = o.modifiers.new('b', 'BEVEL'); b.width = min(pah, min(s)*.45); b.segments = seg; bpy.ops.object.modifier_apply(modifier='b')
    if rot: o.data.transform(__import__('mathutils').Euler(rot).to_matrix().to_4x4())
    o.data.transform(Matrix.Translation(c)); o.data.materials.append(mat(m)); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return o
def boru(P, r, m, n=10):
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 2; cu.resolution_u = 5; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(P)-1)
    for q, p in zip(sp.bezier_points, P): q.co = p; q.handle_left_type = q.handle_right_type = 'AUTO'
    o = bpy.data.objects.new('c', cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o = bpy.context.object; o.data.materials.clear(); o.data.materials.append(mat(m)); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; o.select_set(False); return o
def kure(c, r, m, s=(1, 1, 1), n=40):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=n, ring_count=n//2, radius=r); o = bpy.context.object; o.data.transform(Matrix.Diagonal((*s, 1))); o.data.transform(Matrix.Translation(c)); o.data.materials.append(mat(m)); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return o
def yaz(ad):
    O = [o for o in bpy.context.scene.objects if o.type == 'MESH']; [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active = O[0]; bpy.ops.object.join() if len(O) > 1 else None; o = bpy.context.object; o.name = o.data.name = ad
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    u = o.data.uv_layers.new(name='UV0').data
    for p in o.data.polygons:
        a = max(range(3), key=lambda i: abs(p.normal[i]))
        for l in p.loop_indices: v = o.data.vertices[o.data.loops[l].vertex_index].co; u[l].uv = ((v.y, v.z) if a == 0 else (v.x, v.z) if a == 1 else (v.x, v.y))
    T[ad] = sum(len(p.vertices)-2 for p in o.data.polygons); bpy.ops.export_scene.fbx(filepath=OUT+'/Modeller/'+ad+'.fbx', use_selection=True, mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False); bpy.ops.wm.save_as_mainfile(filepath='/tmp/mr_'+ad+'.blend', copy=True)
# ---- pelvis: sıfır kalça ortası
temizle(); hortum([(-.185, .070, .115, 0), (-.165, .110, .150, 0), (-.13, .142, .180, 0), (-.04, .165, .200, 0), (.05, .160, .200, 0), (.12, .120, .165, 0)], korug=((-.10, .06, .008, 2),), tohum=3, n=48, h=36); halka((0, 0, .12), .158, .012, 'MR_Koyu', oy=1.2); kutu((.168, 0, -.005), (.018, .125, .165), 'MR_Kumas', .008, seg=3); serit([((.180, y, .035), (1, 0, 0)) for y in (-.06, 0, .06)], .020)
for y in (-.050, .050): [kure((.179, y, z), .0055, 'MR_Alu', n=10) for z in (.065, .005, -.055)]
yaz('SM_MR_Pelvis')
# ---- gövde: sıfır bel, yukarı uzar; boyun .47'de
temizle(); GOVDE = [(-.05, .150, .185, 0), (.02, .155, .190, 0), (.12, .160, .205, 0), (.26, .175, .235, .005), (.36, .170, .245, .005), (.44, .140, .200, 0), (.49, .115, .130, 0)]
hortum(GOVDE, n=56, h=60, korug=((.05, .09, .010, 4),), yon=1, tohum=11, us=2.5)
halka((0, 0, .49), .135, .018, 'MR_Alu'); halka((0, 0, .468), .142, .010, 'MR_Koyu')
for s in (-1, 1): halka((0, s*.235, .355), .088, .014, 'MR_Koyu', eks='X').data.transform(Matrix.Translation((0, s*.235, .355)) @ Matrix.Rotation(pi/2, 4, 'Z') @ Matrix.Translation((0, -s*.235, -.355)))
# denetim kutusu (mekanik: anahtarlar ve bir kollu gösterge, ekran yok), altı bağlantı, kayışlar, orta kapak
kutu((.200, 0, .292), (.062, .165, .092), 'MR_Beyaz', .012, seg=3); kutu((.232, -.030, .300), (.008, .060, .038), 'MR_Koyu', .003); kutu((.237, -.030, .300), (.004, .044, .006), 'MR_Alu', .001)
for i in range(3): kutu((.236, .022+i*.024, .304), (.014, .009, .020), 'MR_Alu', .003)
for i in range(4): kure((.232, -.066+i*.044, .262), .0036, 'MR_Koyu', n=8)
for sy in (-1, 1): kutu((.200, sy*.088, .292), (.030, .014, .040), 'MR_Alu', .004)
B = [(-.082, .212, 'MR_Mavi'), (.082, .212, 'MR_Mavi'), (-.092, .142, 'MR_Mavi'), (.092, .142, 'MR_Mavi'), (-.092, .072, 'MR_Kirmizi'), (.092, .072, 'MR_Kirmizi')]
for y, z, m_ in B: baglanti(y, z, m_)
kutu((on(0, .11)+.003, 0, .11), (.016, .070, .215), 'MR_Kumas', .006); serit([((on(0, z)+.011, 0, z), (1, 0, 0)) for z in (.245, .20, .15)], .024); kutu((on(0, .20)+.016, 0, .200), (.010, .034, .026), 'MR_Alu', .003)
for sy in (-1, 1):
    serit([((on(sy*(.075+.075*t), .400-.36*t)+.004, sy*(.075+.075*t), .400-.36*t), yan_yon(sy*(.075+.075*t), .400-.36*t)) for t in [k/12 for k in range(13)]], .026)
    y, z = sy*(.075+.075*.42), .400-.36*.42; kutu((on(y, z)+.010, y, z), (.008, .036, .024), 'MR_Alu', .003)
    y0, z0_ = sy*.092, (.142 if sy < 0 else .072); x0 = on(y0, z0_); m_ = 'MR_Mavi' if sy < 0 else 'MR_Kirmizi'       # bağlı iki hortum
    boru([(x0+.016, y0, z0_), (x0+.040, y0+sy*.004, z0_-.004), (x0+.046, y0+sy*.018, z0_-.026)], .0165, m_, 12)
    boru([(x0+.046, y0+sy*.018, z0_-.022), (x0+.036, y0+sy*.050, z0_-.070), (.070, sy*.238, z0_-.045), (-.06, sy*.245, z0_+.01), (-.20, sy*.215, z0_+.05)], .0155, 'MR_Kumas')
# sırt çantası
def cuval(c, b, pah, t):
    """kumaş kaplı kutu: hafif şişkin, kenarı dikişli"""
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; m_ = o.modifiers.new('s', 'SUBSURF'); m_.subdivision_type = 'SIMPLE'; m_.levels = 4; bpy.ops.object.modifier_apply(modifier='s'); o.data.materials.append(mat('MR_Kumas'))
    for v in o.data.vertices:                                     # köşeleri yuvarlatılmış kutu
        q = Vector([v.co[k]*b[k] for k in range(3)]); i_ = Vector([max(-(b[k]/2-pah), min(b[k]/2-pah, q[k])) for k in range(3)]); d = q-i_; v.co = Vector(c)+i_+(d.normalized()*pah if d.length > 1e-6 else d)
    o.data.update()
    N = [v.normal.copy() for v in o.data.vertices]
    for v, n_ in zip(o.data.vertices, N):
        q = Vector([(v.co[k]-c[k])/(b[k]/2) for k in range(3)]); sis = 1-max(sorted(abs(x) for x in q)[1], 0)**4; w = 1-min(abs(noise.noise(v.co*9+Vector((t, 0, 0))))*3, 1); v.co += n_*(.010*sis-.0055*w*w+.004*noise.noise(v.co*24+Vector((0, t, 0))))
    [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return o
cuval((-.285, 0, .165), (.225, .460, .56), .040, 1.); cuval((-.275, 0, .545), (.200, .400, .165), .036, 7.); kutu((-.405, 0, .13), (.014, .34, .34), 'MR_Kumas', .007); kutu((-.396, 0, .365), (.012, .20, .05), 'MR_Seri', .004)
for s in (-1, 1): kutu((-.408, s*.205, .15), (.012, .022, .46), 'MR_Kayis', .003); kutu((-.414, s*.205, .24), (.010, .034, .024), 'MR_Alu', .003); boru([(-.24, s*.19, .50), (-.06, s*.175, .485), (.07, s*.125, .425)], .013, 'MR_Kayis')
boru([(-.33, .16, .66), (-.33, .165, .80), (-.33, .17, .98)], .0032, 'MR_Koyu'); kutu((-.27, -.13, .630), (.07, .06, .03), 'MR_Turuncu', .008); yaz('SM_MR_Govde')
# ---- kask: sıfır boyun halkası; yuvarlatılmış dikdörtgen vizör
temizle(); kure((-.005, 0, .150), .168, 'MR_Beyaz', (1.02, .98, 1.02), 48); halka((0, 0, .000), .143, .012, 'MR_Mavi'); halka((0, 0, .018), .143, .009, 'MR_Alu'); kutu((.150, 0, .003), (.022, .070, .020), 'MR_Kirmizi', .004); kutu((.160, 0, .003), (.010, .024, .026), 'MR_Alu', .003)
V = []; F = []; nu, nv = 40, 28
for j in range(nv+1):
    for i in range(nu+1):
        u, v = -1+2*i/nu, -1+2*j/nv; k = 4.2; r = (abs(u)**k+abs(v)**k)**(1/k); m_ = max(abs(u), abs(v)); q = m_/r if r > 1e-6 else 1; U, W = u*q, v*q; a, e = U*1.02, W*.60+.02; R = .1745+.012*(1-max(abs(u), abs(v))**6); V.append((-.005+R*1.02*C(e)*C(a), R*.99*C(e)*S(a), .150+R*1.02*S(e)))
F = [(j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]; ag(V, F, 'MR_Vizor')
kn = [i for i in range(nu+1)]+[(j+1)*(nu+1)-1 for j in range(1, nv+1)]+[nv*(nu+1)+i for i in range(nu-1, -1, -1)]+[j*(nu+1) for j in range(nv-1, 0, -1)]; boru([Vector(V[i])*1.0 for i in kn[::4]]+[Vector(V[kn[0]])], .0085, 'MR_Koyu')
for s in (-1, 1): kutu((.02, s*.166, .165), (.06, .022, .05), 'MR_Alu', .008); kutu((.035, s*.120, .262), (.060, .040, .034), 'MR_Koyu', .008, rot=(-s*.75, 0, 0)); kutu((.066, s*.120, .262), (.006, .030, .022), 'MR_Lamba', .002, rot=(-s*.75, 0, 0))
yaz('SM_MR_Kask')
# ---- kol: üst kol .29, önkol .26
temizle(); kure((0, -.006, -.002), .0935, 'MR_Kumas', (1., 1.02, .96), 28); hortum([(-.055, .070, .068, 0), (0, .086, .084, 0), (.07, .080, .078, 0), (.17, .069, .067, 0), (.26, .066, .064, 0), (.315, .060, .058, 0)], korug=((.03, .07, .007, 4), (.275, .07, .008, 5)), tohum=21, n=36, h=48, renk=((.205, .32, 'MR_Gri'),)); kapak_cep((0, .078, -.125), (.080, .022, .085), 'Y', 1); kutu((0, .072, -.185), (.060, .012, .020), 'MR_Seri', .003); yaz('SM_MR_UstKol')
temizle(); hortum([(-.035, .058, .056, 0), (.01, .067, .065, 0), (.09, .066, .063, 0), (.19, .053, .051, 0), (.245, .047, .045, 0)], korug=((.0, .06, .008, 4),), tohum=31, n=36, h=44, renk=((-.05, .055, 'MR_Gri'),)); halka((0, 0, -.234), .0475, .010, 'MR_Kirmizi'); halka((0, 0, -.250), .0475, .009, 'MR_Mavi'); kutu((.044, 0, -.242), (.014, .030, .022), 'MR_Alu', .003); kapak_cep((0, .058, -.135), (.070, .016, .070), 'Y', 1); yaz('SM_MR_Onkol')
# ---- eldiven: hafif kapalı el
temizle(); hortum([(-.01, .043, .041, 0), (.035, .036, .046, .002), (.085, .028, .050, .006), (.105, .020, .044, .008)], 'MR_Eldiven', 36, 30, .002, ((.02, .03, .004, 2),), 41, 2.6)
for i in range(4):
    y = (-.033+i*.022); L_ = (.052, .060, .057, .046)[i]; boru([(.006, y, -.092), (.012, y, -.092-L_*.45), (.030, y*.96, -.092-L_*.85), (.050, y*.92, -.092-L_*.98)], .0118, 'MR_Eldiven'); kure((.052, y*.92, -.092-L_*.98), .0125, 'MR_Lastik', n=12)
boru([(.012, -.042, -.030), (.034, -.056, -.056), (.055, -.050, -.082)], .0130, 'MR_Eldiven'); kure((.057, -.049, -.085), .0135, 'MR_Lastik', n=12); kutu((-.030, .002, -.055), (.008, .060, .050), 'MR_Gri', .003); serit([((.040*C(a), .047*S(a), -.020), (C(a), S(a), 0)) for a in [2*pi*k/20 for k in range(21)]], .012, 'MR_Kayis', .003); yaz('SM_MR_El')
# ---- bacak: uyluk .43, baldır .41
temizle(); hortum([(-.075, .090, .088, 0), (0, .112, .104, 0), (.10, .106, .100, 0), (.26, .088, .085, 0), (.385, .080, .078, 0), (.455, .070, .068, 0)], korug=((.02, .08, .009, 4), (.41, .08, .010, 5)), tohum=51, n=40, h=64, renk=((.335, .46, 'MR_Gri'),)); kapak_cep((.018, .098, -.195), (.130, .044, .170), 'Y', 1); kutu((.018, .108, -.100), (.10, .008, .020), 'MR_Seri', .002); yaz('SM_MR_Uyluk')
temizle(); hortum([(-.045, .068, .066, 0), (.01, .082, .079, .004), (.12, .082, .080, -.006), (.26, .069, .067, 0), (.34, .072, .070, 0), (.375, .066, .064, 0)], korug=((.0, .07, .010, 4), (.33, .06, .006, 2)), tohum=61, n=40, h=60, renk=((-.06, .055, 'MR_Gri'),)); kapak_cep((.076, 0, -.115), (.095, .014, .055), 'X', 1); yaz('SM_MR_Baldir')
# ---- bot: sıfır bilek; taban -.085
temizle(); hortum([(-.075, .030, .030, 0), (-.062, .056, .054, 0), (-.03, .070, .067, 0), (.02, .074, .068, .004), (.05, .088, .060, .022), (.07, .100, .055, .036)], 'MR_Gri', 40, 24, .003, tohum=71)
n = 44; V = []; F = []
def ayak(a, k=1.): x = C(a); y = S(a); return ((.178 if x > 0 else .104)*math.copysign(abs(x)**.82, x)*k+.018, (.068 if x > 0 else .056)*math.copysign(abs(y)**.82, y)*k)
for z, kk in ((.004, .60), (-.020, .92), (-.045, 1.02), (-.058, 1.02)): V += [(*ayak(2*pi*i/n, kk), z) for i in range(n)]
F = [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(3) for i in range(n)]+[tuple(range(n))]; ag(V, F, 'MR_Gri')
V = []
for z, kk in ((-.056, 1.05), (-.060, 1.07), (-.082, 1.07), (-.085, 1.04)): V += [(*ayak(2*pi*i/n, kk), z) for i in range(n)]
F = [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(3) for i in range(n)]+[tuple(range(n)), tuple(range(4*n-1, 3*n-1, -1))]; ag(V, F, 'MR_Lastik', False)
[kutu((-.065+i*.026, 0, -.087), (.012, .10, .010), 'MR_Lastik', .002) for i in range(9)]; 
# üst bot: oluklu burun, iki kayış
V = []; nb = 60
for zz, kk, ol in ((-.058, 1.045, 0.), (-.052, 1.075, 1.), (-.040, 1.075, 1.), (-.028, 1.02, 1.), (-.016, .90, .8), (-.008, .74, .3)):
    for i in range(nb+1): a = -1.45+2.9*i/nb; k_ = kk+.016*ol*max(C(a*11), -.2); x, y = ayak(a, k_); V.append((x, y, zz))
F = [(j*(nb+1)+i, j*(nb+1)+i+1, (j+1)*(nb+1)+i+1, (j+1)*(nb+1)+i) for j in range(5) for i in range(nb)]; ag(V, F, 'MR_Lastik')
for x_, zt, w_ in ((.052, -.006, .064), (.088, -.020, .064)): serit([((x_+.0, w_*S(a), zt-.030+.040*C(a)), (0.2, S(a), C(a))) for a in [-1.75+3.5*k/14 for k in range(15)]], .020)
kutu((.056, .030, .028), (.026, .022, .008), 'MR_Alu', .002, rot=(-.5, 0, 0)); serit([((.078*C(a), .076*S(a), .012), (C(a), S(a), 0)) for a in [2*pi*k/24 for k in range(25)]], .022); yaz('SM_MR_Bot')
print(T, sum(T.values())+sum(T[k] for k in ('SM_MR_UstKol', 'SM_MR_Onkol', 'SM_MR_El', 'SM_MR_Uyluk', 'SM_MR_Baldir', 'SM_MR_Bot')))
