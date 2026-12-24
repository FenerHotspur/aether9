# MetaHuman dışa aktarımından oyun karakteri: tek iskelet, tek model, uçuş tulumu, küçük dokular. MetaHuman ya da saç eklentisi gerekmez.
# python3 Tools/a9_mh_yap.py <dışa aktarım klasörü A9_NN> <çıktı kökü> <soyad> [ön izleme.jpg]      Paketler: bpy, numpy, scipy, open3d-cpu, PIL
import bpy, sys, os, glob, math, json, numpy as np
from mathutils import Vector, Matrix
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from PIL import Image, ImageDraw, ImageFont
import open3d as o3d
Image.MAX_IMAGE_PIXELS = None
K, CK, SOYAD = sys.argv[1].rstrip('/')+'/', sys.argv[2].rstrip('/')+'/', sys.argv[3]; AD = K.rstrip('/').split('/')[-1]; MD, DD = CK+'Modeller/', CK+'Dokular/'
os.makedirs(MD, exist_ok=True); os.makedirs(DD, exist_ok=True); rapor = {'ad': AD}
PAR = ['thumb_01', 'thumb_02', 'thumb_03'] + [f+s for f in ('index', 'middle', 'ring', 'pinky') for s in ('_metacarpal', '_01', '_02', '_03')]
ANA = {'root', 'pelvis', 'spine_01', 'spine_02', 'spine_03', 'spine_04', 'spine_05', 'neck_01', 'neck_02', 'head'} | {b+'_'+s for s in 'lr' for b in ['clavicle', 'upperarm', 'lowerarm', 'hand', 'thigh', 'calf', 'foot', 'ball']+[q+'_twist_0'+k for q in ('upperarm', 'lowerarm', 'thigh') for k in '12']+PAR}
bpy.ops.wm.read_factory_settings(use_empty=True)

def oku(yol, lod='LOD0'):
    """FBX: seçilen LOD'un ağı (cm) ve iskeletin kemikleri"""
    eski = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=yol, use_anim=False); yeni = set(bpy.data.objects)-eski
    M = [o for o in yeni if o.type == 'MESH' and (lod in o.name.split('Mesh')[-1] or lod in o.name)] or [o for o in yeni if o.type == 'MESH']; o = M[0]; m = o.data; m.calc_loop_triangles()
    A = [x for x in yeni if x.type == 'ARMATURE']; olc = 1. if max(abs(v.co.z) for v in m.vertices) > 10 else 100.
    P = np.array([v.co[:] for v in m.vertices])*olc; T = np.array([t.vertices[:] for t in m.loop_triangles]); L = np.array([t.loops[:] for t in m.loop_triangles]); mi = np.array([t.material_index for t in m.loop_triangles]); uv = np.array([d.uv[:] for d in m.uv_layers[0].data])
    nl = np.array([l.normal[:] for l in m.loops]) if m.loops else None; G = [o.vertex_groups[i].name for i in range(len(o.vertex_groups))]; W = [{G[g.group]: g.weight for g in v.groups if g.weight > .001} for v in m.vertices]
    B = {b.name: (np.array(b.head_local)*(1. if A[0].data.bones[0].length > 0 and max(abs(c) for x in A[0].data.bones for c in x.head_local) > 10 else 100.), b.parent.name if b.parent else None) for b in A[0].data.bones} if A else {}
    for x in yeni: bpy.data.objects.remove(x)
    return dict(P=P, T=T, UV=uv[L], N=nl[L], mi=mi, W=W, B=B)
yuz = oku(K+'SKM_%s_FaceMesh.fbx' % AD); bed = oku(K+'SKM_%s_BodyMesh.fbx' % AD); giy = oku(K+'%s_Outfits.fbx' % AD, 'LOD1')
TB = glob.glob(os.path.dirname(K.rstrip('/'))+'_b/'+AD+'/TAM_*_FullBody.fbx'); tam = oku(TB[0], 'LOD1') if TB else None      # giysisiz tam beden (mh_5_beden.py): tulumun kalıbı
SAC = {}
for f in sorted(glob.glob(K+'*Card*Mesh*_LOD*.fbx')):
    kok, l = os.path.basename(f).split('_Card')[0], int(f.split('_LOD')[-1][0]); SAC.setdefault(kok, {})[l] = f
KEM = dict(yuz['B']); KEM.update({k: v for k, v in bed['B'].items() if k not in KEM or k in ANA})
# ---- yüzün 250 kemiği 13 kontrole iner: her kişide aynı ad, aynı eksen (mafsal göz ya da çene merkezi)
KON = {'Cene': KEM['FACIAL_C_Jaw'][0]}
for s_ in 'LR':
    g_ = KEM['FACIAL_%s_Eye' % s_][0]; KON.update({'Goz_'+s_: g_, 'UstKapak_'+s_: g_, 'AltKapak_'+s_: g_}); X_ = [v for k, (v, q) in KEM.items() if k.startswith('FACIAL_%s_LipCorner' % s_)]; KON['Dudak_'+s_] = np.mean(X_, axis=0)
    X_ = [v for k, (v, q) in KEM.items() if k.startswith('FACIAL_%s_ForeheadIn' % s_) or k.startswith('FACIAL_%s_ForeheadMid' % s_)]; KON['Kas_'+s_] = np.mean(X_, axis=0); X_ = [v for k, (v, q) in KEM.items() if k.startswith('FACIAL_%s_CheekInner' % s_)]; KON['Yanak_'+s_] = np.mean(X_, axis=0)
for k, v in KON.items(): KEM[k] = (np.asarray(v, float), 'head')
def kontrol(ad):
    """MetaHuman yüz kemiği -> [(kontrol, pay)]"""
    t = ad[7:]; s = t[0]; n = t[2:]
    if s in 'LR':
        if n.startswith('EyelidUpperFurrow'): return [('UstKapak_'+s, .25), ('Kas_'+s, .35), ('head', .4)]
        if n.startswith('EyelidUpper') or n.startswith('Eyelash'): return [('UstKapak_'+s, 1.)]
        if n.startswith('EyelidLower'): return [('AltKapak_'+s, 1.)]
        if n in ('Eye', 'EyeParallel', 'Pupil'): return [('Goz_'+s, 1.)]
        if n.startswith('LipCorner'): return [('Dudak_'+s, 1.)]
        if n.startswith('LipLower'): return [('Cene', .8), ('Dudak_'+s, .2)]
        if n.startswith('LipUpperOuter'): return [('Dudak_'+s, .45), ('head', .55)]
        if n.startswith('Forehead') or n.startswith('EyesackUpper'): return [('Kas_'+s, .8), ('head', .2)]
        if n.startswith('CheekInner') or n.startswith('EyesackLower'): return [('Yanak_'+s, .8), ('head', .2)]
        if n.startswith('Nasolabial'): return [('Yanak_'+s, .3), ('Dudak_'+s, .3), ('head', .4)]
        if n.startswith('CheekLower') or n.startswith('JawBulge'): return [('Cene', .45), ('head', .55)]
        if n.startswith('Chin') or n.startswith('Jawline') or n.startswith('JawRecess'): return [('Cene', .9), ('head', .1)]
        if n.startswith('UnderChin') or n.startswith('Neck'): return [('Cene', .5), ('head', .5)]
        return [('head', 1.)]
    if any(n.startswith(k) for k in ('Jaw', 'Chin', 'LipLower', 'LowerLip', 'MouthLower', 'TeethLower', 'Tongue')): return [('Cene', 1.)]
    if n.startswith('UnderChin'): return [('Cene', .6), ('head', .4)]
    if n.startswith('Forehead'): return [('Kas_L', .3), ('Kas_R', .3), ('head', .4)]
    return [('head', 1.)]
def ana(ad, yuzde):
    while ad:
        if ad in ANA: return ad
        ad = KEM[ad][1]
    return 'pelvis'
YK = set(KON)
def sade(W, yuzde=False):
    Y = []
    for w in W:
        d = {}
        for b, g in w.items():
            for a, o in (kontrol(b) if yuzde and b.startswith('FACIAL') else [(ana(b, yuzde), 1.)]): d[a] = d.get(a, 0)+g*o
        d = dict(sorted(d.items(), key=lambda t: -t[1])[:4]); s = sum(d.values()) or 1; Y.append({k: v/s for k, v in d.items()} if d else {'pelvis': 1.})
    return Y
for a in [q for q in (yuz, bed, giy, tam) if q]: a['W'] = sade(a['W'], a is yuz)
BOY = max(yuz['P'][:, 2]); J = {b: KEM[b][0] for b in KEM}
rapor['yuz_ucgen'] = len(yuz['T'])

# ---- yüz parçaları: malzeme sırası dışa aktarımda kayıyor, parçalar kemik ve yerden tanınır
def parca(a):
    ad = {}
    for m in sorted(set(a['mi'])):
        S = a['mi'] == m; v = np.unique(a['T'][S]); c = a['P'][v].mean(0); kem = {}
        for i in v:
            for b, g in a['W'][i].items(): kem[b] = kem.get(b, 0)+g
        en = max(kem, key=kem.get); boy = np.ptp(a['P'][v], axis=0).max()
        n = 'GozL' if en == 'Goz_L' and boy < 4.2 else 'GozR' if en == 'Goz_R' and boy < 4.2 else 'Deri' if boy > 20 else 'Kirpik' if en.startswith('UstKapak') else 'Dis' if abs(c[2]-J['Cene'][2]) < 5 and boy < 10 and c[2] < J['Goz_L'][2]-3 else 'At'
        ad[m] = n; rapor.setdefault('parca', {})[str(m)] = [n, en, round(float(boy), 1), int(S.sum())]
    return ad
PA = parca(yuz)

# ---- tulum: giysi + kollar + bacaklar tek kapalı yüzeye (Poisson), sonra şişirme, yaka ve bilekte kesim
def ornek(P, T, n):
    m = o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(P), o3d.utility.Vector3iVector(T)); m.compute_vertex_normals(); pc = m.sample_points_uniformly(n); return np.asarray(pc.points), np.asarray(pc.normals)
o3d.utility.random.seed(7)
gx_, gn_ = ornek(giy['P'], giy['T'], 90000)
def kol_disi(X):
    """tişörtün bol kolu tulumda torba yapar: kol eksenine uzak noktalar atılır"""
    k = np.ones(len(X), bool)
    for s_ in 'lr':
        a, b = J['upperarm_'+s_], J['lowerarm_'+s_]; d = b-a; t = (X-a)@d/(d@d); u = np.linalg.norm(X-(a+np.clip(t, 0, 1)[:, None]*d), axis=1); yan = np.abs(X[:, 0]) > abs(a[0])*.80; k &= ~((np.sign(X[:, 0]) == np.sign(a[0])) & yan & (u > 5.3) & (X[:, 2] < a[2]+2) & (X[:, 2] > J['spine_02'][2]))
    return k
kd = kol_disi(gx_); gx_, gn_ = gx_[kd], gn_[kd]
def kol_boru(s_):
    a, b = J['upperarm_'+s_], J['lowerarm_'+s_]; d = b-a; L_ = np.linalg.norm(d); d = d/L_; e1 = np.cross(d, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1); t, f = np.random.default_rng(3).uniform(.16, .85, 9000), np.random.default_rng(4).uniform(0, 2*np.pi, 9000); n_ = np.cos(f)[:, None]*e1+np.sin(f)[:, None]*e2; return a+(t*L_)[:, None]*d+n_*(4.8-.9*t)[:, None], n_
C = [(gx_, gn_), ornek(bed['P'], bed['T'], 60000), kol_boru('l'), kol_boru('r')]
bust = yuz['T'][np.isin(yuz['mi'], [m for m, n in PA.items() if n == 'Deri'])]; bust = bust[(yuz['P'][bust][:, :, 2] < J['neck_01'][2]+2).all(1)]
if len(bust): C.append(ornek(yuz['P'], bust, 12000))
if tam:      # tek ve eksiksiz kalıp: tişört, şort ve deri artık üst üste binmez, delik ve çukur kalmaz
    C = [ornek(tam['P'], tam['T'], 20000)]
X, N = np.concatenate([c[0] for c in C]), np.concatenate([c[1] for c in C])
# normaller dışa: en yakın gövde kemiği ekseninden uzağa
EK = [(J[a], J[b]) for a, b in [('pelvis', 'spine_03'), ('spine_03', 'spine_05'), ('spine_05', 'neck_01'), ('neck_01', 'head')]+[(x+s, y+s) for s in ('_l', '_r') for x, y in (('upperarm', 'lowerarm'), ('lowerarm', 'hand'), ('thigh', 'calf'), ('calf', 'foot'), ('foot', 'ball'))]]
def eksen(X):
    en = np.full(len(X), 1e9); yon = np.zeros((len(X), 3))
    for a, b in EK:
        d = b-a; t = np.clip(((X-a)@d)/(d@d), 0, 1); v = X-(a+t[:, None]*d); r = np.linalg.norm(v, axis=1); s = r < en; en[s] = r[s]; yon[s] = v[s]
    return yon, en
NH = N.copy(); y_, r_ = eksen(X)
gv_ = (np.abs(X[:, 0]) < abs(J['upperarm_l'][0])+1) & (X[:, 2] < J['upperarm_l'][2]-4) & (X[:, 2] > J['pelvis'][2]); y_[gv_] = (X[gv_]-J['spine_03'])*[1, 1, 0]  # koltuk altı: en yakın kemik kol olsa da yüzey gövdenindir
N = np.where(((N*y_).sum(1) < 0)[:, None], -N, N)
if tam: N = NH if (NH*y_).sum() > 0 else -NH      # kapalı ağın kendi normalleri doğrudur, yalnız işareti denetlenir
# başka bir katın altında kalan noktalar (astar, kumaşın altındaki ten, kıvrım içi) atılır: yüzeyde top ve çukur yapıyorlardı
def ortulu(X, N):
    ag_ = cKDTree(X); o = np.zeros(len(X), bool)
    for h in (1.0, 1.7, 2.6, 3.6): o |= ag_.query(X+N*h, distance_upper_bound=.42)[0] < .42
    return o
o_ = (ortulu(X, N) & (X[:, 2] < J['neck_01'][2]-5)) if not tam else np.zeros(len(X), bool); print('örtülü', int(o_.sum()), '/', len(X)); X, N = X[~o_], N[~o_]
ag_ = cKDTree(X).query(X, k=24)[1]; iyi = ((N[ag_].mean(1)*N).sum(1) > .3) | (X[:, 2] > J['neck_01'][2]-5) | (tam is not None); print('komşuya ters', int((~iyi).sum())); X, N = X[iyi], N[iyi]
pc = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(X)); pc.normals = o3d.utility.Vector3dVector(N)
def kumas(g):
    """Kumaşın hacmi: beden önce R kadar şişirilir, sonra geri alınır (girintiler ve parmak araları kapanır, kumaş germeden geçer); kalan pay yere göre değişen bolluktur. Bacaklar ayrı hesaplanır, birbirine yapışmaz."""
    from scipy.ndimage import distance_transform_edt as edt, zoom
    from skimage.measure import marching_cubes
    h = .55; V_ = np.asarray(g.vertices); a = V_.min(0)-7; b = V_.max(0)+7; bo = np.ceil((b-a)/h).astype(int); ek = [a[i]+h*np.arange(bo[i]) for i in range(3)]; XX, YY, ZZ = np.meshgrid(*ek, indexing='ij')
    # içerisi / dışarısı 11 ışının çoğunluğuyla bulunur; beden başıyla birlikte kapalıdır (boyundan kesilince göğüste sivri uçlar çıkıyordu)
    sah = o3d.t.geometry.RaycastingScene(); sah.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(g)); f = sah.compute_signed_distance(o3d.core.Tensor(np.stack([XX, YY, ZZ], -1).astype(np.float32)), nsamples=11).numpy().astype(np.float32)
    zc = J['pelvis'][2]-5.; f = np.maximum(f, ZZ-J['neck_01'][2]-5.5); taban = J['foot_l'][2]*.40; k = int((taban-a[2])/h); f[:, :, :k] = f[:, :, k:k+1]; f = np.maximum(f, -(ZZ+.7))      # botun yanı düz iner, tabanı düzdür
    def kapali(f, R):
        ic = f <= R; dis = edt(ic)*h; return np.where(ic, R-dis, R+edt(~ic)*h)
    ust = kapali(np.maximum(f, zc-2-ZZ), 3.6); sol = kapali(np.maximum(np.maximum(f, ZZ-zc-9), .15-XX), 2.8); sag = kapali(np.maximum(np.maximum(f, ZZ-zc-9), .15+XX), 2.8); F_ = np.minimum(ust, np.minimum(sol, sag)); F_ = gaussian_filter(F_, 1.5)
    pay = np.interp(ZZ, [0, taban+4, J['foot_l'][2]+5, J['foot_l'][2]+9, J['calf_l'][2]-12, J['calf_l'][2], J['thigh_l'][2]-14, J['pelvis'][2], J['spine_01'][2]+3, J['spine_03'][2], J['spine_05'][2], J['neck_01'][2]-1], [.9, .8, .7, 1.3, 1.7, 1.5, 1.4, 1.0, 1.1, 1.8, 1.1, .45])
    kol = np.minimum(np.sqrt((XX-J['hand_l'][0])**2+(YY-J['hand_l'][1])**2+(ZZ-J['hand_l'][2])**2), np.sqrt((XX-J['hand_r'][0])**2+(YY-J['hand_r'][1])**2+(ZZ-J['hand_r'][2])**2)); pay *= np.clip((kol+2)/15, .35, 1)
    v, t, _, _ = marching_cubes(F_-pay, 0.); g2 = o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(v*h+a), o3d.utility.Vector3iVector(t)); par, say, _ = g2.cluster_connected_triangles(); g2.remove_triangles_by_mask(np.asarray(par) != np.argmax(say)); g2.remove_unreferenced_vertices()
    g2 = g2.filter_smooth_taubin(12); g2 = g2.simplify_quadric_decimation(60000); g2.compute_vertex_normals()
    if (np.asarray(g2.vertex_normals)*eksen(np.asarray(g2.vertices))[0]).sum() < 0: g2.triangles = o3d.utility.Vector3iVector(np.asarray(g2.triangles)[:, ::-1]); g2.compute_vertex_normals()
    print('kumaş', len(g2.triangles)); return g2
if tam:      # tek ve kapalı ağ: yüzey tahmin edilmez
    g = o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(tam['P']), o3d.utility.Vector3iVector(tam['T'])); g.merge_close_vertices(.02); g.remove_degenerate_triangles(); g.remove_duplicated_triangles()
    par, say, _ = g.cluster_connected_triangles(); g.remove_triangles_by_mask(np.asarray(par) != np.argmax(say)); g.remove_unreferenced_vertices(); g.compute_vertex_normals()
    if (np.asarray(g.vertex_normals)*eksen(np.asarray(g.vertices))[0]).sum() < 0: g.triangles = o3d.utility.Vector3iVector(np.asarray(g.triangles)[:, ::-1]); g.compute_vertex_normals()
    g = kumas(g)
else:
    g, yog = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(pc, depth=8, scale=1.05); g = g.filter_smooth_taubin(30)
def kabarcik(g):
    """Poisson yüzeyinin gövdede bıraktığı top ve çukurlar: ağır yumuşatmadan 6 mm'den çok ayrılan bölge yumuşak yüzeye çekilir"""
    P0 = np.asarray(g.vertices).copy(); S = np.asarray(g.filter_smooth_laplacian(120, .5).vertices); d = np.linalg.norm(P0-S, axis=1)
    m = (d > .6) & (np.abs(P0[:, 0]) < abs(J['upperarm_l'][0])*1.02) & (P0[:, 2] > J['pelvis'][2]+2) & (P0[:, 2] < J['spine_05'][2]-2); w = m.astype(float); T0 = np.asarray(g.triangles)
    for _ in range(10):
        y = np.zeros(len(w)); say = np.zeros(len(w))
        for a_, b_ in ((0, 1), (1, 2), (2, 0)): np.add.at(y, T0[:, a_], w[T0[:, b_]]); np.add.at(y, T0[:, b_], w[T0[:, a_]]); np.add.at(say, T0[:, a_], 1); np.add.at(say, T0[:, b_], 1)
        w = np.maximum(m, y/np.maximum(say, 1))
    zz = P0[:, 2]; w = np.maximum(w, np.clip((zz-J['calf_l'][2]-3)/7, 0, 1)*np.clip((J['pelvis'][2]+14-zz)/7, 0, 1)*(np.linalg.norm(P0-J['hand_l'], axis=1) > 11)*(np.linalg.norm(P0-J['hand_r'], axis=1) > 11))  # şort ve tişört eteğinin basamağı tulumda olmaz
    print('kabarcık', int(m.sum()), 'nokta'); g.vertices = o3d.utility.Vector3dVector(P0*(1-w[:, None])+S*w[:, None]); return g
g = g if tam else kabarcik(g); g.compute_vertex_normals(); P, n = np.asarray(g.vertices).copy(), np.asarray(g.vertex_normals).copy()
def tara(P, k=5):
    """en yakın kaynak köşelerden kemik ağırlığı"""
    KG = [tam] if tam else [bed, giy]; KP = np.concatenate([q['P'] for q in KG]+[yuz['P']]); KW = sum([q['W'] for q in KG], [])+[{(b if b in ANA else 'head'): g for b, g in w.items()} for w in yuz['W']]; d, i = cKDTree(KP).query(P, k=k); Y = []
    for dd, ii in zip(d, i):
        e = {}
        for a, b in zip(1/(dd+.2)**2, ii):
            for kk, gg in KW[b].items(): e[kk] = e.get(kk, 0)+a*gg
        e = dict(sorted(e.items(), key=lambda t: -t[1])[:4]); s = sum(e.values()); Y.append({k: v/s for k, v in e.items()})
    return Y
def bol(P):
    """uzuv boyunca konum: bilekten uzaklık, ayak bileği, yaka"""
    r = {}
    for s in 'lr':
        a, b = J['lowerarm_'+s], J['hand_'+s]; d = (b-a)/np.linalg.norm(b-a); r['bilek_'+s] = (P-b)@d
    return r
def sis(P):
    kol = np.minimum(np.linalg.norm(P-J['hand_l'], axis=1), np.linalg.norm(P-J['hand_r'], axis=1)); y = .55+.45*np.clip((P[:, 2]-J['calf_l'][2])/25, 0, 1)*np.clip((J['spine_05'][2]-P[:, 2])/12, .1, 1); y = np.where(P[:, 2] < J['foot_l'][2]+4, .35, y); return y*np.clip(kol/9, .45, 1)
KS = 1-np.exp(-((P[:, 0]/11)**2+((P[:, 2]-J['pelvis'][2]+12)/9)**2)**2)  # kasıkta iki bacağın kumaşı birbirine girmesin
P = P if tam else P+n*(sis(P)*(.25+.75*KS))[:, None]
# kumaş bolluğu: eklemlerde yumuşak kıvrımlar
rg = np.random.default_rng(5)
def gurultu(P, f, tohum):
    q = np.random.default_rng(tohum); y = np.zeros(len(P))
    for _ in range(7): v = q.normal(size=3); v[2] *= 1.8; v *= f/np.linalg.norm(v); y += np.sin(P@v+q.uniform(0, 6.28))
    return y/7
def kivrim(P):
    e = np.zeros(len(P))
    for b, r in (('lowerarm_l', 9), ('lowerarm_r', 9), ('calf_l', 11), ('calf_r', 11), ('thigh_l', 13), ('thigh_r', 13), ('spine_01', 13), ('foot_l', 10), ('foot_r', 10), ('upperarm_l', 9), ('upperarm_r', 9)): e = np.maximum(e, np.exp(-(np.linalg.norm(P-J[b], axis=1)/r)**2))
    return e*np.sin(P[:, 2]*1.25+gurultu(P, .22, 3)*3.2)*.5+gurultu(P, .33, 4)*.35
P += n*(KS*kivrim(P)*(.38 if tam else .55)*(P[:, 2] > J['foot_l'][2]+3))[:, None]
# yaka boyna oturur
SZ_ = J['neck_01'][2]; YP = yuz['P'][np.abs(yuz['P'][:, 2]-SZ_-2.5) < 1.2]; BM = YP[:, :2].mean(0) if len(YP) else J['neck_01'][:2]; BR = np.percentile(np.linalg.norm(YP[:, :2]-BM, axis=1), 90)+1.1 if len(YP) else 8.
t_ = np.clip((P[:, 2]-SZ_+4.5)/5.5, 0, 1); t_ = t_*t_*(3-2*t_)*(np.linalg.norm(P[:, :2]-BM, axis=1) < 17); rr = np.linalg.norm(P[:, :2]-BM, axis=1); hedef = np.minimum(rr, BR+np.clip(SZ_+1-P[:, 2], 0, 9)*1.9); P[:, :2] = P[:, :2] if tam else BM+(P[:, :2]-BM)*(((1-t_)*rr+t_*hedef)/np.maximum(rr, 1e-6))[:, None]
g.vertices = o3d.utility.Vector3dVector(P); T = np.asarray(g.triangles); b_ = bol(P); YAKA = J['neck_01'][2]+2.6
KESIM = [(J['hand_'+k_]-(J['hand_'+k_]-J['lowerarm_'+k_])/np.linalg.norm(J['hand_'+k_]-J['lowerarm_'+k_])*1.2, (J['hand_'+k_]-J['lowerarm_'+k_])/np.linalg.norm(J['hand_'+k_]-J['lowerarm_'+k_]), J['hand_'+k_], 24) for k_ in 'lr']+[(np.array([0, J['neck_01'][1], YAKA]), np.array([0, -.22, 1])/np.hypot(1, .22), None, 0)]
def kes(P, T):
    """bilek ve yaka düzlemle kesilir: ağız düz bir çizgidir, diş diş değil"""
    import bmesh
    m = bpy.data.meshes.new('kes'); m.from_pydata(P.tolist(), [], T.tolist()); b = bmesh.new(); b.from_mesh(m)
    for co, no, mr, yr in KESIM:
        G_ = [f for f in b.faces if mr is None or (np.linalg.norm(np.array(f.calc_center_median())-mr) < yr)]; bmesh.ops.bisect_plane(b, geom=list({v for f in G_ for v in f.verts})+list({e for f in G_ for e in f.edges})+G_, plane_co=co, plane_no=no, dist=1e-4)
        sil = [f for f in b.faces if (np.array(f.calc_center_median())-co)@no > 1e-4 and (mr is None or np.linalg.norm(np.array(f.calc_center_median())-mr) < yr)]; bmesh.ops.delete(b, geom=sil, context='FACES')
    bmesh.ops.triangulate(b, faces=b.faces[:]); b.to_mesh(m); b.free(); return np.array([v.co[:] for v in m.vertices]), np.array([p.vertices[:] for p in m.polygons])
if not tam:
    el = ((b_['bilek_l'] > -1.2) & (np.linalg.norm(P-J['hand_l'], axis=1) < 24)) | ((b_['bilek_r'] > -1.2) & (np.linalg.norm(P-J['hand_r'], axis=1) < 24)); bas = P[:, 2] > YAKA+(P[:, 1]-J['neck_01'][1])*.22
    g.remove_vertices_by_mask(el | bas); par, say, _ = g.cluster_connected_triangles(); par = np.asarray(par); g.remove_triangles_by_mask(par != np.argmax(say)); g.remove_unreferenced_vertices()
g = g.simplify_quadric_decimation(9800 if tam else 7600); g.compute_vertex_normals()
if tam: P, T = kes(np.asarray(g.vertices), np.asarray(g.triangles)); g = o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(P), o3d.utility.Vector3iVector(T)); par, say, _ = g.cluster_connected_triangles(); g.remove_triangles_by_mask(np.asarray(par) != np.argmax(say)); g.remove_unreferenced_vertices(); g.compute_vertex_normals()
P, T, n = np.asarray(g.vertices), np.asarray(g.triangles), np.asarray(g.vertex_normals)

# ---- Blender: UV açılımı ve kenar kalınlığı
def ag(ad, P, T):
    m = bpy.data.meshes.new(ad); m.from_pydata(P.tolist(), [], T.tolist()); o = bpy.data.objects.new(ad, m); bpy.context.scene.collection.objects.link(o); return o
o = ag('Tulum', P, T); bpy.context.view_layer.objects.active = o; o.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.mesh.select_non_manifold(extend=False, use_wire=False, use_boundary=True, use_multi_face=False, use_non_contiguous=False, use_verts=False)
def astar():
    """ağızda kalınlık, sonra 5 cm içeri giren iç yüz: bakınca kumaşın içi görünür, boşluk değil"""
    import bmesh
    b = bmesh.from_edit_mesh(o.data)
    def uzat(E_, it):
        q = bmesh.ops.extrude_edge_only(b, edges=E_); V_ = [v for v in q['geom'] if isinstance(v, bmesh.types.BMVert)]
        for v in V_: v.co = Vector(it(np.array(v.co)))
        return [e for e in q['geom'] if isinstance(e, bmesh.types.BMEdge) and all(x in set(V_) for x in e.verts)]
    for co, no, mr, yr in KESIM:
        E_ = [e for e in b.edges if e.is_boundary and all(abs((np.array(v.co)-co)@no) < .05 for v in e.verts) and (mr is None or np.linalg.norm(np.array(e.verts[0].co)-mr) < yr)]
        if not E_: continue
        ort = np.mean([np.array(v.co) for e in E_ for v in e.verts], axis=0); ic_ = lambda q, k: q+(ort-q)/max(np.linalg.norm(ort-q), 1e-6)*k
        E_ = uzat(E_, lambda q: ic_(q, .15)+no*.25); E_ = uzat(E_, lambda q: ic_(q, .35)); uzat(E_, lambda q: ic_(q, .1 if mr is None else .75)-no*(5. if mr is None else 2.6))
    bmesh.update_edit_mesh(o.data)
astar() if tam else (bpy.ops.mesh.extrude_region_move(), bpy.ops.transform.shrink_fatten(value=1.5)); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.006); bpy.ops.object.mode_set(mode='OBJECT')
m = o.data; m.calc_loop_triangles(); TP = np.array([v.co[:] for v in m.vertices]); TT = np.array([t.vertices[:] for t in m.loop_triangles]); TL = np.array([t.loops[:] for t in m.loop_triangles]); TU = np.array([d.uv[:] for d in m.uv_layers[0].data])[TL]; TN = np.array([v.normal[:] for v in m.vertices]); bpy.data.objects.remove(o)
if (TN*eksen(TP)[0]).sum() < 0: TT = TT[:, ::-1]; TU = TU[:, ::-1]; TN = -TN
TW = tara(TP); rapor['tulum_ucgen'] = len(TT)
# ağırlıklar kumaş boyunca yayılır: koltuk altı ve kasıkta komşu köşeler ayrı kemiğe gidip yırtılmasın
KA = sorted({b for w in TW for b in w}); KI = {b: i for i, b in enumerate(KA)}; WM = np.zeros((len(TP), len(KA)))
for i, w in enumerate(TW):
    for b, g_ in w.items(): WM[i, KI[b]] = g_
_, es_ = np.unique(np.round(TP, 3), axis=0, return_inverse=True); es_ = es_.ravel(); nk = es_.max()+1; E_ = np.unique(np.sort(np.concatenate([es_[TT[:, [0, 1]]], es_[TT[:, [1, 2]]], es_[TT[:, [2, 0]]]]), 1), axis=0); E_ = E_[E_[:, 0] != E_[:, 1]]
W_ = np.zeros((nk, len(KA))); np.add.at(W_, es_, WM); W_ /= np.bincount(es_)[:, None]; dg = np.bincount(E_.ravel(), minlength=nk)[:, None]
for _ in range(6): Q_ = np.zeros_like(W_); np.add.at(Q_, E_[:, 0], W_[E_[:, 1]]); np.add.at(Q_, E_[:, 1], W_[E_[:, 0]]); W_ = .5*W_+.5*Q_/np.maximum(dg, 1)
WM = W_[es_]; TW = []
for w in WM: k_ = np.argsort(-w)[:4]; k_ = k_[w[k_] > .01]; TW.append({KA[k]: float(w[k]/w[k_].sum()) for k in k_})

# ---- tulum dokusu: her pikselin gövdedeki yeri bilinir; dikiş, fermuar, cep, isimlik oradan çizilir
R = 1024
def raster(U, V):
    """UV üçgenlerine köşe değerleri yayar"""
    I = np.zeros((R, R, V.shape[-1]), np.float32); D = np.zeros((R, R), bool)
    for u, v in zip(U, V):
        q = np.stack([u[:, 0]*R, (1-u[:, 1])*R], 1); a0, a1 = np.floor(q.min(0)-1.5).astype(int), np.ceil(q.max(0)+1.5).astype(int); a0 = np.clip(a0, 0, R-1); a1 = np.clip(a1, 1, R)
        xx, yy = np.meshgrid(np.arange(a0[0], a1[0])+.5, np.arange(a0[1], a1[1])+.5); d = (q[1, 1]-q[2, 1])*(q[0, 0]-q[2, 0])+(q[2, 0]-q[1, 0])*(q[0, 1]-q[2, 1])
        if abs(d) < 1e-9: continue
        a = ((q[1, 1]-q[2, 1])*(xx-q[2, 0])+(q[2, 0]-q[1, 0])*(yy-q[2, 1]))/d; b = ((q[2, 1]-q[0, 1])*(xx-q[2, 0])+(q[0, 0]-q[2, 0])*(yy-q[2, 1]))/d; c = 1-a-b; e = 1.2/max(math.sqrt(abs(d)), 1.2); s = (a > -e) & (b > -e) & (c > -e)
        Yy, Xx = yy[s].astype(int), xx[s].astype(int); w = np.stack([a[s], b[s], c[s]], 1); bos = ~D[Yy, Xx] | ((w > 0).all(1)); I[Yy[bos], Xx[bos]] = (w@v)[bos]; D[Yy, Xx] = True
    return I, D
I, D = raster(TU, np.concatenate([TP[TT], TN[TT]], -1)); H = I.reshape(-1, 6); p, nn = H[:, :3], H[:, 3:]/np.maximum(np.linalg.norm(H[:, 3:], axis=1, keepdims=True), 1e-6); x, y, z = p.T; on = nn[:, 1] < -.15; arka = nn[:, 1] > .15
b_ = bol(p); bl = np.maximum(np.where(np.linalg.norm(p-J['hand_l'], axis=1) < 26, b_['bilek_l'], -99), np.where(np.linalg.norm(p-J['hand_r'], axis=1) < 26, b_['bilek_r'], -99))
cz = lambda d, w: np.exp(-(d/w)**2)
h = np.zeros(len(p)); renk = np.tile(np.array([.150, .178, .235]), (len(p), 1)); govde = np.abs(x) < 17
def boya(s, c, guc=1.):
    global renk
    s = np.clip(s, 0, 1)[:, None]*guc; renk = renk*(1-s)+np.array(c)*s
def dikis(d, s=1):
    global h
    h -= cz(d, .22)*.10*s; h += (cz(d-.55, .12)+cz(d+.55, .12))*.035*s*(.6+.4*np.sin((x+y+z)*9)); boya(cz(d, .3)*.35*s, (.075, .09, .12))
SZ, BEL, GZ, OM = J['neck_01'][2], J['spine_01'][2]+1, J['spine_04'][2]+4, J['upperarm_l'][2]
fz = on & (z > J['pelvis'][2]-6) & govde; h += cz(x, .5)*.12*fz; boya(cz(x, .42)*fz, (.42, .40, .36)); h += cz(x, .5)*.05*np.sin(z*14)*fz; dikis(np.abs(x)-2.1, fz)
dikis(z-BEL, govde*1.); dikis(z-BEL-3.2, govde*1.); boya(((z > BEL) & (z < BEL+3.2) & govde)*.25, (.10, .12, .16))
dikis(np.where(np.abs(y-J['spine_03'][1]) < 30, y-J['spine_03'][1]+2, 99), (~on & ~arka)*1.)
def kutu(cx, cz_, gx, gz, yuzey, kapak=True, r=.8):
    """dikdörtgen cep: kabarık, kenarı dikişli"""
    global h
    dx, dz = np.abs(x-cx)-gx, np.abs(z-cz_)-gz; d = np.hypot(np.maximum(dx+r, 0), np.maximum(dz+r, 0))+np.minimum(np.maximum(dx, dz)+r, 0)-r; ic = yuzey*(1/(1+np.exp(d*7))); h += ic*.22; boya(ic*.16, (.21, .24, .30)); dikis(d+.45, yuzey*.8)
    if kapak: dikis(z-(cz_+gz-2.6), ic); boya(cz(np.hypot(x-cx, z-(cz_+gz-1.4)), .45)*ic, (.45, .44, .42))
GX = 8.3
for s in (1, -1): kutu(s*GX, GZ, 4.6, 5.2, on*1.); kutu(s*(J['thigh_l'][0]+2.2), (J['thigh_l'][2]+J['calf_l'][2])/2+2, 5.0, 7.5, on*1.)
kutu(-J['calf_l'][0]*1.02, (J['calf_l'][2]+J['foot_l'][2])/2+4, 3.6, 5.5, on*1.)
def yazi(im, cx, cz_, gx, gz):
    """gövdenin önüne resim basar (kendi çizimimiz; gerçek kurum işareti yok)"""
    global renk
    A = np.asarray(im.convert('RGBA'), float)/255; s = on & (np.abs(x-cx) < gx) & (np.abs(z-cz_) < gz)
    u = np.clip(((x-cx)/gx*.5+.5)*A.shape[1], 0, A.shape[1]-1).astype(int); v = np.clip((.5-(z-cz_)/gz*.5)*A.shape[0], 0, A.shape[0]-1).astype(int); a = (A[v, u, 3]*s)[:, None]; renk = renk*(1-a)+(A[v, u, :3]**2.2)*a
YT = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'; F = lambda b: ImageFont.truetype(YT, b) if os.path.exists(YT) else ImageFont.load_default()
im = Image.new('RGBA', (400, 100), (214, 205, 184, 255)); d_ = ImageDraw.Draw(im); d_.rectangle((5, 5, 394, 94), outline=(60, 66, 80, 255), width=5); fb = 58
while d_.textlength(SOYAD.upper(), font=F(fb)) > 350: fb -= 2
d_.text((200, 50), SOYAD.upper(), font=F(fb), fill=(38, 44, 58, 255), anchor='mm'); ISIM = im      # gövdenin sol göğsü: +X
im = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); d_ = ImageDraw.Draw(im); d_.ellipse((6, 6, 250, 250), fill=(190, 92, 38, 255), outline=(224, 214, 192, 255), width=12); d_.ellipse((70, 88, 178, 196), fill=(224, 214, 192, 255)); d_.arc((34, 60, 222, 226), 200, 340, fill=(224, 214, 192, 255), width=9); d_.text((124, 142), 'A9', font=F(64), fill=(38, 44, 58, 255), anchor='mm'); ARMA = im
AT = Image.new('RGB', (512, 256), (214, 205, 184)); AT.paste(ISIM.resize((500, 124)).convert('RGB'), (6, 2)); ar = ARMA.resize((126, 126)); zm = Image.new('RGB', (126, 126), (92, 104, 124)); zm.paste(ar, (0, 0), ar); AT.paste(zm, (0, 129)); AT.save(DD+'T_%s_Yama.png' % AD)
def yama(cx, cz_, gx, gz, u0, v0, u1, v1, nx, nz):
    """tulumun önüne oturan küçük ızgara"""
    of = TP[TN[:, 1] < -.1]; ag_ = cKDTree(of[:, [0, 2]]); XX, ZZ = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(1, -1, nz)); q = np.stack([cx+XX.ravel()*gx, cz_+ZZ.ravel()*gz], 1); d, i = ag_.query(q, k=6); w = 1/(d+.15)**2; Y = (of[i, 1]*w).sum(1)/w.sum(1)
    A_ = np.stack([XX.ravel()*0+1, XX.ravel(), ZZ.ravel(), XX.ravel()**2], 1); k_ = np.linalg.lstsq(A_, Y, rcond=None)[0]; Y = A_@k_; Y -= max(0, (Y-(of[i, 1]).min(1)).max())+.12; V = np.stack([q[:, 0], Y, q[:, 1]], 1); uv = np.stack([u0+(XX.ravel()*.5+.5)*(u1-u0), 1-(v0+(.5-ZZ.ravel()*.5)*(v1-v0))], 1); F_ = []
    for a in range(nz-1):
        for b in range(nx-1): i0 = a*nx+b; F_ += [[i0, i0+nx, i0+1], [i0+1, i0+nx, i0+nx+1]]
    return V, np.array(F_), uv
YM = [yama(GX, GZ+7.8, 4.5, 1.12, 6/512, 2/256, 506/512, 126/256, 9, 3), yama(-GX, GZ+8.7, 2.5, 2.5, 0, 129/256, 126/512, 255/256, 6, 6)]
mans = (bl > -4.6)*1.; boya(mans*.45, (.09, .105, .14)); dikis(np.where(bl > -30, bl+4.6, 99)); h += mans*.12*np.sin(bl*7)
yk = (z > SZ-1.5) & (np.hypot(x, y-J['neck_01'][1]) < 11); boya(yk*.45, (.09, .105, .14)); h += yk*.10*np.sin(z*7)
AY = J['foot_l'][2]+3.5; corap = z < AY; boya(corap*.92, (.40, .385, .345) if not tam else (.075, .068, .060)); boya((z < 1.9)*(.9 if tam else 0.), (.30, .27, .22)); h += corap*(.05*np.sin(np.hypot(x-np.sign(x)*J['foot_l'][0], y)*7)); dikis(z-AY, 1.)
kv = kivrim(p); h += np.where(corap, 0, kv*.42); doku = np.sin((x+z)*22)*np.sin((x-z+y)*22); renk *= (1+.07*doku+.10*gurultu(p, .5, 8)+.10*kv)[:, None]*(1-.16*cz(np.linalg.norm(p-J['calf_l'], axis=1), 7)*0)[:, None]
for b in ('calf_l', 'calf_r', 'lowerarm_l', 'lowerarm_r'): boya(cz(np.linalg.norm(p-J[b], axis=1), 7)*.22, (.24, .27, .33))      # diz ve dirsek ağarması
sakla = lambda A: A.reshape(R, R, -1)
def yay(A):
    """boşluğu komşu renkle doldurur (mip sızıntısı)"""
    from scipy.ndimage import distance_transform_edt
    i = distance_transform_edt(~D, return_distances=False, return_indices=True); return A[i[0], i[1]]
Hh = yay(sakla(h[:, None]))[..., 0]; Pp = yay(sakla(p)); olcek = np.maximum(np.linalg.norm(np.gradient(Pp, axis=1), axis=2), .02); olcek = np.clip(gaussian_filter(olcek, 2), .05, .6)
gx, gy = np.gradient(Hh, axis=1)/olcek, np.gradient(Hh, axis=0)/olcek; mk = ~D; gx[mk] = gy[mk] = 0; ny = np.stack([-gx, gy, np.ones_like(gx)], -1); ny = np.clip(ny, -2.2, 2.2); ny /= np.linalg.norm(ny, axis=2, keepdims=True)      # DirectX yeşili malzemede çevrilmez: gy burada UV aşağı yönünde
ny[..., 1] *= -1
srgb = lambda c: np.where(c <= .0031308, c*12.92, 1.055*np.clip(c, 1e-6, 1)**(1/2.4)-.055)
Image.fromarray((np.clip(srgb(yay(sakla(renk))), 0, 1)*255+.5).astype(np.uint8)).save(DD+'T_%s_Tulum_BC.png' % AD); Image.fromarray(((ny*.5+.5)*255+.5).astype(np.uint8)).save(DD+'T_%s_Tulum_N.png' % AD)

# ---- kendi dokuları küçült
def kucult(ad, yeni, b, kanal='RGB'):
    f = K+ad+'.png'
    if os.path.exists(f): Image.open(f).convert('RGBA').convert(kanal).resize((b, b), Image.LANCZOS).save(DD+'T_%s_%s.png' % (AD, yeni)); return True
KF = next(k for k in ('T_Head', 'T_Head_LOD3', 'T_Head_LOD5to7') if os.path.exists(K+k+'_BC.png'))
rapor['dokular'] = sorted(os.path.basename(f) for f in glob.glob(K+'*.png'))
for e, b in (('BC', 1024), ('N', 1024), ('SRMF', 512)): kucult(('T_Head_LOD5to7' if e == 'BC' and os.path.exists(K+'T_Head_LOD5to7_BC.png') else KF)+'_'+e, 'Yuz_'+e, b)
for e, b in (('BC', 512), ('N', 512)): kucult('T_Body_'+e, 'El_'+e, b)
kucult('T_Teeth_BC', 'Dis_BC', 256)
for s in 'LR':      # göz: ak + iris + gözbebeği tek dokuda
    a_ = np.asarray(Image.open(K+'T_EyeSclera%s_BC.png' % s).convert('RGB').resize((512, 512), Image.LANCZOS), float); IR = .158; n_ = int(512*IR*2); ir = np.asarray(Image.open(K+'T_EyeIris%s_BC.png' % s).convert('RGB').resize((n_, n_), Image.LANCZOS), float); o_ = (512-n_)//2
    yy, xx = np.mgrid[0:512, 0:512]; r_g = np.hypot(xx-255.5, yy-255.5)/512; katman = a_.copy(); katman[o_:o_+n_, o_:o_+n_] = np.clip(ir*2.1+8, 0, 255); m_ = np.clip((IR-r_g)/.012, 0, 1)[..., None]; a_ = a_*(1-m_)+katman*m_; a_ *= (1-.55*np.exp(-((r_g-IR)/.012)**2))[..., None]; a_ *= np.clip((r_g-.048)/.008, .03, 1)[..., None]; Image.fromarray(np.clip(a_, 0, 255).astype(np.uint8)).save(DD+'T_%s_Goz%s.png' % (AD, s))
for k in SAC:
    f = glob.glob(K+k+'*RootUVSeedCoverage.png')
    if f: Image.open(f[0]).save(DD+'T_%s_%s.png' % (AD, k.split('_')[0]))

# ---- birleştir: tek ağ, malzeme yuvaları, sade iskelet
PP, TTT, UU, MM, WW, YU = [], [], [], [], [], []
def ekle(P, T, UV, W, yuva):
    if not len(T): return
    v, i = np.unique(T, return_inverse=True); i = i.reshape(T.shape); b = sum(len(q) for q in PP); PP.append(P[v]); TTT.append(i+b); UU.append(UV); WW.extend([W[k] for k in v])
    if yuva not in YU: YU.append(yuva)
    MM.extend([YU.index(yuva)]*len(T))
for m_, n_ in PA.items():
    if n_ == 'At': continue
    S = yuz['mi'] == m_
    if n_ == 'Deri':      # boyun yakanın içinde 11 cm aşağı iner ve yakadan dar kalır: baş dönünce arası açılmaz
        q_ = yuz['P'][yuz['T']]; S &= ~(q_[:, :, 2] < YAKA-11).any(1); P_ = yuz['P']; rr_ = np.linalg.norm(P_[:, :2]-BM, axis=1); ic_ = np.clip((YAKA+2.5-P_[:, 2])/3.5, 0, 1); dar = np.minimum(rr_*.93, BR+.4) if tam else np.minimum(rr_, BR-.7); yeni_ = rr_*(1-ic_)+dar*ic_; yuz['P'] = P_.copy(); yuz['P'][:, :2] = BM+(P_[:, :2]-BM)*(yeni_/np.maximum(rr_, 1e-6))[:, None]      # tulumun içinde kalan göğüs atılır
    if n_ == 'Kirpik': continue
    ekle(yuz['P'], yuz['T'][S], yuz['UV'][S], yuz['W'], n_)
bb = bol(bed['P']); el = ((bb['bilek_l'] > -8) & (np.linalg.norm(bed['P']-J['hand_l'], axis=1) < 27)) | ((bb['bilek_r'] > -8) & (np.linalg.norm(bed['P']-J['hand_r'], axis=1) < 27)); S = el[bed['T']].any(1)
eluv = bed['UV'][S]; ekle(bed['P'], bed['T'][S], eluv, bed['W'], 'El'); rapor['el_uv'] = [eluv.reshape(-1, 2).min(0).tolist(), eluv.reshape(-1, 2).max(0).tolist()]
ekle(TP, TT, TU, TW, 'Tulum')
for V_, F_, u_ in YM: ekle(V_, F_, u_[F_], tara(V_), 'Yama')
for k, L_ in SAC.items():
    if k.startswith('Eyebrow'): continue      # kaş yüz dokusunda pişmiştir
    HED = 11000 if k.startswith('Hair') else 1500; sec = next((l for l in sorted(L_) if True), None); A = None
    for l in sorted(L_):
        A = oku(L_[l])
        if len(A['T']) <= HED: break
    kafa = [{'head': 1.}]*len(A['P'])
    if not k.startswith('Hair'):      # kaş, kirpik, bıyık: yüzle birlikte oynar
        d, i = cKDTree(yuz['P']).query(A['P'], k=1); kafa = [yuz['W'][q] for q in i]
    ekle(A['P'], A['T'], A['UV'], kafa, k.split('_')[0]); rapor.setdefault('sac', {})[k] = len(A['T'])
P = np.concatenate(PP); T = np.concatenate(TTT); U = np.concatenate(UU); rapor['ucgen'] = len(T); rapor['kose'] = len(P); rapor['yuva'] = YU
me = bpy.data.meshes.new('SK_'+AD); me.from_pydata(P.tolist(), [], T.tolist()); uvl = me.uv_layers.new(name='UV0'); uvl.data.foreach_set('uv', U.reshape(-1).astype(np.float32)); me.polygons.foreach_set('material_index', np.array(MM, np.int32)); me.polygons.foreach_set('use_smooth', [True]*len(T))
for y in YU: me.materials.append(bpy.data.materials.new('MH_'+y))
ob = bpy.data.objects.new('SK_'+AD, me); bpy.context.scene.collection.objects.link(ob)
kul = {b for w in WW for b in w}
for b in list(kul):
    q = KEM[b][1]
    while q:
        if q in ANA or q in YK: kul.add(q)
        q = KEM[q][1]
kul |= {b for b in ANA if b in KEM and not any(b.startswith(f) for f in ('index_met',))} | set(KON); kul.discard('root')
arm = bpy.data.armatures.new('root'); ao = bpy.data.objects.new('root', arm); bpy.context.scene.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
sira = lambda b: 0 if KEM[b][1] is None else 1+sira(KEM[b][1])
for b in sorted(kul, key=sira):
    e = arm.edit_bones.new(b); e.head = Vector(J[b]); e.tail = e.head+Vector((0, 0, 2)); e.roll = 0; q = KEM[b][1]
    while q and q not in kul: q = KEM[q][1]
    if q: e.parent = arm.edit_bones[q]
bpy.ops.object.mode_set(mode='OBJECT'); rapor['kemik'] = len(kul); rapor['eklem'] = {b: [round(float(c), 3) for c in J[b]] for b in sorted(kul)}
GR = {b: ob.vertex_groups.new(name=b) for b in sorted(kul)}
for i, w in enumerate(WW):
    for b, g_ in w.items(): GR[b].add([i], g_, 'REPLACE')
ob.parent = ao; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = ao
bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.unit_settings.scale_length = .01
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); ao.select_set(True)
bpy.ops.export_scene.fbx(filepath=MD+'SK_%s.fbx' % AD, use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type='FACE', use_tspace=False, primary_bone_axis='Y', secondary_bone_axis='X', apply_unit_scale=True)
json.dump(rapor, open(CK+AD+'.json', 'w'), ensure_ascii=False, indent=1); bpy.ops.wm.save_as_mainfile(filepath='/tmp/%s.blend' % AD)
print(json.dumps({k: v for k, v in rapor.items() if k not in ('eklem', 'dokular')}, ensure_ascii=False))
