# Immersion modelleri ve etiket dokusu (Blender bpy). Tamami bu projede uretildi; hazir varlik yoktur.
#   python3 Tools/a9_im_mesh_uret.py Kaynak_Varliklar/Immersion      Olculer metre, kokpit v3 koordinati (+X ileri, +Y sol, +Z yukari).
# SM_IM_KaskIci   : kask ici. Aciklik koseleri yuvarlatilmis dikdortgen (superelips). v17-v18'de elipsti; sahibinin istegiyle v19'da geri dondu.
# SM_IM_Vizor     : elipsoid kubbe; iki yonde de kavisli, normaller yuzeyden.
# SM_IM_Kask_*    : Apollo A7L/LEVA oranlarinda dis kask (kabuk, altin vizor, boyun halkasi) ve katlanir raf.
# SM_IM_KokpitEk  : mevcut kokpitin USTUNE konan ek: kabartma etiketler, ceyrek donuslu baglantilar, kablo demetleri, kart, LPD olcegi.
import sys, math, os, random
OUT = os.path.abspath(sys.argv[1]); BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0], os.path.join(OUT, 'Modeller') + '/', '-']
os.makedirs(OUT + '/Modeller', exist_ok=True); os.makedirs(OUT + '/Dokular', exist_ok=True)
import bpy
exec(open(os.path.join(BURA, 'a9_er_mesh_uret.py'), encoding='utf-8').read().split('# ---- Komuta modulu')[0])
C, S = math.cos, math.sin
def M_(n): return bpy.data.materials.get(n) or bpy.data.materials.new(n)
N = 128
# ------------------------------------------------------------------ KASK ICI
# Koseleri yuvarlatilmis dikdortgen, altta (cene) cok hafif daralir. Eksenler goz uzayinda tanjant; ekran koseleri icin disari surer.
TY, TU, TA, DZ = 1.000, .585, .570, -.004
US = .50   # superelips ussu: 1 = elips, 0 = dikdortgen
def kose(a): c, s = C(a), S(a); return math.copysign(abs(c)**US, c), math.copysign(abs(s)**US, s)
def halka(x, k, ek=0.):
    r = []
    for i in range(N):
        a = 2*pi*i/N; c, s = kose(a); tz = TU if s > 0 else TA; dar = 1. - (.025*max(0., -s)**1.5)
        r.append((x, x*(TY*k + ek)*c*dar, x*((tz*k + ek)*s + DZ)))
    return r
def serit(ad, hs, mat):
    V = [p for h in hs for p in h]; F = []; U = []
    for j in range(len(hs)-1):
        for i in range(N):
            k = (i+1) % N; F.append((j*N+i, j*N+k, (j+1)*N+k, (j+1)*N+i)); U.append([(i/N*12, j/3), ((i+1)/N*12, j/3), ((i+1)/N*12, (j+1)/3), (i/N*12, (j+1)/3)])
    return mesh(ad, V, F, U, 0, [mat])
def yuvarlak(x0, k0, x1, k1, bom, n=8):   # iki halka arasi disbukey dolgu kesiti
    o = []
    for q in range(n+1):
        t = q/n; o.append(halka(x0 + (x1-x0)*t - bom*S(pi*t), k0 + (k1-k0)*t))
    return o
yeni()
serit('cam_kalinlik', [halka(.196, .962), halka(.1935, .972), halka(.1905, .984)], 'IM_CamKenar')       # polikarbonat kubbenin kalinligi
serit('fitil', yuvarlak(.1905, .984, .186, 1.022, .0035), 'VE_Conta')
serit('cerceve', yuvarlak(.186, 1.022, .181, 1.060, .0018, 6), 'VE_Metal')
serit('ic_kabuk', [halka(.181, 1.060), halka(.179, 1.075), halka(.170, 1.13), halka(.158, 1.24), halka(.140, 1.46), halka(.112, 2.0)], 'IM_IcKabuk')
serit('dolgu', yuvarlak(.1755, 1.095, .166, 1.18, .0045, 7), 'VE_Dolgu')
def boru(ad, pts, r, mat, n=10):
    V = []; F = []; U = []; P = [Vector(p) for p in pts]
    for q, p in enumerate(P):
        t = (P[min(q+1, len(P)-1)] - P[max(q-1, 0)]).normalized(); u = t.cross(Vector((0, 0, 1)) if abs(t.z) < .95 else Vector((1, 0, 0))).normalized(); w = t.cross(u)
        for i in range(n): a = 2*pi*i/n; V.append(tuple(p + (u*C(a) + w*S(a))*r))
    for j in range(len(P)-1):
        for i in range(n): k = (i+1) % n; F.append((j*n+i, j*n+k, (j+1)*n+k, (j+1)*n+i)); U.append([(j, i/n), (j, k/n), (j+1, k/n), (j+1, i/n)])
    return mesh(ad, V, F, U, 0, [mat])
for s in (-1, 1):   # iletisim basligi mikrofonlari: cerceveden iceri, goruntunun en altinda
    boru('kol', [(.150, s*.118, -.0945), (.156, s*.098, -.0935), (.160, s*.078, -.0915), (.162, s*.064, -.0905)], .0019, 'VE_Metal')
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=.0046, location=(.1622, s*.0585, -.0903)); o = bpy.context.object; o.scale = (1, 1.5, 1); o.data.materials.append(M_('VE_Kopuk'))
    for p in o.data.polygons: p.use_smooth = True
yaz('SM_IM_KaskIci')
# ------------------------------------------------------------------ VIZOR KUBBESI: merkezi gozun 5 cm gerisinde elipsoid
yeni(); EA, EB, EC, X0 = .258, .205, .186, -.050; K = 22; V = []; F = []; U = []
def isin(ty, tz):   # gozden (1,ty,tz) yonunde elipsoide
    a = 1/EA**2 + ty*ty/EB**2 + tz*tz/EC**2; b = -2*X0/EA**2; c = X0*X0/EA**2 - 1; t = (-b + math.sqrt(b*b - 4*a*c))/(2*a); return (t, t*ty, t*tz)
V.append(isin(0, DZ)); uv = [(.5, .5)]
for j in range(1, K+1):
    r = j/K
    for i in range(N):
        a = 2*pi*i/N; c, s = kose(a); tz = TU if s > 0 else TA; dar = 1. - (.025*max(0., -s)**1.5)
        V.append(isin(TY*.985*r*c*dar, tz*.985*r*s + DZ)); uv.append((.5 + r*c*.5, .5 + r*s*.5))
for i in range(N): F.append((0, 1+i, 1+(i+1) % N))
for j in range(K-1):
    for i in range(N): k = (i+1) % N; F.append((1+j*N+i, 1+(j+1)*N+i, 1+(j+1)*N+k, 1+j*N+k))
mesh('v', V, F, [[uv[q] for q in f] for f in F], 0, ['IM_Vizor']); yaz('SM_IM_Vizor')
# ------------------------------------------------------------------ DIS KASK (A7L + LEVA oranlari). Merkez: kure merkezi; +X yuz yonu.
def yuzey(ad, f, nt, nf, mat, uvs=1.):
    V = [f(j/nt, i/nf) for j in range(nt+1) for i in range(nf)]; F = []; U = []
    for j in range(nt):
        for i in range(nf): k = (i+1) % nf; F.append((j*nf+i, (j+1)*nf+i, (j+1)*nf+k, j*nf+k)); U.append([(i/nf*uvs, j/nt), (i/nf*uvs, (j+1)/nt), ((i+1)/nf*uvs, (j+1)/nt), ((i+1)/nf*uvs, j/nt)])
    return mesh(ad, V, F, U, 0, [mat])
def yon(th, f, ax, ay, az, pay=0.):   # th: yuz ekseninden aci
    d = Vector((C(th), S(th)*C(f), S(th)*S(f))); r = 1/math.sqrt((d.x/ax)**2 + (d.y/ay)**2 + (d.z/az)**2) + pay; return d*r
def ac(f):   # aciklik: koseleri yuvarlatilmis dikdortgen, ustte alnina kadar, altta cene
    c, s = C(f), S(f); b = math.radians(50 if s > 0 else 45); a = math.radians(68); return a*b/((b*abs(c))**4 + (a*abs(s))**4)**.25
AX, AY, AZ = .172, .150, .176; TABAN = -.128
def duz(p):   # boyun: alt yarim boyun halkasina iner
    if p.z < TABAN: p = p*(TABAN/p.z)
    return tuple(p)
def kuruma(ad):
    yuzey('kabuk', lambda v, u: duz(yon(ac(2*pi*u) + (pi - ac(2*pi*u))*v, 2*pi*u, AX, AY, AZ)), 40, 72, 'IM_KaskBeyaz', 3)
    yuzey('dudak', lambda v, u: duz(yon(ac(2*pi*u) + .055*C(pi*v) + .02, 2*pi*u, AX, AY, AZ, .0015 + .0050*S(pi*v))), 8, 72, 'IM_KaskBeyaz', 3)
    yuzey('ic_dudak', lambda v, u: duz(yon(ac(2*pi*u) - .035 + .012*v, 2*pi*u, AX, AY, AZ, -.007 + .009*v)), 3, 72, 'VE_Conta', 3)
    # gunesligin ust siperi ve yan mentese gobekleri
    def siper(v, u):
        f = math.radians(18 + 144*u); th = ac(f) - .10*S(pi*u)**.5 + .30*v; return tuple(yon(th, f, AX, AY, AZ, .0075 + .003*S(pi*v)))
    Vs = [siper(j/6, i/36) for j in range(7) for i in range(37)]
    mesh('siper', Vs, [(j*37+i, (j+1)*37+i, (j+1)*37+i+1, j*37+i+1) for j in range(6) for i in range(36)], [[(i/36, j/6)]*4 for j in range(6) for i in range(36)], 0, ['IM_KaskBeyaz'])
    for s in (-1, 1):
        for r, h0, h1, m in ((.026, .140, .1565, 'IM_KaskBeyaz'), (.017, .1565, .1600, 'VE_Metal'), (.0045, .160, .1625, 'VE_Conta')):
            bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=h1-h0, location=(.022, s*(h0+h1)/2, .012), rotation=(pi/2, 0, 0)); o = bpy.context.object; o.data.materials.append(M_(m))
            b = o.modifiers.new('b', 'BEVEL'); b.width = .0015; b.segments = 2; bpy.ops.object.modifier_apply(modifier='b')
            for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    # boyun halkasi: eloksalli kilit halkasi, mandallar, alt conta
    lathe('halka', [(.118, -.146, 0), (.1385, -.146, .1), (.1405, -.143, .2), (.1405, -.134, .3), (.1375, -.131, .4), (.1375, -.127, .5), (.133, -.124, .6), (.118, -.124, .7)], 72, ['VE_Metal'], x0=(-.004, 0, 0))
    lathe('halka2', [(.1408, -.1415, 0), (.1418, -.1405, .5), (.1418, -.1365, .5), (.1408, -.1355, 1)], 72, ['IM_Eloksal'], x0=(-.004, 0, 0))
    for i in range(8): a = 2*pi*(i+.5)/8; kutu('m%d' % i, (-.004 + .143*C(a), .143*S(a), -.139), (.006, .018, .008), 'VE_Metal', rz=a)
yeni(); kuruma('k'); yaz('SM_IM_Kask_Kabuk')
yeni(); yuzey('vizor', lambda v, u: duz(yon((ac(2*pi*u) + .06)*max(v, 1e-4), 2*pi*u, AX*.965, AY*.955, AZ*.965)), 28, 72, 'IM_AltinVizor', 1); yaz('SM_IM_Kask_Vizor')
yeni()   # katlanir raf: iki kol dayanagi arasinda, kask kayisi
kutu('t', (0, 0, -.004), (.27, .56, .008), 'IM_RafAlu')
for y in (-.25, -.125, 0, .125, .25): kutu('n', (0, y, -.014), (.25, .008, .014), 'IM_RafAlu')
for s in (-1, 1): kutu('k%d' % s, (0, s*.278, .004), (.27, .006, .024), 'IM_RafAlu')
torus('yuva', .128, .005, 48, 8, ['VE_Conta'], z=.004)
for s in (-1, 1): boru('kayis', [(s*.0 - .10, s*.16, .002), (-.05, s*.150, .006), (.03, s*.158, .006), (.10, s*.165, .002)], .004, 'VE_Dolgu', 6)
yaz('SM_IM_Raf')
# ------------------------------------------------------------------ ETIKET ATLASI
from PIL import Image, ImageDraw, ImageFont
FT = os.path.join(BURA, '..', 'Content', 'Slate', 'Fonts', 'Archivo-Medium.ttf'); PX = 2600; AW, AH = 2048, 1024   # piksel / metre
atlas = Image.new('L', (AW, AH), 6); dr = ImageDraw.Draw(atlas); im_ = {'x': 0, 'y': 0, 'h': 0}; bellek = {}
def yazi(d, x, y, t, h, ara, c=232, anc='mm'):   # donem tipi: buyuk harf, acik aralik
    f = ImageFont.truetype(FT, h); w = [f.getlength(q) for q in t]; top = sum(w) + ara*(len(t)-1); x0 = x - top/2 if anc[0] == 'm' else x
    for q, a in zip(t, w): d.text((x0, y), q, fill=c, font=f, anchor='lm'); x0 += a + ara
    return top
def yer(w, h):
    if im_['x'] + w + 2 > AW: im_['x'] = 0; im_['y'] += im_['h'] + 2; im_['h'] = 0
    x, y = im_['x'], im_['y']; im_['x'] += w + 2; im_['h'] = max(im_['h'], h); assert y + h <= AH, 'atlas dolu'; return x, y
def karo(w, h, ciz, anahtar=None):
    if anahtar in bellek: return bellek[anahtar]
    W, H = max(4, round(w*PX)), max(4, round(h*PX)); t = Image.new('L', (W, H), 6); ciz(ImageDraw.Draw(t), W, H); x, y = yer(W, H); atlas.paste(t, (x, y))
    r = ((x+.5)/AW, 1 - (y+H-.5)/AH, (x+W-.5)/AW, 1 - (y+.5)/AH)
    if anahtar: bellek[anahtar] = r
    return r
# ------------------------------------------------------------------ KOKPIT EK: v3 kurucunun kendi cerceveleriyle ayni duzlemler
yeni(); random.seed(9)
kod = open(os.path.join(BURA, 'blender', 'build_cockpit_v3.py'), encoding='utf-8').read().split('# ============================================================ CALISTIR')[0]
sys.path.insert(0, os.path.join(BURA, 'blender')); _lathe, _kutu, _mesh, _yaz, _boru = lathe, kutu, mesh, yaz, boru
ns = {'__file__': os.path.join(BURA, 'blender', 'build_cockpit_v3.py'), '__name__': 'kokpit'}; exec(kod, ns); ns['materials']()
K_ = ns['K']; FF = {n: ns['front_frame'](*p[:5], ns['XTOP'][n]) for n, p in K_.PANELS.items()}
P11, P8 = ns['side_frame']('+Y', 'ust', .35, 1.15), ns['side_frame']('+Y', 'duz', .30, 1.18, 4.18, 4.95)
P16, P14 = ns['side_frame']('-Y', 'ust', .35, 1.15), ns['side_frame']('-Y', 'duz', .30, 1.18, 4.18, 4.95)
LV, LF, LU = [], [], []
def plaka(F, u, v, w, h, r, d=.0034):
    q = [F.p(u-w/2, v-h/2, d), F.p(u+w/2, v-h/2, d), F.p(u+w/2, v+h/2, d), F.p(u-w/2, v+h/2, d)]; b = len(LV); LV.extend(tuple(x) for x in q); LF.append((b, b+1, b+2, b+3)); LU.append([(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])])
def etiket(F, u, v, t, h=.0052, w=None, d=.0034):
    H = h*1.75; f = ImageFont.truetype(FT, round(h*1.32*PX)); W = w or (f.getlength(t)/PX + len(t)*.0006 + .005)
    def ciz(q, a, b):
        fs = round(h*1.32*PX)
        while ImageFont.truetype(FT, fs).getlength(t) + len(t)*1.5 > a - 5 and fs > 7: fs -= 1
        yazi(q, a/2, b/2, t, fs, 1.5)
    plaka(F, u, v, W, H, karo(W, H, ciz, ('e', t, round(W, 4), H)), d)
def sira(F, u0, v, du, ads, h=.0105, w=None):   # kesici sirasi: siradaki siyah seridin tam ustu, her kesicinin altinda kendi adi
    n = len(ads); W = n*du; ds = round(.0050*1.32*PX)
    def ciz(q, a, b):
        for i, t in enumerate(ads):
            fs = ds
            while ImageFont.truetype(FT, fs).getlength(t) > du*PX - 5 and fs > 8: fs -= 1
            yazi(q, (i+.5)*du*PX, b/2, t, fs, .6)
            if i: q.line([(i*du*PX, b*.2), (i*du*PX, b*.8)], fill=70)
    plaka(F, u0 + (n-1)*du/2, v, W, h, karo(W, h, ciz))
def baslik(F, u, v, w, t, h=.0125, d=.0036): plaka(F, u, v, w, h, karo(w, h, lambda q, a, b: yazi(q, a/2, b/2, t, round(.0072*1.32*PX), 3.5), ('b', t, w)), d)
def grup(F, u0, u1, v, t):   # kose cizgili grup basligi
    w = u1-u0; h = .009
    def ciz(q, a, b):
        l = yazi(q, a/2, b/2, t, round(.0052*1.32*PX), 2.2)
        for s in (-1, 1): x = a/2 + s*(l/2+9); q.line([(x, b/2), (a/2 + s*(a/2-3), b/2)], fill=200, width=2); q.line([(a/2 + s*(a/2-3), b/2), (a/2 + s*(a/2-3), b-1)], fill=200, width=2)
    plaka(F, (u0+u1)/2, v, w, h, karo(w, h, ciz))
F = P11; v0 = F.h/2 + .085
for j, r in enumerate(("AC BUS A|XDUCER|ASC ENG|DES ENG|ENG ARM|OVRD|THR CMD|ABORT|AELD|ATCA|DSKY|GASTA|LGC|IMU HTR|IMU OPR|SIG STR", "BUS TIE|DC BUS|INV 1|INV 2|FDAI|MSN TMR|RNG|ALT|CROSS PT|TAPE|DISP|SE AUD|ED|LDG RDR|RNDZ|CWEA", "QUAD 1|QUAD 2|QUAD 3|QUAD 4|MAIN SOV|CRSFD|TEMP|PQGS|HTR 1|HTR 2|HTR 3|HTR 4|RDR HTR|S-BD HTR|WINDOW|AOT", "VHF A|VHF B|S-BAND 1|S-BAND 2|UP DATA|TELEM|AUDIO|TV|FLOOD|ANUN|NUM|INTGL|DOCK|TRACK|UTIL|SPARE")): sira(F, .10, v0 - j*.05 - .020, .0405, r.split('|'))
baslik(F, F.w/2, F.h - .012, .22, 'CIRCUIT BREAKERS  11')
F = P16; v0 = F.h/2 + .085
for j, r in enumerate(("AC BUS B|XDUCER|ASC ENG|DES ENG|ENG ARM|AEA|ASA|DEDA|CDU|ATCA B|DISP|FDAI|INV 1|INV 2|BUS TIE|CWEA", "GLYCOL 1|GLYCOL 2|AUTO|SUIT 1|SUIT 2|CO2 SNSR|CABIN|DIVERT|REPRESS|H2O SEP|PRESS|O2 QTY|LGC PMP|SUIT FLW|DUMP|SPARE", "LDG RDR|RNDZ|SLF TST|ANT|HTR 1|HTR 2|AGS|ASA HTR|DEDA|ALT|RATE|RNG|R RATE|TRUN|SHAFT|SPARE", "FLOOD|ANUN|NUM|INTGL|SEQ CAM|TV|UTIL|DOCK|TRACK|COAS|AOT LMP|LAMP TST|MASTER|SIDE|EXT|SPARE")): sira(F, .10, v0 - j*.05 - .020, .0405, r.split('|'))
baslik(F, F.w/2, F.h - .012, .22, 'CIRCUIT BREAKERS  16')
F = P8
for j, r in enumerate(("BATT A|BATT B|LOGIC A|LOGIC B|ED TEST|ABORT A|ABORT B|STAGE A|STAGE B|LG DEP|DES VENT|ASC PRS|HE SEL|SPARE", "DES PRS|DES REG|ASC HE 1|ASC HE 2|RCS A|RCS B|BOLTS A|NUTS A|CUTTER A|DEADFC A|CKT INT A|LG PIN|VENT|SPARE", "DES PRS|DES REG|ASC HE 1|ASC HE 2|RCS A|RCS B|BOLTS B|NUTS B|CUTTER B|DEADFC B|CKT INT B|LG PIN|VENT|SPARE")): sira(F, .07, F.h - .05 - j*.05 - .020, .04, r.split('|'))
for i, t in enumerate(('LDG GEAR', 'DES PRPLNT', 'ASC HE', 'RCS PRESS', 'STAGE', 'DES VENT', 'ED BATT', 'MASTER ARM')): etiket(F, .08 + i*.075, .205, t, .0046, .056)
for i, t in enumerate(('S-BAND', 'ICS', 'RELAY', 'VOX', 'VHF A', 'VHF B', 'MASTER', 'TONE')): etiket(F, .08 + i*.075, .355, t, .0046, .052); etiket(F, .08 + i*.075, .478, ('T/R', 'RCV', 'T/R', 'OFF', 'T/R', 'RCV', 'ON', 'OFF')[i], .0040)
for i, t in enumerate(('VOX SENS', 'VOLUME', 'BALANCE')): etiket(F, .12 + i*.09, .046, t, .0046)
for i, t in enumerate(('S-BAND', 'VHF A', 'VHF B', 'UP LINK', 'COAX', 'RANGE')): etiket(F, .42 + i*.065, .115, t, .0046); etiket(F, .42 + i*.065, .046, ('OFF',)*6 and 'OFF', .0036)
baslik(F, F.w/2, F.h - .012, .24, 'EXPLOSIVE DEVICES / AUDIO  8'); grup(F, .05, .635, .565, 'AUDIO  COMMANDER'); grup(F, .05, .635, .275, 'PYROTECHNIC')
F = P14
for j, r in enumerate(("BATT 1|BATT 2|BUS A|BUS B|TIE A|TIE B|DES 1|DES 2|LUNAR|SPARE", "BATT 3|BATT 4|BUS A|BUS B|TIE A|TIE B|DES 3|DES 4|LUNAR|SPARE", "ASC 5|ASC 6|NORM|BACKUP|FEED A|FEED B|INV|XLUNAR|ESS|SPARE")): sira(F, .07, F.h - .05 - j*.05 - .020, .042, r.split('|'))
for i, t in enumerate(('BATT 1', 'BATT 2', 'BATT 3', 'BATT 4', 'BATT 5', 'BATT 6')): etiket(F, .07 + i*.075, .148, t, .0046); etiket(F, .07 + i*.075, .078, ('HI VOLT', 'LO VOLT', 'HI VOLT', 'LO VOLT', 'NORM', 'BACKUP')[i], .0040)
for i, t in enumerate(('BUS A', 'BUS B', 'TIE', 'INV', 'FEED A', 'FEED B')): etiket(F, .07 + i*.075, .405, t, .0046, .052)
for (u, v), t in (((.62, F.h-.128), 'VOLTS'), ((.76, F.h-.128), 'AMPS'), ((.62, .422), 'VOLTS'), ((.76, .422), 'AMPS')): etiket(F, u, v, t, .0050)
baslik(F, F.w/2, F.h - .012, .22, 'ELECTRICAL POWER  14'); grup(F, .03, .49, .585, 'BUS SELECT'); grup(F, .03, .49, .215, 'BATTERY')
F = FF['P1_CDR_Ana']   # oyundaki GERCEK salterler (A9_Demo_Kur.json: P1_Alt_0..6)
for i, t in enumerate(('CABIN O2', 'ENG ARM', 'LDG RDR', 'BUS A', 'BUS B', 'RCS 1', 'RCS 2')): etiket(F, .27 + i*.032, .0095, t, .0042, .0305, .0125)
for i, t in enumerate(('RATE', 'GUID', 'MODE', 'X-PTR')): etiket(F, .040, .0125 + i*.042, t, .0038, .024, .0085 if i == 0 else .0034)
etiket(F, .155, F.h/2 - .002, 'X-POINTER', .0042); etiket(F, .155, F.h/2 - .102, 'RANGE', .0042); etiket(F, .08, F.h/2 + .003, 'THRUST', .0042); etiket(F, .155, F.h - .049, 'RATE / ERR', .0038)
baslik(F, F.w/2, F.h - .022, .20, 'COMMANDER  1')
F = FF['P2_LMP_Ana']
for i, t in enumerate(('RCS A PRS', 'RCS B PRS', 'RCS A QTY', 'RCS B QTY')): etiket(F, (.06, .06, .145, .145)[i], (F.h/2 + .013, F.h/2 - .087)[i % 2], t, .0040)
for i, t in enumerate(('SUIT FAN', 'GLYCOL', 'O2 / H2O', 'CO2', 'CABIN', 'REPRESS', 'DUMP')): etiket(F, .36 + i*.032, .0095, t, .0040, .0305, .0125)
baslik(F, F.w/2, F.h - .022, .20, 'SYSTEMS  2')
F = FF['P3_Orta_Kolon']
for i, t in enumerate(('RCS 3', 'RCS 4', 'TIMER', 'LAMP')): etiket(F, .04 + i*.054, F.h - .119, t, .0044, .034)
etiket(F, F.w/2, F.h - .0725, 'MISSION TIME   HR  MIN  SEC', .0040); etiket(F, F.w/2 + .055, F.h - .110, 'EVENT TIME', .0040) if False else None
for i, t in enumerate(('ABORT', 'ABORT STAGE')): etiket(F, .06 + i*.12, .0775, t, .0056, .056)
etiket(F, .06, .0215, 'ATT MODE', .0042); etiket(F, .18, .0215, 'RADAR', .0042); baslik(F, F.w/2, F.h - .022, F.w*.6, 'TIME / ABORT  3')
F = FF['P5_CDR_Alt_Dis']
for i, t in enumerate(('FLOOD', 'ANUN', 'NUMERIC', 'INTEGRAL')): etiket(F, .035 + i*.06, .095, t, .0044)
for i, t in enumerate(('START', 'STOP', 'RESET', '+X TRANS', 'SIDE', 'UTIL')): etiket(F, .03 + i*.04, .0205, t, .0040, .037)
baslik(F, F.w/2, F.h - .022, .156, 'LIGHTING / START  5'); baslik(FF['P6_LMP_Alt_Dis'], FF['P6_LMP_Alt_Dis'].w/2, FF['P6_LMP_Alt_Dis'].h - .022, .156, 'DATA ENTRY  6')
for n, t in (('P1_CDR_Alt', 'TRACE  A'), ('P2_LMP_Alt', 'TRACE  B')): baslik(FF[n], FF[n].w/2, FF[n].h - .022, .20, t)
baslik(FF['P4_DSKY'], FF['P4_DSKY'].w/2, FF['P4_DSKY'].h - .022, FF['P4_DSKY'].w*.6, 'COMPUTER  4', d=.0080)
# ---- hatirlatma karti (bant ile): inis sirasi. Metin bu proje icin yazildi; oyundaki siraya uyar.
def kart(q, a, b):
    q.rectangle([0, 0, a, b], fill=205); yazi(q, a/2, 24, 'LANDING CARD', 25, 3, 20); q.line([(12, 42), (a-12, 42)], fill=40, width=2)
    for i, t in enumerate(('ENG ARM ........ ON', 'LDG RDR ........ ON', 'VERB 16 NOUN 60', '150 M .... -4 M/S', ' 30 M .... -2 M/S', ' 10 M .... -1 M/S', 'CONTACT ... STOP')): yazi(q, 14, 64 + i*29, t, 20, 1, 25, 'l')
class Kare: pass
def serbest(o, u, n):
    U_ = Vector(u).normalized(); N_ = Vector(n).normalized(); return ns['Frame'](o, U_, N_.cross(U_), N_, 0, 0)
ku = P8; plaka(ku, .735, .245, .105, .105, karo(.105, .105, kart), .0040)
bant = [(u, v) for u in (.692, .778) for v in (.296, .194)]
_mesh('etiket', LV, LF, LU, 0, ['IM_Etiket'], smooth=False)
# ---- LPD: pencere ic camina kazinmis inis noktasi olcegi. Isaretler, pilot gozunden (0.55,0.40,5.10) ufuk altindaki GERCEK acilardir.
gx, gy, gz = .55, .40, 5.10; cx = 1.352; LV, LF, LU = [], [], []
def cizgi(y0, z0, y1, z1, k=.0011):
    d = Vector((0, y1-y0, z1-z0)).normalized(); s = Vector((0, -d.z, d.y))*k/2; b = len(LV)
    for p, q in (((y0, z0), 1), ((y1, z1), 1), ((y1, z1), -1), ((y0, z0), -1)): LV.append((cx, p[0] + s.y*q, p[1] + s.z*q))
    LF.append((b, b+1, b+2, b+3)); LU.append([(.5, .5)]*4)
za = lambda g: gz - (cx-gx)*math.tan(math.radians(g))
cizgi(gy, za(2), gy, za(21), .0010)
for g in range(2, 22, 2): L = .020 if g % 10 == 0 else .010; cizgi(gy-L, za(g), gy+L, za(g))
SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged'}; SP = {'a': ((0, 2), (1, 2)), 'b': ((1, 2), (1, 1)), 'c': ((1, 1), (1, 0)), 'd': ((0, 0), (1, 0)), 'e': ((0, 1), (0, 0)), 'f': ((0, 2), (0, 1)), 'g': ((0, 1), (1, 1))}
for g in (10, 20):
    for i, q in enumerate(str(g)):
        for s in SEG[q]: (a, b), (c, d) = SP[s]; y = gy - .028 - i*.011; z = za(g) - .0065; cizgi(y - a*.0065, z + b*.0065, y - c*.0065, z + d*.0065, .0009)
_mesh('lpd', LV, LF, LU, 0, ['IM_Kazima'], smooth=False)
# ---- ceyrek donuslu panel baglantilari (Dzus): kenar boyunca, yarikli bas
def dzus(F, u, v, r=.0042):
    a = random.uniform(-.5, .5); T = F.T(u, v, .0082); V = []; n = 12
    for (rr, z) in ((r*1.45, 0), (r*1.45, .0006), (r, .0009), (r*.92, .0017)): V += [tuple(T @ Vector((rr*C(2*pi*i/n), rr*S(2*pi*i/n), z))) for i in range(n)]
    F_ = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(3) for i in range(n)] + [tuple(range(3*n, 4*n))]
    _mesh('dz', V, F_, [[(0, 0)]*len(f) for f in F_], 0, ['VE_Metal'], smooth=False)
    e, f = Vector((C(a), S(a), 0))*r*.82, Vector((-S(a), C(a), 0))*r*.13; _mesh('dzy', [tuple(T @ (p + Vector((0, 0, .0018)))) for p in (-e-f, e-f, e+f, -e+f)], [(0, 1, 2, 3)], [[(0, 0)]*4], 0, ['VE_Conta'], smooth=False)
for F in list(FF.values()) + [P11, P8, P16, P14]:
    if F is FF['P4_DSKY']: continue
    for (L, yat) in ((F.w, 1), (F.h, 0)):
        n = max(1, int(L/.16))
        for i in range(n):
            t = L*(i+.5)/n + .02
            if abs(t - L/2) < .02 or t > L - .03: continue
            for e in (.006, (F.h if yat else F.w) - .006): dzus(F, *((t, e) if yat else (e, t)), .0032)
# ---- kablo demetleri: yan panellerin alt ve on kenarinda, kelepceli
def demet(pts, n=7, r=.0032, R=.0085, kel=.11):
    P = [Vector(p) for p in pts]; yol = []
    for a, b in zip(P, P[1:]): yol += [a.lerp(b, i/8) for i in range(8)]
    yol.append(P[-1])
    for _ in range(3): yol = [yol[0]] + [(yol[i-1] + yol[i]*2 + yol[i+1])/4 for i in range(1, len(yol)-1)] + [yol[-1]]
    for q in range(n):
        a = 2*pi*q/(n-1) if q else 0; k = R*.62 if q else 0; ofs = []
        for i, p in enumerate(yol):
            t = (yol[min(i+1, len(yol)-1)] - yol[max(i-1, 0)]).normalized(); u = t.cross(Vector((.13, .21, .97))).normalized(); w = t.cross(u); b = a + i*.05; ofs.append(p + (u*C(b) + w*S(b))*k)
        _boru('d', ofs, r, 'IM_KabloBeyaz' if q % 3 else 'VE_Conta', 6)
    s = 0.
    for i in range(1, len(yol)-1):
        s += (yol[i]-yol[i-1]).length
        if s > kel: s = 0; t = (yol[i+1]-yol[i-1]).normalized(); _boru('kel', [yol[i]-t*.005, yol[i]+t*.005], R*1.12, 'IM_RafAlu', 12)
for F, s in ((P8, 1), (P14, -1)):
    a, b = (0, F.w) if s > 0 else (F.w, 0)
    demet([F.p(a, -.022, -.012), F.p((a+b)/2, -.022, -.012), F.p(b, -.022, -.012)]); demet([F.p(a, -.045, -.018), F.p(b, -.045, -.018)], 5, .0026, .0065)
for F in (FF['P1_CDR_Ana'], FF['P2_LMP_Ana']): demet([F.p(.02, -.016, -.03), F.p(F.w-.02, -.016, -.03)], 7, .0026, .0070, .09)
F = FF['P3_Orta_Kolon']
for u in (-.014, F.w + .014): demet([F.p(u, .01, -.02), F.p(u, F.h-.01, -.02)], 5, .0026, .0065, .08)
# ---- kart bandi ve cirt parcalari
for u, v in bant: _kutu('b', tuple(P8.p(u, v, .004)), (.020, .0006, .011), 'VE_Dolgu')
tri = sum(len(p.vertices)-2 for o in bpy.context.scene.objects if o.type == 'MESH' for p in o.data.polygons); print('KokpitEk ucgen', tri)
for m in list(bpy.data.materials):
    if m.users == 0: bpy.data.materials.remove(m)
_yaz('SM_IM_KokpitEk'); atlas.save(OUT + '/Dokular/T_IM_Etiket.png'); print('atlas', im_)
