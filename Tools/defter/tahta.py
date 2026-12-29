"""Helikopter pilotunun diz tahtası (sahibin resmi 05a, 05b): menteşeli kapak, yaylı mandal, kâğıt blok, kalem, kırmızı camlı lamba. python3 Tools/defter/tahta.py doku | yap | bak <çıktı.jpg> [derece]
Parçalar: Sag (tepsi, blok, mandal, kalem, lamba kolu), Sol (kapak), Isik (kırmızı cam: gece yanar). Eksen model.py ile aynı; yaprak ve sırt yoktur."""
import sys; ARG = sys.argv[:]; sys.argv = ['model.py', 'tahta']
import math, cv2, numpy as np
sys.path.insert(0, '/home/claude/aether9/Tools/defter'); from kisiler import KISI, PILOT, YAZI
S = '/home/claude/aether9/Kaynak_Varliklar/Florida/Defter/sahip/'; CI = '/home/claude/aether9/Kaynak_Varliklar/Florida/Defter/cikti/'; N = 2048
YER = dict(on=(0, 0, 1024, 1536), arka=(1024, 0, 2048, 1536), ic=(0, 1536, 512, 2048), mandal=(512, 1536, 1024, 1830), kalem=(1024, 1536, 2048, 1600), kol=(1024, 1600, 2048, 1664), cam=(1024, 1664, 1152, 1792), celik=(1152, 1664, 1280, 1792), boya=(1280, 1664, 1536, 1920), kagit=(1024, 1920, 2048, 2048))
def doku():
    a = cv2.imread(S+'05a_pilot_tahta.jpg'); O = np.zeros((N, N, 4), 'uint8'); O[..., 3] = 165
    def koy(ad, x0, y0, x1, y1, pr, don=False):
        X0, Y0, X1, Y1 = YER[ad]; k = a[y0:y1, x0:x1]; k = cv2.rotate(k, cv2.ROTATE_90_COUNTERCLOCKWISE) if don else k; O[Y0:Y1, X0:X1, :3] = cv2.resize(k, (X1-X0, Y1-Y0), interpolation=cv2.INTER_CUBIC); g = cv2.cvtColor(O[Y0:Y1, X0:X1, :3], 6).astype('f'); O[Y0:Y1, X0:X1, 3] = np.clip((pr-(g-g.mean())*.0016)*255, 60, 245)
    koy('on', 240, 207, 511, 676, .60); koy('arka', 882, 207, 1152, 676, .60); koy('ic', 1326, 213, 1590, 676, .66); koy('mandal', 1661, 207, 1823, 300, .42); koy('kalem', 1882, 306, 1905, 634, .40, True); koy('kol', 737, 172, 743, 262, .38, True); koy('cam', 2300, 1085, 2385, 1165, .12); koy('celik', 1700, 262, 1790, 284, .40); koy('boya', 1390, 320, 1540, 470, .62)
    X0, Y0, X1, Y1 = YER['kagit']; r = np.random.default_rng(5); O[Y0:Y1, X0:X1, :3] = np.clip(np.float32([178, 196, 200])*(1+.10*r.normal(0, 1, (Y1-Y0, 1, 1))), 0, 255); O[Y0:Y1, X0:X1, 3] = 230; cv2.imwrite(CI+'T_DF_Pilot_Kap.png', O)
    import doku as D; D.sayfa_yap('Pilot', PILOT)
if ARG[1] == 'doku': doku(); sys.exit()
src = open('/home/claude/aether9/Tools/defter/model.py').read(); exec(src[:src.index("bpy.ops.wm.read_factory_settings")])
W, H, T = PILOT['olcu']; h = T/2
def uv(ad, u, v): x0, y0, x1, y1 = YER[ad]; return np.stack([(x0+(x1-x0)*(np.asarray(u, float)*.97+.015))/N, 1-(y0+(y1-y0)*(np.asarray(v, float)*.97+.015))/N], -1)
def cerceve(x0, x1, y0, y1, r, n=9):      # yuvarlak köşeli çevre, saat yönünün tersine
    P = []
    for cx, cy, a0 in ((x1-r, y1-r, 0), (x0+r, y1-r, 90), (x0+r, y0+r, 180), (x1-r, y0+r, 270)): P += [(cx+r*math.cos(math.radians(a0+90*k/(n-1))), cy+r*math.sin(math.radians(a0+90*k/(n-1)))) for k in range(n)]
    return np.array(P+[P[0]])
def dolu(A, C, z, uvf, ters, renk=1., mat=0):      # düz yüz: merkezden yelpaze
    m = C.mean(0); P = np.stack([np.concatenate([np.repeat(m[None], len(C), 0), np.full((len(C), 1), z)], 1), np.concatenate([(C+m)/2, np.full((len(C), 1), z)], 1), np.concatenate([C, np.full((len(C), 1), z)], 1)]); A.izgara(P, uvf(P[..., 0], P[..., 1]), np.full(P.shape[:2], renk), mat, ters)
def duvar(A, katlar, uvf, ters, renk): P = np.stack([np.concatenate([C, np.full((len(C), 1), z)], 1) for C, z in katlar]); A.izgara(P, uvf(P), np.tile(np.array(renk, float)[:, None], (1, P.shape[1])), 0, ters)
def boru(A, yol, r, ad, kose=9, mat=0):
    yol = np.array(yol, float); Tn = np.gradient(yol, axis=0); Tn /= np.linalg.norm(Tn, axis=1)[:, None]; ref = np.array([.13, .2, .97]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(yol, axis=0), axis=1))]); L /= L[-1]; r = np.broadcast_to(np.asarray(r, float), (len(yol),)); P = []; U = []
    for j in range(kose+1): a = 2*math.pi*j/kose; K_ = np.cross(Tn, ref); K_ /= np.linalg.norm(K_, axis=1)[:, None]; B = np.cross(K_, Tn); P.append(yol+(K_*math.cos(a)+B*math.sin(a))*r[:, None]); U.append(uv(ad, L, np.full(len(L), .5+.46*math.cos(a))))
    A.izgara(np.array(P), np.array(U), np.ones((kose+1, len(yol))), mat, False)
def kutu(A, x0, x1, y0, y1, z0, z1, ad, r=.12, renk=1.):
    C = lambda k: cerceve(x0+k, x1-k, y0+k, y1-k, r, 4); f = lambda X, Y: uv(ad, (X-x0)/(x1-x0), 1-(Y-y0)/(y1-y0)); duvar(A, [(C(0), z0), (C(0), z1-.05), (C(.05), z1)], lambda P: f(P[..., 0], P[..., 1]), False, [.6*renk, renk, renk]); dolu(A, C(.05), z1, f, False, renk)
def tepsi(yon):      # sığ tepsi: dışı arka ya da ön yüz, içi kapağın içi; kenarı kıvrık sac
    A = M(); x0, x1 = .22, W-.30; ana = 'arka' if yon > 0 else 'on'; dis = lambda X, Y: uv(ana, (1-(X-x0)/(x1-x0)) if yon > 0 else (X-x0)/(x1-x0), 1-(Y+H/2)/H); ic = lambda X, Y: uv('ic', (X-x0)/(x1-x0) if yon > 0 else 1-(X-x0)/(x1-x0), 1-(Y+H/2)/H); C = lambda k, r=1.35: cerceve(x0+k, x1-k, -H/2+k, H/2-k, max(r-k, .2)); boya = lambda P: uv('boya', np.linspace(0, 1, P.shape[1])[None]*np.ones(P.shape[:2]), np.linspace(.2, .8, P.shape[0])[:, None]*np.ones(P.shape[:2])); y = yon < 0
    dolu(A, C(.30), 0., dis, not y); duvar(A, [(C(.30), 0.), (C(.09), .09), (C(0), .30), (C(0), h-.10), (C(.05), h-.02), (C(.12), h-.02), (C(.16), h-.10), (C(.18), .30), (C(.34), .14)], boya, y, [1, 1, 1, 1, 1, 1, .9, .55, .45]); dolu(A, C(.34), .14, ic, y, .75)
    for k in range(9): yy = -H/2+2.6+k*(H-5.2)/8; boru(A, np.stack([np.full(6, .0), np.linspace(yy-1.05, yy+1.05, 6), np.full(6, h-.02)], 1), .20, 'boya', 8) if k % 2 == (yon > 0) else None
    return A
def parcalar():
    A = tepsi(1); px0, px1, py0, py1 = PILOT['kagit']; sf = lambda X, Y: np.stack([.5+.5*(X-px0)/(px1-px0), (Y-py0)/(py1-py0)], -1); C = lambda k: cerceve(px0+k, px1-k, py0+k, py1-k, .5, 6); g = np.random.default_rng(2)
    duvar(A, [(C(.10), .15), (C(.02), .50), (C(0.), .78)], lambda P: uv('kagit', np.linspace(0, 1, P.shape[1])[None]*np.ones(P.shape[:2]), np.linspace(1, 0, 3)[:, None]*np.ones(P.shape[:2])), False, [.35, .7, 1.])
    for z, kal in ((.79, 0.), (.81, .30)):      # üst yaprak: mandalın altından çıkar, alt köşesi hafif kalkar
        x = np.linspace(0, 1, 22); y = np.linspace(0, 1, 26); X, Y = np.meshgrid(x, y); r = .04; XX = px0+X*(px1-px0); YY = py0+Y*(py1-py0); Z = z+kal*np.clip((X-.45)/.55, 0, 1)**2*np.clip((.55-Y)/.55, 0, 1)**2+.018*np.sin(Y*9)*np.sin(X*5)*(1-Y); golge = 1-.55*np.exp(-np.maximum(0, (PILOT['mandal_alt']-YY))/.35); A.izgara(np.stack([XX, YY, Z], -1), sf(XX, YY), golge, 1, False)
    ma = PILOT['mandal_alt']; kutu(A, 2.9, 10.9, ma+.0, H/2-.1, .80, 1.12, 'mandal', .25); kutu(A, 3.0, 10.8, ma-.12, ma+1.15, 1.02, 1.30, 'celik', .2); boru(A, np.stack([np.linspace(4.2, 9.6, 40), np.full(40, H/2-1.75)+.0, 1.42+.0*np.arange(40)], 1), .17, 'celik', 8); th = np.linspace(0, 2*math.pi*13, 260); boru(A, np.stack([np.linspace(5.6, 8.2, 260), H/2-1.75+.33*np.cos(th), 1.42+.33*np.sin(th)], 1), .075, 'celik', 5)
    boru(A, np.stack([np.full(24, W+.28), np.linspace(7.4, -8.6, 24), np.full(24, .42)], 1), [.40]*20+[.38, .27, .15, .05], 'kalem', 12); kutu(A, W-.12, W+.66, -.2, 1.6, .0, .92, 'boya', .15)
    P = np.array([(W+.28, 7.6, .42), (W+.30, 9.6, .5), (W+.1, 11.6, .9), (W-1., 13.3, 1.9), (W-2.9, 14.1, 3.0), (W-4.6, 13.9, 3.5)]); t = np.linspace(0, 5, 80); K_ = np.stack([np.interp(t, range(6), P[:, k]) for k in range(3)], 1)
    for _ in range(14): K_[1:-1] = (K_[:-2]+2*K_[1:-1]+K_[2:])/4
    boru(A, K_, .30+.028*np.sin(np.arange(80)*2.1), 'kol', 9); d = K_[-1]-K_[-4]; d /= np.linalg.norm(d); d = d+np.array([-.25, -.45, -.35]); d /= np.linalg.norm(d); u = np.linspace(0, 1, 12)[:, None]; boru(A, K_[-1]+d*u*1.5, [.30, .42, .62, .66, .66, .66, .72, .72, .72, .72, .66, .60], 'celik', 14)
    c = K_[-1]+d*1.45; f = np.linspace(0, math.pi/2, 9); I = M(); boru(I, c+d*np.concatenate([[0], .45+.60*np.sin(f)])[:, None], np.concatenate([[.56], .56*np.cos(f)+.004]), 'cam', 14); print('lamba yeri', np.round(c+d*.5, 2)); return {'Sag': A, 'Sol': (lambda B: ([v.__setitem__(0, -v[0]) for v in B.v], B)[1])(tepsi(-1)), 'Isik': I}
bpy.ops.wm.read_factory_settings(use_empty=True)
def kur2(): return {p: a.yap('SM_DF_Pilot_'+p) for p, a in parcalar().items()}
if ARG[1] == 'yap':
    for p, o in kur2().items():
        for n in (('Kap', 'Sayfa') if p == 'Sag' else ('Kap',)): o.data.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.export_scene.fbx(filepath=K+o.name+'.fbx', use_selection=True, axis_forward='-Y', axis_up='Z', global_scale=.01, apply_unit_scale=False, apply_scale_options='FBX_SCALE_NONE', mesh_smooth_type='FACE', bake_anim=False, path_mode='STRIP', colors_type='LINEAR'); print(o.name, len(o.data.polygons)*2)
else:
    import textwrap; KISI = dict(KISI, Pilot=PILOT); kur = lambda ad: (kur2(), h); t = textwrap.dedent(src[src.index("    ad, cik = sys.argv[2:4]"):]); sys.argv = ['model.py', 'bak', 'Pilot', ARG[2], 'TR', ARG[3] if len(ARG) > 3 else '14']; KATLA = float(sys.argv[5])
    def katla(R, s, fi): f = math.radians(fi); R['Sol'].location = (-.35*T*math.sin(f), 0, T*(1-math.cos(f))/2); R['Sol'].rotation_euler = (0, f, 0)
    t = t.replace("co.location = (1.5, -13, 22)", "co.location = (3, -20, 34)").replace("Vector((0.4, -.4, 0))", "Vector((1.5, .5, 0))").replace("use_dof = True", "use_dof = False"); exec(t)
