# Görev tableti: elde tutulan, boyası aşınmış metal kutu. Blender'da modellenip saydam zeminle tek resim olarak işlenir; yazılar oyunda camın üstüne basılır.
#   python3 Tools/a9_tablet_uret.py <çıktı.png> [genişlik]      cam: resimde beyaz maske için ikinci argümandan sonra "maske"
import bpy, sys, math, random
from mathutils import Vector
CIK = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 2048; H = W*3//4
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; random.seed(9)
def mal(ad, kur):
    m = bpy.data.materials.new(ad); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']; kur(n, l, b); return m
def boya(renk, esik=.572, cok=1.):
    def k(n, l, b):
        tc = n.new('ShaderNodeTexCoord'); geo = n.new('ShaderNodeNewGeometry')
        def gur(s, d=6., r=.6): t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = s; t.inputs['Detail'].default_value = d; t.inputs['Roughness'].default_value = r; l.new(tc.outputs['Object'], t.inputs['Vector']); return t.outputs['Fac']
        def mat(op, a, c): t = n.new('ShaderNodeMath'); t.operation = op; [l.new(q, t.inputs[i]) if hasattr(q, 'links') else setattr(t.inputs[i], 'default_value', q) for i, q in enumerate((a, c))]; return t.outputs[0]
        def ramp(f, a, c): t = n.new('ShaderNodeMapRange'); t.interpolation_type = 'SMOOTHSTEP'; l.new(f, t.inputs[0]); t.inputs[1].default_value = a; t.inputs[2].default_value = c; return t.outputs[0]
        def mix(f, a, c):
            t = n.new('ShaderNodeMix'); t.data_type = 'RGBA'; l.new(f, t.inputs[0])
            for i, q in ((6, a), (7, c)): (l.new(q, t.inputs[i]) if hasattr(q, 'links') else setattr(t.inputs[i], 'default_value', (*q, 1)))
            return t.outputs[2]
        bev = n.new('ShaderNodeBevel'); bev.inputs['Radius'].default_value = .055; bev.samples = 8; dot = n.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; l.new(bev.outputs[0], dot.inputs[0]); l.new(geo.outputs['Normal'], dot.inputs[1])
        kenar = ramp(dot.outputs['Value'], .999, .90)                       # keskin kenar = 1
        g1, g2, g3 = gur(1.3), gur(7.), gur(34., 8.)
        a = mat('ADD', mat('ADD', mat('MULTIPLY', g2, .55), mat('MULTIPLY', g3, .45)), mat('MULTIPLY', kenar, .34*cok))
        a = mat('ADD', a, mat('MULTIPLY', mat('SUBTRACT', g1, .5), .22))
        astar = ramp(a, esik, esik+.012); metal = ramp(a, esik+.030, esik+.042)
        kir = ramp(mat('ADD', mat('MULTIPLY', gur(3.1), .7), mat('MULTIPLY', g3, .3)), .42, .70)
        c = mix(kir, renk, tuple(x*.50 for x in renk)); c = mix(astar, c, (.50, .47, .39)); c = mix(metal, c, (.42, .41, .39)); l.new(c, b.inputs['Base Color']); l.new(metal, b.inputs['Metallic'])
        r = mat('ADD', mat('MULTIPLY', g2, .35), .30); l.new(r, b.inputs['Roughness'])
        ciz = n.new('ShaderNodeTexNoise'); mp = n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, .5); mp.inputs['Scale'].default_value = (3, 160, 3); l.new(tc.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], ciz.inputs['Vector'])
        bm = n.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = .7; bm.inputs['Distance'].default_value = .02; hh = mat('SUBTRACT', mat('MULTIPLY', ramp(ciz.outputs['Fac'], .70, .78), -.35), mat('MULTIPLY', astar, .6)); l.new(mat('ADD', hh, mat('MULTIPLY', gur(60.), .25)), bm.inputs['Height']); l.new(bm.outputs[0], b.inputs['Normal'])
    return k
def duz(renk, met=0., ruf=.5, isi=None):
    def k(n, l, b):
        b.inputs['Base Color'].default_value = (*renk, 1); b.inputs['Metallic'].default_value = met; b.inputs['Roughness'].default_value = ruf
        if isi: b.inputs['Emission Color'].default_value = (*isi[:3], 1); b.inputs['Emission Strength'].default_value = isi[3]
    return k
GRI = mal('gri', boya((.145, .165, .135))); KOYU = mal('koyu', boya((.030, .031, .032), .635)); CELIK = mal('celik', boya((.30, .30, .29), .55)); LAST = mal('lastik', duz((.018, .018, .018), 0, .8)); TUR = mal('turuncu', boya((.42, .12, .018), .62)); KREM = mal('krem', boya((.50, .46, .36), .64))
CAM = mal('cam', duz((.004, .006, .005), 0, .10)); KAGIT = mal('kagit', boya((.52, .46, .33), .9)); LAMBA = mal('lamba', duz((.05, .22, .07), 0, .3, (.10, .75, .22, 1.2)))
def kutu(ad, x, y, z, w, h, d, m, bev=.04, seg=4, rot=0.):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z), rotation=(0, 0, rot)); o = bpy.context.object; o.name = ad; o.scale = (w, h, d); bpy.ops.object.transform_apply(scale=True, location=False, rotation=False)
    q = o.modifiers.new('b', 'BEVEL'); q.width = bev; q.segments = seg; q.limit_method = 'ANGLE'; o.data.materials.append(m); [setattr(f, 'use_smooth', True) for f in o.data.polygons]; return o
def sil(ad, x, y, z, r, d, m, v=48, bev=.015):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=(x, y, z)); o = bpy.context.object; q = o.modifiers.new('b', 'BEVEL'); q.width = bev; q.segments = 3; q.limit_method = 'ANGLE'; o.data.materials.append(m); [setattr(f, 'use_smooth', True) for f in o.data.polygons]; return o
def oyuk(o, *a, **k):
    c = kutu('kes', *a, **k); c.hide_render = True; c.display_type = 'WIRE'; q = o.modifiers.new('o', 'BOOLEAN'); q.object = c; q.operation = 'DIFFERENCE'; q.solver = 'EXACT'
# birim: 1 = 10 cm. gövde 7.4 x 5.3; cam 5.3 x 3.9
g = kutu('govde', 0, 0, 0, 7.4, 5.3, .62, GRI, .16, 6); oyuk(g, -.35, .10, .30, 5.62, 4.22, .36, GRI, bev=.10)
c = kutu('cerceve', -.35, .10, .26, 5.60, 4.20, .20, KOYU, .05); oyuk(c, -.35, .10, .30, 5.22, 3.86, .5, KOYU, bev=.16)
kutu('cam', -.35, .10, .16, 5.3, 3.95, .06, CAM, .02)
for sx in (-1, 1):
    for sy in (-1, 1): kutu('kose', sx*3.52, sy*2.47, 0, .62, .62, .78, LAST, .14, 5); sil('civ', sx*3.52, sy*2.47, .40, .10, .05, CELIK)
def vida(x, y, a):
    sil('v', x, y, .315, .075, .05, CELIK, bev=.012); kutu('y', x, y, .345, .13, .018, .012, LAST, .001, 1, a)
for i, x in enumerate((-2.6, -1.2, .3, 1.7)): vida(x+.75, 2.42, i*1.3); vida(x, -2.42, i*.8+.4)
for i, y in enumerate((1.3, 0, -1.3)): vida(-3.46, y, i*1.7)
# sağ sütun: sayfa seçici, lamba, hoparlör
sil('halka', 3.08, 1.30, .33, .40, .06, KOYU); sil('dugme', 3.08, 1.30, .46, .31, .28, KREM, 28, .03); kutu('ibre', 3.08, 1.47, .61, .05, .24, .02, TUR, .004, 1)
sil('lh', 3.08, .62, .33, .13, .06, CELIK); sil('lamba', 3.08, .62, .37, .09, .06, LAMBA, bev=.03)
for i in range(3): kutu('tus', 3.08, .10-i*.46, .36, .52, .33, .16, (KREM, KREM, TUR)[i], .035); kutu('yuva', 3.08, .10-i*.46, .30, .64, .43, .05, KOYU, .02)
for i in range(4):
    for j in range(5): sil('d', 2.86+j*.11, -1.56-i*.11, .313, .032, .01, LAST, 12, .002)
kutu('bant', -.45, -2.31, .37, 1.35, .26, .012, KAGIT, .004, 1, -.03)
bpy.ops.object.text_add(location=(-.45, -2.365, .380), rotation=(0, 0, -.03)); t = bpy.context.object; t.data.body = 'AETHER 9  /  CDR'; t.data.size = .17; t.data.align_x = 'CENTER'; t.data.font = bpy.data.fonts.load('/root/.fonts/share-tech-mono-latin-400-normal.ttf'); t.data.materials.append(LAST)
bpy.ops.object.text_add(location=(-3.05, 2.37, .312)); t = bpy.context.object; t.data.body = 'FLIGHT PLAN UNIT'; t.data.size = .10; t.data.font = bpy.data.fonts.load('/root/.fonts/michroma-latin-400-normal.ttf'); t.data.materials.append(KREM)
# ışık: sol üstten sert, sağdan zayıf soğuk dolgu, karanlık oda
def alan(p, s, e, r, hedef=(0, 0, 0)):
    d = bpy.data.lights.new('l', 'AREA'); d.size = s; d.energy = e; d.color = r; o = bpy.data.objects.new('l', d); o.location = p; o.rotation_euler = (Vector(hedef)-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
alan((-6, 6, 6.5), 1.6, 620, (1, .95, .86)); alan((8, -2, 5), 4, 130, (.70, .82, 1)); alan((0, -8, 3), 5, 60, (1, .9, .8))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.05, .055, .06, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); cam.location = (0, 0, 24); cd.lens = 100; cd.sensor_width = 36; sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.render.film_transparent = True; sc.render.resolution_x = W; sc.render.resolution_y = H; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = CIK; bpy.ops.render.render(write_still=True)
