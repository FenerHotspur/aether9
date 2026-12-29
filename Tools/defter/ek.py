"""Defterlerin takılı parçaları: Earl'ün lastiği ve düz kalemi, oyuncunun deri bağı ve kalemi, Walt'ın, kancacının ve gazetecinin ipi. Kapalı defterin ekseninde, cm (model.py ile aynı).
python3 Tools/defter/ek.py doku | yap | bak <çıktı.jpg>     Köşe rengi: R değme gölgesi, G bağın boyu (0 dip, 1 uç): oyunda bağ uçtan dibe çözülür."""
import sys, os; ARG = sys.argv[:]; sys.argv = ['model.py', 'ek']
import math, cv2, numpy as np
sys.path.insert(0, '/home/claude/aether9/Tools/defter'); from kisiler import KISI
S = '/home/claude/aether9/Kaynak_Varliklar/Florida/Defter/sahip/'; CI = '/home/claude/aether9/Kaynak_Varliklar/Florida/Defter/cikti/'
SERIT = [('lastik', '02a_earl_defter.jpg', (150, 438), (330, 438), 30), ('earlkalem', '02a_earl_defter.jpg', (402, 236), (338, 666), 44), ('bag', '08a_oyuncu_defter.jpg', (296, 446), (224, 600), 15), ('oyuncukalem', '08a_oyuncu_defter.jpg', (450, 568), (450, 243), 25), ('waltip', '04a_walt_defter.jpg', (1760, 862), (1870, 893), 20), ('waltkalem', '04a_walt_defter.jpg', (1113, 474), (1170, 628), 30), ('kancaip', '06a_kanca_defter.jpg', (650, 1094), (540, 1150), 30), ('gazeteip', '01a_gazeteci_defter.jpg', (1262, 1134), (1200, 1206), 24),
         ('eddiekalem', '03a_eddie_defter.jpg', (1512, 916), (1160, 1337), 50), ('klips', '03a_eddie_defter.jpg', (1290, 950), (1146, 1124), 34), ('evikalem', '07a_evi_defter.jpg', (445, 277), (446, 636), 25), ('evitel', '07a_evi_defter.jpg', (462, 338), (460, 420), 7)]
SIRA = {a[0]: i for i, a in enumerate(SERIT)}
def doku():
    O = np.zeros((2048, 2048, 4), 'uint8')
    for i, (ad, f, p0, p1, w) in enumerate(SERIT):
        im = cv2.imread(S+f); p0, p1 = np.float32(p0), np.float32(p1); d = (p1-p0)/np.linalg.norm(p1-p0); n = np.float32([-d[1], d[0]])*w/2; M = cv2.getPerspectiveTransform(np.float32([p0-n, p1-n, p1+n, p0+n]), np.float32([[0, 0], [2048, 0], [2048, 128], [0, 128]])); O[i*128:i*128+128, :, :3] = cv2.warpPerspective(im, M, (2048, 128), flags=cv2.INTER_CUBIC); O[i*128:i*128+128, :, 3] = int(255*{'lastik': .62, 'earlkalem': .55, 'bag': .85, 'oyuncukalem': .45, 'waltkalem': .5, 'eddiekalem': .5, 'klips': .38, 'evikalem': .42, 'evitel': .32}.get(ad, .92))
    j = SIRA['eddiekalem']*128; s = O[j:j+128, :, :3]; k0, k1, k2 = 700, 1480, 1040; tm = s[:, k1:1700].copy(); y = np.concatenate([tm, tm[:, ::-1]], 1); s[:, k0:k1] = np.tile(y, (1, 3, 1))[:, :k1-k0]      # klipsin kalemi örttüğü yer: ağacın açık bölümüyle doldurulur
    j = SIRA['klips']*128; O[j:j+128, :, :3] = np.clip(O[j:j+128, :, :3].astype('f')*.62, 0, 255).astype('uint8')      # paslı çelik güneşte beyaz görünüyordu (df4)
    cv2.imwrite(CI+'T_DF_Ek.png', O); cv2.imwrite('/tmp/yazi/ek.jpg', cv2.resize(O[..., :3], (1200, 1200)))
if ARG[1] == 'doku': doku(); sys.exit()
src = open('/home/claude/aether9/Tools/defter/model.py').read(); exec(src[:src.index("bpy.ops.wm.read_factory_settings")])
UV = lambda ad, u, v: ((u*.98+.01), 1-(SIRA[ad]+.06+.88*v)/16)
class E(M):
    def __init__(s): super().__init__(); s.g = []
    def bant(s, ad, yol, nor, en, kal, tekrar=1., bas=0., son=1., kapali=False):      # kayış: yol n x 3, dış yön n x 3
        yol, nor = np.array(yol, float), np.array(nor, float); T = np.gradient(yol, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; nor -= T*(nor*T).sum(1)[:, None]; nor /= np.linalg.norm(nor, axis=1)[:, None]; W_ = np.cross(T, nor); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(yol, axis=0), axis=1))]); L /= L[-1]; h, k = en/2, kal
        kes = [(-h, 0, 0.), (-h, k*.7, .02), (-h+k*.4, k, .08), (0, k*1.06, .5), (h-k*.4, k, .92), (h, k*.7, .98), (h, 0, 1.), (0, 0, .5), (-h, 0, 0.)]; P = np.stack([yol+W_*a+nor*b for a, b, _ in kes]); U = np.array([[UV(ad, abs(((l*tekrar) % 2)-1), v) for l in L] for _, _, v in kes]); C = np.array([[.55 if j in (0, 6, 7, 8) else 1.]*len(L) for j in range(len(kes))]); n0 = len(s.f); s.izgara(P, U, C, 0, False); s.g += [bas+(son-bas)*float(np.mean([L[(q-(len(s.v)-P.shape[0]*P.shape[1])) % P.shape[1]] for q in f])) for f in s.f[n0:]]
    def boru(s, ad, yol, r, tekrar=1., kose=8, r1=None, sivri=0., son=1.):      # ip ve kalem gövdesi
        yol = np.array(yol, float); T = np.gradient(yol, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; ref = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(yol, axis=0), axis=1))]); L /= L[-1]; P = []; U = []
        for j in range(kose+1):
            a = 2*math.pi*j/kose; A = np.cross(T, ref); A /= np.linalg.norm(A, axis=1)[:, None]; B_ = np.cross(A, T); rr = np.array([r*(1 if l < 1-sivri else max(.06, (1-l)/sivri)) if sivri else r for l in L])[:, None]; P.append(yol+(A*math.cos(a)+B_*math.sin(a)*(r1/r if r1 else 1))*rr); U.append([UV(ad, abs(((l*tekrar) % 2)-1) if tekrar != 1 else l, .5+.46*math.cos(a)) for l in L])
        n0 = len(s.f); s.izgara(np.array(P), np.array(U), np.ones((kose+1, len(L))), 0, False); s.g += [0.]*(len(s.f)-n0)
    def yap(s, ad):
        o = M.yap(s, ad); c = o.data.color_attributes['Renk']; a = np.zeros(len(c.data)*4, 'f'); c.data.foreach_get('color', a); a = a.reshape(-1, 4); k = 0
        for f, g in zip(o.data.polygons, s.g): a[list(f.loop_indices), 1] = g
        c.data.foreach_set('color', a.ravel()); return o
def ara(P, n):      # yumuşak eğri (Catmull-Rom), eşit aralık
    P = np.array(P, float); Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); O = []
    for i in range(1, len(Q)-2):
        for t in np.linspace(0, 1, 12, endpoint=False): a, b, c, d = Q[i-1:i+3]; O.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    O = np.array(O+[P[-1]]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(O[:, :3], axis=0), axis=1))]); u = np.linspace(0, L[-1], n); return np.stack([np.interp(u, L, O[:, k]) for k in range(O.shape[1])], 1)
def parcalar():
    R = {}
    W, H, T = KISI['Earl']['olcu']; d = KISI['Earl']['tahta']; X, F, Bk = W+.36, T+d+.02, -d-.02; e = E(); y = .18; kx = lambda t: 7.9-(t-0)*1.72
    # lastik: kalemin üstünden geçerken kabarır
    yol = []; nor = []
    for x in np.linspace(-.02, X, 40): b = math.exp(-((x-7.0)/.85)**2)*.60; yol.append((x, y, F+b)); nor.append((0, 0, 1))
    for a in np.linspace(0, 1, 9)[1:]: yol.append((X+.03, y, F+(Bk-F)*a)); nor.append((1, 0, .5-a))
    for x in np.linspace(X, -.02, 20)[1:]: yol.append((x, y, Bk)); nor.append((0, 0, -1))
    for a in np.linspace(0, 1, 9)[1:]: yol.append((-.05-.10*math.sin(a*math.pi), y, Bk+(F-Bk)*a)); nor.append((-1, 0, a-.5))
    e.bant('lastik', yol, nor, .90, .085, 3.); p0, p1 = np.array((7.85, 5.4, F+.27)), np.array((6.15, -5.8, F+.27)); e.boru('earlkalem', p0+(p1-p0)*np.linspace(0, 1, 40)[:, None], .56, kose=8, r1=.27, sivri=.15); R['Earl_Ek'] = e
    W, H, T = KISI['Oyuncu']['olcu']; d = KISI['Oyuncu']['tahta']; X, F, Bk = W+.33, T+d+.03, -d-.03; Z = T/2; e = E(); k = .15
    Y = [(X+.06, .2, Z, 1, 0), (X-.2, 1.25, F, .3, 1), (6.5, .75, F, 0, 1), (.5, -.30, F, -.1, 1), (-.30, -.32, Z, -1, 0), (.4, -.25, Bk, 0, -1), (5, .1, Bk, 0, -1), (X-.3, .45, Bk, .2, -1), (X+.10, .0, Z, 1, 0), (X-.2, -.72, F+k*.3, .3, 1), (7.2, -.52, F+k, 0, 1), (4., .12, F+k*1.4, 0, 1), (.4, .62, F+k*.3, -.1, 1), (-.34, .60, Z, -1, 0), (.4, .52, Bk-k*.3, 0, -1), (5, .1, Bk-k*1.2, 0, -1), (X-.3, -.5, Bk-k*.4, .2, -1), (X+.18, .5, Z, 1, 0), (X-.3, 1.55, F+k, .3, 1), (7.6, 1.15, F+k*2.4, 0, 1), (6.7, .55, F+k*2.9, 0, 1), (5.7, -1.2, F+k*1.2, 0, 1), (4.6, -3.4, F+.06, 0, 1), (3.5, -5.9, F+.20, 0, 1)]
    q = ara(Y, 260); e.bant('bag', q[:, :3], np.stack([q[:, 3], q[:, 0]*0, q[:, 4]], 1), .62, k, 8.); R['Oyuncu_Ek'] = e
    e = E(); e.boru('oyuncukalem', np.stack([np.full(30, X+.52), np.linspace(-4.3, 5.4, 30), np.full(30, -.05)], 1), .37, kose=6, sivri=.11); a = np.linspace(0, 2*math.pi, 25); e.bant('bag', np.stack([X+.52+.44*np.cos(a), np.full(25, -.6), -.05+.44*np.sin(a)], 1), np.stack([np.cos(a), a*0, np.sin(a)], 1), 1.5, .11, 2., 0., 0.); R['Oyuncu_Kalem'] = e
    # Eddie: arka kapağın kenarına kıstırılmış paslı klips ve silgili kalem (defterin sağ yarısıyla durur)
    W, H, T = KISI['Eddie']['olcu']; d = KISI['Eddie']['tahta']; X = W+.33; zo = -d/2; yk = .4; e = E()
    g = ara([(X-.34, zo+d/2+.10, 0), (X-.05, zo+.32, 0), (X+.18, zo+.34, 0), (X+.36, zo+.18, 0), (X+.38, zo-.12, 0), (X+.22, zo-.36, 0), (X-.10, zo-.34, 0), (X-.95, zo-d/2-.10, 0)], 44); T_ = np.gradient(g, axis=0); e.bant('klips', np.stack([g[:, 0], np.full(44, yk), g[:, 1]], 1), np.stack([-T_[:, 1], T_[:, 0]*0, T_[:, 0]], 1), 2.7, .055, 1.)
    for s_ in (1, -1):
        b = ara([(X+.20, .30), (X+.45, .46), (X+.80, .50), (X+1.06, .46)], 14); e.bant('klips', np.stack([b[:, 0], np.full(14, yk), zo+s_*b[:, 1]], 1), np.tile((0, 0, float(s_)), (14, 1)), .80, .06, 1.); a = np.linspace(0, 2*math.pi, 37); e.bant('klips', np.stack([X+1.50+.42*np.cos(a), yk+.42*np.sin(a), np.full(37, zo+s_*.47)], 1), np.tile((0, 0, float(s_)), (37, 1)), .44, .075, 2.)
    e.boru('eddiekalem', np.stack([np.full(40, X+.80), np.linspace(5.6, -5.2, 40), np.full(40, zo)], 1), .37, kose=6, sivri=.10); R['Eddie_Kalem'] = e
    # Evi: ön kapağa takılı kısa kalem, pirinç klipsiyle (ön kapakla birlikte döner)
    W, H, T = KISI['Evi']['olcu']; d = KISI['Evi']['tahta']; F = T+d; e = E(); xk = W*.872; e.boru('evikalem', np.stack([np.full(40, xk), np.linspace(8.15, -8.15, 40), np.full(40, F+.44)], 1), .45, kose=6, sivri=.115)
    b = ara([(6.0, .92), (5.7, 1.10), (4.6, 1.08), (3.2, .98), (2.7, .90), (2.45, .99)], 24); e.bant('evitel', np.stack([np.full(24, xk+.16), b[:, 0], F+b[:, 1]], 1), np.tile((0, 0, 1.), (24, 1)), .26, .05, 1.); a = np.linspace(0, 2*math.pi, 25); e.bant('evitel', np.stack([xk+.455*np.cos(a), np.full(25, 5.75), F+.44+.455*np.sin(a)], 1), np.stack([np.cos(a), a*0, np.sin(a)], 1), .42, .04, 2.); R['Evi_Kalem'] = e
    def ip(ad, doku_, r, P, kalem=None, ikiz=.22):      # dönme yeri: delik (0,0,0)
        e = E(); c = ara(P, 46); w = np.linspace(0, 1, 46)
        for s_ in (-1, 1): off = np.stack([np.cos(w*17)*ikiz*s_*np.minimum(1, w*6)*(1 if not kalem else np.minimum(1, (1-w)*7)), w*0, np.sin(w*17)*ikiz*.6*s_], 1); e.boru(doku_, c+off, r, 5., 7)
        for t in (.16, .97):      # düğüm
            m = c[int(t*45)]; a = np.linspace(0, 2*math.pi, 13); e.boru(doku_, np.stack([m[0]+(r+ikiz*.8)*np.cos(a), m[1]+.10*np.sin(2*a), m[2]+(r+ikiz*.8)*np.sin(a)], 1), r*1.1, 2., 7)
        if kalem: b = c[-1]; e.boru(kalem, np.stack([b[0]+np.linspace(.1, -.9, 24), b[1]+np.linspace(.9, -4.4, 24), np.full(24, b[2])], 1), .47, kose=10, sivri=.26)
        R[ad] = e
    ip('Walt_Ip', 'waltip', .115, [(0, 0, .02), (-.7, .05, .22), (-1.5, -.7, -.3), (-2.1, -3.2, -.9), (-1.9, -6.2, -1.1)], 'waltkalem')
    ip('Kanca_Ip', 'kancaip', .135, [(0, 0, .02), (-.7, .05, .24), (-1.6, -.6, -.3), (-2.2, -3., -.8), (-2.1, -5.6, -.9)]); ip('Gazeteci_Ip', 'gazeteip', .085, [(0, 0, .02), (-.6, .10, .18), (-1.3, -.3, -.2), (-1.9, -2.3, -.5), (-1.8, -5.4, -.6)], None, .16); return R
bpy.ops.wm.read_factory_settings(use_empty=True); R = parcalar()
if ARG[1] == 'yap':
    for n, e in R.items():
        o = e.yap('SM_DF_'+n); o.data.materials.append(bpy.data.materials.new('Ek')) if n == 'Earl_Ek' else o.data.materials.append(bpy.data.materials['Ek']); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=K+o.name+'.fbx', use_selection=True, axis_forward='-Y', axis_up='Z', global_scale=.01, apply_unit_scale=False, apply_scale_options='FBX_SCALE_NONE', mesh_smooth_type='FACE', bake_anim=False, path_mode='STRIP', colors_type='LINEAR'); print(o.name, len(o.data.polygons)*2)
else:
    import textwrap; t = textwrap.dedent(src[src.index("    ad, cik = sys.argv[2:4]"):]); i = t.index("sc = bpy.context.scene"); hep = [('Eddie', -4), ('Evi', 14)] if len(ARG) > 3 else [('Earl', -14), ('Oyuncu', 0), ('Walt', 15), ('Kanca', 33)]; govde = t[t.index("    def mal(") if "    def mal(" in t else t.index("def mal("):i]; di = 'TR'
    for ad, dx in hep:
        P_, s = kur(ad); katla(P_, s, 180.); q = KISI[ad]; R_ = P_; g2 = govde.replace('for o in R.values()', 'for o in R_.values()'); exec(g2); L_ = list(P_.values())
        m = bpy.data.materials.new('Ek'); m.use_nodes = True; n9 = m.node_tree; i9 = n9.nodes.new('ShaderNodeTexImage'); i9.image = bpy.data.images.load(CI+'T_DF_Ek.png'); i9.image.alpha_mode = 'CHANNEL_PACKED'; b9 = n9.nodes['Principled BSDF']; n9.links.new(i9.outputs[0], b9.inputs[0]); n9.links.new(i9.outputs[1], b9.inputs['Roughness'])
        for n, e in R.items():
            if n.startswith(ad): o = e.yap('SM_DF_'+n); o.data.materials.append(m); L_.append(o); o.location = (.85, q['olcu'][1]/2-1.05, q['olcu'][2]+q['tahta']) if n.endswith('_Ip') else (0, 0, 0)
        for o in L_: o.location.x += dx
    t = t[i:].replace("co.location = (1.5, -13, 22)", "co.location = (16, -26, 40)").replace("Vector((0.4, -.4, 0))", "Vector((15, -1, 0))").replace("ca.angle = math.radians(52)", "ca.angle = math.radians(66)").replace("use_dof = True", "use_dof = False"); cik = ARG[2]; exec(t)
