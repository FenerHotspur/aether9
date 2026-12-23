# OPS-01'in dışı: tonoz gövde, kuşaklar, pencere çerçevesi, kapak, ayaklar, anten, küçük güneş paneli, basamak.
#   python3 Tools/a9_oc_dis.py Kaynak_Varliklar/Operations
import sys, os, math, random
OUT = os.path.abspath(sys.argv[1]); BURA = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0], OUT+'/Modeller/', '-']
import bpy, bmesh
from mathutils import Matrix, Vector, Euler, noise
_a = open(os.path.join(BURA, 'a9_oc_mesh.py'), encoding='utf-8').read(); exec(open(os.path.join(BURA, 'a9_er_mesh_uret.py'), encoding='utf-8').read().split('# ---- Komuta modulu')[0])
_l = open(os.path.join(BURA, 'a9_ln_mesh.py'), encoding='utf-8').read(); exec(_l[_l.index('def mat_(n)'):_l.index('def yay(a)')]); exec(_l[_l.index('def kose('):_l.index('# ---------------------------------------------------------------- kabuk')]); exec(_l[_l.index('def birles(L, ad):'):_l.index('kb = birles(')])
C, S = math.cos, math.sin; random.seed(7); A, B_, ZS, X0, X1 = 2.45, 1.38, 1.12, -2.05, 2.05
def pt(t, d=0.): return ((A-d)*C(t), ZS+(B_-d)*S(t))
exec(_a[_a.index('def ad()'):_a.index('def etiket(')]); exec(_a[_a.index('def percin('):_a.index('def grup(')])
BE, FO, KO, AL, TU = 'EX_Beyaz', 'EX_Folyo', 'EX_Koyu', 'EX_Alu', 'EX_Turuncu'; yeni(); D = -.16; PX0, PX1, PZ0, PZ1 = .16, .87, .98, 1.62; DZ = 2.0; TW = math.asin((DZ-ZS)/B_); XR = [X0-.06, -1.03, 0., 1.03, X1+.06]; PERC = []
def yzl(L, m, sm=True, uv=None): return serit(L, m, kapali=False, smooth=sm)
n = 24
for i in range(4):
    a, b = XR[i]+.012, XR[i+1]-.012; pen = i == 2
    # kemer levhaları: dörde bölünmüş, derzli
    t0s = [0, .72, pi/2, pi-.72, pi] if not pen else [TW+.03, pi/2, pi-.72, pi]
    for t0, t1 in zip(t0s, t0s[1:]):
        m = 10; P = lambda t, d: pt(t, D+d); L = [[(x, *P(t0+.008+(t1-t0-.016)*q/m, d)) for q in range(m+1)] for x, d in ((a, .03), (a, 0), (b, 0), (b, .03))]; yzl(L, BE)
        PERC += [((x, *P(t0+(t1-t0)*q/m, 0)), (0, P(t0+(t1-t0)*q/m, 0)[0], P(t0+(t1-t0)*q/m, 0)[1]-ZS)) for q in range(1, m) for x in (a+.05, b-.05)]
    for s in (-1, 1):
        if pen and s > 0: continue
        k(((a+b)/2, s*(A+.16), ZS/2+.04), (b-a, .03, ZS-.10), BE, pah=.006); PERC += [((x, s*(A+.177), z), (0, s, 0)) for x in (a+.05, b-.05) for z in (.16, .42, .68, .94)]
# derzlerin altı koyu
yzl([[(x, *pt(pi*q/40, D+.035)) for q in range(41)] for x in (X0-.05, X1+.05)], KO) if 0 else [yzl([[(x, *pt(t0+(t1-t0)*q/30, D+.035)) for q in range(31)] for x in (xa, xb)], KO) for xa, xb, t0, t1 in ((X0-.05, 0, 0, pi), (0, 1.03, TW+.03, pi), (1.03, X1+.05, 0, pi))]
for s in (-1, 1): [k(((xa+xb)/2, s*(A+.13), ZS/2), (xb-xa, .02, ZS), KO, pah=0) for xa, xb in (((X0, X1),) if s < 0 else ((X0, 0.), (1.03, X1)))]
# pencere cebi
xc, zc, pw, ph = (PX0+PX1)/2, (PZ0+PZ1)/2, PX1-PX0, PZ1-PZ0; ax, bx = .012, 1.018; yw = A+.175
def cevre(w, h, r, y): return [(xc-p, y, zc+q) for p, q in kose(w, h, r, 8)]
R = []
for p, q in kose(pw+.05, ph+.05, .19, 8):
    a = math.atan2(q/(ph/2), p/(pw/2)); u, v = C(a), S(a); m_ = max(abs(u), abs(v)); u, v = u/m_, v/m_; R.append((xc-(u*(xc-ax) if u > 0 else u*(bx-xc)), yw, zc+(v*(DZ+.10-zc) if v > 0 else v*(zc-.08))))
serit([R, cevre(pw+.05, ph+.05, .19, yw)], BE, smooth=False); serit([cevre(pw+.20, ph+.20, .25, yw), cevre(pw+.20, ph+.20, .25, yw+.05), cevre(pw+.16, ph+.16, .235, yw+.065), cevre(pw+.05, ph+.05, .19, yw+.065), cevre(pw-.03, ph-.03, .16, yw+.02), cevre(pw-.03, ph-.03, .16, A+.05)], AL)
PERC += [((xc+p, yw+.065, zc+q), (0, 1, 0)) for p, q in kose(pw+.11, ph+.11, .21, 4)]
yt = pt(TW)[0]; k(((ax+bx)/2, (yt+yw)/2, DZ+.11), (bx-ax+.04, yw-yt+.12, .03), BE, pah=.008)
for x in (ax, bx): mesh(ad(), [(x, yw, ZS-.05), (x, yw, DZ+.10), (x, yt-.05, DZ+.10)]+[(x, *pt(TW*(1-q/6), D+.02)) for q in range(7)], [tuple(range(10))], [[(0, 0)]*10], 0, [BE], smooth=False)
# kuşaklar
def kusak(x, w=.05, d=.06):
    L = []
    for s, dd in ((-w/2, 0), (-w/2, -d), (w/2, -d), (w/2, 0)): L.append([(x+s, y, z) for y, z in [(A-D-dd, .05), (A-D-dd, ZS*.6)]+[pt(pi*q/28, D+dd) for q in range(29)]+[(-A+D+dd, ZS*.6), (-A+D+dd, .05)]])
    serit(L, AL, kapali=False)
[kusak(x) for x in XR]
# uçlar
for x, s in ((X0-.10, -1), (X1+.10, 1)):
    P = [(x, -A-.12, .05)]+[(x, A+.12, .05)]+[(x, *pt(pi*q/40, D+.03)) for q in range(41)]; dolu(P, BE)
    for y in (-1.6, -.8, .8, 1.6): h = ZS+(B_+.1)*math.sqrt(1-(y/(A+.1))**2)-.10; k((x+s*.008, y, h/2+.04), (.016, .07, h-.05), AL, pah=.004); PERC += [((x+s*.017, y, .15+(h-.25)*q/9), (s, 0, 0)) for q in range(10)]
x = X0-.10; yz = lambda P, xx, cz=1.0: [(xx, -y, cz+z) for y, z in P]
serit([yz(kose(1.16, 1.96, .40, 8), x-.004), yz(kose(1.16, 1.96, .40, 8), x-.09), yz(kose(1.10, 1.90, .38, 8), x-.11), yz(kose(.96, 1.76, .32, 8), x-.11), yz(kose(.94, 1.74, .31, 8), x-.03)], AL); dolu(yz(kose(.94, 1.74, .31, 8), x-.035), BE); [k((x-.05, 0, 1.0+z), (.03, .80, .07), AL, pah=.01) for z in (-.5, .5)]
o = torus(ad(), .17, .015, 28, 8, [TU]); o.matrix_world = Matrix.Translation((x-.13, 0, 1.0)) @ Matrix.Rotation(pi/2, 4, 'Y'); [k((x-.13, 0, 1.0), (.014, .32, .018), TU, rot=(a, 0, 0), pah=.003) for a in (.3, .3+pi/2)]; k((x-.08, 0, 1.0), (.10, .05, .05), KO, pah=.006)
for s in (-1, 1): boru(egri([(x-.02, s*.72, .55), (x-.12, s*.72, .60), (x-.12, s*.72, 1.45), (x-.02, s*.72, 1.5)], 5), .016, TU, 8)
k((x-.02, .95, 1.55), (.05, .34, .12), KO, pah=.008); k((x-.047, .95, 1.55), (.004, .28, .07), 'EX_Etiket', pah=0) if 0 else None
# lamba ve basamak
k((x-.07, 0, 2.16), (.12, .30, .07), KO, pah=.01); k((x-.09, 0, 2.12), (.07, .24, .012), 'EX_Lamba', pah=0); k((x-.50, 0, -.10), (.75, 1.1, .03), AL, pah=.006); [k((x-.50+q*.12-.30, 0, -.082), (.02, 1.06, .012), KO, pah=0) for q in range(6)]
# ayaklar ve alt kiriş
for xx in (-1.7, 0, 1.7):
    k((xx, 0, -.05), (.12, 4.7, .14), AL, pah=.01)
    for s in (-1, 1): sil((xx, s*1.9, -.62), .05, .55, AL, 'Z', 14); sil((xx, s*1.9, -.66), .19, .06, AL, 'Z', 24); boru([(xx, s*1.9, -.45), (xx, s*1.2, -.10)], .022, AL, 8)
k((0, 0, -.085), (4.2, 4.85, .06), FO, pah=.01)
for s in (-1, 1): k((0, s*(A+.145), .02), (4.2, .05, .16), FO, pah=.01)
# çatı: anten, kutular, küçük panel
z = ZS+B_+.17; sil((-1.2, .35, z-.10), .035, .5, AL, 'Z', 12); boru([(-1.2, .35, z+.35), (-1.2, .35, z+1.7)], .010, AL, 6); o = lathe(ad(), [(.0001, 0, 0), (.12, .012, .3), (.24, .05, .6), (.33, .10, 1), (.335, .10, 1), (.24, .04, .6), (.0001, -.012, 0)], 28, [BE]); M = Matrix.Translation((-.75, .25, z+.42)) @ Euler((-.5, .7, 0)).to_matrix().to_4x4(); o.matrix_world = M; boru([(-.75, .25, z-.1), (-.75, .25, z+.40)], .022, AL, 8); boru([M @ Vector((0, 0, 0)), M @ Vector((0, 0, .22))], .008, AL, 6)
k((.9, -.3, z-.02), (.70, .5, .16), BE, pah=.02); k((1.5, .45, z-.05), (.35, .35, .20), FO, pah=.02)
for i in range(3): k((-1.35+i*1.35, -A-.62, .86), (1.25, .03, .95), 'EX_Panel', rot=(.62, 0, 0), pah=.004); [boru([(-1.35+i*1.35+q, -A-.62, .86), (-1.35+i*1.35+q, -A-.17, .62)], .014, AL, 6) for q in (-.4, .4)]
boru(egri([(1.95, -A-.17, .5), (2.4, -A-.3, .1), (2.6, -A-.1, -.45), (2.5, -1.2, -.60)], 6), .022, KO, 8)
percin(PERC); bpy.data.materials['OC_Kaburga'].name = AL+'2' if AL in bpy.data.materials else AL
o = birles(list(bpy.context.scene.objects), 'SM_OC_Dis'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
_p = open(os.path.join(BURA, 'a9_ln_mesh.py'), encoding='utf-8').read(); exec(_p[_p.index('def ada(o):'):_p.index('AD = ada(kb)')]); AD = ada(o); b = bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table(); acik = {AD[e.link_faces[0].index] for e in b.edges if len(e.link_faces) == 1}; oy = {}
for f in b.faces:
    if AD[f.index] in acik: d = f.calc_center_median()-Vector((0, 0, 1.1)); oy[AD[f.index]] = oy.get(AD[f.index], 0)+f.normal.dot(d.normalized())*f.calc_area()
bmesh.ops.reverse_faces(b, faces=[f for f in b.faces if AD[f.index] in acik and oy[AD[f.index]] < 0]); b.to_mesh(o.data); b.free()
n0 = [m.name for m in o.data.materials]; i0 = n0.index(AL)
for i, n in enumerate(n0):   # perçinler de alüminyum: tek yuva
    if n != AL and n.startswith(AL):
        for f in o.data.polygons: f.material_index = i0 if f.material_index == i else f.material_index
        o.data.materials.pop(index=i)
print(sum(len(p.vertices)-2 for p in o.data.polygons), [m.name for m in o.data.materials]); bpy.ops.wm.save_as_mainfile(filepath='/tmp/ops_dis.blend')
bpy.ops.export_scene.fbx(filepath=OUT+'/Modeller/SM_OC_Dis.fbx', use_selection=True, mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False)
