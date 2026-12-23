# Oyuncunun elleri: Apollo dönemi görünümlü iki eldiven (iç basınç eldiveni, Ay yüzeyi eldiveni). Yalnız el ve kısa bilek. Özgün model.
#   python3 Tools/a9_hd_mesh.py Kaynak_Varliklar/Eller     cikti: SK_HD_{Ic,Dis}_{Sag,Sol}.fbx, kemikler.json
# Uzay: UE bileşen uzayı, cm. +X parmaklara, +Z el sırtına, sağ elde başparmak -Y. Blender'a y ters yazılır.
import sys, os, json, math
import numpy as np
from skimage import measure
OUT = os.path.abspath(sys.argv[1]); os.makedirs(OUT, exist_ok=True)
A = np.array
# kemik: ad, üst, baş, uç, yarıçap baş, yarıçap uç
def iskelet(k):
    K = [('El', None, (0, 0, 0), (9.2, -.2, .1), 0, 0)]
    P = {'Isaret': [(9.3, -3.05, .25), (13.7, -3.45, .05), (16.4, -3.65, -.35), (18.5, -3.75, -.85)], 'Orta': [(9.7, -.95, .45), (14.6, -1.05, .25), (17.6, -1.1, -.2), (19.9, -1.1, -.75)],
         'Yuzuk': [(9.3, 1.15, .30), (13.8, 1.35, .10), (16.7, 1.45, -.35), (18.9, 1.5, -.9)], 'Serce': [(8.6, 3.05, -.05), (12.0, 3.5, -.25), (14.2, 3.75, -.6), (16.0, 3.9, -1.05)],
         'Bas': [(2.6, -2.5, -.9), (6.0, -5.0, -1.9), (9.3, -6.6, -2.4), (12.0, -7.6, -2.7)]}
    R = {'Isaret': (1.12, 1.05, .98, .88), 'Orta': (1.16, 1.08, 1.0, .90), 'Yuzuk': (1.10, 1.03, .96, .86), 'Serce': (1.0, .94, .88, .78), 'Bas': (1.45, 1.28, 1.16, 1.02)}
    for f, p in P.items():
        for i in range(3): K.append(('%s%d' % (f, i+1), 'El' if i == 0 else '%s%d' % (f, i), p[i], p[i+1], R[f][i]*k, R[f][i+1]*k))
    return K
def kapsul(X, a, b, ra, rb):
    a, b = A(a, float), A(b, float); d = b-a; t = np.clip(((X-a)@d)/(d@d), 0, 1); return np.linalg.norm(X-a-t[..., None]*d, axis=-1)-(ra+(rb-ra)*t), t
def sm(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b+(a-b)*h-k*h*(1-h)
def kutu(X, c, y, r, egim=0.):
    q = np.abs(X-A(c))-A(y)+r; return np.linalg.norm(np.maximum(q, 0), axis=-1)+np.minimum(q.max(-1), 0)-r
def uret(tur):
    dis = tur == 'Dis'; kalin = 1.13 if dis else 1.0; K = iskelet(kalin); h = .13
    ax = [np.arange(-8.5, 22.5, h), np.arange(-10.5, 6.8, h), np.arange(-6.2, 5.2, h)]
    X = np.stack(np.meshgrid(*ax, indexing='ij'), -1).astype(np.float32)
    x, y, z = X[..., 0], X[..., 1], X[..., 2]
    # avuç: iki yuvarlak kutu + topuk + başparmak kası
    p = kutu(X, (5.0, 0, 0), (4.9, 4.05*kalin, 1.5*kalin), 1.35)
    p = sm(p, kutu(X, (1.2, .2, -.1), (3.2, 3.1*kalin, 1.75*kalin), 1.6), 1.2)
    p = sm(p, kapsul(X, (1.4, -1.6, -1.0), (5.6, -4.0, -1.7), 1.75*kalin, 1.45*kalin)[0], 1.0)
    p = sm(p, kapsul(X, (1.6, 2.4, -1.0), (6.4, 2.9, -.9), 1.35*kalin, 1.2*kalin)[0], .9)
    d = p; ayri = []
    for f in ('Isaret', 'Orta', 'Yuzuk', 'Serce', 'Bas'):
        g = None
        for n, u, a, b, ra, rb in K:
            if not n.startswith(f): continue
            q, t = kapsul(X, a, b, ra, rb); a_, b_ = A(a, float), A(b, float); L = np.linalg.norm(b_-a_)
            i = int(n[-1])
            # eklem körükleri: parmak eklemlerinin iki yanında halkalar, en çok el sırtında
            s = t*L; w = np.zeros_like(s)
            if i > 1 or f != 'Bas':
                m = np.clip(1-(s/1.25)**2, 0, 1); w = w+m*np.cos(s*2*math.pi/.78)
            if i < 3: m = np.clip(1-((L-s)/1.25)**2, 0, 1); w = w+m*np.cos((L-s)*2*math.pi/.78)
            q = q-(.075 if dis else .095)*w*np.clip(.55+.45*(z-(a_[2]+(b_[2]-a_[2])*t)), .25, 1)
            # kumaş gerginliği ve dikiş izi (yanlarda)
            yan = np.abs(y-(a_[1]+(b_[1]-a_[1])*t)); zz = np.abs(z-(a_[2]+(b_[2]-a_[2])*t)-.12)
            if f != 'Bas': q = q-.05*np.exp(-(zz/.09)**2)*(yan > .5*ra)
            g = q if g is None else sm(g, q, .25)
            if i == 3 and dis:      # mavi silikon parmak ucu: kalın kap
                kap = np.maximum(kapsul(X, a, b, ra+.10, rb+.12)[0], .55*L-s); g = sm(g, kap, .06)
        d = sm(d, g, .75 if f != 'Bas' else 1.1); ayri.append(g)
    # parmak araları açık kalır: iki en yakın parmağa eşit uzaklıkta dar boşluk
    iki = np.sort(np.stack(ayri[:4]), 0); d = np.maximum(d, np.where(x > 10.9, (.17-(iki[1]-iki[0]))*.6, np.where(x > 10.0, (.17-(iki[1]-iki[0]))*.6-(10.9-x)*1.2, -9.)))
    # avuç tutma şeridi ve el sırtı dikişleri
    if not dis:
        d = sm(d, kutu(X, (6.3, 0, -1.62), (.55, 3.7, .25), .2), .12)                                  # avuç kayışı
        d = sm(d, kutu(X, (6.3, 0, 1.62), (.75, 2.6, .16), .14), .10)
    else:
        for yy in (-2.0, .1, 2.2): d = d+.06*np.exp(-((y-yy)/.12)**2)*((z > .6) & (x < 8.6) & (x > .5))
    # bilek: körük + kilit halkası
    r = np.sqrt((y*.93)**2+(z*1.08)**2); rb = 2.95*kalin
    kor = .13*np.cos((x+1)*2*math.pi/1.05)*np.clip((.2-x)/.6, 0, 1)*np.clip((x+4.6)/.6, 0, 1)
    d = sm(d, np.maximum(r-rb-kor, np.abs(x+2.0)-3.0), .7)
    hal = np.maximum(np.abs(np.sqrt(y*y+z*z)-(3.35*kalin))-.42, np.abs(x+5.35)-.75)-.06
    hal = np.minimum(hal, np.maximum(np.abs(np.sqrt(y*y+z*z)-(3.62*kalin))-.42, np.abs(x+5.75)-.22)-.05)
    for a_ in (0, 2.1, 4.2): hal = np.minimum(hal, kutu(X, (-5.2, 3.95*kalin*math.cos(a_), 3.95*kalin*math.sin(a_)), (.38, .42, .42), .1))
    d = np.minimum(d, hal)
    kol = np.maximum(np.sqrt(y*y+z*z)-3.05*kalin, np.abs(x+6.4)-1.3); d = np.minimum(d, kol)            # halkanın gerisinde kısa kol, içi kapalı
    d = np.maximum(d, -np.maximum(np.sqrt(y*y+z*z)-2.7*kalin, np.abs(x+8.0)-.75))
    V, F, _, _ = measure.marching_cubes(d.astype(np.float32), 0., spacing=(h, h, h)); V = V+A([a[0] for a in ax]); F = F[:, ::-1]
    return V, F, K, kalin
def agirlik(V, K):
    ad = [k[0] for k in K]; W = np.zeros((len(V), len(K))); D = {}
    for f in ('Isaret', 'Orta', 'Yuzuk', 'Serce', 'Bas'): D[f] = np.min([kapsul(V, *K[ad.index('%s%d' % (f, i))][2:])[0] for i in (1, 2, 3)], axis=0)
    fs = list(D); M = np.stack([D[f] for f in fs]); en = M.argmin(0)
    for j, f in enumerate(fs):
        s = en == j; X = V[s]; n0 = ad.index(f+'1'); P = [A(K[n0+i][2], float) for i in range(3)]+[A(K[n0+2][3], float)]
        w = np.zeros((len(X), 4)); w[:, 0] = 1
        for i in range(3):
            # eklem düzlemi: iki komşu kemiğin açıortayı
            y0 = (P[i]-(P[i-1] if i else P[0]-(P[1]-P[0]))); y1 = P[i+1]-P[i]; nrm = y0/np.linalg.norm(y0)+y1/np.linalg.norm(y1); nrm /= np.linalg.norm(nrm)
            g = 1.15 if i == 0 else .62; t = np.clip(((X-P[i])@nrm)/(2*g)+.5, 0, 1); t = t*t*(3-2*t)
            if i == 0: t *= np.clip(1.9-M[j][s]*1.2, 0, 1)
            w[:, i+1] = w[:, i]*t; w[:, i] -= w[:, i+1]
        W[s, 0] = w[:, 0]
        for i in range(3): W[s, n0+i] = w[:, i+1]
    W[V[:, 0] < .8] = 0; W[V[:, 0] < .8, 0] = 1
    return W/W.sum(1, keepdims=True)
import bpy
from mathutils import Vector
def renk(V, K, tur, kalin):
    """köşe rengi: R kauçuk uç / avuç, G metal halka, B kumaş kol, A açık"""
    ad = [k[0] for k in K]; R = np.zeros(len(V)); 
    for f in ('Isaret', 'Orta', 'Yuzuk', 'Serce', 'Bas'):
        k = K[ad.index(f+'3')]; q, t = kapsul(V, *k[2:]); L = np.linalg.norm(A(k[3], float)-A(k[2], float)); R = np.maximum(R, (q < .35)*np.clip((t*L-.5*L)/.12, 0, 1)) if tur == 'Dis' else R
    r = np.sqrt(V[:, 1]**2+V[:, 2]**2); G = ((V[:, 0] < -4.45) & (V[:, 0] > -6.2) & (r > 2.9*kalin)).astype(float); B = (V[:, 0] <= -6.15).astype(float); B[(V[:, 0] < -7.0) & (r < 2.78*kalin)] = .5      # kolun içi: karanlık
    if tur == 'Ic': R = np.maximum(R, ((V[:, 2] < -.4) & (V[:, 0] > 1)).astype(float))
    return np.stack([R, G, B, np.ones(len(V))], 1)
def yap(tur, sol):
    V, F, K, kalin = uret(tur); ay = -1. if not sol else 1.      # Blender y = -UE y; sol el aynadır
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.unit_settings.scale_length = .01
    me = bpy.data.meshes.new('El'); VB = V*A([1, ay, 1]); FF = F[:, ::-1] if ay > 0 else F      # yüzler dışa bakar (hacim işareti sınandı)
    me.from_pydata(VB.tolist(), [], FF.tolist()); o = bpy.data.objects.new('El', me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    m = o.modifiers.new('y', 'SMOOTH'); m.factor = .5; m.iterations = 2
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1., 9000/len(F))
    for n in ('y', 'd'): bpy.ops.object.modifier_apply(modifier=n)
    for p in me.polygons: p.use_smooth = True
    N = np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co', N); N = N.reshape(-1, 3); NU = N*A([1, ay, 1])
    me.materials.append(bpy.data.materials.new('HD_Eldiven'))
    C = renk(NU, K, tur, kalin); at = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
    for l in me.loops: at.data[l.index].color = C[l.vertex_index]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=6.0, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    ar = bpy.data.armatures.new('Iskelet'); ao = bpy.data.objects.new('Iskelet', ar); bpy.context.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
    for n, u, a, b, *_ in K: e = ar.edit_bones.new(n); e.head = Vector(a)*1.; e.tail = Vector(b); e.head.y *= ay; e.tail.y *= ay; e.parent = ar.edit_bones[u] if u else None
    bpy.ops.object.mode_set(mode='OBJECT')
    W = agirlik(NU, K)
    for j, k in enumerate(K):
        g = o.vertex_groups.new(name=k[0])
        for i in np.nonzero(W[:, j] > .004)[0]: g.add([int(i)], float(W[i, j]), 'REPLACE')
    o.parent = ao; o.modifiers.new('s', 'ARMATURE').object = ao
    return o, ao, K
if __name__ == '__main__':
    for tur in ('Ic', 'Dis'):
        for yan in ('Sag', 'Sol'):
            o, ao, K = yap(tur, yan == 'Sol'); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active = ao
            f = '%s/SK_HD_%s_%s.fbx' % (OUT, tur, yan)
            bpy.ops.export_scene.fbx(filepath=f, use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type='FACE', colors_type='LINEAR', axis_forward='X', axis_up='Z', apply_unit_scale=True)
            print(f, len(o.data.polygons), os.path.getsize(f))
    json.dump([[k[0], k[1], list(k[2]), list(k[3]), k[4], k[5]] for k in iskelet(1.0)], open(OUT+'/kemikler.json', 'w'))
