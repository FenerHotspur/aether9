# Ay aracı, ikinci sürüm: tel örgü tekerlek, bükülmüş çamurluk (biri harita kâğıdı ve bantla onarılmış), dokuma koltuk, alet askısı, kablolar, torbalar.
# Tamamı bu projede modellendi; ölçüler 1971 aracına yakın, işaretler kurgudur. Oyuna bağlı ölçüler değişmez: teker x ±1.14, y ±.92, yarıçap .41; göz (-.34, -.34, 1.58).
#   python3 Tools/a9_arac_mesh.py Kaynak_Varliklar/Expedition      metre, +Z yukarı, +X ileri
import sys, math, os, random
OUT = os.path.abspath(sys.argv[1]); BURA = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0], OUT + '/Modeller/', '-']
import bpy
exec(open(os.path.join(BURA, 'a9_er_mesh_uret.py'), encoding='utf-8').read().split('# ---- Komuta modulu')[0])
from mathutils import Vector, Matrix, Euler
C, S = math.cos, math.sin; random.seed(1971); nn = [0]
AL, KR, TU, KO, KU, FO, TE, PA, BA = 'EX_ArAlu', 'EX_ArKrem', 'EX_ArTuruncu', 'EX_ArKoyu', 'EX_ArKumas', 'EX_ArFolyo', 'EX_ArTel', 'EX_Panel', 'EX_ArBant'
mt = lambda m: bpy.data.materials.get(m) or bpy.data.materials.new(m)
def ad_(p): nn[0] += 1; return p+str(nn[0])
def hat(P, r, m, n=8, kapali=False, yum=3):
    """bükülmüş boru: köşeler yumuşatılır, kesit sürekli"""
    P = [Vector(p) for p in P]
    for _ in range(yum if len(P) > 2 else 0):
        Q = [P[0]]
        for a, b in zip(P, P[1:]): Q += [a.lerp(b, .25), a.lerp(b, .75)]
        P = Q+[P[-1]]
    V, F, U = [], [], []; t0 = (P[1]-P[0]).normalized(); u = t0.orthogonal().normalized(); L = 0
    for i, p in enumerate(P):
        t = ((P[min(i+1, len(P)-1)]-P[max(i-1, 0)])).normalized(); u = (u-t*u.dot(t)).normalized(); v = t.cross(u); L += (p-P[i-1]).length if i else 0
        for j in range(n): a = 2*pi*j/n; V.append(tuple(p+u*C(a)*r+v*S(a)*r))
    for i in range(len(P)-1):
        for j in range(n): F.append((i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j)); U.append([(0, 0)]*4)
    b = len(V); V += [tuple(P[0]), tuple(P[-1])]; e = (len(P)-1)*n
    for j in range(n): F += [(b, (j+1) % n, j), (b+1, e+j, e+(j+1) % n)]; U += [[(0, 0)]*3]*2
    return mesh(ad_('h'), V, F, U, 0, [m])
def k(c, s, m, rot=(0, 0, 0), pah=.008, seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.data.transform(Matrix.Diagonal((*s, 1))); o.name = ad_('k')
    if pah and min(s) > pah*2.2: b = o.modifiers.new('b', 'BEVEL'); b.width = pah; b.segments = seg; bpy.ops.object.modifier_apply(modifier='b')
    o.data.materials.append(mt(m)); o.matrix_world = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4(); return o
def don(prof, n, m, M=Matrix()): o = lathe(ad_('l'), [(max(r, 1e-4), z, i/len(prof)) for i, (r, z) in enumerate(prof)], n, [m]); o.matrix_world = M; return o
def yon(c, d): return Matrix.Translation(c) @ Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()
def torba(c, s, m=KU, tohum=0):
    """dolu bez torba: köşeleri şişkin, üstü katlı"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12); o = bpy.context.object; r = random.Random(tohum)
    for v in o.data.vertices:
        x, y, z = v.co; f = [math.copysign(abs(q)**.45, q) for q in (x, y, z)]; g = 1+.05*S(7*x+tohum)+.05*S(9*z+5*y+tohum); v.co = (f[0]*s[0]/2*g, f[1]*s[1]/2*g, f[2]*s[2]/2*(1 if z < 0 else .94+.08*S(8*x+tohum)))
    for f in o.data.polygons: f.use_smooth = True
    o.data.materials.append(mt(m)); o.location = c; return o
def vida(c, d, r=.008, m=AL): don([(0, r*.7), (r*.8, r*.6), (r, 0)], 8, m, yon(c, d))
# ================================================================ gövde
yeni()
for s in (-1, 1): hat([(-1.40, s*.30, .50), (-1.40, s*.44, .50), (1.40, s*.44, .50), (1.40, s*.30, .50)], .030, AL, 10, yum=2)
for x in (-1.40, 1.40): hat([(x, -.31, .50), (x, .31, .50)], .030, AL, 10)
for x in (-.95, -.62, -.08, .40, .82): hat([(x, -.44, .50), (x, .44, .50)], .022, AL)
for x in (-.62, .82): [k((x, s*.44, .50), (.09, .085, .085), KR, pah=.012) for s in (-1, 1)]; [vida((x+e, s*.485, .50), (0, s, 0)) for s in (-1, 1) for e in (-.025, .025)]     # katlama menteşeleri
def oluklu(x0, x1, y0, y1, z, m, n):
    """oluklu döşeme sacı"""
    V, F, U = [], [], []; N = n*4
    for i in range(N+1): y = y0+(y1-y0)*i/N; q = z+(.009 if i % 4 in (1, 2) else 0); V += [(x0, y, q), (x1, y, q), (x0, y, q-.006), (x1, y, q-.006)]
    for i in range(N): a, b = i*4, i*4+4; F += [(a, a+1, b+1, b), (a+2, b+2, b+3, a+3)]; U += [[(0, 0)]*4]*2
    for a in (0, N*4): F.append((a, a+2, a+3, a+1)); U.append([(0, 0)]*4)
    mesh(ad_('o'), V, F, U, 0, [m], smooth=False)
for s in (-1, 1): oluklu(-.60, .80, min(s*.06, s*.42), max(s*.06, s*.42), .528, AL, 7)
k((.10, 0, .535), (1.38, .10, .03), KR, pah=.006); [vida((-.5+i*.3, 0, .55), (0, 0, 1)) for i in range(5)]
# askı: çift salıncak, burulma çubuğu, amortisör, tekerlek motoru
for x in (-1.14, 1.14):
    for s in (-1, 1):
        for dz, r in ((.055, .015), (-.045, .015)): hat([(x-.13, s*.43, .50+dz), (x-.015, s*.79, .42+dz*.8), (x+.13, s*.43, .50+dz)], r, AL, 8, yum=2)
        hat([(x, s*.47, .73), (x, s*.62, .575)], .024, KR, 12); hat([(x, s*.62, .575), (x, s*.77, .42)], .013, AL, 10); [don([(.0, -.012), (.030, -.012), (.030, .012), (0, .012)], 14, AL, yon((x, s*.47+s*t*.15, .73-t*.155), (0, s*.70, -.72))) for t in (0, .95)]
        don([(0, 0), (.095, 0), (.105, .02), (.105, .10), (.085, .13), (0, .13)], 22, KR, yon((x, s*.665, .41), (0, s, 0))); [vida((x+.075*C(a), s*.662, .41+.075*S(a)), (0, -s, 0), .007) for a in [i*pi/3 for i in range(6)]]
        hat([(x+.05, s*.68, .50), (x+.06, s*.58, .58), (x+.09, s*.44, .55), (x*.9, s*.30, .53)], .008, KO, 6)
def camurluk(x, s, a0, a1, m, w=.29, eg=0):
    V, F, U = [], [], []; n = 18; R = .492
    for i in range(n+1):
        a = math.radians(a0+(a1-a0)*i/n)
        for j, (dy, dr) in enumerate(((-w/2, -.055), (-w/2+.012, -.012), (-w/4, .004), (0, .008), (w/4, .004), (w/2-.012, -.012), (w/2, -.055))): V.append((x+(R+dr)*C(a), s*.92+dy, .41+(R+dr)*S(a)+eg*i/n*dy))
    for i in range(n):
        for j in range(6): F.append((i*7+j, i*7+j+1, i*7+j+8, i*7+j+7)); U.append([(i/n, j/6), (i/n, (j+1)/6), ((i+1)/n, (j+1)/6), ((i+1)/n, j/6)])
    mesh(ad_('c'), V, F, U, 0, [m]); [hat([(x+(R-.02)*C(math.radians(q)), s*.80, .41+(R-.02)*S(math.radians(q))), (x+.05*C(math.radians(q)), s*.70, .58)], .009, AL, 6) for q in (62, 118)]
for x in (-1.14, 1.14):
    for s in (-1, 1): sag = x < 0 and s > 0; camurluk(x, s, 22 if not sag else 62, 158 if x > 0 else 172 if not sag else 172, TU)
# sağ arka: kopan parçanın yerine dört harita levhası, kelepçe ve gümüş bant
for i in range(4):
    a = math.radians(60-i*13.5); M = Matrix.Translation((-1.14+.505*C(a), .92+(i % 2)*.012-.006, .41+.505*S(a))) @ Matrix.Rotation(-a+pi/2+.05*(-1)**i, 4, 'Y') @ Matrix.Rotation(.04*(-1)**i, 4, 'Z'); o = k((0, 0, 0), (.150, .285, .0025), 'EX_ArHarita', pah=0); o.matrix_world = M
    for e in (-1, 1): o = k((0, 0, 0), (.155, .034, .0032), BA, pah=0); o.matrix_world = M @ Matrix.Translation((0, e*.118, .0012)) @ Matrix.Rotation(.05*e, 4, 'Z')
    o = k((0, 0, 0), (.036, .292, .0036), BA, pah=0); o.matrix_world = M @ Matrix.Translation((-.066, 0, .0016)) @ Matrix.Rotation(.06*(i-1.5), 4, 'Z')
for e in (-1, 1): k((-1.14+.505*C(1.08), .92+e*.10, .41+.505*S(1.08)+.012), (.07, .018, .022), KO, (0, -.45, 0), .004)
# koltuklar: boru iskelet, dokuma kayış
for s in (-1, 1):
    y = s*.34
    for d in (-.215, .215):
        hat([(-.02, y+d, .895), (-.44, y+d, .845), (-.50, y+d, .86), (-.655, y+d, 1.36)], .0145, AL, 10, yum=2); hat([(-.42, y+d, .53), (-.42, y+d, .85)], .012, AL); hat([(-.06, y+d, .53), (-.06, y+d, .888)], .012, AL)
    hat([(-.02, y-.215, .895), (.0, y-.18, .90), (.0, y+.18, .90), (-.02, y+.215, .895)], .0145, AL, 10); hat([(-.655, y-.215, 1.36), (-.67, y-.16, 1.405), (-.67, y+.16, 1.405), (-.655, y+.215, 1.36)], .0145, AL, 10)
    for i in range(6): k((-.055-i*.072, y, .895-i*.0086), (.058, .435, .006), KU, (0, -.12, 0), .002, 1); k((-.520-i*.0247, y, .935+i*.079), (.006, .435, .062), KU, (0, -.302, 0), .002, 1)
    for i in range(5): k((-.23, y-.16+i*.08, .884), (.40, .046, .006), KU, (0, -.12, 0), .002, 1); k((-.585, y-.16+i*.08, 1.13), (.006, .046, .45), KU, (0, -.302, 0), .002, 1)
    hat([(-.36, y-.225, .87), (-.20, y-.10, .925), (-.20, y+.10, .925), (-.36, y+.225, .87)], .011, TU, 6); k((-.19, y, .932), (.055, .075, .022), KO, pah=.005)     # kemer ve tokası
    k((.70, y, .56), (.24, .29, .018), AL, (0, -.55, 0), .005); [k((.62+i*.055, y, .528+i*.034), (.012, .28, .016), KO, (0, -.55, 0), .003) for i in range(4)]; hat([(.50, y+s*.17, .53), (.50, y+s*.17, .80), (.46, y+s*.17, .83), (.46, y+s*.05, .83)], .010, TU, 8)
    torba((-.30, y, .69), (.34, .34, .20), KU, 3+s)
# kumanda: sütun, eğik yüzlü pano, T kol, kol dayama
hat([(.44, 0, .52), (.40, 0, .80), (.37, 0, 1.02)], .028, AL, 12)
M = Matrix.Translation((.36, 0, 1.14)) @ Matrix.Rotation(-.42, 4, 'Y')
def kp(c, s, m, pah=.006, rot=(0, 0, 0)): o = k((0, 0, 0), s, m, pah=pah); o.matrix_world = M @ Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4()
kp((0, 0, 0), (.15, .38, .27), KR, .018); kp((-.077, 0, .0), (.006, .35, .245), KO, .002); kp((-.03, 0, .150), (.13, .40, .012), KR, .004)
for y, z, r in ((-.115, .062, .036), (-.03, .062, .036), (.055, .062, .036), (.13, .066, .024)):
    don([(r*1.18, 0), (r*1.18, .008), (r, .011), (r, .005), (0, .005)], 22, AL, M @ yon((-.080, y, z), (-1, 0, 0))); o = k((0, 0, 0), (.002, .004, r*.8), TU, pah=0); o.matrix_world = M @ Matrix.Translation((-.0865, y, z)) @ Matrix.Rotation(y*9, 4, 'X') @ Matrix.Translation((0, 0, r*.35))
for i in range(6): z = -.045; hat([M @ Vector((-.080, -.135+i*.054, z)), M @ Vector((-.108, -.135+i*.054, z+(.012 if i % 3 else -.012)))], .0042, AL, 6); kp((-.082, -.135+i*.054, z-.030), (.002, .034, .009), KR, 0)
for i in range(3): don([(.019, 0), (.017, .016), (0, .017)], 14, KO, M @ yon((-.080, -.10+i*.10, -.095), (-1, 0, 0)))
hat([(-.08, 0, .58), (-.08, 0, .80), (-.05, 0, .885)], .020, AL, 10); k((-.20, 0, .895), (.34, .105, .026), KU, (0, -.03, 0), .012, 3); k((-.03, 0, .905), (.10, .12, .05), KO, pah=.012, seg=3); hat([(-.02, 0, .92), (-.01, 0, 1.025)], .010, AL); hat([(-.01, -.062, 1.03), (-.01, .062, 1.03)], .017, KO, 12)
# aküler: folyo gövde, aynalı ışınım yüzü, biri aralık bez kapak
for s in (-1, 1):
    k((1.04, s*.215, .615), (.44, .37, .22), FO, pah=.02); [k((.90+i*.093, s*.215, .728), (.086, .34, .006), 'EX_Cam', pah=0) for i in range(4)]; k((1.045, s*.215, .738 if s < 0 else .80), (.46, .385, .012), KR, (0 if s < 0 else .33, 0, 0), .004); [vida((.84+i*.40, s*.215+e*.17, .748), (0, 0, 1)) for i in range(2) for e in (-1, 1)] if s < 0 else None
    hat([(.84, s*.12, .60), (.72, s*.10, .56), (.55, s*.04, .55), (.46, s*.02, .60)], .010, KO, 6)
# ön: haberleşme kutusu, kamera, şemsiye anten
k((1.345, .02, .80), (.16, .42, .24), FO, pah=.016); k((1.262, .02, .80), (.006, .36, .18), KR, pah=.002); hat([(1.34, .02, .68), (1.34, .02, .52)], .02, AL)
hat([(1.38, .30, .52), (1.38, .30, 1.60), (1.36, .30, 1.98)], .017, AL, 10); [hat([(1.38, .30, 1.15), (1.36, .30+e*.12, .92)], .008, AL, 6) for e in (-1, 1)]
A = Matrix.Translation((1.35, .30, 2.03)) @ Matrix.Rotation(-.62, 4, 'Y'); V, F, U = [], [], []; n = 48; kt = 9
for i in range(kt+1):
    r = .03+.45*i/kt
    for j in range(n): a = 2*pi*j/n; dz = 1.05*r*r*(1-.10*abs(S(a*6))*(i/kt)); V.append(tuple(A @ Vector((r*C(a), r*S(a), dz))))
for i in range(kt):
    for j in range(n): F.append((i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j)); g = lambda q, w: ((.03+.45*q/kt)*C(2*pi*w/n), (.03+.45*q/kt)*S(2*pi*w/n)); U.append([g(i, j), g(i, j+1), g(i+1, j+1), g(i+1, j)])
mesh(ad_('canak'), V, F, U, 0, [TE])
for j in range(12): a = 2*pi*j/12; hat([A @ Vector((r*C(a), r*S(a), 1.05*r*r+.003)) for r in (.03, .18, .33, .485)], .0032, AL, 5, yum=1)
hat([A @ Vector((0, 0, 0)), A @ Vector((0, 0, .36))], .009, AL, 8); don([(0, 0), (.035, 0), (.05, .03), (.05, .05), (0, .055)], 16, KR, A @ Matrix.Translation((0, 0, .34)))
hat([(1.38, -.30, .52), (1.38, -.30, 1.10)], .017, AL, 10); don([(0, 0), (.045, 0), (.045, .06), (.03, .075), (0, .075)], 16, KR, Matrix.Translation((1.38, -.30, 1.08))); k((1.38, -.30, 1.24), (.27, .13, .14), KR, pah=.014); k((1.36, -.30, 1.325), (.30, .16, .014), FO, pah=.004); don([(.045, 0), (.045, .05), (.055, .055), (.055, .09), (.046, .09), (.042, .03), (0, .03)], 22, KO, yon((1.515, -.30, 1.24), (1, 0, 0))); hat([(1.27, -.30, 1.20), (1.22, -.25, 1.05), (1.26, -.14, .90), (1.30, -.06, .82)], .008, KO, 6)
hat([(.56, -.46, .52), (.52, -.48, 1.30), (.50, -.48, 1.62)], .010, AL); don([(.05, 0), (.052, .15), (.035, .175), (0, .178)], 18, KR, Matrix.Translation((.50, -.48, 1.60)))
# arka: alet kapısı, askılar, torbalar
for y in (-.42, .42): hat([(-1.36, y, .52), (-1.36, y, 1.34), (-1.36, y*.85, 1.38)], .016, AL, 10)
hat([(-1.36, -.36, 1.38), (-1.36, .36, 1.38)], .016, AL, 10); [hat([(-1.36, -.42, z), (-1.36, .42, z)], .011, AL) for z in (.78, 1.08)]
k((-1.16, 0, .70), (.34, .80, .30), KR, pah=.018); k((-1.16, 0, .86), (.36, .82, .012), AL, pah=.003); [k((-1.16, -.27+i*.27, .872), (.10, .20, .016), KO, pah=.004) for i in range(3)]; torba((-1.16, -.16, 1.01), (.26, .24, .25), KU, 11)
x = -1.385
hat([(x, -.32, .62), (x, -.32, 1.52)], .011, AL); hat([(x, -.32, .62), (x, -.32, .60)], .013, KO); [hat([(x, -.32, .62), (x-.012, -.32+(i-2)*.018, .55), (x-.03, -.32+(i-2)*.040, .47)], .0032, AL, 5) for i in range(5)]       # maşa
hat([(x, -.12, .58), (x, -.12, 1.46)], .011, AL); k((x, -.12, .54), (.014, .22, .05), AL, pah=.004); [hat([(x, -.215+i*.0318, .535), (x-.02, -.215+i*.0318, .43)], .0032, AL, 5) for i in range(7)]          # tırmık
hat([(x, .10, .60), (x, .10, 1.40)], .012, TU); k((x-.01, .10, .55), (.03, .10, .13), AL, (0, .25, 0), .005)                                                                        # kepçe
hat([(x, .24, .95), (x, .24, 1.28)], .012, KO); k((x, .24, 1.30), (.035, .13, .04), AL, pah=.006); [hat([(x, .32+i*.045, .62), (x, .32+i*.045, 1.02)], .018, AL if i else KR, 12) for i in range(2)]             # çekiç, karot boruları
for s in (-1, 1): torba((-1.44, s*.24, .70), (.13, .30, .27), KU, 30+s); k((-1.50, s*.24, .78), (.012, .30, .10), KU, (0, .1, 0), .004); k((-1.51, s*.24, .74), (.012, .05, .06), KO, pah=.003)
[hat([(-1.36, y, 1.08), (-1.44, y, 1.10), (-1.45, y, 1.14)], .006, AL, 6) for y in (-.32, -.12, .10, .24)]
# ---- sahibin resmi (Alet/Arac/aether9_veh_lunar_rover_intact, 24.12.2026): taş sepeti, çamurluk kenarı ve kayışı, paçalık, koltuk tokaları, kamera folyosu
X0, X1, YS, Z0, Z1 = -1.335, -.985, .405, .885, 1.255
for i in range(5): z = Z0+(Z1-Z0)*i/4; hat([(X0, -YS, z), (X1, -YS, z), (X1, YS, z), (X0, YS, z), (X0, -YS, z)], .0075 if i in (0, 4) else .0036, AL, 6, yum=0)
for i in range(11): y = -YS+2*YS*i/10; [hat([(x, y, Z0), (x, y, Z1)], .0036, AL, 5) for x in (X0, X1)]; hat([(X0, y, Z0), (X1, y, Z0)], .0036, AL, 5)
for i in range(1, 5): x = X0+(X1-X0)*i/5; [hat([(x, y, Z0), (x, y, Z1)], .0036, AL, 5) for y in (-YS, YS)]
def tas(c, r, t):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1); o = bpy.context.object; g = random.Random(t); W_ = [Vector((g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, 1))).normalized() for _ in range(9)]; L_ = [g.uniform(.62, .92) for _ in W_]
    for v in o.data.vertices:
        d = v.co.normalized(); q = 1.
        for w, l in zip(W_, L_): e = d.dot(w); q = min(q, l/e) if e > .05 else q      # düz kırık yüzler
        v.co = Vector((d.x*r[0], d.y*r[1], d.z*r[2]))*q*(1+.03*S(d.x*13+t)*C(d.y*11))
    o.data.materials.append(mt('EX_Tas_1')); o.location = c
for c, r, t in (((-1.16, .26, 1.00), (.12, .12, .11), 1), ((-1.13, .05, .98), (.10, .10, .09), 2), ((-1.18, .13, 1.13), (.10, .11, .09), 3), ((-1.17, -.33, .96), (.09, .07, .07), 5)): tas(c, r, t)
for x in (-1.14, 1.14):
    for s in (-1, 1):
        a0, a1 = (62 if x < 0 and s > 0 else 22), (158 if x > 0 else 172)
        for e in (-1, 1): hat([(x+.440*C(math.radians(a0+(a1-a0)*i/16)), s*.92+e*.1455, .41+.440*S(math.radians(a0+(a1-a0)*i/16))) for i in range(17)], .0085, KR, 6, yum=1)
        for q in (72, 112): hat([(x+.4995*C(math.radians(q)), s*.92+j*.036, .41+(.4995+(-.012 if abs(j) == 4 else .004))*S(math.radians(q))) for j in range(-4, 5)], .0075, KO, 6, yum=1)
        a = math.radians(92); o = k((0, 0, 0), (.15, .11, .003), BA, pah=0); o.matrix_world = Matrix.Translation((x+.5035*C(a), s*.98, .41+.5035*S(a))) @ Matrix.Rotation(-a+pi/2, 4, 'Y')
        a = math.radians(a1 if x < 0 else 158); k((x+.482*C(a), s*.92, .41+.482*S(a)-.075), (.010, .25, .17), KO, (0, .12, 0), .003)
for s in (-1, 1):
    y = s*.34
    for e in (-1, 1): hat([(-.645, y+e*.16, 1.36), (-.560, y+e*.11, 1.10), (-.492, y+e*.055, .925), (-.40, y+e*.05, .895)], .0085, KO, 5, yum=2); k((-.532, y+e*.082, 1.02), (.020, .050, .042), AL, (0, -.302, 0), .005)
k((1.38, -.30, 1.175), (.10, .10, .055), FO, pah=.012); k((1.42, -.30, 1.245), (.135, .150, .150), FO, pah=.014)
yaz('SM_EX_Arac_Govde')
# ================================================================ tekerlek
yeni(); R, W = .408, .232
Y = Matrix.Rotation(-pi/2, 4, 'X')
don([(0, -.115), (.055, -.115), (.075, -.10), (.135, -.075), (.150, -.05), (.150, .05), (.135, .075), (.075, .10), (.055, .115), (0, .115)], 28, KR, Y); [vida((.105*C(a), s*.088, .105*S(a)), (0, s, 0), .010) for a in [i*pi/5 for i in range(10)] for s in (-1, 1)]
don([(.150, -.03), (.285, -.055), (.292, -.075), (.300, -.075), (.296, -.03), (.296, .03), (.300, .075), (.292, .075), (.285, .055), (.150, .03)], 40, AL, Y)      # sahibin resmindeki gibi çıplak metal jant
for i in range(8): a = 2*pi*(i+.5)/8; [don([(0, 0), (.030, 0), (.030, .004), (0, .004)], 14, KO, yon((.222*C(a), s*.0445, .222*S(a)), (0, s, 0))) for s in (-1, 1)]       # hafifletme delikleri
V, F, U = [], [], []; n = 72; prof = [(.300, -.074), (.340, -.108), (.378, -.116), (.398, -.092), (.405, -.045), (.407, 0), (.405, .045), (.398, .092), (.378, .116), (.340, .108), (.300, .074)]; yay = [0]
for a, b in zip(prof, prof[1:]): yay.append(yay[-1]+math.dist(a, b))
for i in range(n):
    for r, y in prof: a = 2*pi*i/n; V.append((r*C(a), y, r*S(a)))
m = len(prof)
for i in range(n):
    for j in range(m-1): F.append((i*m+j, i*m+j+1, ((i+1) % n)*m+j+1, ((i+1) % n)*m+j)); q = 2*pi*R/n; U.append([(i*q, yay[j]), (i*q, yay[j+1]), ((i+1)*q, yay[j+1]), ((i+1)*q, yay[j])])
mesh('orgu', V, F, U, 0, [TE])
for i in range(24):   # titanyum lameller: balık sırtı, hafif bombeli
    for s in (-1, 1):
        V, F = [], []; a0 = 2*pi*(i+(.5 if s > 0 else 0)*0)/24
        for j in range(5):
            t = j/4; y = s*(.004+t*.106); rr = .4115-.010*t**3; a = a0+t*.115
            for da, dr in ((-.036, 0), (-.030, .0045), (.030, .0045), (.036, 0)): V.append(((rr+dr)*C(a+da), y, (rr+dr)*S(a+da)))
        for j in range(4):
            for q in range(3): F.append((j*4+q, j*4+q+1, j*4+q+5, j*4+q+4))
        mesh(ad_('lam'), V, F, [[(0, 0)]*4]*len(F), 0, [AL], smooth=False)
yaz('SM_EX_Arac_Teker')
