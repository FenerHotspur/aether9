# Açılış filmi setleri (Blender bpy, tamamı bu dosyada üretilir; kurgusal, işaretsiz).
#   SM_PR_Uydu     ilk uydu: küre + dört kamçı anten        SM_PR_Roket   üç kademeli taşıyıcı
#   SM_PR_Rampa    rampa, kafes kule, kar                    SM_PR_Motor   dört memeli motor grubu
#   SM_PR_Alev     egzoz konileri (4) SM_PR_AlevTek tek büyük alev       SM_PR_Duman   kamera yönlü duman kartları (-X'ten bakılır)
#   SM_PR_Kontrol  kontrol salonu: konsollar, ekranlar, harita duvarı, oturan operatör siluetleri (+X duvara bakar)
# Kullanım: python a9_prolog_mesh.py <çıktı klasörü>
import sys, os, random
_k = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "a9_er_mesh_uret.py"), encoding="utf-8").read().split("# ---- Komuta modulu")[0]
exec(_k.replace("NASA=sys.argv[2]", "NASA=''").replace("if ad not in('SM_ER_Plazma','SM_ER_Parasut','SM_ER_Okyanus')", "if ad not in('SM_PR_Duman',)"))
random.seed(1957)
def cub(p, q, r, mat):   # iki nokta arası silindir
    p, q = Vector(p), Vector(q); d = q - p; bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=r, depth=d.length, location=(p + q) / 2, rotation=d.to_track_quat('Z', 'Y').to_euler())
    o = bpy.context.object; o.data.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat)); bpy.ops.object.shade_smooth(); return o
def kure(c, r, mat, s=(1, 1, 1), n=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=n, ring_count=n // 2, radius=r, location=c); o = bpy.context.object; o.scale = s; o.data.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat)); bpy.ops.object.shade_smooth(); return o
def levha(ad, c, w, h, mat, yon='x', egim=0):    # yüzü -X'e bakan dikdörtgen (uv: u = +y, v = +z), egim: üst kenar +X'e yatar
    x, y, z = c; k = math.sin(egim); q = math.cos(egim)
    V = [(x - h / 2 * k, y - w / 2, z - h / 2 * q), (x - h / 2 * k, y + w / 2, z - h / 2 * q), (x + h / 2 * k, y + w / 2, z + h / 2 * q), (x + h / 2 * k, y - w / 2, z + h / 2 * q)]
    return mesh(ad, V, [(0, 3, 2, 1)], [[(0, 0), (0, 1), (1, 1), (1, 0)]], 0, [mat], smooth=False)
# ---- uydu
yeni(); kure((0, 0, 0), .29, 'PR_Metal', n=64); torus('hal', .292, .012, 64, 8, ['PR_Koyu'])
for i in range(12): a = pi / 6 * i; kure((.296 * math.cos(a), .296 * math.sin(a), .03), .010, 'PR_Koyu', n=8); kure((.296 * math.cos(a), .296 * math.sin(a), -.03), .010, 'PR_Koyu', n=8)
for i in range(4):
    a = pi / 4 + i * pi / 2; b = (.20 * math.cos(a), .20 * math.sin(a), -.20); cub((b[0] * .9, b[1] * .9, b[2] * .9), (b[0] * 1.35, b[1] * 1.35, b[2] * 1.35), .022, 'PR_Koyu')
    cub((b[0] * 1.3, b[1] * 1.3, b[2] * 1.3), (1.15 * math.cos(a), 1.15 * math.sin(a), -2.35), .006, 'PR_Metal')
yaz('SM_PR_Uydu')
# ---- roket
yeni(); g = lambda a, p, m: (a, p[1] / 36)
lathe('g', [(1.95, 0, 0), (1.95, .6, 0), (1.62, 3.2, 0), (1.5, 6, 0), (1.5, 17.6, 0), (1.52, 17.6, 0), (1.52, 18.3, 0), (1.5, 18.3, 0), (1.42, 18.5, 0), (1.42, 26.2, 0), (1.45, 26.2, 0), (1.45, 26.7, 0), (1.15, 27.6, 0), (1.15, 30.6, 0), (1.32, 31.0, 0), (1.32, 32.6, 0), (1.05, 33.9, 0), (.55, 35.1, 0), (.12, 35.8, 0), (.0001, 35.9, 0)], 72, ['PR_Govde'], 0, g)
for i in range(4):
    a = pi / 4 + i * pi / 2; o = kutu('kan%d' % i, (2.35 * math.cos(a), 2.35 * math.sin(a), 1.5), (1.5, .09, 2.6), 'PR_Koyu', rz=a)
    lathe('m%d' % i, [(.30, 0, 0), (.36, -.25, 0), (.52, -.7, 0), (.62, -1.15, 0), (.58, -1.15, 0), (.30, -.3, 0)], 28, ['PR_Nozul'], x0=(.85 * math.cos(a), .85 * math.sin(a), 0))
for i in range(2): a = i * pi + .4; kutu('kab%d' % i, (1.56 * math.cos(a), 1.56 * math.sin(a), 11), (.16, .30, 13), 'PR_Koyu', rz=a)
yaz('SM_PR_Roket')
# ---- rampa
yeni()
lathe('yer', [(.0001, -.02, 0), (30, -.02, 0), (90, -.6, 0), (260, -3, 0)], 64, ['PR_Kar'], 0, lambda a, p, m: (p[0] * math.cos(a * 2 * pi) / 20, p[0] * math.sin(a * 2 * pi) / 20))
lathe('masa', [(3.0, 0, 0), (3.2, 1.0, 0), (3.2, 1.6, 0), (2.1, 1.6, 0), (2.1, 0, 0)], 32, ['PR_Koyu'])
kx, ky, s = 0, 6.6, 1.5
for ix in (-s, s):
    for iy in (-s, s): cub((kx + ix, ky + iy, 0), (kx + ix * .8, ky + iy * .8, 40), .13, 'PR_Celik')
for k in range(16):
    z0, z1 = k * 2.5, k * 2.5 + 2.5; f0, f1 = 1 - .2 * z0 / 40, 1 - .2 * z1 / 40
    for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        cub((kx + a[0] * s * f1, ky + a[1] * s * f1, z1), (kx + b[0] * s * f1, ky + b[1] * s * f1, z1), .055, 'PR_Celik')
        cub((kx + a[0] * s * f0, ky + a[1] * s * f0, z0), (kx + b[0] * s * f1, ky + b[1] * s * f1, z1), .045, 'PR_Celik')
    if k % 3 == 2: kutu('plat%d' % k, (kx, ky, z1), (3.0 * f1, 3.0 * f1, .08), 'PR_Celik'); kure((kx - s * f1 - .1, ky - s * f1, z1 + .9), .11, 'PR_Lamba', n=10)
for z in (12.5, 22.5, 32.5): kutu('kol%d' % z, (kx, ky - 3.2, z), (.7, 3.2, .5), 'PR_Celik')
for q in ((-26, -20), (-24, 26), (34, -28), (36, 30)):
    cub((q[0], q[1], 0), (q[0], q[1], 17), .14, 'PR_Celik')
    for j in range(3): kure((q[0], q[1] + (j - 1) * .7, 17.2), .22, 'PR_Lamba', n=12)
for x in (-60, -45, 45, 70): kutu('b%d' % x, (60 + abs(x) * .4, x, 2), (12, 16, 5 + abs(x) % 4), 'PR_Koyu')
yaz('SM_PR_Rampa')
# ---- motor grubu (memeler aşağı bakar)
yeni(); lathe('plaka', [(.0001, .5, 0), (2.1, .5, 0), (2.2, .35, 0), (2.2, .15, 0), (.0001, .15, 0)], 64, ['PR_Koyu'])
C4 = [(.95 * math.cos(pi / 4 + i * pi / 2), .95 * math.sin(pi / 4 + i * pi / 2)) for i in range(4)]
for i, (x, y) in enumerate(C4):
    pr = [(.20, .15, 0), (.24, 0, 0), (.17, -.22, 0)]
    for t in [j / 12 for j in range(1, 13)]: pr.append((.17 + .50 * t ** .62, -.22 - 1.35 * t, t))
    pr += [(.645, -1.57, 1), (.60, -1.4, .9), (.40, -.75, .4), (.15, -.25, 0)]
    lathe('m%d' % i, pr, 48, ['PR_Nozul'], x0=(x, y, 0), uvf=lambda a, p, m: (a * 24, p[2]))
    for z, r in ((-.55, .425), (-.9, .53), (-1.25, .615), (-1.56, .675)): torus('h%d%s' % (i, z), r, .022, 40, 8, ['PR_Koyu'], z, 0, (x, y))
    a = math.atan2(y, x); cub((x * 1.25, y * 1.25, .15), (x * 1.32, y * 1.32, -.35), .06, 'PR_Metal'); cub((x * 1.32, y * 1.32, -.35), (x * 1.18, y * 1.18, -.62), .06, 'PR_Metal')
    cub((x * .55, y * .55, .15), (x * .72, y * .72, -.3), .045, 'PR_Metal'); kure((x * 1.38, y * 1.38, .02), .13, 'PR_Metal', n=16)
for i in range(4): a = i * pi / 2; cub((1.0 * math.cos(a), 1.0 * math.sin(a), .1), (.35 * math.cos(a), .35 * math.sin(a), -.35), .05, 'PR_Koyu'); kutu('kut%d' % i, (1.55 * math.cos(a), 1.55 * math.sin(a), -.02), (.32, .5, .3), 'PR_Koyu', rz=a)
yaz('SM_PR_Motor')
yeni()
for i, (x, y) in enumerate(C4): lathe('a%d' % i, [(.60 + .06 * math.sin(t * 9) * (1 - t) - .28 * t * t, -1.5 - 7 * t, t) for t in [j / 24 for j in range(25)]], 32, ['PR_Alev'], x0=(x, y, 0))
yaz('SM_PR_Alev')
yeni(); lathe('a', [(1.5 + 1.9 * t ** .7 - 2.0 * t ** 3, -1.0 - 30 * t, t) for t in [j / 30 for j in range(31)]], 40, ['PR_Alev']); yaz('SM_PR_AlevTek')
# ---- duman kartları: yüzü -X, uv 0..1, UV1.x = tohum
yeni(); V = []; F = []; U = []; U1 = []
for i in range(30):
    y = random.uniform(-1, 1); y = math.copysign(abs(y) ** .8, y) * 30; w = random.uniform(11, 18) + abs(y) * .25; h = w * random.uniform(.62, .85); x = random.uniform(-10, 12); z = h * .36 + random.uniform(-.5, 2.5) * (1 - abs(y) / 40)
    b = len(V); V += [(x, y - w / 2, z - h / 2), (x, y + w / 2, z - h / 2), (x, y + w / 2, z + h / 2), (x, y - w / 2, z + h / 2)]; F.append((b, b + 3, b + 2, b + 1)); U.append([(0, 0), (0, 1), (1, 1), (1, 0)]); U1.append([(i / 30, abs(y) / 40)] * 4)
mesh('d', V, F, U, 0, ['PR_Duman'], U1, smooth=False); yaz('SM_PR_Duman')
# ---- kontrol salonu
yeni()
def beden(no):      # oturan operatör: birleşik gövde (voxel remesh), ceket omuzları, saç ve kulaklık; yüzü ayrıntısız siluet
    n0 = set(bpy.data.objects); uz = [.0, .12, -.05][no]; donus = [.0, .30, -.22][no]; m = 'PR_Siluet'
    kure((.0, 0, .60), .20, m, (.95, 1.0, .75)); kure((.0, 0, .76), .19, m, (.72, .95, 1.05)); kure((.03, 0, .98), .205, m, (.62, 1.05, 1.0)); kure((.03, 0, 1.12), .17, m, (.60, 1.28, .52))
    for y in (-1, 1):
        kure((.03, y * .205, 1.13), .078, m, (1, 1, .95)); cub((.03, y * .215, 1.12), (.12 + uz * .3, y * .27, .88), .056, m); kure((.12 + uz * .3, y * .27, .88), .055, m); cub((.12 + uz * .3, y * .27, .88), (.40 + uz * (y > 0), y * (.17 - .05 * no), .90), .044, m); kure((.43 + uz * (y > 0), y * (.165 - .05 * no), .905), .05, m, (1.3, .8, .55))
        cub((.02, y * .10, .58), (.42, y * .12, .56), .080, m); cub((.42, y * .12, .56), (.40, y * .12, .12), .058, m); kure((.45, y * .12, .06), .07, m, (1.7, .7, .7))
    cub((.035, 0, 1.12), (.055, 0, 1.27), .058, m); hx, hy, hz = .075, donus * .05, 1.365
    kure((hx, hy, hz), .098, m, (1.02, .80, 1.14)); kure((hx + .035, hy + donus * .06, hz - .055), .062, m, (1, .86, 1.0)); kure((hx + .098, hy + donus * .10, hz - .012), .016, m, (1.1, .8, 1.5)); kure((hx - .022, hy, hz + .028), .101, m, (1.0, .84, 1.0))
    for y in (-1, 1): kure((hx - .005, hy + y * .080, hz - .008), .026, m, (1, .5, 1.3))
    ob = [o for o in bpy.data.objects if o not in n0]
    bpy.ops.object.select_all(action='DESELECT')
    for o in ob: o.select_set(True)
    bpy.context.view_layer.objects.active = ob[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); o = bpy.context.object
    for tip, k in (('REMESH', dict(mode='VOXEL', voxel_size=.012)), ('SMOOTH', dict(factor=.6, iterations=7)), ('DECIMATE', dict(ratio=.10))):
        md = o.modifiers.new(tip, tip); [setattr(md, a, b) for a, b in k.items()]; bpy.ops.object.modifier_apply(modifier=tip)
    bpy.ops.object.shade_smooth()
    if not o.data.uv_layers: o.data.uv_layers.new(name='UV0')
    o.data.uv_layers[0].name = 'UV0'; o.data.materials.clear(); o.data.materials.append(bpy.data.materials[m])
    t = torus('kul', .108, .010, 28, 6, ['PR_Koyu']); t.rotation_euler = (0, pi / 2, 0); t.location = (hx - .005, hy, hz + .005); t.scale = (1.08, .84, 1)
    for y in (-1, 1): kure((hx - .005, hy + y * .094, hz - .01), .036, 'PR_Koyu', (1, .5, 1.15), 14)
    cub((hx, hy + .10, hz - .03), (hx + .11, hy + .055, hz - .085), .005, 'PR_Koyu')
    bpy.ops.object.select_all(action='DESELECT')
    for q in [x for x in bpy.data.objects if x not in n0]: q.select_set(True)
    bpy.context.view_layer.objects.active = o; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); return bpy.context.object
BEDEN = [beden(i) for i in range(3)]
kutu('zemin', (0, 0, -.05), (24, 22, .1), 'PR_Zemin'); kutu('tavan', (0, 0, 6.2), (24, 22, .1), 'PR_Zemin'); kutu('duvar', (9.6, 0, 3), (.2, 22, 6.4), 'PR_Konsol')
for sy in (-1, 1): kutu('yan%d' % sy, (0, sy * 10.6, 3), (24, .2, 6.4), 'PR_Konsol')
levha('harita', (9.45, 0, 3.7), 9.6, 3.5, 'PR_Harita'); kutu('cer1', (9.44, 0, 5.52), (.12, 9.9, .12), 'PR_Koyu'); kutu('cer2', (9.44, 0, 1.88), (.12, 9.9, .12), 'PR_Koyu')
for sy in (-1, 1): levha('yanek%d' % sy, (9.45, sy * 7.2, 3.9), 2.6, 2.4, 'PR_Ekran')
for r in range(3):
    x0 = 5.2 - 3.6 * r; z0 = .28 * r
    kutu('bas%d' % r, (x0 - .6, 0, z0 / 2 - .02), (3.6, 17, z0 + .02), 'PR_Zemin')
    for c in range(6):
        y0 = (c - 2.5) * 2.55
        kutu('k%d%d' % (r, c), (x0 + .35, y0, z0 + .42), (.75, 2.3, .84), 'PR_Konsol'); kutu('t%d%d' % (r, c), (x0 - .12, y0, z0 + .80), (.62, 2.3, .06), 'PR_Koyu')
        kutu('u%d%d' % (r, c), (x0 + .52, y0, z0 + 1.12), (.42, 2.3, .56), 'PR_Konsol')
        for j in (-1, 1):
            kutu('ec%d%d%d' % (r, c, j), (x0 + .32, y0 + j * .56, z0 + 1.13), (.06, .66, .48), 'PR_Koyu'); levha('e%d%d%d' % (r, c, j), (x0 + .285, y0 + j * .56, z0 + 1.13), .54, .38, 'PR_Ekran')
        levha('l%d%d' % (r, c), (x0 - .02, y0, z0 + .90), 2.0, .16, 'PR_Lamba', egim=.9)
        if random.random() < .82:      # operatör: sandalye, gövde, omuz, baş, kulaklık
            xp = x0 - .85; yp = y0 + random.uniform(-.25, .25); eg = random.uniform(.0, .16); hz = z0 + random.uniform(-.03, .04)
            kutu('sa%d%d' % (r, c), (xp - .24, yp, hz + .80), (.06, .42, .40), 'PR_Koyu'); kutu('ss%d%d' % (r, c), (xp, yp, hz + .46), (.46, .46, .07), 'PR_Koyu'); cub((xp, yp, hz), (xp, yp, hz + .44), .035, 'PR_Koyu')
            o = BEDEN[random.randrange(3)].copy(); o.data = o.data.copy(); bpy.context.scene.collection.objects.link(o); o.location = (xp, yp, hz); o.rotation_euler = (0, eg * .5, random.uniform(-.22, .22)); o.scale = (random.uniform(.96, 1.05),) * 3
for b in BEDEN: bpy.data.objects.remove(b)
yaz('SM_PR_Kontrol')
