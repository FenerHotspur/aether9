# Seyir odasının içi: 2001 dönemi uzay tasarımından esinlenen özgün oda (beyaz kemer, ışık veren tavan, parlak zemin, kırmızı deri koltuklar).
#   python3 Tools/a9_ln_mesh.py Kaynak_Varliklar/Moonbase <PolyHaven klasörü> [taslak]
# Kabuk bu projede üretildi; eşyalar Poly Haven (CC0, Tools/a9_ln_indir.py). Işık burada pişer (Cycles, dolaylı ışık dahil), oyunda ek yük getirmez:
#   kabuk : UV1 -> T_LN_Isik.png (karekök, tavan değeri ISIK_UST)      eşya : UV1 = (karekök parlaklık, sıcaklık), doku gerekmez
import sys, os, json, math, random
OUT = os.path.abspath(sys.argv[1]); PH = os.path.abspath(sys.argv[2])+'/'; TASLAK = 'taslak' in sys.argv; BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0], OUT+'/Modeller/', '-']; os.makedirs(OUT+'/Dokular', exist_ok=True)
import bpy
from mathutils import Matrix, Vector, Euler
exec(open(os.path.join(BURA, 'a9_er_mesh_uret.py'), encoding='utf-8').read().split('# ---- Komuta modulu')[0])
C, S = math.cos, math.sin; random.seed(2001); R = 2.38; Z0 = .95; ZF = .30; X0, X1 = -2.70, 1.0; ISIK_UST = 4.0
PA, CE, ZE, IS, KO, AL, KS, KP = 'LN_Panel', 'LN_Cerceve', 'LN_Zemin', 'LN_Isik', 'LN_Koyu', 'LN_Alu', 'LN_Konsol', 'LN_Kapi'
yeni()
def mat_(n): return bpy.data.materials.get(n) or bpy.data.materials.new(n)
def k(c, s, m, rot=(0, 0, 0), pah=.012, seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.data.transform(Matrix.Diagonal((*s, 1)))
    if pah and min(s) > pah*2.2: b = o.modifiers.new('b', 'BEVEL'); b.width = pah; b.segments = seg; bpy.ops.object.modifier_apply(modifier='b')
    me = o.data; me.materials.append(mat_(m)); uv = me.uv_layers.active.data
    for p in me.polygons:
        p.use_smooth = True; n = p.normal; a = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices: v = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = ((v.y, v.z) if a == 0 else (v.x, v.z) if a == 1 else (v.x, v.y))
    me.uv_layers[0].name = 'UV0'; me.set_sharp_from_angle(angle=.9); o.matrix_world = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4(); return o
def yay(a): return R*C(a), Z0+R*S(a)
def dilim(a0, a1, x0, x1, r, kal, m, n=6, pah=.012):
    """kemer yüzeyine oturan kavisli levha: iç yüzü r yarıçapında, kenarları pahlı"""
    V = []; F = []; U = []; da = pah/r; xs = [x0, x0+pah, x1-pah, x1]; an = [a0, a0+da]+[a0+da+(a1-a0-2*da)*i/n for i in range(1, n)]+[a1-da, a1]; q = len(an)
    for i, a in enumerate(an):
        for j, x in enumerate(xs): e = i in (0, q-1) or j in (0, 3); rr = r+pah if e else r; V.append((x, rr*C(a), Z0+rr*S(a)))
    for i in range(q-1):
        for j in range(3): f = (i*4+j, i*4+j+1, (i+1)*4+j+1, (i+1)*4+j); F.append(f); U.append([(V[t][0], r*an[t//4]) for t in f])
    b = len(V)
    kenar = [i*4 for i in range(q)]+[(q-1)*4+j for j in (1, 2)]+[i*4+3 for i in range(q-1, -1, -1)]+[2, 1]; g = len(kenar)
    for t in kenar: x, y, z = V[t]; a = math.atan2(z-Z0, y); V.append((x, (r+kal)*C(a), Z0+(r+kal)*S(a)))
    for i in range(g): i2 = (i+1) % g; f = (kenar[i], kenar[i2], b+i2, b+i); F.append(f); U.append([(0, 0)]*4)
    o = mesh('d%d' % random.randrange(9**9), V, F, U, 0, [m]); o.data.set_sharp_from_angle(angle=1.2); return o
def kose(w, h, r, n=6):
    """yuvarlak köşeli dikdörtgen çizgisi (y, z), merkez 0"""
    P = []
    for cy, cz, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, pi/2), (-w/2+r, -h/2+r, pi), (w/2-r, -h/2+r, 3*pi/2)): P += [(cy+r*C(a0+pi/2*i/n), cz+r*S(a0+pi/2*i/n)) for i in range(n+1)]
    return P
def serit(L, m, kapali=True, smooth=True):
    """aynı sayıda noktalı 3B çizgiler arasında yüzey"""
    n = len(L[0]); V = [p for l in L for p in l]; F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(L)-1) for i in range(n if kapali else n-1)]
    o = mesh('s%d' % random.randrange(9**9), V, F, [[(V[t][0]+V[t][1], V[t][2]) for t in f] for f in F], 0, [m], smooth=smooth); o.data.set_sharp_from_angle(angle=.7); return o
def dolu(P, m): return mesh('p%d' % random.randrange(9**9), P, [tuple(range(len(P)))], [[(p[0]+p[1], p[2]) for p in P]], 0, [m], smooth=False)
# ---------------------------------------------------------------- kabuk
N = 5; W = (X1-X0)/N; A0, A1 = .80, pi-.80   # ışıklı tavanın açıları
for i in range(N):
    a, b = X0+i*W+.012, X0+(i+1)*W-.012
    for t0, t1 in ((-.02, .36), (.375, A0-.035), (pi-A0+.035, pi-.375), (pi-.36, pi+.02)): dilim(t0, t1, a, b, R-.028, .05, PA)
    for j in range(3): g = (A1-A0)/3; dilim(A0+j*g+.021, A0+(j+1)*g-.021, a+.030, b-.030, R-.004, .02, IS, pah=.004)
for i in range(N+1): x = X0+i*W; dilim(A0-.022, A1+.022, max(X0, x-.042), min(X1, x+.042), R-.075, .10, CE, n=22, pah=.016)
for j in range(4): a = A0+j*(A1-A0)/3; dilim(a-.0185, a+.0185, X0, X1, R-.060, .09, CE, n=1, pah=.014)
dilim(-.05, pi+.05, X0, X1, R+.03, .02, KO, n=40, pah=.004)                              # derzlerin arkası
[k(((X0+X1)/2, s*(R+.02), (ZF+Z0)/2), (X1-X0, .03, Z0-ZF), KO, pah=0) for s in (-1, 1)]
[k((X0+(i+.5)*W, s*(R-.004), ZF+.10+.27), (W-.024, .03, .52), PA) for i in range(N) for s in (-1, 1)]
[k(((X0+X1)/2, s*(R-.012), ZF+.045), (X1-X0-.04, .02, .045), IS, pah=0) for s in (-1, 1)]   # zemin dibinde ışık çizgisi
kemer = [(X1-.02, yay(pi*i/40)[0]*1.008, Z0+(yay(pi*i/40)[1]-Z0)*1.008) for i in range(41)]
def halkax(x, r0, r1, m): serit([[(x, r*C(pi*i/40), Z0+r*S(pi*i/40)) for i in range(41)] for r in (r0, r1)], m, kapali=False)
halkax(X1+.004, R-.09, R+.06, CE); serit([[(x, (R-.09)*C(pi*i/40), Z0+(R-.09)*S(pi*i/40)) for i in range(41)] for x in (X1+.004, X1-.10)], CE, kapali=False)
# zemin: tek parça, ön yarım daire
on = [(X1+(R+.02)*S(pi*i/24), -(R+.02)*C(pi*i/24)) for i in range(25)]; PZ = [(X0, -R-.02)]+on+[(X0, R+.02)]
mesh('zemin', [(x, y, ZF) for x, y in PZ], [tuple(range(len(PZ)))], [[(x, y) for x, y in PZ]], 0, [ZE], smooth=False)
# ön parapet: ışık çizgisi, panel, geniş yuvarlak küpeşte
def onde(r, z, n=36): return [(X1+r*S(pi*i/n), -r*C(pi*i/n), z) for i in range(n+1)]
serit([onde(R-.03, ZF+.09), onde(R-.03, Z0-.06)], PA, kapali=False); serit([onde(R-.012, ZF+.02), onde(R-.012, ZF+.07)], IS, kapali=False); serit([onde(R+.01, ZF), onde(R+.01, Z0)], KO, kapali=False)
serit([onde(r, z) for r, z in ((R+.02, Z0-.05), (R-.14, Z0-.05), (R-.165, Z0-.035), (R-.170, Z0-.015), (R-.155, Z0+.004), (R-.12, Z0+.010), (R+.06, Z0+.010))], CE, kapali=False)
# arka duvar, kapı
dolu([(X0, R*C(pi*i/40), Z0+R*S(pi*i/40)) for i in range(41)]+[(X0, -R, ZF), (X0, R, ZF)], PA)
def yz(P, x, cz=ZF+1.09): return [(x, y, cz+z) for y, z in P]
serit([yz(kose(1.44, 2.32, .30), X0+.001), yz(kose(1.44, 2.32, .30), X0+.06), yz(kose(1.40, 2.28, .28), X0+.08), yz(kose(1.22, 2.10, .22), X0+.08), yz(kose(1.18, 2.06, .20), X0+.06), yz(kose(1.18, 2.06, .20), X0-.02)], CE)
serit([yz(kose(1.53, 2.41, .34), X0+.012), yz(kose(1.455, 2.335, .305), X0+.012)], IS); dolu(yz(kose(1.18, 2.06, .20), X0+.012), KP)
serit([yz(kose(.60, .60, .299), X0+.014, ZF+1.42), yz(kose(.58, .58, .289), X0+.034, ZF+1.42), yz(kose(.48, .48, .239), X0+.034, ZF+1.42), yz(kose(.46, .46, .229), X0+.016, ZF+1.42)], AL); dolu(yz(kose(.46, .46, .229), X0+.016, ZF+1.42), KO)
k((X0+.05, -.44, ZF+1.0), (.035, .035, .34), AL, pah=.012); [k((X0+.03, -.44, ZF+1.0+s*.13), (.05, .02, .02), AL, pah=.004) for s in (-1, 1)]
k((X0+.012, .98, ZF+1.12), (.024, .16, .26), KS, pah=.008); [k((X0+.027, .98, ZF+1.17-i*.05), (.008, .09, .022), (IS, AL, 'LN_Kirmizi')[i], pah=.002) for i in range(3)]
# konsollar: yerden kopuk, beyaz
for s in (-1, 1):
    y = s*(R-.32); xa, xb = -2.45, -.62; xm = (xa+xb)/2; k((xm, y+s*.03, ZF+.07), (xb-xa-.16, .40, .14), KO, pah=0); k((xm, y, ZF+.41), (xb-xa, .50, .56), KS, pah=.045, seg=4)
    for j in range(3): w = (xb-xa-.12)/3; k((xa+.06+(j+.5)*w, y-s*.253, ZF+.41), (w-.012, .012, .46), KS, pah=.005); k((xa+.06+(j+.5)*w, y-s*.262, ZF+.60), (w-.14, .010, .014), KO, pah=0)
ZK = ZF+.69
# AETHER9 WORLD RADIO: fırçalı alüminyum yüz, kehribar kadran
rx, ry = -1.15, R-.30; k((rx, ry, ZK+.17), (.70, .30, .32), 'LN_Radyo', pah=.03, seg=3); k((rx, ry-.151, ZK+.17), (.62, .012, .25), AL, pah=.005); k((rx-.09, ry-.158, ZK+.235), (.38, .008, .075), 'MB_Ekran', pah=0); k((rx-.12, ry-.164, ZK+.235), (.006, .006, .070), 'LN_Kirmizi', pah=0)
def dugme(x, z, r, kal=.034): o = lathe('dg%d' % random.randrange(9**9), [(.0001, kal, 0), (r*.86, kal, .3), (r, kal-.005, .5), (r, 0, 1)], 32, [KO]); o.data.set_sharp_from_angle(angle=.8); o.matrix_world = Matrix.Translation((x, ry-.157, z)) @ Matrix.Rotation(pi/2, 4, 'X')
[dugme(rx+a, ZK+.105, r) for a, r in ((-.24, .036), (-.12, .022), (-.05, .022), (.05, .036))]
for i in range(9): k((rx+.215, ry-.160, ZK+.075+i*.023), (.14, .006, .009), KO, pah=0)
# ---------------------------------------------------------------- eşyalar
KABUK = list(bpy.context.scene.objects); HEDEF = {'chess_set': 9000, 'tea_set_01': 3000, 'potted_plant_04': 5000}
def oku(ad, sec=None):
    j = json.load(open(PH+ad+'/'+ad+'.gltf'))
    for m in j['materials']: m['pbrMetallicRoughness'] = {}; [m.pop(q, None) for q in ('normalTexture', 'occlusionTexture', 'emissiveTexture', 'extensions')]
    [j.pop(q, None) for q in ('images', 'textures', 'samplers')]; [j.pop(q, None) for q in ('extensionsUsed', 'extensionsRequired')]; g = PH+ad+'/_yalin.gltf'; json.dump(j, open(g, 'w'))
    once = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=g); os.remove(g); L = [o for o in bpy.data.objects if o not in once]; V, F, U, MI, adlar = [], [], [], [], []
    for o in L:
        if o.type != 'MESH' or o.name.startswith('Icosphere') or (sec and not sec(o.name)): continue
        me = o.data; me.calc_loop_triangles(); b = len(V); V += [o.matrix_world @ v.co for v in me.vertices]; uv = me.uv_layers[0].data
        for t in me.loop_triangles:
            n = me.materials[t.material_index].name.split('.')[0]; n = {'modern_ceiling_globe': 'LN_Kure', 'modern_ceiling_lamp_01_glass': 'LN_Kure', 'wall_clock_glass': None}.get(n, 'PH_'+n)
            if n is None: continue
            if n not in adlar: adlar.append(n)
            F.append([b+i for i in t.vertices]); U.append([tuple(uv[l].uv) for l in t.loops]); MI.append(adlar.index(n))
    [bpy.data.objects.remove(o) for o in L]; me = bpy.data.meshes.new('ph_'+ad); me.from_pydata([tuple(v) for v in V], [], F); [me.materials.append(mat_(n)) for n in adlar]; q = me.uv_layers.new(name='UV0').data
    for p, u, m in zip(me.polygons, U, MI): p.material_index = m; p.use_smooth = True; [setattr(q[l], 'uv', x) for l, x in zip(p.loop_indices, u)]
    o = bpy.data.objects.new('ph', me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; [x.select_set(False) for x in bpy.context.selected_objects]; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.mesh.delete_loose(); bpy.ops.object.mode_set(mode='OBJECT'); n0 = len(me.polygons); h = HEDEF.get(ad, 10**9)
    if n0 > h: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = h/n0; bpy.ops.object.modifier_apply(modifier='d')
    o.data.set_sharp_from_angle(angle=.7); print(ad, n0, len(o.data.polygons), adlar); s = o.data.copy(); s.use_fake_user = True; bpy.data.objects.remove(o); return s
def e(s, c, rz=0., ol=1.): o = bpy.data.objects.new('e', s.copy()); bpy.context.collection.objects.link(o); o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(ol, 4); return o
def ortala(s): xs = [v.co for v in s.vertices]; m = Vector([(min(v[i] for v in xs)+max(v[i] for v in xs))/2 for i in range(2)]+[min(v[2] for v in xs)]); s.transform(Matrix.Translation(-m)); return s
koltuk = oku('mid_century_lounge_chair')
def koltuk_ayir(me):
    """deri kırmızı, ahşap kabuk beyaz lake olur, ayak metal kalır: parça başına doku rengiyle ayrılır"""
    from PIL import Image; import numpy as np
    I = np.asarray(Image.open(PH+'mid_century_lounge_chair/textures/mid_century_lounge_chair_diff_2k.jpg').convert('RGB').resize((512, 512)), dtype=np.float32)/255; uv = me.uv_layers[0].data; AD = ada_(me); T = {}
    for p, a in zip(me.polygons, AD): u = sum((uv[l].uv for l in p.loop_indices), Vector((0, 0)))/len(p.loop_indices); T.setdefault(a, []).append((p.area, I[min(511, int((1-u.y) % 1*512)), min(511, int(u.x % 1*512))]))
    [me.materials.append(mat_('PH_koltuk_'+n)) for n in ('deri', 'kabuk', 'ayak')]; S_ = {}
    for a, L in T.items():
        g = sum(q[0] for q in L); r = sum(q[0]*q[1] for q in L)/g; doy = (r.max()-r.min())/max(r.max(), 1e-3); S_[a] = 3 if doy < .16 or r[0] < .17 else (2 if r[0] > .33 else 1); print('koltuk parça', len(L), round(g, 3), [round(float(x), 2) for x in r], S_[a])
    for p, a in zip(me.polygons, AD): p.material_index = S_[a]
def ada_(me):
    P = list(range(len(me.vertices)))
    def bul(a):
        while P[a] != a: P[a] = P[P[a]]; a = P[a]
        return a
    for ed_ in me.edges: a, b = map(bul, ed_.vertices); P[a] = b
    return [bul(p.vertices[0]) for p in me.polygons]
koltuk_ayir(koltuk); [e(koltuk, (-.20, s*.84, ZF), pi/2+s*.10*-1, .96) for s in (-1, 1)]
e(oku('coffee_table_round_01'), (1.28, 0, ZF), .5, .84); ZM = ZF+.491*.84
e(oku('chess_set'), (1.30, .02, ZM), pi/2-.12, .72)
f = ortala(oku('tea_set_01', lambda n: 'cup_small_01' in n)); t = ortala(oku('tea_set_01', lambda n: 'saucer_circular_04' in n)); [(e(t, (1.02, s*.36, ZM), s, .72), e(f, (1.02, s*.36, ZM+.007), s*2+.5, .72)) for s in (-1, 1)]
e(oku('ceramic_vase_01'), (-2.08, R-.34, ZK), .7, 1.05); e(oku('potted_plant_04'), (-.90, -R+.36, ZK), .9, 1.25); saat = oku('wall_clock'); e(saat, (X0+.004, -1.30, ZF+1.72), pi/2, 1.05)
kure = oku('modern_ceiling_lamp_01'); [e(kure, (-2.02, s*1.36, Z0+math.sqrt((R-.06)**2-1.36**2)-1.165*.82), 0, .82) for s in (-1, 1)]
ESYA = [o for o in bpy.context.scene.objects if o not in KABUK]
# ---------------------------------------------------------------- ışık pişirme
RENK = {PA: (.80, .80, .78), CE: (.84, .84, .82), ZE: (.62, .62, .60), KO: (.03, .03, .032), AL: (.55, .55, .55), KS: (.82, .82, .80), KP: (.62, .63, .62), 'LN_Kirmizi': (.45, .02, .015), 'LN_Radyo': (.10, .10, .10), 'MB_Ekran': (.3, .16, .03),
        'PH_koltuk_deri': (.26, .016, .014), 'PH_koltuk_kabuk': (.78, .77, .74), 'PH_koltuk_ayak': (.5, .5, .5), 'PH_coffee_table_round_01': (.60, .60, .60), 'PH_chess_set_board': (.35, .35, .35), 'PH_chess_set_pieces_white': (.7, .7, .68), 'PH_chess_set_pieces_black': (.03, .03, .03), 'PH_ceramic_vase_01': (.8, .8, .78), 'PH_potted_plant_04': (.4, .42, .33), 'PH_tea_set_01': (.8, .8, .78), 'PH_wall_clock': (.7, .7, .7), 'PH_modern_ceiling_lamp_01': (.8, .8, .8)}
SC = bpy.context.scene; SC.render.engine = 'CYCLES'; SC.cycles.device = 'CPU'; w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
for m in bpy.data.materials:
    m.use_nodes = True; T = m.node_tree; T.nodes.clear(); o = T.nodes.new('ShaderNodeOutputMaterial')
    if m.name in (IS, 'LN_Kure'): b = T.nodes.new('ShaderNodeEmission'); b.inputs[0].default_value = (1., .955, .885, 1) if m.name == IS else (1., .84, .62, 1); b.inputs[1].default_value = 5.2 if m.name == IS else 7.
    else: b = T.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value = (*RENK.get(m.name, (.5, .5, .5)), 1)
    T.links.new(b.outputs[0], o.inputs[0])
def birles(L, ad):
    [o.select_set(False) for o in bpy.context.selected_objects]; [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); o = bpy.context.object; o.name = ad; o.data.name = ad
    for u in list(o.data.uv_layers):
        if u.name != 'UV0': o.data.uv_layers.remove(u)
    return o
kb = birles(KABUK, 'SM_MB_LOUNGE_Ic'); es = birles(ESYA, 'SM_MB_LOUNGE_Esya')
def yuzle(o, ice):
    """yüzler odaya baksın: levhalar kapalı olmadığı için yön ışın yerine oda merkezine göre seçilir"""
    me = o.data; import bmesh; b = bmesh.new(); b.from_mesh(me); c = Vector((-.6, 0, 1.5)); cv = [f for f in b.faces if ice(f, c)]; bmesh.ops.reverse_faces(b, faces=cv); b.to_mesh(me); b.free()
bpy.context.view_layer.objects.active = kb; [o.select_set(False) for o in bpy.context.selected_objects]; kb.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
MA = [m.name for m in kb.data.materials]
def ada(o):
    me = o.data; P = list(range(len(me.vertices)))
    def bul(a):
        while P[a] != a: P[a] = P[P[a]]; a = P[a]
        return a
    for ed in me.edges: a, b = map(bul, ed.vertices); P[a] = b
    return [bul(p.vertices[0]) for p in me.polygons]
AD = ada(kb); oy = {}
for p, a in zip(kb.data.polygons, AD):   # açık levhalarda ada başına oylama: yüzlerin çoğu merkeze bakmalı
    if MA[p.material_index] in (PA, CE, ZE, IS, KO, KP): oy.setdefault(a, [0., 0.]); q = p.normal.dot((Vector((-.6, 0, 1.5))-p.center).normalized())*p.area; oy[a][0] += q; oy[a][1] += abs(q)
kapali = {}
for ed in kb.data.edges: pass
import bmesh
b = bmesh.new(); b.from_mesh(kb.data); b.faces.ensure_lookup_table(); acik = set()
for ed in b.edges:
    if len(ed.link_faces) == 1: acik.add(AD[ed.link_faces[0].index])
bmesh.ops.reverse_faces(b, faces=[f for f in b.faces if AD[f.index] in acik and oy.get(AD[f.index], [1])[0] < 0]); b.to_mesh(kb.data); b.free()
# UV1: kabuk için ışık haritası
BOY = 1024 if TASLAK else 2048   # 2048: köşe gölgeleri keskin
l1 = kb.data.uv_layers.new(name='UV1'); kb.data.uv_layers.active = l1; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.05, island_margin=3/BOY, area_weight=.4, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=3/BOY, rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
im = bpy.data.images.new('isik', BOY, BOY, float_buffer=True, alpha=False)
for m in kb.data.materials: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
SC.cycles.samples = 24 if TASLAK else 40; SC.cycles.use_denoising = False; SC.cycles.max_bounces = 10; SC.cycles.diffuse_bounces = 10; SC.cycles.sample_clamp_indirect = 4
bk = SC.render.bake; bk.use_pass_direct = True; bk.use_pass_indirect = True; bk.use_pass_color = False; bk.margin = 6; bk.margin_type = 'EXTEND'
import numpy as np, time
t0 = time.time(); [o.select_set(False) for o in bpy.context.selected_objects]; kb.select_set(True); bpy.context.view_layer.objects.active = kb; bpy.ops.object.bake(type='DIFFUSE'); print('kabuk pişti %.0f sn' % (time.time()-t0))
A = np.array(im.pixels[:], dtype=np.float32).reshape(BOY, BOY, -1)[..., :3]
np.save('/tmp/ln_ham.npy', A); import cv2; exec(open(os.path.join(BURA, 'a9_ln_suz.py'), encoding='utf-8').read()); suz(A, ISIK_UST, OUT+'/Dokular/T_LN_Isik.png'); print('ışık ort %.2f, %%99 %.2f' % (A[A.sum(2) > 0].mean(), np.percentile(A, 99)))
# eşya: köşe başına
for m in es.data.materials: pass
ca = es.data.color_attributes.new('isik', 'FLOAT_COLOR', 'POINT'); es.data.color_attributes.active_color = ca; bk.target = 'VERTEX_COLORS'; SC.cycles.samples = 48 if TASLAK else 600; SC.cycles.use_denoising = False
[o.select_set(False) for o in bpy.context.selected_objects]; es.select_set(True); bpy.context.view_layer.objects.active = es; t0 = time.time(); bpy.ops.object.bake(type='DIFFUSE'); print('eşya pişti %.0f sn' % (time.time()-t0))
q = np.zeros(len(es.data.vertices)*4, dtype=np.float32); ca.data.foreach_get('color', q); q = q.reshape(-1, 4)[:, :3]; L = q @ np.array([.3, .59, .11]); sic = np.clip(q[:, 0]/np.maximum(q[:, 2], 1e-4)-1, 0, 2)/2; E1 = np.clip(np.sqrt(L/ISIK_UST), 0, 1)
# saat kadranının köşeleri çerçevenin içinde kalır ve kararır: kadran duvarın ışığını alır
for ad in ('PH_wall_clock', 'PH_chess_set_board'):   # satranç tahtasının büyük üçgenleri de aynı nedenle lekelenir
    sm = [i for i, m in enumerate(es.data.materials) if m.name == ad]; sv = np.array(sorted({v for p in es.data.polygons if p.material_index in sm for v in p.vertices})); E1[sv] = np.maximum(E1[sv], np.percentile(E1[sv], 85)*.92)
l1 = es.data.uv_layers.new(name='UV1'); vi = np.zeros(len(es.data.loops), dtype=np.int32); es.data.loops.foreach_get('vertex_index', vi); l1.data.foreach_set('uv', np.stack([E1[vi], sic[vi]], 1).astype(np.float32).ravel()); es.data.color_attributes.remove(ca)
json.dump({'ISIK_UST': ISIK_UST}, open(OUT+'/Dokular/T_LN_Isik.json', 'w'))
for o in (kb, es):
    o.data.uv_layers.active_index = 0; [x.select_set(False) for x in bpy.context.selected_objects]; o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=OUT+'/Modeller/'+o.name+'.fbx', use_selection=True, mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False); print(o.name, sum(len(p.vertices)-2 for p in o.data.polygons), [m.name for m in o.data.materials])
bpy.ops.wm.save_as_mainfile(filepath='/tmp/lounge.blend')
