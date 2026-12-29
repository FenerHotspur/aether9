"""Açık defter modeli, cm. Orta dikiş x=0, sayfanın üstü +y, okuyana bakan yüz +z. Üç parça: Sag (duran), Sol (dikişte menteşeli, kapanınca katlanır), Sirt (iki kapağın arasında gerilir; açıkken arkada kaybolur).
python3 Tools/defter/model.py yap        python3 Tools/defter/model.py bak <ad> <çıktı.jpg> [dil] [katlanma derecesi]
Köşe rengi R: değme gölgesi (dikişe inen sayfa, kapağın sayfa altında kalan yeri)."""
import sys, math, numpy as np, bpy
sys.path.insert(0, '/home/claude/aether9/Tools/defter')
from kisiler import KISI
K = '/home/claude/aether9/Kaynak_Varliklar/Florida/Defter/cikti/'
class M:
    def __init__(s): s.v, s.f, s.uv, s.c, s.m = [], [], [], [], []
    def izgara(s, P, U, C, mat, ters=False):      # P: ny x nx x 3
        n, m = P.shape[:2]; o = len(s.v); s.v += P.reshape(-1, 3).tolist(); U = U.reshape(-1, 2); C = np.asarray(C).reshape(-1)
        for j in range(n-1):
            for i in range(m-1):
                q = [j*m+i, j*m+i+1, (j+1)*m+i+1, (j+1)*m+i]; q = q[::-1] if ters else q; s.f.append([o+k for k in q]); s.uv += [U[k].tolist() for k in q]; s.c += [float(C[k]) for k in q]; s.m.append(mat)
    def yap(s, ad):
        me = bpy.data.meshes.new(ad); me.from_pydata(s.v, [], s.f); l = me.uv_layers.new(name='UV0'); l.data.foreach_set('uv', np.ravel(s.uv)); c = me.color_attributes.new('Renk', 'BYTE_COLOR', 'CORNER'); c.data.foreach_set('color', np.stack([s.c, s.c, s.c, np.ones(len(s.c))], 1).ravel()); me.polygons.foreach_set('material_index', s.m); me.polygons.foreach_set('use_smooth', np.ones(len(s.f), bool)); me.validate(); me.update()
        o = bpy.data.objects.new(ad, me); bpy.context.collection.objects.link(o); return o
def satirlar(H, r, ny=30): a = np.linspace(0, 1, 9); k = H/2-r*(1-np.sin(a*math.pi/2)); ic = np.linspace(-(H/2-r), H/2-r, ny); return np.concatenate([-k[::-1][:-1], ic, k[1:]])
def ucx(y, W, H, r): t = np.maximum(np.abs(y)-(H/2-r), 0); return W-r+np.sqrt(np.maximum(r*r-t*t, 0))
def tepe(x, W, h): return h*(.20+.80*(1-np.exp(-(np.maximum(x, 0)/(.42+.30*h))**1.15)))-.09*h*(x/W)**3
def yarim(q, yon, rng):      # yon +1 sağ, -1 sol
    W, H, T = q['olcu']; h = T/2; s = h; d = q['tahta']; r = q['kose']; A = M(); ters = yon < 0; Uof = lambda x, y: np.stack([.5+.5*yon*x/W, .5+y/H], -1)
    ys = satirlar(H, r); t = np.concatenate([np.linspace(0, .30, 16), np.linspace(.30, 1, 22)[1:]])
    golge = lambda x: .34+.66*(1-np.exp(-(np.maximum(x, 0)/.62)))
    # yaprak bloğu ve üstündeki üç serbest yaprak; her biri biraz başka yerde biter, alt köşesi hafif kalkar
    for n, (kis, kalk, z0) in enumerate(((0., 0., -.050), (.075, .02, -.030), (.02, .05, -.012), (.11 if yon > 0 else .05, .16 if yon > 0 else .10, 0.))):
        y = ys*(1-kis*.10/H*2); X = np.outer(ucx(ys, W, H, r)-kis, t); Y = np.tile(y[:, None], (1, len(t))); dal = .012*np.sin(Y*1.1+n*2.1)*np.sin(X*.8+n); kose = np.clip((X/W-.55)/.45, 0, 1)**2*np.clip((-Y/H*2+.1)/1.1, 0, 1)**2; ustk = np.clip((X/W-.6)/.4, 0, 1)**2*np.clip((Y/H*2-.3)/.7, 0, 1)**2
        Z = tepe(X, W, h)+z0+(kalk*kose+.4*kalk*ustk+dal*(X/W))*(n > 0); C = golge(X)*(1 if n == 3 else .72)
        A.izgara(np.stack([yon*X, Y, Z], -1), Uof(X, Y), C, 1, ters)
        if n == 0: B0 = (X, Y, Z)
    if q.get('kurdele') and yon > 0:      # kurdele: dikişte duran, hafif kabaran ince şerit; altta sayfadan taşar
        k = np.load(K+'kurdele_%s.npy' % q['kurdele_ad']); a = np.linspace(0, 1, 9); u = k[:, 1:2]+(k[:, 2:3]-k[:, 1:2])*a; X = (u-.5)*2*W; Y = np.repeat((.5-k[:, :1])*H, 9, 1); Z = tepe(X, W, h)+.05+.05*np.sin(a*math.pi)[None]+.05*np.sin(Y*.9); U = np.stack([u, .5+Y/H], -1); P = np.stack([X, Y, Z], -1)
        uc = P[-1:]+np.array([[[.10, -.7, -.35]], [[.22, -1.5, -1.0]], [[.30, -2.4, -1.9]]]); P = np.concatenate([P, uc]); U = np.concatenate([U, U[-6:-3][::-1]]); A.izgara(P, U, np.ones(P.shape[:2]), 1, False)
    # bloğun kenarı: ön ağız, üst ve alt. Yelpaze gibi açılır: altta kapağa doğru biraz geri çekilir
    X, Y, Z = B0; yol = [(X[0, i], Y[0, i], Z[0, i]) for i in range(len(t))]+[(X[j, -1], Y[j, -1], Z[j, -1]) for j in range(1, len(ys))]+[(X[-1, i], Y[-1, i], Z[-1, i]) for i in range(len(t)-2, -1, -1)]; yol = np.array(yol); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(yol[:, :2], axis=0), axis=1))]); ka = np.linspace(0, 1, 6); P = np.zeros((6, len(yol), 3)); U = np.zeros((6, len(yol), 2)); C = np.zeros((6, len(yol)))
    for k, a in enumerate(ka):
        geri = .20*h*a*np.clip(yol[:, 0]/W, 0, 1)**2; P[k, :, 0] = yon*(yol[:, 0]-geri); P[k, :, 1] = yol[:, 1]; P[k, :, 2] = yol[:, 2]*(1-a); U[k, :, 0] = (L/L[-1])*.98+.01; U[k, :, 1] = .118-.112*a*np.clip(yol[:, 2]/h, .2, 1); C[k] = (1-.62*a**1.5)*golge(yol[:, 0]+.25)
    A.izgara(P, U, C, 0, not ters)
    # kapak: sayfadan taşar, kenarı yuvarlaktır
    pay = .30 if d > .1 else .03; Wk, Hk, rk = W+pay, H+2*pay, r+.8*pay; yk = satirlar(Hk, rk, 22); tk = np.concatenate([np.linspace(0, .9, 8), np.linspace(.9, 1, 9)[1:]]); b = min(d*.45, .09)
    def yuz(z, ic):
        X = np.outer(ucx(yk, Wk, Hk, rk)-ic, tk); Y = np.tile((yk*(1-2*ic/Hk))[:, None], (1, len(tk))); return X, Y, np.full_like(X, z)
    def uvk(X, Y, ic_):
        f = np.clip(X/Wk, 0, 1)*.965+.012; v = np.clip(.5-Y/Hk, 0, 1)
        if ic_: v = .20+.20*np.abs(((v*3.1) % 2)-1)
        else: v = v*.965+.0175
        return np.stack([f*.5 if yon < 0 else 1-f*.5, 1-v*.75], -1)
    X, Y, Z = yuz(0, b); uz = np.maximum(np.maximum(X-W, np.abs(Y)-H/2), 0); A.izgara(np.stack([yon*X, Y, Z], -1), uvk(X, Y, True), .40+.60*np.clip(uz/.24, 0, 1), 0, ters)
    X2, Y2, Z2 = yuz(-d, b); A.izgara(np.stack([yon*X2, Y2, Z2], -1), uvk(X2, Y2, False), np.ones_like(X2), 0, not ters)
    ha = [(0, b)]+[(-b*(1-math.cos(a)), b*(1-math.sin(a))) for a in np.linspace(0, math.pi/2, 5)[1:]]+[(-d+b*(1-math.sin(a)), b*(1-math.cos(a))) for a in np.linspace(0, math.pi/2, 5)]; hal = []
    for z, ic in ha:
        X, Y, Z = yuz(z, ic); hal.append(np.concatenate([np.stack([X[0], Y[0], Z[0]], -1), np.stack([X[1:, -1], Y[1:, -1], Z[1:, -1]], -1), np.stack([X[-1, ::-1][1:], Y[-1, ::-1][1:], Z[-1, ::-1][1:]], -1)]))
    P = np.stack(hal); U = uvk(P[..., 0]*.985, P[..., 1]*.985, True); P[..., 0] *= yon; A.izgara(P, U, np.full(P.shape[:2], .9), 0, not ters)
    return A
def sirt(q):
    W, H, T = q['olcu']; s = T/2; d = q['tahta']; Hk = H+(.6 if d > .1 else .06); A = M(); x = np.linspace(-s-d, s+d, 14); y = np.linspace(-Hk/2, Hk/2, 24); X, Y = np.meshgrid(x, y); f = (X/(s+d)); U = np.stack([(.5+Y/Hk)*.98+.01, .25-(.5+f*.5)*.12-.0025], -1)
    A.izgara(np.stack([X, Y, -d-.10*(1-f**2)], -1), U, np.ones_like(X), 0, True); A.izgara(np.stack([X, Y, -d*.4-.10*(1-f**2)], -1), U, np.full_like(X, .35), 0, False); return A
def yaprak(q):      # çevrilen tek yaprak: dikişten (x=0) dışarı düz durur, oyunda malzeme büker
    W, H, T = q['olcu']; r = q['kose']; W -= .06; ys = satirlar(H, r, 6); t = np.linspace(0, 1, 26); A = M(); X = np.outer(ucx(ys, W, H, r), t); Y = np.tile(ys[:, None], (1, 26)); A.izgara(np.stack([X, Y, np.zeros_like(X)], -1), np.stack([X/W, .5+Y/H], -1), np.ones_like(X), 0, False); return A
def kur(ad):
    q = dict(KISI[ad], kurdele_ad=ad); rg = np.random.default_rng(3); s = q['olcu'][2]/2; R = {}
    for p, a, piv in (('Sag', yarim(q, 1, rg), 0.), ('Sol', yarim(q, -1, rg), 0.), ('Sirt', sirt(q), 0.)):
        for v in a.v: v[0] -= piv
        o = a.yap('SM_DF_%s_%s' % (ad, p)); o.location.x = piv; R[p] = o
    return R, s
def katla(R, s, fi):      # oyundaki hesabın aynısı (UA9Notebook)
    f = math.radians(fi); T = 2*s; x, z = -.35*T*math.sin(f), T*(1-math.cos(f))/2; c = math.hypot(x, z); R['Sol'].location = (x, 0, z); R['Sol'].rotation_euler = (0, f, 0); R['Sirt'].location = (x/2, 0, z/2); R['Sirt'].rotation_euler = (0, math.atan2(z, -x), 0); R['Sirt'].scale = (max(c/T, .02), 1, 1)
bpy.ops.wm.read_factory_settings(use_empty=True)
if sys.argv[1] == 'yap':
    for ad in KISI:
        R, s = kur(ad); R['Yaprak'] = yaprak(KISI[ad]).yap('SM_DF_%s_Yaprak' % ad)
        for p, o in R.items():
            for n in (('Kap', 'Sayfa') if p != 'Yaprak' else ('Yaprak',)): o.data.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
            o.location = (0, 0, 0); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.export_scene.fbx(filepath=K+o.name+'.fbx', use_selection=True, axis_forward='-Y', axis_up='Z', global_scale=.01, apply_unit_scale=False, apply_scale_options='FBX_SCALE_NONE', mesh_smooth_type='FACE', bake_anim=False, path_mode='STRIP', colors_type='LINEAR'); print(o.name, len(o.data.polygons)*2)
else:
    ad, cik = sys.argv[2:4]; di = sys.argv[4] if len(sys.argv) > 4 else 'TR'; R, s = kur(ad); katla(R, s, float(sys.argv[5]) if len(sys.argv) > 5 else 6.)
    def mal(n, yazi):
        m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; L = t.links.new; b = t.nodes['Principled BSDF']; N = lambda k: t.nodes.new(k)
        def im(f, renk): i = N('ShaderNodeTexImage'); i.image = bpy.data.images.load(K+f); i.image.colorspace_settings.name = 'sRGB' if renk else 'Non-Color'; i.image.alpha_mode = 'CHANNEL_PACKED'; return i
        i = im('T_DF_%s_%s.png' % (ad, 'Sayfa' if yazi else 'Kap'), 1); c = i.outputs[0]; L(i.outputs[1], b.inputs['Roughness'])
        if yazi:
            y = im('T_DF_%s_Yazi_%s.png' % (ad, di), 0); sp = N('ShaderNodeSeparateColor'); L(y.outputs[0], sp.inputs[0]); x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(sp.outputs[0], x.inputs[0]); L(c, x.inputs[6]); x.inputs[7].default_value = (*KISI[ad].get('kalem', (.036, .034, .038)), 1); c = x.outputs[2]
        v = N('ShaderNodeVertexColor'); v.layer_name = 'Renk'; g = N('ShaderNodeMix'); g.data_type = 'RGBA'; g.blend_type = 'MULTIPLY'; g.inputs[0].default_value = .5; L(c, g.inputs[6]); L(v.outputs[0], g.inputs[7]); L(g.outputs[2], b.inputs[0])
        bw = N('ShaderNodeRGBToBW'); L(i.outputs[0], bw.inputs[0]); bu = N('ShaderNodeBump'); bu.inputs['Strength'].default_value = .25 if yazi else .5; bu.inputs['Distance'].default_value = .02; L(bw.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal']); return m
    ms = [mal('Kap', 0), mal('Sayfa', 1)]
    for o in R.values(): [o.data.materials.append(m) for m in ms]
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.40, .52, .72, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    l = bpy.data.lights.new('g', 'SUN'); l.energy = 3.4; l.angle = .01; l.color = (1, .93, .82); g = bpy.data.objects.new('g', l); g.rotation_euler = (math.radians(38), math.radians(-32), 0); sc.collection.objects.link(g)
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -9)); zm = bpy.data.materials.new('z'); zm.use_nodes = True; zm.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.12, .11, .09, 1); bpy.context.object.data.materials.append(zm)
    ca = bpy.data.cameras.new('c'); ca.angle = math.radians(52); co = bpy.data.objects.new('c', ca); sc.collection.objects.link(co); co.location = (1.5, -13, 22); from mathutils import Vector; co.rotation_euler = (Vector((0.4, -.4, 0))-co.location).to_track_quat('-Z', 'Y').to_euler(); ca.dof.use_dof = True; ca.dof.focus_distance = 25; ca.dof.aperture_fstop = 5.6; sc.camera = co
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1360, 765; sc.view_settings.view_transform = 'AgX'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93; sc.render.filepath = cik; bpy.ops.render.render(write_still=True)
