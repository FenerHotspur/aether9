# Sefer (Expedition) modelleri: roket kademeleri, iniş aracının iki yarısı, deney takımı, flama, örnek taşları, ayak izi. Tamamı bu projede üretildi.
#   python3 Tools/a9_ex_mesh_uret.py Kaynak_Varliklar/Expedition      Ölçüler metre, +Z yukarı.
import sys, math, os, random
OUT = os.path.abspath(sys.argv[1]); BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(BURA)
sys.argv = [sys.argv[0], OUT + '/Modeller/', '-']; os.makedirs(OUT + '/Modeller', exist_ok=True); os.makedirs(OUT + '/Dokular', exist_ok=True)
import bpy, bmesh
exec(open(os.path.join(BURA, 'a9_er_mesh_uret.py'), encoding='utf-8').read().split('# ---- Komuta modulu')[0])
from mathutils import noise
C, S = math.cos, math.sin; random.seed(1969)
# ---- roket: filmdeki roketin aynı profili, ayrılabilen dört parça (parça taban düzlemi z=0)
g = lambda a, p, m: (a, p[1]/36)
def kisim(ad, prof, z0, ek):
    yeni(); lathe('g', [(r, z-z0, 0) for r, z in prof], 72, ['PR_Govde'], 0, lambda a, p, m: (a, (p[1]+z0)/36)); ek(); yaz(ad)
def memeler(n, R, k, z=0.):
    def f():
        lathe('taban', [(.0001, .02+z, 0), (R*1.75 if n > 1 else R*2.6, .02+z, 0)], 48, ['PR_Koyu'])
        for i in range(n):
            a = pi/4 + 2*pi*i/n; c = (R*C(a), R*S(a), z) if n > 1 else (0, 0, z)
            lathe('m%d' % i, [(.30*k, 0, 0), (.36*k, -.25*k, 0), (.52*k, -.7*k, 0), (.62*k, -1.15*k, 0), (.58*k, -1.15*k, 0), (.30*k, -.3*k, 0)], 28, ['PR_Nozul'], x0=c)
    return f
def kanat():
    memeler(4, .85, 1.)()
    for i in range(4): a = pi/4 + i*pi/2; kutu('kan%d' % i, (2.35*C(a), 2.35*S(a), 1.5), (1.5, .09, 2.6), 'PR_Koyu', rz=a)
    for i in range(2): a = i*pi + .4; kutu('kab%d' % i, (1.56*C(a), 1.56*S(a), 10), (.16, .30, 11), 'PR_Koyu', rz=a)
kisim('SM_EX_Kademe1', [(1.95, 0), (1.95, .6), (1.62, 3.2), (1.5, 6), (1.5, 17.6), (1.52, 17.6), (1.52, 18.3), (1.40, 18.3), (1.30, 17.9), (.0001, 17.8)], 0, kanat)
kisim('SM_EX_Kademe2', [(1.30, 18.6), (1.42, 18.7), (1.42, 26.2), (1.45, 26.2), (1.45, 26.6), (1.25, 26.6), (1.1, 26.3), (.0001, 26.2)], 18.6, memeler(4, .62, .62))
kisim('SM_EX_Kademe3', [(1.05, 26.9), (1.42, 27.0), (1.42, 30.4), (1.36, 30.5), (1.15, 30.5), (.0001, 30.4)], 26.9, memeler(1, .5, .95))
kisim('SM_EX_Burun', [(1.42, 30.5), (1.32, 31.0), (1.32, 32.6), (1.05, 33.9), (.55, 35.1), (.12, 35.8), (.0001, 35.9)], 30.5, lambda: None)
# ---- iniş aracı: gövde ağı bağlantısız parçalarına göre ikiye ayrılır (alt kademe üstü z=3.24 m). Yeni geometri yok.
def yarim(ad, ust):
    yeni(); bpy.ops.import_scene.fbx(filepath=KOK + '/Kaynak_Varliklar/Blender/Aether9_Dis/UE_M2/SM_A9_LM_Govde.fbx')
    o = [q for q in bpy.data.objects if q.type == 'MESH'][0]; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for m in o.data.materials: m.name = m.name.split('.')[0]
    bm = bmesh.new(); bm.from_mesh(o.data); gor = set(); sil = []
    for v in bm.verts:
        if v in gor: continue
        yig = [v]; gor.add(v); par = []
        while yig:
            q = yig.pop(); par.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w not in gor: gor.add(w); yig.append(w)
        orta = (min(q.co.z for q in par) + max(q.co.z for q in par))/2
        if (orta >= 3.24) != ust: sil += par
    bmesh.ops.delete(bm, geom=sil, context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.update()
    if ust: lathe('meme', [(.28, 3.35, 0), (.34, 3.10, 0), (.50, 2.75, 0), (.56, 2.50, 0), (.53, 2.50, 0), (.28, 3.25, 0)], 32, ['Nozul_Niyobyum_Isinmis'], x0=(0, 0, 0))   # kalkış motoru: ayrılınca görünür
    yaz(ad)
yarim('SM_EX_LM_Cikis', True); yarim('SM_EX_LM_Alt', False)
# ---- deney takımı
def ayak(r, h, n=4):
    for i in range(n): a = 2*pi*(i+.5)/n; kutu('a%d' % i, (r*C(a), r*S(a), h/2), (.02, .02, h), 'EX_Alu')
yeni(); kutu('g', (0, 0, .20), (.66, .56, .17), 'EX_Folyo'); kutu('t', (0, 0, .295), (.70, .60, .02), 'EX_Beyaz'); ayak(.36, .12)
for i in range(5): kutu('k%d' % i, (-.24+i*.12, -.22, .33), (.05, .05, .06), 'EX_Alu')
lathe('direk', [(.014, .30, 0), (.014, 1.12, 1)], 12, ['EX_Alu'])
for i in range(9): lathe('hel%d' % i, [(.030, 1.12+i*.035, 0), (.036, 1.135+i*.035, .5), (.030, 1.15+i*.035, 1)], 16, ['EX_Folyo'])
torus('ant', .10, .008, 32, 8, ['EX_Alu'], z=1.10)
for s in (-1, 1): kutu('p%d' % s, (0, s*.62, .30), (.50, .56, .015), 'EX_Panel'); kutu('pc%d' % s, (0, s*.33, .29), (.04, .10, .01), 'EX_Alu')
yaz('SM_EX_Istasyon')
yeni(); lathe('g', [(.0001, 0, 0), (.14, 0, .1), (.15, .03, .3), (.15, .22, .6), (.12, .27, .8), (.0001, .29, 1)], 32, ['EX_Folyo']); lathe('etek', [(.15, .04, 0), (.62, .008, .6), (.64, .004, 1)], 40, ['EX_Folyo']); lathe('gost', [(.02, .29, 0), (.02, .33, 1), (.0001, .33, 1)], 12, ['EX_Alu']); yaz('SM_EX_Sismometre')
yeni(); kutu('g', (0, 0, 0), (.52, .44, .30), 'EX_Folyo'); kutu('g2', (.0, .0, .17), (.46, .40, .06), 'EX_Beyaz'); kutu('s', (0, .26, .02), (.12, .06, .12), 'EX_Alu')
for s in (-1, 1): kutu('kol%d' % s, (0, s*.18, .24), (.02, .02, .10), 'EX_Alu')
kutu('kol', (0, 0, .29), (.02, .38, .02), 'EX_Alu'); yaz('SM_EX_Paket')
# ---- flama: üst çubuklu, hafif kırışık kumaş; üzerinde oyunun kendi amblemi
yeni(); lathe('d', [(.012, 0, 0), (.012, 2.15, 1)], 10, ['EX_Alu']); kutu('u', (0, .60, 2.12), (.012, 1.20, .012), 'EX_Alu')
V = []; F = []; U = []; nx, nz = 26, 16
for j in range(nz+1):
    for i in range(nx+1):
        u, v = i/nx, j/nz; V.append((.030*S(u*11+v*2.)*(.3+v) + .018*S(u*23+1.3)*v, .02+1.16*u, 2.10-.78*v-.02*S(u*9)*v))
for j in range(nz):
    for i in range(nx): a = j*(nx+1)+i; F.append((a, a+1, a+nx+2, a+nx+1)); U.append([(i/nx, 1-j/nz), ((i+1)/nx, 1-j/nz), ((i+1)/nx, 1-(j+1)/nz), (i/nx, 1-(j+1)/nz)])
mesh('k', V, F, U, 0, ['EX_Flama']); yaz('SM_EX_Flama')
# ---- örnek taşları: beş tür, farklı biçim ve kırıklık
TUR = [('Breccia', .23, .55, 2.2), ('Basalt', .19, .30, 3.4), ('Anorthosite', .17, .42, 1.6), ('Glass', .13, .75, 4.2), ('Olivine', .21, .36, 2.8)]
for k, (ad, r, sert, fr) in enumerate(TUR):
    yeni(); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1); o = bpy.context.object; o.data.materials.append(bpy.data.materials.new('EX_Tas_%d' % (k+1))); of = Vector((k*7.1, k*3.3, 1.7))
    duz = [Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized() for _ in range(7)]
    for v in o.data.vertices:
        p = v.co.normalized(); d = 1 + sert*.55*noise.noise(p*1.1*fr*.5+of) + sert*.22*noise.noise(p*fr*1.7+of) + .05*noise.noise(p*fr*6+of) + .018*noise.noise(p*fr*17+of); q = p*d
        for n_ in duz:   # kırık yüzler
            e = q.dot(n_) - .80
            if e > 0: q -= n_*e*.85
        v.co = Vector((q.x*1.15, q.y*.92, q.z*.78))*r
    for p in o.data.polygons: p.use_smooth = True
    yaz('SM_EX_Tas_%d' % (k+1))
# ---- ayak izi: kabartma yok, doku + düzlem
from PIL import Image, ImageDraw, ImageFilter
W = 256; H = 512; im = Image.new('L', (W, H), 128); d = ImageDraw.Draw(im); m = Image.new('L', (W, H), 0); dm = ImageDraw.Draw(m)
dm.rounded_rectangle([46, 26, 210, 330], 80, fill=255); dm.rounded_rectangle([58, 300, 198, 486], 66, fill=255); m2 = m.filter(ImageFilter.GaussianBlur(5))
for y in range(44, 480, 26): d.rectangle([40, y, 216, y+12], fill=60); d.rectangle([40, y+13, 216, y+16], fill=205)
b = im.filter(ImageFilter.GaussianBlur(2.0)); kenar = m.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(7))
import numpy as np
A = np.asarray(m2, float)/255; K = np.clip(np.asarray(kenar, float)/255 - A, 0, 1); h_ = np.asarray(b, float)/255*A + (.5+.42*K)*(1-A)
Image.fromarray(np.dstack([(h_*255).astype(np.uint8), ((A*.9 + K*.55)*255).clip(0, 255).astype(np.uint8), np.zeros((H, W), np.uint8)])).save(OUT + '/Dokular/T_EX_Ayakizi.png')
# ---- tekerlek izi: V dişler, boyuna döşenir (kenarlar yumuşak, uçlar kesintisiz)
yy, xx = np.mgrid[0:H, 0:W].astype(float); u = xx/W*2-1; dis = (yy/H*8 + np.abs(u)*1.6) % 1; yk = np.clip((.80-np.abs(u))/.10, 0, 1); sirt = np.exp(-((np.abs(u)-.86)/.07)**2)
h2 = .5 + yk*(-.20 + .16*np.where(dis < .45, -1., .35)) + sirt*.20; h2 = np.asarray(Image.fromarray((h2.clip(0, 1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2)), float); a2 = np.clip((.97-np.abs(u))/.12, 0, 1)*.85
Image.fromarray(np.dstack([h2.astype(np.uint8), (a2*255).astype(np.uint8), np.zeros((H, W), np.uint8)])).save(OUT + '/Dokular/T_EX_Tekerizi.png')
# ---- flama dokusu
from PIL import ImageFont
S_ = 2; im = Image.new('RGB', (1200*S_, 800*S_), (222, 216, 200)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 1200*S_, 800*S_], fill=(16, 22, 36)); d.rectangle([0, 640*S_, 1200*S_, 670*S_], fill=(196, 92, 40)); d.rectangle([0, 685*S_, 1200*S_, 700*S_], fill=(222, 216, 200))
amb = Image.open(KOK + '/Kaynak_Varliklar/Cinematics/Dokular/T_A9_Amblem.png').convert('RGBA').resize((420*S_, 420*S_), Image.LANCZOS); im.paste(amb, (390*S_, 60*S_), amb)
f = ImageFont.truetype(KOK + '/Content/Slate/Fonts/Archivo-Medium.ttf', 92*S_); w = [f.getlength(c) for c in 'AETHER9']; x = 600*S_ - (sum(w) + 6*26*S_)/2
for c, q in zip('AETHER9', w): d.text((x, 560*S_), c, font=f, fill=(222, 216, 200), anchor='lm'); x += q + 26*S_
im.resize((1200, 800), Image.LANCZOS).resize((1024, 1024), Image.LANCZOS).save(OUT + '/Dokular/T_EX_Flama.png')
# ---- alevler: eksen -Z, v = 0 çıkışta, 1 uçta
yeni(); lathe('a', [((4.2 + 3.2*t**.6 + 2.2*S(t*9)*t*(1-t) - 6.5*t**4)*1.0, -78*t, t) for t in [j/36 for j in range(37)]], 48, ['EX_Alev']); yaz('SM_EX_AlevRoket')
yeni(); lathe('a', [(.95 + 9.0*t**.75, -30*t, t) for t in [j/24 for j in range(25)]], 40, ['EX_AlevVakum']); yaz('SM_EX_AlevVakum')
