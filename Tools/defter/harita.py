"""Katlanan kâğıt harita ve iğneleri (sahibin resimleri: Defter/sahip H1, H2; BeyazHarita/sahip 03, 04). python3 Tools/defter/harita.py doku | yap | bak <çıktı.jpg>
Kâğıt 64 x 36 cm, sekiz panel (4 x 2); çizim yeri oyundaki haritanın aynısıdır (1920 x 1080, Tools/a9_bh_masa.py). Yazılar ve kalem izi oyunda kâğıdın üstüne basılır (UA9MapTable, mürekkep)."""
import sys; ARG = sys.argv[:]
import math, os, cv2, numpy as np
R = '/home/claude/aether9/'; S = R+'Kaynak_Varliklar/Florida/Defter/sahip/'; CI = R+'Kaynak_Varliklar/Florida/Defter/cikti/'; W, H = 64., 36.; NX, NY = 4096, 2048
def doku():
    from PIL import Image, ImageDraw, ImageFont
    p = cv2.imread(S+'H1_harita_kagidi.jpg')[6:-6, 6:-6]; p = cv2.resize(p, (NX, NY), interpolation=cv2.INTER_CUBIC).astype('f'); k = NX/1920.; kv = NY/1080.
    sc = 2.2; Wd, Hd = int(1920*sc), int(1080*sc); im = Image.new('RGB', (Wd, Hd), (255, 255, 255)); g = cv2.imread(R+'Kaynak_Varliklar/Florida/BeyazHarita/sahip/04_gemini_kare.jpg').astype('f'); MX, MY, MK = [int(v*sc) for v in (640, 70, 940)]
    g = cv2.resize(g, (MK, MK), interpolation=cv2.INTER_LANCZOS4); g = np.clip(g+1.1*(g-cv2.GaussianBlur(g, (0, 0), 1.6)), 0, 255); g = np.clip(g/np.float32([234, 243, 246])*255, 0, 255).astype('uint8'); im.paste(Image.fromarray(g[:, :, ::-1]), (MX, MY)); d = ImageDraw.Draw(im, 'RGBA'); f = lambda b, a='LiberationSerif-Regular': ImageFont.truetype('/usr/share/fonts/truetype/liberation/%s.ttf' % a, int(b*sc)); ink = (38, 35, 32, 235)
    d.rectangle([MX, MY, MX+MK, MY+MK], outline=ink, width=5); d.rectangle([MX-15, MY-15, MX+MK+15, MY+MK+15], outline=(38, 35, 32, 130), width=2)
    for i in range(1, 6): a = i*MK/6; d.line([MX+a, MY, MX+a, MY+MK], fill=(50, 50, 60, 40), width=2); d.line([MX, MY+a, MX+MK, MY+a], fill=(50, 50, 60, 40), width=2)
    for i in range(6): d.text((MX+(i+.5)*MK/6, MY-22*sc), 'ABCDEF'[i], font=f(17, 'LiberationSans-Regular'), fill=ink, anchor='mm'); d.text((MX-22*sc, MY+(i+.5)*MK/6), str(i+1), font=f(17, 'LiberationSans-Regular'), fill=ink, anchor='mm')
    d.text((178*sc, 84*sc), 'PORT HALCYON', font=f(40), fill=ink); d.text((178*sc, 132*sc), 'and the lagoon coast, Florida', font=f(23, 'LiberationSerif-Italic'), fill=ink); d.line([178*sc, 170*sc, 560*sc, 170*sc], fill=ink, width=4); b = MK/3000*500
    for i in range(2): d.rectangle([120*sc+i*b, 985*sc, 120*sc+(i+1)*b, 992*sc], fill=ink if i == 0 else (255, 255, 255, 255), outline=ink)
    for i, t in enumerate(('0', '500', '1000 m')): d.text((120*sc+i*b, 972*sc), t, font=f(15, 'LiberationSans-Regular'), fill=ink, anchor='mm')
    d.line([1618*sc, 70*sc, 1618*sc, 1010*sc], fill=(38, 35, 32, 80), width=2); b_ = cv2.resize(np.array(im)[:, :, ::-1], (NX, NY), interpolation=cv2.INTER_AREA).astype('f')/255
    gr = cv2.cvtColor(p.astype('uint8'), 6).astype('f'); kr = gr-cv2.GaussianBlur(gr, (0, 0), 14); asin = np.clip((-kr-7)/16, 0, 1)[..., None]*.75      # katın üstünde baskı aşınır
    o = p*(b_*(1-asin)+asin*np.maximum(b_, .93)); cv2.imwrite(CI+'T_HR_Harita.png', np.dstack([np.clip(o, 0, 255), np.full((NY, NX), 222, 'f')]).astype('uint8'))
    a = cv2.imread(S+'H2_katli_harita.jpg'); q = np.zeros((1024, 1024, 4), 'uint8'); q[..., 3] = 220; q[:, :512, :3] = cv2.resize(a[148:718, 106:385], (512, 1024), interpolation=cv2.INTER_CUBIC); q[:, 512:, :3] = cv2.resize(a[148:718, 700:990], (512, 1024), interpolation=cv2.INTER_CUBIC); cv2.imwrite(CI+'T_HR_Kapak.png', q)
    n = cv2.imdecode(np.fromfile(R+'Content/Data/Media/igne.img', 'uint8'), -1); m = n[..., 3] > 128; d_, l = cv2.distanceTransformWithLabels((~m).astype('uint8'), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.nonzero(m); lut = np.zeros((l.max()+1, 3), 'uint8'); lut[l[ys, xs]] = n[ys, xs, :3]; c = lut[l]; c[m] = n[m][:, :3]; c = cv2.resize(c, (2048, 1300), interpolation=cv2.INTER_LANCZOS4); z = np.zeros((2048, 2048, 4), 'uint8'); z[..., 3] = 90; z[:1300, :, :3] = c; cv2.imwrite(CI+'T_HR_Igne.png', z)
if ARG[1] == 'doku': doku(); sys.exit()
sys.argv = ['model.py', 'harita']; src = open(R+'Tools/defter/model.py').read(); exec(src[:src.index("bpy.ops.wm.read_factory_settings")]); W, H = 64., 36.
from mathutils import Vector, geometry
def paneller():      # her panelin ekseni kendi üst kat çizgisinin ortasıdır: x -8..8, y 0..-18 (alt sıra) ya da 0..18 (üst sıra)
    O = {}
    for r in range(2):
        for c in range(4):
            A = M(); x = np.linspace(-8, 8, 19); y = np.linspace(0, 18, 19)*(1 if r == 0 else -1); X, Y = np.meshgrid(x, y); g = np.random.default_rng(r*4+c); kab = lambda X, Y: .13*np.cos(X/8*math.pi/2)*np.sin(np.abs(Y)/18*math.pi)*(1 if (r+c) % 2 else -.7)+.05*np.sin(X*.7+c)*np.sin(Y*.5+r*2); Z = kab(X, Y); u = (c*16+X+8)/W; v = .5+Y/H; yak = np.minimum(np.minimum(8-np.abs(X), np.abs(Y)), 18-np.abs(Y)); g_ = .86+.14*np.clip(yak/.6, 0, 1)
            A.izgara(np.stack([X, Y, Z], -1), np.stack([u, v], -1), g_, 0, r == 1)
            kp = (r, c) == (0, 0); ub = (X+8)/16; vb = np.abs(Y)/18; U = np.stack([(.5-.5*ub) if kp else 1-.5*ub*1., vb if r == 0 else 1-vb], -1); A.izgara(np.stack([X, Y, Z-.02], -1), U, g_, 1, r == 0); O['SM_HR_P%d%d' % (r, c)] = A
    return O
def igneler():      # 260 x 220 kare; uç (100, 212). 1 cm = 81 piksel (oyundaki boy: 96 birim = 3,2 cm)
    n = cv2.imdecode(np.fromfile(R+'Content/Data/Media/igne.img', 'uint8'), -1)[..., 3]; O = {}
    for i in range(12):
        ox, oy = (i % 4)*260, (i//4)*220; m = (n[oy:oy+220, ox:ox+260] > 128).astype('uint8'); A = M(); px = lambda x, y: ((x-100)/81., (212-y)/81.); uv = lambda x, y: ((ox+x)/1040., 1-(oy+y)/660.*1300/2048.)
        bas = m.copy(); bas[int(np.nonzero(m.sum(1) > 24)[0].max())+2:] = 0; K_, _ = cv2.findContours(cv2.resize(bas, None, fx=4, fy=4, interpolation=cv2.INTER_LINEAR), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); C = max(K_, key=cv2.contourArea); C = cv2.approxPolyDP(C, 2.2, True)[:, 0]/4.; bayrak = i in (0, 1, 3, 4, 7, 10); kal = .035 if bayrak else .085
        P = [Vector((*px(*q), 0)) for q in C]; dl = lambda q: .07*math.sin((q[0]-100)/70*math.pi*1.2) if bayrak else 0.
        T3 = geometry.tessellate_polygon([P])
        for yuz, z in ((1, kal), (-1, -kal)):
            b0 = len(A.v); A.v += [[*px(*q), z+dl(q)] for q in C]
            for t in T3:
                a, b, c = t; nz = (P[b]-P[a]).cross(P[c]-P[a]).z; t = (a, b, c) if nz*yuz > 0 else (a, c, b); A.f.append([b0+k for k in t]); A.uv += [uv(*C[k]) for k in t]; A.c += [1.]*3; A.m.append(0)
        N_ = len(C); b0 = len(A.v); A.v += [[*px(*q), z+dl(q)] for z in (kal, -kal) for q in C]; me_ = C.mean(0)
        for k in range(N_):
            j = (k+1) % N_; A.f.append([b0+k, b0+N_+k, b0+N_+j, b0+j]); A.uv += [uv(*(C[w]+(me_-C[w])*.04)) for w in (k, k, j, j)]; A.c += [.8]*4; A.m.append(0)
        ust = int(np.nonzero(m[:, 100])[0].min()) if bayrak else int(np.nonzero(bas.sum(1))[0].max())-3; yy = np.array([212, 200, 190, 150, ust]); rr = np.array([.005, .035, .055, .06, .06]); a = np.linspace(0, 2*math.pi, 11); PP = np.stack([np.stack([rr*math.cos(t), (212-yy)/81., rr*math.sin(t)], -1) for t in a]); UU = np.stack([np.stack([np.full(5, (ox+100+3.5*math.cos(t))/1040.), 1-(oy+np.clip(yy, ust+2, 206))/660.*1300/2048.], -1) for t in a]); A.izgara(PP, UU, np.ones((11, 5)), 0, False); O['SM_HR_Igne%d' % i] = A
    return O
bpy.ops.wm.read_factory_settings(use_empty=True)
if ARG[1] == 'yap':
    for n, A in {**paneller(), **igneler()}.items():
        o = A.yap(n)
        for y in (('Harita', 'Arka') if '_P' in n else ('Igne',)): o.data.materials.append(bpy.data.materials.get(y) or bpy.data.materials.new(y))
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.export_scene.fbx(filepath=CI+n+'.fbx', use_selection=True, axis_forward='-Y', axis_up='Z', global_scale=.01, apply_unit_scale=False, apply_scale_options='FBX_SCALE_NONE', mesh_smooth_type='FACE', bake_anim=False, path_mode='STRIP', colors_type='LINEAR'); print(n, len(o.data.polygons))
else:
    from mathutils import Matrix
    def mal(n, f):
        m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(CI+f); i.image.alpha_mode = 'CHANNEL_PACKED'; t.links.new(i.outputs[0], b.inputs[0]); t.links.new(i.outputs[1], b.inputs['Roughness']); return m
    mh, mk, mi = mal('Harita', 'T_HR_Harita.png'), mal('Arka', 'T_HR_Kapak.png'), mal('Igne', 'T_HR_Igne.png'); a, b = math.radians(1.6), math.radians(4); x = -32.
    for n, A in paneller().items():
        r, c = int(n[7]), int(n[8]); o = A.yap(n); o.data.materials.append(mh); o.data.materials.append(mk); s = 1 if c % 2 == 0 else -1; xm = -2*16*math.cos(a)+(c+.5)*16*math.cos(a); o.matrix_world = Matrix.Translation((xm, 0, 8*math.sin(a)))@Matrix.Rotation(-s*a, 4, 'Y')@Matrix.Rotation(b if r == 1 else 0, 4, 'X')
    for i, (n, A) in enumerate(igneler().items()):
        o = A.yap(n); o.data.materials.append(mi); u, v = [(1220, 635), (1021, 629), (825, 352), (719, 280), (815, 191), (1234, 340), (1257, 357), (1320, 320), (900, 700), (1100, 800), (1400, 500), (980, 480)][i]; o.matrix_world = Matrix.Translation(((u/1920-.5)*64, (.5-v/1080)*36, .6))@Matrix.Rotation(math.radians(38), 4, 'X')
    t = src[src.index("    sc = bpy.context.scene; w = bpy.data"):]; import textwrap; t = textwrap.dedent(t); cik = ARG[2]; t = t.replace("co.location = (1.5, -13, 22)", "co.location = (0, -14, 42)").replace("Vector((0.4, -.4, 0))", "Vector((0, -1, 0))").replace("ca.angle = math.radians(52)", "ca.angle = math.radians(76)").replace("use_dof = True", "use_dof = False").replace("samples = 20", "samples = 16"); exec(t)
