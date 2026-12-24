# Kokpitteki sıfır yerçekimi göstergeleri: kâğıt turna, tahta kukla astronot, teneke roket, pirinç zil. Tamamı bu projede modellendi.
# Başlangıç noktası ipin bağlandığı yer, -Z aşağı, birim cm. Köşe rengi: RGB renk, A = metal.
#   python3 Tools/a9_oyuncak_mesh.py Kaynak_Varliklar/Immersion/Oyuncak
import bpy, sys, math
from mathutils import Vector, Matrix
O = sys.argv[1]; C, S = math.cos, math.sin
KREM, KIRMIZI, SIYAH, AHSAP, PIRINC, TENEKE, TURUNCU, KAGIT, MAVI = (.62, .57, .45, 0), (.42, .035, .02, 0), (.02, .02, .02, 0), (.40, .20, .075, 0), (.62, .38, .10, 1), (.52, .51, .48, 1), (.55, .15, .02, 0), (.66, .12, .07, 0), (.03, .09, .20, 0)
def temiz(): bpy.ops.wm.read_factory_settings(use_empty=True)
P = []
def ag(ad, V, F, renk, yumusak=False):
    m = bpy.data.meshes.new(ad); m.from_pydata([tuple(v) for v in V], [], F); m.validate(); m.update(); a = m.color_attributes.new('Renk', 'BYTE_COLOR', 'CORNER')
    for i, d in enumerate(a.data): r = renk(m.loops[i].vertex_index) if callable(renk) else renk; d.color = r
    for f in m.polygons: f.use_smooth = yumusak
    o = bpy.data.objects.new(ad, m); bpy.context.collection.objects.link(o); P.append(o); return o
def torna(pr, renk, n=28, M=Matrix(), yumusak=True):
    """pr: [(yarıçap, z)...] üstten alta; renk: tek ya da her halka için liste"""
    V, F, R = [], [], []
    for i in range(len(pr)-1):   # her kuşak ayrı köşeli: renk sınırı keskin
        b = len(V); q = renk[i] if isinstance(renk, list) else renk
        for r, z in pr[i:i+2]:
            for k in range(n): a = 2*math.pi*k/n; V.append(M @ Vector((r*C(a), r*S(a), z))); R.append(q)
        for k in range(n): l = (k+1) % n; F.append((b+k, b+n+k, b+n+l, b+l))
    return ag('t', V, F, lambda i: R[i], yumusak)
def kure(c, r, renk, sq=(1, 1, 1), n=20): pr = [(max(r*S(math.pi*k/14), 1e-4), r*C(math.pi*k/14)) for k in range(15)]; return torna(pr, renk, n, Matrix.Translation(c) @ Matrix.Diagonal((*sq, 1)))
def cubuk(a, b, r0, r1, renk, n=16):
    a, b = Vector(a), Vector(b); d = b-a; M = Matrix.Translation(a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); L = d.length; return torna([(1e-4, 0), (r0*.8, 0), (r0, .08*L), (r1, .92*L), (r1*.8, L), (1e-4, L)], renk, n, M)
def yaz(ad, kaynak=.0005):
    bpy.ops.object.select_all(action='DESELECT')
    for o in P: o.select_set(True)
    bpy.context.view_layer.objects.active = P[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = ad; o.data.materials.clear(); m = bpy.data.materials.new('A9_Oyuncak'); o.data.materials.append(m)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=kaynak); bpy.ops.object.mode_set(mode='OBJECT')
    o.scale = (.01,)*3; bpy.ops.object.transform_apply(scale=True); u = sum(len(f.vertices)-2 for f in o.data.polygons)
    bpy.ops.export_scene.fbx(filepath=f'{O}/{ad}.fbx', use_selection=True, apply_unit_scale=True, bake_space_transform=False, axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE', colors_type='LINEAR'); print(ad, u, 'ucgen'); P.clear()
    for q in list(bpy.data.objects): bpy.data.objects.remove(q)
temiz()
# ---- kâğıt turna: katlanmış yüzler, iki yönlü (malzeme çift taraflı)
B, K1, K2 = (.72, .69, .60, 0), (.46, .02, .015, 0), (.28, .012, .010, 0)
def yuz(*v, r=B): ag('k', [Vector(q)*1.25 for q in v], [tuple(range(len(v)))], r)
for y in (1, -1):   # gövde: beyaz kâğıt, altta gölgeli kat
    yuz((0, 0, 0), (2.1, 0, -1.6), (0, y*.55, -2.5)); yuz((0, 0, 0), (0, y*.55, -2.5), (-2.1, 0, -1.6)); yuz((2.1, 0, -1.6), (0, 0, -3.1), (0, y*.55, -2.5), r=(.50, .47, .40, 0)); yuz((-2.1, 0, -1.6), (0, y*.55, -2.5), (0, 0, -3.1), r=(.50, .47, .40, 0))
    # kanat: beyaz kök, kırmızı kuşak, beyaz çizgi, kırmızı uç; yukarı kalkık
    P0, P1 = [(1.35, y*.25, -1.6), (1.15, y*1.4, -.55), (1.0, y*1.7, -.30), (.75, y*2.9, .45), (.55, y*4.3, .75)], [(-1.35, y*.25, -1.6), (-.95, y*1.4, -.55), (-.85, y*1.7, -.30), (-.35, y*2.9, .45), (.35, y*4.3, .75)]
    for k, r in enumerate((B, K1, B, K1)): yuz(P0[k], P1[k], P1[k+1], P0[k+1], r=r)
for y in (.16, -.16):   # uzun ince boyun, kırık gaga, kalkık kuyruk
    yuz((1.9, y, -1.3), (1.2, y, -2.2), (3.2, y*.5, .9), (3.5, y*.4, 1.05)); yuz((3.5, y*.4, 1.05), (3.2, y*.5, .9), (3.35, y*.4, .55), r=K1); yuz((3.5, y*.4, 1.05), (3.35, y*.4, .55), (4.5, 0, .25), r=K1)
    yuz((-1.9, y, -1.3), (-1.2, y, -2.2), (-3.4, y*.6, .7)); yuz((-1.9, y, -1.3), (-3.4, y*.6, .7), (-4.2, 0, 1.5), r=K1)
yaz('SM_OY_Turna')
# ---- tahta kukla: gövde + kask; kol ve bacak ayrı sarkar
cubuk((0, 0, -4.6), (0, 0, -2.5), 1.02, .92, KREM); torna([(1.04, -3.9), (1.07, -3.85), (1.07, -3.6), (1.04, -3.55)], KIRMIZI, 16); kure((0, 0, -1.35), 1.28, KREM); kure((.42, 0, -1.30), .98, SIYAH, (1, .98, .80)); torna([(.60, -2.62), (.74, -2.55), (.74, -2.36), (.60, -2.30)], TENEKE, 18)
ag('kutu', [(x, y, z) for x in (-1.55, -.75) for y in (-.72, .72) for z in (-4.3, -2.5)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)], tuple(v*.8 for v in KREM[:3])+(0,))
ag('gogus', [(x, y, z) for x in (.85, 1.10) for y in (-.40, .40) for z in (-3.45, -2.85)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)], SIYAH); torna([(1e-4, .02), (.10, .02), (.10, -.10), (1e-4, -.10)], PIRINC, 10)
yaz('SM_OY_Kukla')
kure((0, 0, -.05), .30, AHSAP, n=12); cubuk((0, 0, -.1), (0, 0, -1.35), .30, .26, KREM, 12); torna([(.31, -1.02), (.33, -1.0), (.33, -.86), (.31, -.84)], KIRMIZI, 12); kure((0, 0, -1.52), .34, AHSAP, (1, .85, 1), 12); yaz('SM_OY_KuklaKol')
kure((0, 0, -.05), .36, AHSAP, n=12); cubuk((0, 0, -.1), (0, 0, -1.75), .40, .34, KREM, 12); kure((.20, 0, -2.02), .46, SIYAH, (1.35, .85, .62), 12); yaz('SM_OY_KuklaBacak')
# ---- teneke roket
pr = [(1e-4, -.0), (.10, -.02), (.10, -.35), (.36, -1.05), (.66, -1.8), (.84, -2.5), (.90, -3.0), (.92, -3.35), (.92, -5.0), (.84, -5.7), (.66, -6.25), (.60, -6.3), (.72, -6.75), (.50, -6.75), (.40, -6.35), (1e-4, -6.3)]
torna(pr, [PIRINC, PIRINC, KIRMIZI, KIRMIZI, KIRMIZI, KREM, KREM, KREM, KREM, KIRMIZI, SIYAH, TENEKE, TENEKE, SIYAH, SIYAH], 32); torna([(.92, -3.18), (.95, -3.16), (.95, -3.06), (.90, -3.04)], TENEKE, 32)
for k in range(3):
    a = 2*math.pi*k/3+.5; M = Matrix.Rotation(a, 4, 'Z'); t = .05; pr = [(.80, -4.5), (1.75, -5.9), (1.75, -7.0), (1.35, -6.6), (.62, -6.15)]; V = [M @ Vector((x, y, z)) for y in (-t, t) for x, z in pr]; n = len(pr); ag('kanat', V, [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)], KIRMIZI)
for a in (.0, math.pi): M = Matrix.Translation((.90*C(a), .90*S(a), -3.9)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi/2, 4, 'Y'); torna([(.34, -.02), (.36, .05), (.28, .07), (.26, .03)], PIRINC, 20, M); torna([(1e-4, .035), (.27, .035)], MAVI, 20, M)
yaz('SM_OY_Roket')
# ---- pirinç zil
torna([(1e-4, 0), (.16, -.02), (.20, -.18), (.12, -.34), (.30, -.42), (.62, -.62), (.86, -1.05), (.96, -1.7), (1.06, -2.3), (1.34, -2.85), (1.62, -3.05), (1.60, -3.13), (1.42, -3.05), (1.02, -2.5), (.86, -1.7), (.72, -1.0), (1e-4, -.62)], PIRINC, 36); cubuk((0, 0, -.7), (0, 0, -2.7), .05, .05, PIRINC, 8); kure((0, 0, -2.85), .27, PIRINC, n=14); yaz('SM_OY_Zil')
