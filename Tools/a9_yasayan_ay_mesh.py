# Yaşayan Ay modelleri: ay aracı, eski cihazlar. Tamamı bu projede üretildi; ölçüler 1960'ların gerçek araçlarına yakın, işaretler kurgudur.
#   python3 Tools/a9_yasayan_ay_mesh.py Kaynak_Varliklar/Expedition      metre, +Z yukarı, +X ileri
import sys, math, os, random
OUT = os.path.abspath(sys.argv[1]); BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0], OUT + '/Modeller/', '-']
import bpy, bmesh
exec(open(os.path.join(BURA, 'a9_er_mesh_uret.py'), encoding='utf-8').read().split('# ---- Komuta modulu')[0])
from mathutils import Vector
C, S = math.cos, math.sin; random.seed(71)
AL, FO, BE, PA = 'EX_Alu', 'EX_Folyo', 'EX_Beyaz', 'EX_Panel'
nn = [0]
def boru(p, q, r=.018, mat=AL, n=8):
    """iki nokta arası boru"""
    nn[0] += 1; p = Vector(p); q = Vector(q); d = q-p; bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=d.length, location=(p+q)/2)
    o = bpy.context.object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.name = 'boru%d' % nn[0]; o.data.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
    for f in o.data.polygons: f.use_smooth = len(f.vertices) == 4
    return o
def k(c, s, m, **a): nn[0] += 1; return kutu('k%d' % nn[0], c, s, m, **a)
def dondur(ad, prof, n, mats, eksen='y', at=(0, 0, 0)):
    o = lathe(ad, prof, n, mats)
    if eksen == 'y': o.rotation_euler = (pi/2, 0, 0)
    if eksen == 'x': o.rotation_euler = (0, pi/2, 0)
    o.location = at; return o
# ---- ay aracı gövdesi (3,1 m; tekerlek merkezleri x = ±1.14, y = ±0.92, z = 0.41)
yeni()
for s in (-1, 1): boru((-1.35, s*.42, .50), (1.35, s*.42, .50), .032); boru((-1.35, s*.42, .50), (-1.35, -s*.42, .50), .026); boru((1.35, s*.42, .50), (1.35, -s*.42, .50), .026)
for x in (-.9, -.35, .3, .85): boru((x, -.42, .50), (x, .42, .50), .022)
k((-.10, 0, .535), (1.25, .80, .02), AL); k((.42, 0, .47), (.60, .98, .02), AL)
for x in (-1.14, 1.14):
    for s in (-1, 1):
        boru((x-.10, s*.42, .52), (x-.02, s*.80, .43), .016); boru((x+.10, s*.42, .52), (x+.02, s*.80, .43), .016); boru((x, s*.42, .46), (x, s*.80, .38), .014)
        boru((x, s*.46, .72), (x, s*.76, .42), .020, FO)
        for i in range(9):   # çamurluk
            a = math.radians(28 + i*15.5); k((x + .475*C(a), s*.92, .41 + .475*S(a)), (.135, .27, .008), 'EX_Turuncu', ry=-a+pi/2)
for s in (-1, 1):   # koltuklar: boru + dokuma
    y = s*.34
    for d in (-.21, .21): boru((-.46, y+d, .84), (-.02, y+d, .88), .014); boru((-.46, y+d, .84), (-.62, y+d, 1.34), .014); boru((-.40, y+d, .54), (-.40, y+d, .85), .012); boru((-.06, y+d, .54), (-.06, y+d, .87), .012)
    k((-.24, y, .866), (.44, .40, .012), BE, ry=-.09); k((-.545, y, 1.10), (.012, .40, .46), BE, ry=-.31)
    k((.72, y, .52), (.26, .30, .02), AL, ry=-.45)
# kumanda sütunu
boru((.42, 0, .50), (.36, 0, 1.02), .026); k((.38, 0, 1.12), (.13, .34, .24), 'EX_Koyu', ry=-.35)
k((.306, 0, 1.155), (.008, .30, .19), PA, ry=-.35)
boru((-.02, 0, .86), (-.02, 0, 1.02), .014); boru((-.02, -.055, 1.03), (-.02, .055, 1.03), .016, 'EX_Koyu'); k((-.12, 0, .855), (.32, .10, .02), AL)
# aküler, yansıtıcı kapaklar
for y in (-.22, .22): k((1.02, y, .60), (.42, .36, .20), FO); k((1.02, y, .706), (.44, .38, .012), BE)
# arka alet rafı
k((-1.12, 0, .80), (.40, .82, .46), AL); k((-1.12, 0, 1.04), (.42, .84, .02), BE)
for i in range(4): boru((-1.34, -.30+i*.2, .70), (-1.36, -.30+i*.2, 1.42 - .09*(i % 2)), .010)
for y in (-.22, .22): k((-1.35, y, .78), (.12, .28, .22), BE)
# yüksek kazançlı şemsiye anten
boru((1.22, .30, .70), (1.22, .30, 1.95), .018)
o = lathe('canak', [(.02, 0, 0), (.16, .03, .3), (.32, .11, .6), (.45, .22, 1), (.452, .224, 1), (.32, .115, .6), (.16, .034, .3), (.02, .004, 0)], 28, ['EX_Tel']); o.rotation_euler = (0, -.62, 0); o.location = (1.22, .30, 2.02)
for i in range(7): a = 2*pi*i/7; boru((1.22, .30, 2.02), (1.22 + (.45*C(a)*C(.62) - .22*S(.62)), .30 + .45*S(a), 2.02 + .45*C(a)*S(.62) + .22*C(.62)), .004)
boru((1.22, .30, 2.02), (1.22-.30*S(.62), .30, 2.02+.30*C(.62)), .008)
# alçak kazançlı anten, kamera
boru((.55, -.44, .55), (.50, -.44, 1.55), .012); o = lathe('lga', [(.05, 0, 0), (.05, .16, 1), (.0001, .17, 1)], 16, [BE]); o.location = (.50, -.44, 1.55)
boru((1.28, -.28, .60), (1.28, -.28, 1.12), .016); k((1.28, -.28, 1.20), (.22, .13, .12), BE); dondur('mercek', [(.035, 0, 0), (.045, .09, 1), (.0001, .09, 1)], 16, ['EX_Koyu'], 'x', (1.39, -.28, 1.20))
yaz('SM_EX_Arac_Govde')
# ---- tel örgü tekerlek (yarıçap .41, genişlik .23), eksen Y
yeni()
dondur('gobek', [(.0001, -.10, 0), (.10, -.10, .1), (.13, -.06, .3), (.13, .06, .7), (.10, .10, .9), (.0001, .10, 1)], 20, [AL])
dondur('ic', [(.255, -.075, 0), (.265, 0, .5), (.255, .075, 1), (.245, .075, 1), (.25, 0, .5), (.245, -.075, 0)], 28, ['EX_Turuncu'])
for i in range(8): a = 2*pi*i/8; boru((.12*C(a), 0, .12*S(a)), (.25*C(a), 0, .25*S(a)), .012)
dondur('lastik', [(.385, -.115, 0), (.402, -.06, .25), (.408, 0, .5), (.402, .06, .75), (.385, .115, 1)], 44, ['EX_Tel'])
for s in (-1, 1): dondur('kenar%d' % s, [(.26, .0, 0), (.386, .0, 1)], 44, ['EX_Tel'], 'y', (0, s*.115, 0))
for i in range(22):   # ok biçimli titanyum lameller
    a = 2*pi*i/22
    for s in (-1, 1): o = k((.411*C(a + s*.035), s*.055, .411*S(a + s*.035)), (.010, .115, .045), AL, ry=-a); o.rotation_euler = (s*.0, -a, 0)
yaz('SM_EX_Arac_Teker')
# ---- eski insansız iniş aracı (kurgu: Aether Scout 3): üç ayak, direk, kamera, güneş paneli
yeni()
for i in range(3):
    a = 2*pi*i/3 + .5; p = (1.35*C(a), 1.35*S(a), .05); boru((.42*C(a), .42*S(a), .92), p, .024); boru((.30*C(a+.5), .30*S(a+.5), .45), p, .014); boru((.30*C(a-.5), .30*S(a-.5), .45), p, .014)
    o = lathe('t%d' % i, [(.0001, .0, 0), (.15, .0, .2), (.17, .05, .6), (.10, .09, 1), (.0001, .10, 1)], 20, [AL]); o.location = (p[0], p[1], 0)
    b = a+pi/3; boru((.44*C(a), .44*S(a), .92), (.44*C(a+2*pi/3), .44*S(a+2*pi/3), .92), .018); boru((.44*C(a), .44*S(a), .92), (.30*C(b), .30*S(b), .45), .014)
k((.05, .28, .74), (.42, .30, .34), BE, rz=.5); k((-.30, -.12, .72), (.30, .36, .30), BE, rz=-.4); o = lathe('kure', [(.0001, -.22, 0), (.16, -.15, .2), (.22, 0, .5), (.16, .15, .8), (.0001, .22, 1)], 24, [FO]); o.location = (.02, -.05, .52)
lathe('meme', [(.07, .34, 0), (.14, .20, 1), (.13, .20, 1), (.06, .34, 0)], 20, ['EX_Koyu']); boru((0, 0, .92), (0, 0, 2.55), .026)
k((-.10, 0, 2.62), (1.0, .72, .03), PA, ry=-.35); k((.18, 0, 2.18), (.86, .78, .025), AL, ry=.95)
o = lathe('kam', [(.0001, 0, 0), (.11, 0, .1), (.11, .42, .7), (.075, .50, .9), (.0001, .50, 1)], 24, [BE]); o.location = (.34, .22, .95); boru((-.42, .30, .90), (-.95, .72, 1.05), .012); o = lathe('omni', [(.03, 0, 0), (.0001, .26, 1)], 12, [BE]); o.location = (-.95, .72, 1.05)
yaz('SM_EX_Sonda')
# ---- eğilmiş işaret direği: kurgusal Krasnograd ajansının vericisi
yeni(); lathe('g', [(.0001, .52, 0), (.20, .44, .2), (.29, .26, .5), (.24, .08, .8), (.0001, 0, 1)], 28, ['EX_Folyo'])
for i in range(4):
    a = 2*pi*i/4 + .3; P = [(.24*C(a), .24*S(a), .24), (.62*C(a), .62*S(a), .10), (.66*C(a), .66*S(a), .015)]; boru(P[0], P[1], .012); L = .55; k((.50*C(a), .50*S(a), .06), (.62, .38, .012), AL, rz=a, ry=.12)
    boru((.16*C(a+.7), .16*S(a+.7), .46), (.16*C(a+.7)+.12*C(a), .16*S(a+.7)+.12*S(a), 1.20), .006)
yaz('SM_EX_Verici')
# ---- lazer yansıtıcı dizisi
yeni(); k((0, 0, .16), (.48, .48, .05), AL, ry=-.30); k((-.10, 0, .06), (.30, .50, .03), AL)
for i in range(8):
    for j in range(8): x, y = -.19+i*.054, -.19+j*.054; o = dondur('c', [(.019, 0, 0), (.019, .016, 1), (.0001, .010, 1)], 10, ['EX_Cam'], 'z', (x*C(.30) - .03*S(.30), y, .165 + x*S(.30) + .028*C(.30)))
boru((-.16, -.22, .12), (-.16, -.22, .02), .012); boru((-.16, .22, .12), (-.16, .22, .02), .012); boru((.18, .20, .2), (.24, .26, .01), .012); boru((.18, -.20, .2), (.24, -.26, .01), .012); yaz('SM_EX_Yansitici')
# ---- kayıt kutusu: kabloyla bağlı ölçüm istasyonu
yeni(); k((0, 0, .17), (.60, .42, .22), FO); k((0, 0, .29), (.64, .46, .02), BE); k((.05, 0, .305), (.26, .22, .012), PA)
for a_, b_ in ((-1, -1), (-1, 1), (1, -1), (1, 1)): boru((a_*.26, b_*.17, .10), (a_*.33, b_*.23, 0), .012)
boru((-.24, .15, .30), (-.24, .15, 1.35), .011); o = lathe('an', [(.0001, 0, 0), (.045, .02, .3), (.045, .10, .7), (.0001, .12, 1)], 16, [BE]); o.location = (-.24, .15, 1.35)
P = [(.30, 0, .08)] + [(.30 + .22*i, .16*S(i*1.1), .012) for i in range(1, 9)]
for p, q in zip(P, P[1:]): boru(p, q, .008, BE, 6)
o = lathe('alg', [(.0001, 0, 0), (.13, 0, .2), (.13, .12, .7), (.0001, .15, 1)], 20, [FO]); o.location = P[-1][:2] + (0,); yaz('SM_EX_Kayitci')
# ---- çarpma enkazı
yeni()
for i in range(26):
    a = random.random()*2*pi; r = .3+2.6*random.random()**1.6; w, h = random.uniform(.12, .75), random.uniform(.08, .42); o = k((r*C(a), r*S(a), .04+.12*random.random()), (w, h, .012), random.choice([AL, AL, FO, 'EX_Koyu', PA])); o.rotation_euler = (random.uniform(-.7, .7), random.uniform(-.7, .7), random.random()*6)
    bpy.ops.object.modifier_add(type='SIMPLE_DEFORM') if i % 2 else None
    if i % 2:
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=3); bpy.ops.object.mode_set(mode='OBJECT'); m = o.modifiers[-1]; m.deform_method = 'BEND'; m.deform_axis = 'Y'; m.angle = random.uniform(-1.4, 1.4); bpy.ops.object.modifier_apply(modifier=m.name)
o = lathe('tank', [(.0001, -.26, 0), (.19, -.18, .2), (.26, 0, .5), (.19, .16, .8), (.06, .20, 1)], 24, [FO]); o.location = (.5, -.3, .16); o.rotation_euler = (1.0, .4, 0)
for i in range(7): a = random.random()*6.3; boru((.4*C(a), .4*S(a), .03), (1.3*C(a+.4), 1.3*S(a+.4), .06+.25*random.random()), .014)
yaz('SM_EX_Enkaz')
# ---- plaket direği
yeni(); boru((0, 0, -.1), (0, 0, .95), .016); k((0, 0, 1.02), (.02, .34, .22), 'EX_Plaka', ry=-.25); boru((-.18, 0, 0), (0, 0, .55), .010); yaz('SM_EX_Plaket')
