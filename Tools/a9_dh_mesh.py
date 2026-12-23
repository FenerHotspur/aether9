# Dark Horizon modelleri: röle uydusu, yüzey rölesi, radyo teleskobu, sismometre, matkap, sığınak, güneş paneli, sandık, katmanlı kaya. Tamamı bu projede üretildi (bpy).
#   python3 Tools/a9_dh_mesh.py Kaynak_Varliklar/DarkHorizon [ad süzgeci]      metre, +Z yukarı, ön +X
import sys, math, os, random
OUT = os.path.abspath(sys.argv[1]); SUZ = sys.argv[2] if len(sys.argv) > 2 else ''; BURA = os.path.dirname(os.path.abspath(__file__)); os.makedirs(OUT+'/Modeller', exist_ok=True)
sys.argv = [sys.argv[0], OUT]; exec(open(os.path.join(BURA, 'a9_yasayan_ay_mesh.py'), encoding='utf-8').read().split('# ---- ay aracı gövdesi')[0].replace("sys.argv = [sys.argv[0], OUT + '/Modeller/', '-']", "sys.argv = [sys.argv[0], OUT + '/Modeller', '-']"))
from mathutils import Vector, Matrix, Euler
_yaz = yaz
def yaz(ad):
    if SUZ in ad: _yaz(ad)
KO, TU, CA, TE, IS = 'EX_Koyu', 'EX_Turuncu', 'EX_Cam', 'EX_Tel', 'MB_Isik'; random.seed(1969)
rn = lambda p: p+str(random.randrange(10**9))
def koy(o, c, eks): o.matrix_world = Matrix.Translation(c) @ Vector(eks).to_track_quat('Z', 'Y').to_matrix().to_4x4(); return o
def dn(prof, n, m, c=(0, 0, 0), eks=(0, 0, 1)): return koy(lathe(rn('d'), [(r, z, i/max(len(prof)-1, 1)) for i, (r, z) in enumerate(prof)], n, [m]), c, eks)
def hal(R, r, m, c, eks=(0, 0, 1), n=24): return koy(torus(rn('t'), R, r, n, 7, [m]), c, eks)
def civ(P, eks=(0, 0, 1), r=.012): [dn([(r, 0), (r, r*.7), (.0001, r*.9)], 6, AL, p, eks) for p in P]
def hortum(P, r=.010, m=KO, n=7):
    Q = [Vector(P[0])]+[Vector(p) for p in P]+[Vector(P[-1])]; L = []
    for i in range(1, len(Q)-2):
        a, b, c, d = Q[i-1:i+3]; L += [.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for t in [j/6 for j in range(6)]]
    L.append(Q[-1]); [boru(tuple(u), tuple(v), r, m, n) for u, v in zip(L, L[1:])]
def canak(R, d, m, c, eks, kaburga=12):
    """parabol çanak, arkasında kaburgalar ve besleme ayakları; eks bakış yönü"""
    M = Matrix.Translation(c) @ Vector(eks).to_track_quat('Z', 'Y').to_matrix().to_4x4(); f = lambda q: d*(q/R)**2
    P = [(.0001, 0)]+[(R*i/8, f(R*i/8)) for i in range(1, 9)]+[(R*1.01, d+.012), (R, d-.012)]+[(R*i/8, f(R*i/8)-.014) for i in range(7, 0, -1)]+[(.0001, -.014)]; o = lathe(rn('cn'), [(r, z, i/18) for i, (r, z) in enumerate(P)], 40, [m]); o.matrix_world = M
    w = lambda x, y, z: tuple(M @ Vector((x, y, z)))
    for i in range(kaburga): a = 2*pi*i/kaburga; [boru(w(R*s*C(a), R*s*S(a), f(R*s)-.028), w(R*t*C(a), R*t*S(a), f(R*t)-.028), .010, AL, 6) for s, t in ((.12, .5), (.5, .98))]
    for i in range(3): a = 2*pi*i/3+.4; boru(w(R*.92*C(a), R*.92*S(a), f(R*.92)), w(0, 0, R*.80), .008, AL, 6)
    dn([(.05, 0), (.06, .03), (.045, .10), (.0001, .11)], 16, KO, w(0, 0, R*.76), eks); dn([(.0001, -.16), (.13, -.16), (.15, -.05), (.0001, -.01)], 20, KO, w(0, 0, 0), eks)
def ayak3(r, z, m=AL, a0=0., tab=.09):
    for i in range(3): a = a0+2*pi*i/3; p = (r*C(a), r*S(a), .03); boru((.06*C(a), .06*S(a), z), p, .016, m, 8); dn([(.0001, 0), (tab, 0), (tab, .012), (.02, .03), (.0001, .03)], 16, AL, (p[0], p[1], 0)); boru((.03*C(a), .03*S(a), z*.45), (r*.5*C(a), r*.5*S(a), z*.5), .008, m, 6)
# ---- röle uydusu (uzayda; çanak +X, gövde altıgen)
yeni(); [k((.36*C(a), .36*S(a), 0), (.04, .44, .72), FO if i % 2 else 'EX_Beyaz', rz=a) for i, a in enumerate([pi/3*i for i in range(6)])]; [dn([(.0001, 0), (.44, 0), (.44, .03), (.0001, .03)], 6, AL, (0, 0, z)) for z in (-.38, .35)]; canak(.62, .20, 'EX_Beyaz', (.52, 0, .05), (1, 0, 0)); boru((.36, 0, .05), (.46, 0, .05), .05, KO, 14)
for s in (-1, 1):
    boru((0, s*.40, 0), (0, s*.75, 0), .022, AL, 10); hal(.05, .012, TU, (0, s*.55, 0), (0, 1, 0))
    for j in range(3): y = s*(1.02+j*.62); k((0, y, 0), (.018, .58, .80), 'EX_Panel'); k((-.012, y, 0), (.010, .60, .82), AL); [k((-.020, y, z), (.012, .58, .03), AL) for z in (-.3, 0, .3)]
dn([(.0001, -.05), (.10, -.05), (.14, .12), (.13, .12), (.0001, .0)], 24, KO, (0, 0, -.52), (0, 0, 1)); boru((0, 0, .38), (0, 0, .98), .012, AL, 8); [boru((0, 0, z), (.16*C(a), .16*S(a), z+.02), .006, AL, 6) for z in (.72, .86, .98) for a in (0, 1.57, 3.14, 4.71)]
[dn([(.018, 0), (.030, .05), (.0001, .01)], 10, KO, (.30*C(a), .30*S(a), z), (C(a), S(a), 0)) for a in (.52, 2.62, 4.71) for z in (-.44, .44)]; [k((-.40, y, z), (.05, .12, .10), KO) for y in (-.09, .09) for z in (-.15, .15)]; yaz('SM_DH_Role')
# ---- yüzey rölesi: gövde ve çanak ayrı (çanak yönelir; ekseni (0, 0, 1.62), bakış +X)
yeni(); ayak3(.78, .62); boru((0, 0, .30), (0, 0, 1.50), .038, AL, 16); hal(.052, .012, TU, (0, 0, .95)); k((.02, .16, .82), (.30, .16, .38), 'EX_Beyaz'); k((.02, .245, .86), (.22, .012, .20), KO); [dn([(.012, 0), (.012, .02), (.0001, .022)], 10, m, (.02+x, .25, .72), (0, 1, 0)) for x, m in ((-.07, TU), (0, IS), (.07, TU))]; [k((.02, .252, .80+i*.03), (.18, .006, .010), AL) for i in range(4)]
hortum([(.02, .10, .64), (.10, .20, .42), (.34, .42, .10), (.62, .70, .02)], .013); k((0, 0, 1.52), (.12, .26, .10), KO); [k((0, s*.12, 1.60), (.09, .025, .18), AL) for s in (-1, 1)]; hal(.075, .008, AL, (0, 0, 1.44)); civ([(.09*C(a), .09*S(a), .60) for a in (0, 2.09, 4.19)]); boru((-.10, 0, .75), (-.10, 0, 2.30), .007, KO, 6); yaz('SM_DH_Anten')
yeni(); canak(.60, .17, 'EX_Tel', (.12, 0, 0), (1, 0, 0), 16); boru((0, -.12, 0), (0, .12, 0), .022, KO, 12); k((.0, 0, 0), (.10, .16, .12), KO); boru((.02, 0, .30), (.36, 0, .30), .022, KO, 12); hal(.026, .005, AL, (.36, 0, .30), (1, 0, 0)); boru((.10, 0, .10), (.10, 0, .30), .008, AL, 6); yaz('SM_DH_Canak')
# ---- radyo teleskobu ögesi: çapraz çift kutuplu alçak anten
yeni(); ayak3(.55, .46, AL, .5, .07); boru((0, 0, .20), (0, 0, 1.25), .028, AL, 14); dn([(.0001, 0), (.10, 0), (.11, .03), (.11, .15), (.08, .19), (.0001, .20)], 24, 'EX_Beyaz', (0, 0, 1.20)); hal(.112, .006, TU, (0, 0, 1.29)); k((0, .15, .60), (.22, .14, .26), FO); hortum([(0, .12, .50), (.05, .3, .25), (.02, .7, .02), (.0, 1.2, .01)], .009)
for a in (pi/4, 3*pi/4, 5*pi/4, 7*pi/4):
    e = Vector((C(a), S(a), 0)); u = Vector((-S(a), C(a), 0)); T = Vector((0, 0, 1.30)); U = T+e*1.35+Vector((0, 0, -.42)); boru(tuple(T+e*.08), tuple(U), .012, AL, 8); [boru(tuple(T+e*.12), tuple(U+u*s*.30), .006, AL, 6) for s in (-1, 1)]; [boru(tuple(T.lerp(U, t)-u*.30*t), tuple(T.lerp(U, t)+u*.30*t), .004, AL, 5) for t in (.3, .5, .7, .85, 1.)]
yaz('SM_DH_Dipol')
# ---- sismometre
yeni(); dn([(.0001, 0), (.24, 0), (.25, .02), (.23, .05), (.13, .09), (.13, .24), (.11, .28), (.0001, .30)], 32, FO, (0, 0, .015)); hal(.132, .008, AL, (0, 0, .13)); dn([(.0001, 0), (.05, 0), (.05, .02), (.0001, .022)], 16, CA, (0, 0, .315)); [dn([(.0001, 0), (.035, 0), (.012, .05), (.012, .10), (.0001, .10)], 12, AL, (.27*C(a), .27*S(a), -.04)) for a in (.3, 2.4, 4.5)]; hortum([(.13, 0, .08), (.32, .05, .03), (.7, -.08, .012), (1.2, .06, .01)], .008, TU); boru((-.30, 0, 0), (-.30, 0, .72), .006, AL, 6); k((-.30, .07, .66), (.004, .14, .09), TU); yaz('SM_DH_Sismo')
# ---- karot matkabı: sehpa, motor, burgu, dizi
yeni(); ayak3(.62, 1.15, AL, 0., .08); hal(.10, .016, AL, (0, 0, 1.12)); boru((0, 0, -.15), (0, 0, 1.55), .019, KO, 14); [hal(.024, .006, AL, (0, 0, .02+i*.045), n=14) for i in range(24)]; dn([(.0001, 0), (.075, 0), (.085, .03), (.085, .26), (.06, .31), (.0001, .32)], 24, 'EX_Beyaz', (0, 0, 1.46)); hal(.087, .008, TU, (0, 0, 1.56)); k((.13, 0, 1.60), (.16, .14, .20), KO); [boru((0, s*.07, 1.62), (0, s*.30, 1.62), .014, AL, 10) for s in (-1, 1)]; [boru((0, s*.24, 1.62), (0, s*.34, 1.62), .020, KO, 12) for s in (-1, 1)]; dn([(.0001, 0), (.09, 0), (.14, .02), (.14, .04), (.0001, .05)], 20, 'MB_Toprak', (0, 0, -.01))
for i in range(4): boru((-.40, -.12+i*.08, .06), (-.40, -.12+i*.08, .72), .017, 'EX_Tel', 10)
k((-.40, 0, .05), (.10, .40, .06), AL); k((-.40, 0, .42), (.06, .40, .03), AL); yaz('SM_DH_Matkap')
# ---- sığınak: kemer kaburgalı, yalıtım örtülü, kısa hava kilidiyle; kapı +X
yeni(); L, R_ = 3.4, 1.35; n = 20
def kemer(x0, x1, r0, r1, m, z0=.18):
    V = []; F = []
    for i in range(n+1): a = pi*i/n; V += [(x0, r0*C(a), z0+r0*S(a)*1.05), (x1, r1*C(a), z0+r1*S(a)*1.05)]
    F = [(i*2, i*2+1, i*2+3, i*2+2) for i in range(n)]; mesh(rn('km'), V, F, [[(V[q][0], q/6) for q in f] for f in F], 0, [m])
for j in range(6):
    a, b = -L/2+j*L/6, -L/2+(j+1)*L/6; c = (a+b)/2; kemer(a, a+.10, R_, R_+.06, 'EX_Beyaz'); kemer(a+.10, b-.10, R_+.06, R_+.06, 'EX_Beyaz'); kemer(b-.10, b, R_+.06, R_, 'EX_Beyaz')
    P = [(a, (R_+.012)*C(t), .18+(R_+.012)*S(t)*1.05) for t in [pi*i/14 for i in range(15)]]; [boru(u, v, .024, AL, 7) for u, v in zip(P, P[1:])]
for x, s in ((-L/2, -1), (L/2, 1)):
    V = [(x, 0, .18)]+[(x+s*.10*S(pi*i/n), R_*C(pi*i/n), .18+R_*1.05*S(pi*i/n)) for i in range(n+1)]; F = [(0, i, i+1) if s > 0 else (0, i+1, i) for i in range(1, n+1)]; mesh(rn('al'), V, F, [[(V[q][1], V[q][2]) for q in f] for f in F], 0, [FO if s < 0 else 'EX_Beyaz'], smooth=False)
k((0, 0, .10), (L+.1, 2*R_+.1, .12), AL); [dn([(.0001, 0), (.16, 0), (.16, .02), (.03, .05), (.0001, .06)], 16, AL, (x, y, -.02)) for x in (-1.5, 1.5) for y in (-1.25, 1.25)]
k((L/2+.42, 0, 1.0), (.80, 1.05, 1.75), 'EX_Beyaz'); k((L/2+.84, 0, .98), (.05, .84, 1.50), KO); k((L/2+.87, 0, .98), (.03, .74, 1.38), 'EX_Beyaz'); k((L/2+.89, 0, 1.36), (.02, .26, .26), CA); hal(.11, .012, TU, (L/2+.92, 0, .92), (1, 0, 0)); boru((L/2+.88, 0, .92), (L/2+.92, 0, .92), .02, AL); k((L/2+.42, 0, 1.92), (.86, 1.12, .06), AL); k((L/2+.85, 0, 1.98), (.10, .30, .06), IS); k((L/2+1.10, 0, .07), (.55, .80, .05), TE); [boru((L/2+.86, s*.48, .55), (L/2+.86, s*.48, 1.5), .014, TU, 8) for s in (-1, 1)]
[dn([(.0001, 0), (.17, .04), (.19, .12), (.19, .62), (.17, .70), (.0001, .74)], 20, m, (-L/2-.32, y, .14)) for y, m in ((-.55, 'EX_Beyaz'), (0, TU), (.55, 'EX_Beyaz'))]; [hortum([(-L/2-.32, y, .88), (-L/2-.18, y*.8, 1.05), (-L/2-.02, y*.5, .95)], .014) for y in (-.55, 0, .55)]; k((-L/2-.35, 0, .12), (.50, 1.60, .05), AL); [boru((-1.2, s*1.42, .02), (-2.1, s*2.1, 0), .006, TU, 5) for s in (-1, 1)]; [boru((1.2, s*1.42, .02), (1.9, s*2.1, 0), .006, TU, 5) for s in (-1, 1)]; yaz('SM_DH_Siginak')
# ---- güneş paneli: iki kanat, eğimli sehpa; +X'e bakar
yeni(); e_ = Euler((0, .62, 0)).to_matrix()
for s in (-1, 1):
    for j in range(2):
        y = s*(.52+j*1.0); c = e_ @ Vector((0, y, 0))+Vector((0, 0, 1.05)); k(tuple(c), (1.30, .96, .024), 'EX_Panel', ry=.62); b = e_ @ Vector((0, y, -.022))+Vector((0, 0, 1.05)); k(tuple(b), (1.34, 1.0, .014), AL, ry=.62)
boru((0, -2.0, 1.02), (0, 2.0, 1.02), .026, AL, 12); [(boru((0, y, 1.02), (.45, y, .02), .020, AL, 8), boru((0, y, 1.02), (-.45, y, .02), .020, AL, 8), boru((.28, y, .40), (-.28, y, .40), .012, AL, 6)) for y in (-1.3, 1.3)]; [dn([(.0001, 0), (.08, 0), (.02, .03), (.0001, .03)], 14, AL, (x, y, 0)) for x in (-.45, .45) for y in (-1.3, 1.3)]; k((-.30, 0, .22), (.42, .60, .34), FO); k((-.52, 0, .24), (.02, .46, .22), KO); [k((-.53, y, .24), (.01, .05, .05), m) for y, m in ((-.14, IS), (0, TU), (.14, IS))]; hortum([(-.3, .3, .1), (-.2, .8, .03), (.1, 1.6, .01), (.0, 2.6, .01)], .014); yaz('SM_DH_Gunes')
# ---- sandık: örnek ve alet; ağız +X
yeni(); k((0, 0, .29), (.70, 1.06, .46), 'EX_Beyaz'); [k((0, y, .29), (.74, .05, .50), AL) for y in (-.44, 0, .44)]; k((0, 0, .54), (.74, 1.10, .05), AL); [k((x, y, .03), (.10, .10, .06), KO) for x in (-.26, .26) for y in (-.44, .44)]; [k((.365, y, .40), (.03, .10, .12), TU) for y in (-.22, .22)]; k((.358, 0, .24), (.012, .30, .14), KO); [boru((x, s*.53, .30), (x*.0, s*.60, .30), .012, KO, 8) for x in (-.10, .10) for s in (-1, 1)]; civ([(.352, y, z) for y in (-.40, .40) for z in (.12, .46)], (1, 0, 0)); yaz('SM_DH_Sandik')
# ---- katmanlı kaya: eski çarpma eriyiğinin yüzeye çıkmış dilimi (kurgu); bantlar malzemede
import numpy as np
from mathutils import noise as NZ
def tas(boy, tohum, det, bant=None, kes=16):
    """kırık yüzlü kaya: küre -> düzlem kesikleri -> gürültü; bant: (eksen, kalınlık, derinlik) katman oyukları"""
    r = np.random.default_rng(tohum); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=det, radius=1); o = bpy.context.object; me = o.data; V = np.array([v.co for v in me.vertices]); B = np.array(boy)/2
    V /= np.max(np.abs(V), 1, keepdims=True)**.62   # küreden kutuya doğru
    for _ in range(kes): n_ = r.normal(size=3)*(1, 1, .8); n_ /= np.linalg.norm(n_); q = r.uniform(.72, 1.02); t = V @ n_; V -= np.outer(np.maximum(t-q, 0), n_)
    V *= B; of = Vector(r.uniform(-50, 50, 3)); L_ = float(max(boy)); N_ = V/np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-6)
    for i, v in enumerate(V):
        w = Vector(v); g = NZ.noise(w*1.1/L_*3+of)*.055*L_+NZ.noise(w*2.6+of)*.055+NZ.noise(w*6.5+of)*.028+abs(NZ.noise(w*1.6-of))*-.07
        if bant: e, kal, der = bant; t = w.dot(Vector(e))/kal+NZ.noise(w*.5+of)*.7; f = t-math.floor(t); id_ = math.floor(t); g -= der*(.35+.65*(math.sin(id_*12.9898)*43758.5 % 1))*(1/(1+math.exp((.5-abs(f-.5)*2)*-18+0)) if id_ % 2 else 0)
        V[i] = v+N_[i]*g
    [setattr(q, 'co', V[i]) for i, q in enumerate(me.vertices)]; me.materials.append(bpy.data.materials.get('DH_Kaya') or bpy.data.materials.new('DH_Kaya')); uv = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UV0'); uv.name = 'UV0'
    for f in me.polygons:
        f.use_smooth = True
        for li in f.loop_indices: v = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = (v.x+v.y, v.z)
    try: me.set_sharp_from_angle(angle=.62)
    except Exception: pass
    return o
def dilim(ad, w, d, h, eg, tohum, kat=9):
    r = np.random.default_rng(tohum); yeni(); o = tas((w, d, h*1.5), tohum, 5, ((.18, .22, 1.), h/kat, .20)); o.location = (0, 0, h*.42); o.rotation_euler = eg
    for i in range(3): a = r.uniform(0, 2*pi); q = tas((w*r.uniform(.18, .34), d*r.uniform(.3, .55), h*r.uniform(.25, .5)), tohum*7+i, 3, ((.1, .1, 1.), h/kat, .08)); q.location = (w/2*.95*C(a), d/2*1.15*S(a), h*.08); q.rotation_euler = (r.uniform(-.4, .4), r.uniform(-.4, .4), r.uniform(0, 3))
    for i in range(22):
        a = r.uniform(0, 2*pi); q = r.uniform(.6, 1.35); s = float(np.clip(r.pareto(2.2)*.14+.08, .07, .7)); b = tas((s*r.uniform(.8, 1.5), s*r.uniform(.7, 1.1), s*r.uniform(.5, .9)), tohum*31+i, 2 if s > .25 else 1); b.location = (w/2*q*C(a), d/2*q*S(a)*1.4, s*.18); b.rotation_euler = (0, 0, r.uniform(0, 6))
    yaz(ad)
dilim('SM_DH_Kaya_1', 9.5, 3.2, 3.6, (.22, -.10, 0), 3); dilim('SM_DH_Kaya_2', 5.2, 2.6, 2.1, (-.18, .14, 0), 8, 7); dilim('SM_DH_Kaya_3', 3.4, 2.2, 1.3, (.10, .25, 0), 21, 5)
# ---- taşınan örnekler: karot kutusu ve breş
yeni(); k((0, 0, .05), (.62, .30, .10), AL); [boru((-.28, -.10+i*.05, .105), (.28, -.10+i*.05, .105), .019, 'EX_Tel' if i % 2 else 'DH_Kaya', 12) for i in range(5)]; [k((x, 0, .10), (.03, .32, .08), KO) for x in (-.24, .24)]; yaz('SM_DH_Karot')
