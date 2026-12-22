# Dünya tarafı: fırlatma alanı ve ay roketi. Kaynak: nasa/NASA-3D-Resources (Saturn V, Mobile Launcher, VAB, Crawler; "free and without copyright").
# İşaretler, bayrak ve amblem dokuları KULLANILMAZ; malzemeler projenin kendisidir. Araçlar, tanklar, zemin bu betikte üretilir.
#   python3 Tools/a9_ed_mesh_uret.py Kaynak_Varliklar/EarthSide      Ölçüler metre, +Z yukarı. NASA/*.glb: gltf-transform copy ile açılmış kopyalar.
import sys, math, os, random
OUT = os.path.abspath(sys.argv[1]); BURA = os.path.dirname(os.path.abspath(__file__)); N = OUT + '/NASA/'
sys.argv = [sys.argv[0], OUT + '/Modeller/', '-']; os.makedirs(OUT + '/Modeller', exist_ok=True)
import bpy, bmesh
exec(open(os.path.join(BURA, 'a9_er_mesh_uret.py'), encoding='utf-8').read().split('# ---- Komuta modulu')[0])
C, S = math.cos, math.sin; random.seed(39)
def getir(ad, k, ad_mat, kay=(0, 0, 0), sec=None):
    """GLB'yi okur, ölçekler, malzeme adlarını proje adlarına çevirir; tek nesne döndürür."""
    yeni(); bpy.ops.import_scene.gltf(filepath=N + ad + '.glb')
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or (sec and not sec(o)): 
            if o.type == 'MESH': bpy.data.objects.remove(o)
    L = [o for o in bpy.data.objects if o.type == 'MESH']; bpy.ops.object.select_all(action='DESELECT')
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(L) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    for q in list(bpy.data.objects):
        if q is not o: bpy.data.objects.remove(q)
    for v in o.data.vertices: v.co = Vector(((v.co.x + kay[0])*k, (v.co.y + kay[1])*k, (v.co.z + kay[2])*k))
    for i, m in enumerate(o.data.materials):
        y = ad_mat(m.name.split('.')[0]); o.data.materials[i] = bpy.data.materials.get(y) or bpy.data.materials.new(y)
    return o
def sil(o, tut):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not tut(f.calc_center_median())], context='FACES'); bm.to_mesh(o.data); bm.free()
def kes(o, z, ust):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_inner=ust, clear_outer=not ust); bm.to_mesh(o.data); bm.free()
def kapak(ad, r, z, m='ED_Koyu', yukari=True): lathe(ad, [(r, z, 0), (r*.6, z + (.4 if yukari else -.4), .5), (.0001, z + (.6 if yukari else -.6), 1)], 48, [m])
# ---- ay roketi: 110,6 m
K = 8.514; SV = lambda m: {'blinn1SG': 'ED_Beyaz', 'blinn2SG': 'ED_Siyah', 'fin_blinn1SG': 'ED_Beyaz', 'fin_blinn2SG': 'ED_Siyah', 'blinn3SG': 'ED_Krem', 'blinn4SG': 'ED_Nozul', 'blinn6SG': 'ED_Gumus', 'initialShadingGr': 'ED_Koyu', 'blinn8SG': 'ED_Mavi'}.get(m, 'ED_Beyaz')
KAY = (0, .74, .14)
def motor(k, x, y, z):
    lathe('mo%.1f%.1f' % (x, y), [(.45*k, 0, 0), (.55*k, -.5*k, .1), (1.0*k, -1.6*k, .5), (1.25*k, -2.6*k, .9), (1.2*k, -2.6*k, .9), (.5*k, -.6*k, .1)], 28, ['ED_Nozul'], x0=(x, y, z))
def kademe(ad, a, b, motorlar, r, cap=True):
    o = getir('Saturn_V', K, SV, KAY); z0, z1 = (a + .14)*K, (b + .14)*K
    if a > 0: kes(o, z0, True)
    if b < 12: kes(o, z1, False)
    for v in o.data.vertices: v.co.z -= max(z0, 0) if a > 0 else 0
    h = z1 - (z0 if a > 0 else 0)
    if a > 0: kapak('alt', r, .3, yukari=True)
    if b < 12 and cap: kapak('ust', r*.985, h - .5, 'ED_Gumus', False)
    for m in motorlar: motor(*m)
    yaz(ad); print('YUKSEK', ad, round(z0 if a > 0 else 0, 2), round(h, 2))
R1 = .631*K; R3 = .438*K
kademe('SM_ED_Kademe1', -1, 4.85, [], R1)
kademe('SM_ED_Kademe2', 4.86, 8.44, [(.85, 0, 0, .5)] + [(.85, 2.7*C(a), 2.7*S(a), .5) for a in (pi/4, 3*pi/4, 5*pi/4, 7*pi/4)], R1)
kademe('SM_ED_Kademe3', 8.45, 10.2, [(.85, 0, 0, .5)], R3)
kademe('SM_ED_Adaptor', 10.21, 11.0, [], R3, False)
kademe('SM_ED_Gemi', 11.01, 11.385, [], .23*K, False)
kademe('SM_ED_KacisKulesi', 11.39, 13, [], .23*K)
# ---- hareketli rampa + kule (kol ayrı, açılır)
MK = 56.; ML = lambda m: 'ED_KuleKorkuluk' if 'rail' in m else 'ED_Kule'
kol = lambda p: p.z/MK > 1.90 and p.z/MK < 2.08 and p.x/MK < .245 and p.y/MK < -.03
o = getir('Mobile_Launcher_assembled', MK, ML); sil(o, lambda p: not kol(p)); yaz('SM_ED_Kule')
o = getir('Mobile_Launcher_assembled', MK, ML); sil(o, kol)
for v in o.data.vertices: v.co -= Vector((.245*MK, -.12*MK, 1.95*MK))   # menteşe
yaz('SM_ED_Kol')
# ---- montaj binası, paletli taşıyıcı
VB = lambda m: {'lambert4SG': 'ED_Pencere', 'lambert6SG': 'ED_Siyah', 'texturedFacets2': 'ED_Siyah', 'lambert5SG': 'ED_Gri'}.get(m, 'ED_Duvar')
o = getir('Vehicle_Assembly_Building_VAB', 11.7, VB, (-2.85, 7.75, 2.93)); yaz('SM_ED_Montaj')
CR = lambda m: {'lambert4SG1': 'ED_Turuncu', 'lambert7SG1': 'ED_Turuncu', 'phong1SG1': 'ED_Pencere'}.get(m, 'ED_Gri')
o = getir('Crawler', 4.56, CR, (-.25, 0, .22)); md = o.modifiers.new('d', 'DECIMATE'); md.ratio = .075; bpy.ops.object.modifier_apply(modifier='d'); yaz('SM_ED_Paletli')
# ---- araçlar (1960'lar kutu hatları)
def teker(x, y, r=.5, w=.32):
    L = [(r*.55, -w/2, 0), (r*.95, -w/2, 0), (r, -w*.35, 0), (r, w*.35, 0), (r*.95, w/2, 0), (r*.55, w/2, 0), (.0001, w*.35, 0)]
    lathe('t%.1f%.1f' % (x, y), L, 18, ['ED_Lastik']); q = bpy.data.objects[-1] if False else [o for o in bpy.data.objects if o.name.startswith('t%.1f%.1f' % (x, y))][0]; q.rotation_euler = (pi/2, 0, 0); q.location = (x, y, r)
def kabin(x, renk, h=2.3, L=1.9, w=2.3):
    kutu('ka', (x, 0, .55 + h*.27), (L, w, h*.5), renk); kutu('kb', (x - .12, 0, .55 + h*.72), (L*.72, w*.94, h*.40), 'ED_Pencere'); kutu('kc', (x - .12, 0, .55 + h*.95), (L*.78, w*.98, .10), renk)
    for s in (-1, 1): kutu('f%d' % s, (x + L/2 + .01, s*w*.36, 1.0), (.04, .22, .22), 'ED_Lamba'); kutu('di%d' % s, (x - .12 + L*.36, s*w*.46, .55 + h*.72), (.09, .09, h*.42), renk); kutu('dj%d' % s, (x - .12 - L*.36, s*w*.46, .55 + h*.72), (.09, .09, h*.42), renk)
    kutu('ta', (x + L/2 + .08, 0, .62), (.16, w, .22), 'ED_Gumus')
def sasi(L, on, ar, w=2.3):
    kutu('sa', (0, 0, .62), (L, 1.0, .22), 'ED_Koyu')
    for x in on + ar:
        for s in (-1, 1): teker(x, s*w*.44)
yeni(); sasi(9.5, [3.6], [-2.2, -3.5]); kabin(3.7, 'ED_Beyaz'); lathe('tank', [(.0001, -6.1, 0), (.7, -6.0, 0), (1.12, -5.7, 0), (1.12, .3, 1), (.7, .6, 1), (.0001, .7, 1)], 28, ['ED_Beyaz'])
t = [o for o in bpy.data.objects if o.name.startswith('tank')][0]; t.rotation_euler = (0, pi/2, 0); t.location = (1.6, 0, 1.95)
for x in (-3.6, -1.6, .8): kutu('kus%.1f' % x, (x, 0, 1.9), (.10, 2.34, 2.30), 'ED_Gri')
yaz('SM_ED_Tanker')
yeni(); sasi(8.2, [2.8], [-2.4]); kabin(3.0, 'ED_Kirmizi', 2.5); kutu('go', (-1.4, 0, 1.55), (5.4, 2.35, 1.6), 'ED_Kirmizi'); kutu('se', (-1.4, 0, 1.0), (5.44, 2.40, .16), 'ED_Beyaz'); kutu('me', (-1.2, .55, 2.62), (6.2, .5, .10), 'ED_Gumus'); kutu('mo', (-.2, -.45, 2.6), (.9, .7, .45), 'ED_Gumus')
for i in range(5): kutu('do%d' % i, (-3.6 + i*1.1, 0, 1.55), (.94, 2.41, .95), 'ED_Gumus')
kutu('la', (2.9, 0, 3.12), (.22, .22, .22), 'ED_Turuncu'); yaz('SM_ED_Itfaiye')
yeni(); sasi(5.6, [1.7], [-1.7], 2.0); kutu('go', (-.4, 0, 1.55), (4.6, 2.0, 1.9), 'ED_Beyaz'); kutu('bu', (2.2, 0, 1.05), (1.0, 1.9, .8), 'ED_Beyaz'); kutu('ca', (1.93, 0, 2.0), (.06, 1.7, .7), 'ED_Pencere'); kutu('se', (-.4, 0, 1.25), (4.64, 2.04, .14), 'ED_Mavi')
for s in (-1, 1): kutu('cy%d' % s, (1.2, s*1.0, 2.0), (.8, .05, .65), 'ED_Pencere'); kutu('f%d' % s, (2.72, s*.7, 1.1), (.05, .22, .22), 'ED_Lamba')
yaz('SM_ED_Minibus')
yeni(); sasi(10.5, [3.9], [-2.4, -3.7]); kabin(4.1, 'ED_Turuncu'); kutu('pl', (-1.2, 0, 1.1), (7.4, 2.4, .22), 'ED_Gri'); kutu('ku', (-1.8, 0, 2.0), (2.2, 2.0, 1.7), 'ED_Turuncu')
for s in (-1, 1): kutu('b%d' % s, (2.6, s*.45, 3.5), (9.6, .10, .10), 'ED_Turuncu'); kutu('c%d' % s, (2.6, s*.45, 2.9), (9.6, .10, .10), 'ED_Turuncu')
for i in range(9): kutu('x%d' % i, (-1.7 + i*1.08, 0, 3.2), (.07, .98, .07), 'ED_Turuncu')
yaz('SM_ED_Vinc')
# ---- depolama küreleri, projektör, su kulesi, kontrol binası, çalı, ot
yeni(); lathe('k', [(9.5*S(pi*i/20), 12 - 9.5*C(pi*i/20), i/20) for i in range(21)], 40, ['ED_Beyaz'])
for i in range(10): a = 2*pi*i/10; kutu('a%d' % i, (8.6*C(a), 8.6*S(a), 5.6), (.5, .5, 11.2), 'ED_Beyaz')
torus('h', 9.62, .12, 40, 6, ['ED_Gri'], z=12); kutu('m', (10.4, 0, 9), (.8, 1.0, 18), 'ED_Gri'); yaz('SM_ED_Kure')
yeni(); kutu('d', (0, 0, 15), (.35, .35, 30), 'ED_Gri'); kutu('p', (0, 0, 30.6), (.4, 4.6, 2.6), 'ED_Gri')
for i in range(12): kutu('l%d' % i, (.24, -1.8 + (i % 4)*1.2, 29.8 + (i//4)*.85), (.12, .8, .6), 'ED_Projektor')
yaz('SM_ED_Projektor')
yeni(); lathe('t', [(.0001, 62, 0), (6, 63, 0), (8, 67, 0), (8, 75, 1), (5, 79, 1), (.0001, 80.5, 1)], 32, ['ED_Beyaz']); lathe('g', [(2.6, 0, 0), (1.3, 8, 0), (1.3, 62.5, 1)], 20, ['ED_Beyaz']); yaz('SM_ED_SuKulesi')
yeni(); kutu('a', (0, 0, 9), (46, 116, 18), 'ED_Duvar'); kutu('b', (6, 0, 21), (30, 110, 6), 'ED_Duvar')
for i in range(4): kutu('c%d' % i, (24.5, -43 + i*28.6, 19), (5, 24, 7), 'ED_Pencere'); kutu('d%d' % i, (26, -57 + i*28.6, 20), (8, 2.5, 11), 'ED_Duvar')
yaz('SM_ED_Kontrol')
from mathutils import noise
def cali(ad, n, r, h):
    yeni(); V = []; F = []; U = []
    for i in range(n):
        a = random.random()*2*pi; e = random.uniform(.35, 1.25); L = h*random.uniform(.7, 1.15); w = .16*h; d = Vector((C(a)*C(e), S(a)*C(e), S(e))); y = Vector((-S(a), C(a), 0)); o0 = Vector((C(a), S(a), 0))*r*random.random()*.5
        b = len(V); u = i/n
        for t, g_ in ((0, .25), (.45, 1.), (1, .05)): 
            p = o0 + d*L*t + Vector((0, 0, -.35*L*t*t)); V += [tuple(p - y*w*g_), tuple(p + y*w*g_)]
        for q in range(2): F.append((b+2*q, b+2*q+1, b+2*q+3, b+2*q+2)); U.append([(0, q/2), (1, q/2), (1, (q+1)/2), (0, (q+1)/2)])
    mesh('c', V, F, U, 0, ['ED_Cali']); yaz(ad)
cali('SM_ED_Cali1', 26, 1.0, 1.7); cali('SM_ED_Cali2', 16, .6, 1.0)
# ---- zemin: 9 km disk (yakında sık halka) + 12 m yüksek rampa tepesi, alev kanalı
yeni(); H = 12.; Rn = [0, 60, 110, 170, 230, 320, 480, 760, 1300, 2300, 4200, 6500, 9000]; sg = 96; V = [(0, 0, H)]; F = []; U = []
def hz(x, y):
    d = max(abs(x)/1.15, abs(y)); k = min(1, max(0, (d - 115)/75)); h = H*(1 - k)
    if -26 > x > -5600 and abs(y) < 24: h = max(h, H*max(0, 1 - max(0, -x - 115)/330))     # taşıyıcı yolu rampası (batı)
    return h
for r in Rn[1:]:
    for i in range(sg): a = 2*pi*i/sg; V.append((r*C(a), r*S(a), hz(r*C(a), r*S(a))))
for i in range(sg): F.append((0, 1+i, 1+(i+1) % sg)); U.append([(0, 0)]*3)
for j in range(len(Rn)-2):
    for i in range(sg): a = 1+j*sg; F.append((a+i, a+sg+i, a+sg+(i+1) % sg, a+(i+1) % sg)); U.append([(0, 0)]*4)
# doğu kıyısı: rampanın 3,3 km doğusunda kara biter, deniz başlar (gökyüzü kubbesindeki kıyı çizgisiyle aynı eğri)
def kiyi(y): return 1000*(3.3 + .35*S(y*.00055) + .12*S(y*.0019))
SU = [p[0] > kiyi(p[1]) for p in V]; V = [(min(p[0], kiyi(p[1])), p[1], p[2]) for p in V]
q = [i for i, f in enumerate(F) if not all(SU[k] for k in f)]; F = [F[i] for i in q]; U = [U[i] for i in q]
mesh('z', V, F, U, 0, ['ED_Zemin']); yaz('SM_ED_Zemin')
