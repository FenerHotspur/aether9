# Mürettebat: eklemli uzay giysisi parçaları. Her parçanın sıfırı üst eklemindedir, parça -Z yönünde uzar (gövde ve kask +Z). Yüzü +X. Metre.
#   python3 Tools/a9_mr_mesh.py Kaynak_Varliklar/Crew
# Özgün tasarım; gerçek amblem ve bayrak yoktur.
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
def hortum(L, m='MR_Kumas', n=36, h=44, kiris=.004, korug=(), tohum=0., us=2.3, yon=-1, kapak=True):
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
            p = Vector((ca*1.4, sa*1.4, z*9+tohum)); w = noise.noise(p*1.5)*.55+noise.noise(Vector((ca*1.1, sa*1.1, z*34+tohum*3)))*.8*(1-min(ic, 1)*.6); r = 1+(k+kiris*w)/max((rx+ry)/2, .01)
            V.append((x*r+dx, y_*r, yon*z))
    for j in range(h):
        for i in range(n): a, b = j*n+i, j*n+(i+1) % n; q = (a, b, b+n, a+n); F.append(q if yon < 0 else q[::-1])
    if kapak:
        for j, s in ((0, 1), (h, -1)): c = len(V); z = z0 if j == 0 else z1; V.append((kes(z, L)[2], 0, yon*z)); F += [((c, j*n+(i+1) % n, j*n+i) if (s > 0) == (yon < 0) else (c, j*n+i, j*n+(i+1) % n)) for i in range(n)]
    return ag(V, F, m)
def halka(c, r, t, m, eks='Z', oy=1., n=40, k=10):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=t, major_segments=n, minor_segments=k, location=(0, 0, 0)); o = bpy.context.object; o.data.materials.append(mat(m))
    if eks == 'X': o.data.transform(Matrix.Rotation(pi/2, 4, 'Y'))
    o.data.transform(Matrix.Diagonal((1, oy, 1, 1))); o.data.transform(Matrix.Translation(c)); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return o
def kutu(c, s, m, pah=.012, rot=None, seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.data.transform(Matrix.Diagonal((*s, 1))); b = o.modifiers.new('b', 'BEVEL'); b.width = min(pah, min(s)*.45); b.segments = seg; bpy.ops.object.modifier_apply(modifier='b')
    if rot: o.data.transform(__import__('mathutils').Euler(rot).to_matrix().to_4x4())
    o.data.transform(Matrix.Translation(c)); o.data.materials.append(mat(m)); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return o
def boru(P, r, m, n=10):
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.resolution_u = 8; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(P)-1)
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
temizle(); hortum([(-.13, .150, .185, 0), (-.04, .165, .200, 0), (.05, .160, .200, 0), (.12, .120, .165, 0)], korug=((-.10, .06, .008, 2),), tohum=3); halka((0, 0, .12), .158, .012, 'MR_Koyu', oy=1.2); kutu((.165, 0, .02), (.02, .10, .06), 'MR_Kumas', .01); yaz('SM_MR_Pelvis')
# ---- gövde: sıfır bel, yukarı uzar; boyun .47'de
temizle(); hortum([(-.05, .150, .185, 0), (.02, .155, .190, 0), (.12, .160, .205, 0), (.26, .175, .235, .005), (.36, .170, .245, .005), (.44, .140, .200, 0), (.49, .115, .130, 0)], n=44, h=54, korug=((.05, .09, .010, 4),), yon=1, tohum=11, us=2.5)
halka((0, 0, .49), .135, .018, 'MR_Alu'); halka((0, 0, .468), .142, .010, 'MR_Koyu')
for s in (-1, 1): halka((0, s*.235, .355), .088, .014, 'MR_Koyu', eks='X').data.transform(Matrix.Translation((0, s*.235, .355)) @ Matrix.Rotation(pi/2, 4, 'Z') @ Matrix.Translation((0, -s*.235, -.355)))
# göğüs kutusu, bağlantılar
kutu((.205, 0, .20), (.085, .235, .150), 'MR_Beyaz', .014); kutu((.251, 0, .235), (.010, .17, .05), 'MR_Koyu', .003); kutu((.257, 0, .235), (.004, .15, .034), 'MR_Ekran', .001)
for i in range(5): kutu((.252, -.08+i*.04, .165), (.016, .018, .018), 'MR_Kirmizi' if i == 2 else 'MR_Alu', .004)
for s in (-1, 1):
    halka((.180, s*.105, .345), .028, .008, 'MR_Mavi' if s < 0 else 'MR_Kirmizi', eks='X'); kutu((.178, s*.105, .345), (.02, .03, .03), 'MR_Alu', .006)
    boru([(.185, s*.105, .345), (.245, s*.150, .30), (.215, s*.215, .24), (.06, s*.262, .24), (-.12, s*.20, .25)], .0135, 'MR_Koyu')
kutu((.150, .165, .40), (.012, .075, .05), 'MR_Seri', .004, rot=(0, -.28, 0))
# sırt çantası
kutu((-.285, 0, .215), (.235, .475, .66), 'MR_Beyaz', .045, seg=4); kutu((-.27, 0, .600), (.20, .40, .13), 'MR_Beyaz', .035, seg=4); kutu((-.406, 0, .20), (.012, .36, .40), 'MR_Kumas', .006); kutu((-.408, 0, .44), (.012, .20, .06), 'MR_Seri', .004)
for s in (-1, 1): kutu((-.40, s*.205, .20), (.016, .022, .50), 'MR_Koyu', .004); boru([(-.24, s*.20, .55), (-.04, s*.18, .50), (.10, s*.13, .42), (.155, s*.115, .30)], .016, 'MR_Koyu')
boru([(-.33, .16, .66), (-.33, .165, .80), (-.33, .17, .98)], .0032, 'MR_Koyu'); kutu((-.27, -.13, .675), (.07, .06, .03), 'MR_Turuncu', .008); yaz('SM_MR_Govde')
# ---- kask: sıfır boyun halkası; yuvarlatılmış dikdörtgen vizör
temizle(); kure((-.005, 0, .150), .168, 'MR_Beyaz', (1.02, .98, 1.02), 48); halka((0, 0, .008), .140, .016, 'MR_Alu')
V = []; F = []; nu, nv = 40, 28
for j in range(nv+1):
    for i in range(nu+1):
        u, v = -1+2*i/nu, -1+2*j/nv; k = 4.2; r = (abs(u)**k+abs(v)**k)**(1/k); m_ = max(abs(u), abs(v)); q = m_/r if r > 1e-6 else 1; U, W = u*q, v*q; a, e = U*1.02, W*.60+.02; R = .1745+.012*(1-max(abs(u), abs(v))**6); V.append((-.005+R*1.02*C(e)*C(a), R*.99*C(e)*S(a), .150+R*1.02*S(e)))
F = [(j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]; ag(V, F, 'MR_Vizor')
kn = [i for i in range(nu+1)]+[(j+1)*(nu+1)-1 for j in range(1, nv+1)]+[nv*(nu+1)+i for i in range(nu-1, -1, -1)]+[j*(nu+1) for j in range(nv-1, 0, -1)]; boru([Vector(V[i])*1.0 for i in kn[::4]]+[Vector(V[kn[0]])], .0085, 'MR_Koyu')
for s in (-1, 1): kutu((.02, s*.166, .165), (.06, .022, .05), 'MR_Alu', .008); kutu((.045, s*.150, .285), (.055, .040, .030), 'MR_Koyu', .008); kutu((.075, s*.150, .285), (.006, .030, .020), 'MR_Lamba', .002)
yaz('SM_MR_Kask')
# ---- kol: üst kol .29, önkol .26
temizle(); hortum([(-.055, .070, .068, 0), (0, .086, .084, 0), (.07, .080, .078, 0), (.17, .069, .067, 0), (.26, .066, .064, 0), (.315, .060, .058, 0)], korug=((.03, .07, .007, 4), (.275, .05, .007, 3)), tohum=21); kutu((0, .078, -.135), (.055, .010, .055), 'MR_Seri', .003); yaz('SM_MR_UstKol')
temizle(); hortum([(-.035, .058, .056, 0), (.01, .067, .065, 0), (.09, .066, .063, 0), (.19, .053, .051, 0), (.245, .047, .045, 0)], korug=((.0, .05, .007, 3),), tohum=31); halka((0, 0, -.238), .047, .011, 'MR_Mavi'); halka((0, 0, -.252), .046, .007, 'MR_Alu'); kutu((.0, .060, -.135), (.085, .012, .07), 'MR_Beyaz', .004); yaz('SM_MR_Onkol')
# ---- eldiven: hafif kapalı el
temizle(); hortum([(-.01, .043, .041, 0), (.035, .036, .046, .002), (.085, .028, .050, .006), (.105, .020, .044, .008)], 'MR_Eldiven', 28, 22, .002, ((.02, .03, .004, 2),), 41, 2.6)
for i in range(4):
    y = (-.033+i*.022); L_ = (.052, .060, .057, .046)[i]; boru([(.006, y, -.092), (.012, y, -.092-L_*.45), (.030, y*.96, -.092-L_*.85), (.050, y*.92, -.092-L_*.98)], .0118, 'MR_Eldiven'); kure((.052, y*.92, -.092-L_*.98), .0125, 'MR_Lastik', n=12)
boru([(.012, -.042, -.030), (.034, -.056, -.056), (.055, -.050, -.082)], .0130, 'MR_Eldiven'); kure((.057, -.049, -.085), .0135, 'MR_Lastik', n=12); yaz('SM_MR_El')
# ---- bacak: uyluk .43, baldır .41
temizle(); hortum([(-.075, .090, .088, 0), (0, .112, .104, 0), (.10, .106, .100, 0), (.26, .088, .085, 0), (.385, .080, .078, 0), (.455, .070, .068, 0)], korug=((.02, .08, .009, 4), (.41, .06, .010, 3)), tohum=51, h=56); kutu((.030, .092, -.20), (.12, .035, .15), 'MR_Kumas', .014); kutu((.030, .111, -.155), (.10, .006, .030), 'MR_Seri', .002); yaz('SM_MR_Uyluk')
temizle(); hortum([(-.045, .068, .066, 0), (.01, .082, .079, .004), (.12, .082, .080, -.006), (.26, .069, .067, 0), (.34, .072, .070, 0), (.375, .066, .064, 0)], korug=((.0, .06, .010, 3), (.33, .06, .006, 2)), tohum=61, h=54); yaz('SM_MR_Baldir')
# ---- bot: sıfır bilek; taban -.085
temizle(); hortum([(-.03, .070, .067, 0), (.02, .074, .068, .004), (.05, .088, .060, .022), (.07, .100, .055, .036)], 'MR_Kumas', 32, 16, .003, tohum=71)
n = 44; V = []; F = []
def ayak(a, k=1.): x = C(a); y = S(a); return ((.168 if x > 0 else .098)*math.copysign(abs(x)**.82, x)*k+.018, (.060 if x > 0 else .050)*math.copysign(abs(y)**.82, y)*k)
for z, kk in ((-.012, .62), (-.034, .90), (-.052, 1.), (-.058, 1.)): V += [(*ayak(2*pi*i/n, kk), z) for i in range(n)]
F = [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(3) for i in range(n)]+[tuple(range(n))]; ag(V, F, 'MR_Kumas')
V = []
for z, kk in ((-.056, 1.05), (-.060, 1.07), (-.082, 1.07), (-.085, 1.04)): V += [(*ayak(2*pi*i/n, kk), z) for i in range(n)]
F = [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(3) for i in range(n)]+[tuple(range(n)), tuple(range(4*n-1, 3*n-1, -1))]; ag(V, F, 'MR_Lastik', False)
[kutu((-.065+i*.026, 0, -.087), (.012, .10, .010), 'MR_Lastik', .002) for i in range(9)]; kutu((.055, 0, -.018), (.035, .135, .018), 'MR_Koyu', .004); yaz('SM_MR_Bot')
print(T, sum(T.values())+sum(T[k] for k in ('SM_MR_UstKol', 'SM_MR_Onkol', 'SM_MR_El', 'SM_MR_Uyluk', 'SM_MR_Baldir', 'SM_MR_Bot')))
