# ITV-01 dış kabuğunun gerçek ayrıntısı (a9_itv_mesh.py içinden çalışır): göktaşı kalkanı levhaları, dikişli ısı örtüleri, oluklu saç, açık bakım yuvaları,
# kablo demetleri, kavrama pimleri, ayak yuvaları, farlar ve elle boyanmış yazılar. Hepsi gerçek istasyonların dış yüzünde bulunan türden parçalardır; dizilim ve işaretler bize aittir.
# UV0 = levha içinde 0..1; UV1 = (sıra*10 + boy, tür*10 + en), metre. Malzeme cıvata, kenar kiri ve çukuru bununla yerleştirir (M_IS_Zirh).
DUZ, ORTU, OLUK, KAPAK, YUVA = 0, 1, 2, 3, 4
_sira = [0]
def yr(r, x): return r if not isinstance(r, tuple) else r[0]+(r[1]-r[0])*(x-r[2])/(r[3]-r[2])      # koni: (r0, r1, x0, x1)
def levha(a0, a1, x0, x1, r_, tur, h=None, m='IS_Zirh'):
    """gövdenin üstünde tek levha: kenarı pahlı, yüzü türüne göre. a: açı, x: eksen (x1 < x0)"""
    h = h if h is not None else rnd(.036, .062); r = yr(r_, (x0+x1)/2)
    _sira[0] += 1; sd = _sira[0] % 97; en, boy = (a1-a0)*r, abs(x1-x0); pah = min(.022, en*.12, boy*.12); ea, ex = pah/r, pah*(1 if x1 > x0 else -1)
    if tur == ORTU: na, nx_ = max(6, round(en/.055)), max(6, round(boy/.055))
    elif tur == OLUK: na, nx_ = max(8, round(en/.030)), 2
    else: na, nx_ = max(3, round((a1-a0)/.075)), 1
    ka, kb = max(1, round(en/.30)), max(1, round(boy/.30)); fz = random.random()*9
    A = [a0, a0]+[a0+ea+(a1-a0-2*ea)*i/na for i in range(na+1)]+[a1, a1]; X = [x0, x0]+[x0+ex+(x1-x0-2*ex)*j/nx_ for j in range(nx_+1)]+[x1, x1]
    V, F, U, U1 = [], [], [], []; NA, NX = len(A), len(X)
    for j, x in enumerate(X):
        for i, a in enumerate(A):
            dip = i in (0, NA-1) or j in (0, NX-1); kn = i in (1, NA-2) or j in (1, NX-2); z = -.01 if dip else h-pah*.8 if kn else h
            u, v = (a-a0)/(a1-a0), (x-x0)/(x1-x0)
            if not dip and not kn:
                if tur == ORTU: s = abs(S(pi*u*ka)*S(pi*v*kb)); z += .034*s**.42-.012+.008*S(u*23+fz)*S(v*19+fz*2)
                elif tur == OLUK: z += .016*(1 if (i % 4) < 2 else 0)
                elif tur == KAPAK: z += .012 if .12 < u < .88 and .12 < v < .88 else 0
            q_ = yr(r_, x)+z; V.append((x, q_*C(a), q_*S(a)))
    q1 = (sd*10+min(boy, 9.9), tur*10+min(en, 9.9))
    for j in range(NX-1):
        for i in range(NA-1):
            q = (j*NA+i, j*NA+i+1, (j+1)*NA+i+1, (j+1)*NA+i); q = q if x1 < x0 else q[::-1]; F.append(q); U.append([((A[p % NA]-a0)/(a1-a0), (X[p//NA]-x0)/(x1-x0)) for p in q]); U1.append([q1]*4)
    return mesh('zr%d' % _sira[0], V, F, U, 0, [m], U1, smooth=True)
def vida_(a, x, r, q=.02): o = lathe('vd%d' % random.randrange(9**9), [(q, -.01, 0), (q, .012, 0), (q*.7, .018, 0), (.0001, .018, 0)], 6, ['IS_Alu']); o.matrix_world = Matrix.Rotation(a, 4, 'X') @ Matrix.Translation((x, r, 0)) @ Matrix.Rotation(-pi/2, 4, 'X')
def oturt(a, x, r, o): o.matrix_world = Matrix.Rotation(a, 4, 'X') @ Matrix.Translation((x, r, 0)) @ Matrix.Rotation(-pi/2, 4, 'X') @ o.matrix_world; return o
def yuva(a0, a1, x0, x1, r):
    """levhası sökülmüş bakım yeri: folyo astar, borular, vana ve bağlantı kutuları; çevresinde açıkta kalan çıta"""
    am, xm = (a0+a1)/2, (x0+x1)/2; en, boy = (a1-a0)*r, abs(x1-x0); levha(a0+.012, a1-.012, x0-.03 if x1 < x0 else x0+.03, x1+.03 if x1 < x0 else x1-.03, r-.004, DUZ, .012, 'IS_Folyo')
    for i in range(max(2, int(en/.24))): a = a0+(a1-a0)*(i+.6)/max(2, int(en/.24)); boru(uzer(a, x0, r+.035), uzer(a, x1, r+.035), random.choice((.016, .024, .032)), random.choice(('IS_Alu', 'IS_Koyu', 'IS_Turuncu', 'IS_Alu')), 8)
    for i in range(3): kutu_(am+rnd(-.3, .3)*(a1-a0), xm+rnd(-.3, .3)*boy, r, (rnd(.16, .34), rnd(.05, .09), rnd(.12, .24)), random.choice(('IS_DisAlu', 'IS_Koyu', 'IS_DisBeyaz')), .01)
    for a in (a0, a1): boru(uzer(a, x0, r+.02), uzer(a, x1, r+.02), .016, 'IS_DisAlu', 6)
def zirh(r_, x0, x1, n=12, sira=2, cam_=(), bos=(), agir=(.44, .28, .14, .14), ara=.034, duz=()):
    """x0..x1 kuşağını kaplar. cam_: [(açı, x, yarı ölçü)] pencere çevresi kesilir; bos: [(açı, x, yarı açı*r, yarı boy)] levha konmaz"""
    r = yr(r_, (x0+x1)/2); yon = -1 if x1 < x0 else 1; X = [x0]; [X.append(x0+(x1-x0)*(j+rnd(-.10, .10))/sira) for j in range(1, sira)]; X.append(x1); da = ara/r
    fark = lambda a, b: (a-b+pi) % (2*pi)-pi
    for j in range(sira):
        xa, xb = X[j]+yon*ara/2, X[j+1]-yon*ara/2; kay = rnd(0, 2*pi/n)*(j % 2); i = 0
        while i < n:
            g = 2 if i < n-1 and random.random() < .22 else 1; a0, a1 = kay+2*pi*i/n+da/2, kay+2*pi*(i+g)/n-da/2; i += g; am, xm = (a0+a1)/2, (xa+xb)/2; en, boy = (a1-a0)*r, abs(xb-xa)
            if any(abs(fark(am, a))*r < en/2+w and abs(xm-x) < boy/2+b for a, x, w, b in bos): continue
            c = [(am+fark(a, am), x, q+.05) for a, x, q in cam_ if abs(fark(am, a))*r < en/2+q and abs(xm-x) < boy/2+q]
            if c:                                                                                    # pencerenin dört yanına kesilmiş parçalar
                a, x, q = c[0]; k0, k1, y0, y1 = max(a0, a-q/r), min(a1, a+q/r), x-yon*q, x+yon*q
                for p0, p1, s0, s1 in ((a0, k0, xa, xb), (k1, a1, xa, xb), (k0, k1, xa, y0), (k0, k1, y1, xb)):
                    if (p1-p0)*r > .07 and (s1-s0)*yon > .07: levha(p0+da/2, p1-da/2, s0, s1, r_, DUZ)
                continue
            t = random.choices((DUZ, ORTU, OLUK, KAPAK), agir)[0]
            sade = any(abs(fark(am, a))*r < en/2+w and abs(xm-x) < boy/2+b for a, x, w, b in duz)          # üstünde yazı var: düz levha
            if sade: levha(a0, a1, xa, xb, r_, DUZ, .045); continue
            if random.random() < .06 and boy > .8 and not isinstance(r_, tuple): yuva(a0, a1, xa, xb, r); continue
            bol = random.random()
            if bol < .20 and boy > .9: xo = xm+rnd(-.2, .2)*boy; [levha(a0, a1, p, q, r_, random.choice((DUZ, DUZ, OLUK, t))) for p, q in ((xa, xo-yon*ara/2), (xo+yon*ara/2, xb))]; continue
            if bol < .36 and en > .9: ao = am+rnd(-.15, .15)*(a1-a0); [levha(p, q, xa, xb, r_, random.choice((DUZ, ORTU, t))) for p, q in ((a0, ao-da/2), (ao+da/2, a1))]; continue
            levha(a0, a1, xa, xb, r_, t, .030 if t == ORTU else None)
            if isinstance(r_, tuple): continue
            if t == KAPAK: boru(uzer(am-.10/r, xm, r+.115), uzer(am+.10/r, xm, r+.115), .013, 'IS_Sari', 6); [boru(uzer(am+e*.10/r, xm, r+.03), uzer(am+e*.10/r, xm, r+.115), .011, 'IS_Alu', 6) for e in (-1, 1)]
            if t == DUZ and random.random() < .30: [vida_(a0+(a1-a0)*u, xa+(xb-xa)*v, r+.038, .026) for u in (.12, .88) for v in (.10, .90)]
def demet(a, x0, x1, r, n=4, sap=.10):
    """kablo demeti: yan yana, hafif dalgalı, her 70 cm'de kelepçe"""
    N = max(3, int(abs(x1-x0)/.35))
    for q in range(n):
        f, rr = random.random()*6, random.choice((.011, .015, .020)); P = [Vector(uzer(a+(q-(n-1)/2)*.040/r+S(i*.9+f)*sap*.10/r+S(i*.23)*sap/r, x0+(x1-x0)*i/N, r+.055+.004*S(i*1.7+f))) for i in range(N+1)]; m = random.choice(('IS_Koyu', 'IS_DisBeyaz', 'IS_Koyu', 'IS_Turuncu'))
        [boru(p, s, rr, m, 6) for p, s in zip(P, P[1:])]
    for i in range(1, N, 2): x = x0+(x1-x0)*i/N; kutu_(a+S(i*.23)*sap/r, x, r+.036, (.035, .050, .045*n+.05), 'IS_Alu', .006)
    for x in (x0, x1): kutu_(a, x, r+.02, (.16, .09, .05*n+.10), 'IS_DisAlu', .012)
def pim(a, x, r):
    """robot kolun tuttuğu pim: taban, üç rampa, mil, üstünde hedef levhası"""
    oturt(a, x, r+.03, lathe('pt%d' % random.randrange(9**9), [(.26, 0, 0), (.26, .035, 0), (.235, .05, 0), (.0001, .05, 0)], 32, ['IS_DisBeyaz']))
    for i in range(3): b = 2*pi*i/3; o = k((.17*C(b), .17*S(b), .075), (.05, .09, .05), 'IS_DisAlu', (0, 0, b), .01); oturt(a, x, r+.03, o)
    boru(uzer(a, x, r+.05), uzer(a, x, r+.33), .014, 'IS_Alu', 8); kure(uzer(a, x, r+.34), .026, 'IS_Alu', 10); kutu_(a+.40/r, x, r+.03, (.16, .03, .16), 'IS_Koyu', .006); kutu_(a+.40/r, x, r+.06, (.02, .10, .02), 'IS_DisBeyaz', 0)
def ayak(a, x, r): oturt(a, x, r+.03, lathe('ay%d' % random.randrange(9**9), [(.060, 0, 0), (.060, .10, 0), (.036, .10, 0), (.036, .02, 0), (.0001, .02, 0)], 12, ['IS_Sari']))
def far(a, x, r, e=1):
    boru(uzer(a, x, r), uzer(a, x, r+.30), .025, 'IS_DisAlu', 8); o = lathe('fr%d' % random.randrange(9**9), [(.0001, -.10, 0), (.07, -.09, 0), (.125, .04, 0), (.125, .09, 0), (.110, .09, 0), (.105, .05, 0)], 20, ['IS_Koyu']); c = lathe('fc%d' % random.randrange(9**9), [(.107, .055, 0), (.0001, .07, 0)], 20, ['IS_Isik'])
    M = Matrix.Rotation(a, 4, 'X') @ Matrix.Translation((x, r+.36, 0)) @ Matrix.Rotation(e*pi/2, 4, 'Y'); o.matrix_world = M; c.matrix_world = M
def havalik(a, x, r):
    kutu_(a, x, r+.02, (.34, .10, .34), 'IS_DisAlu', .02); [kutu_(a, x-.12+i*.06, r+.115, (.012, .05, .28), 'IS_Koyu', 0) for i in range(5)]
def yazi_(t, a, x, r, h, m='IS_Yazi', yon=1, font='michroma-latin-400-normal'):
    """gövdeye boyanmış yazı: harfler eğriliğe oturur. a: harfin orta açısı, x: yazının başı, okuma yönü -X (yon=1) ya da +X"""
    bpy.ops.object.text_add(); o = bpy.context.object; o.data.body = t; o.data.size = h; o.data.font = bpy.data.fonts.load('/root/.fonts/%s.ttf' % font); o.data.fill_mode = 'FRONT'; o.data.space_character = 1.10; bpy.ops.object.convert(target='MESH'); o = bpy.context.object; me = o.data
    bm = bmesh.new(); bm.from_mesh(me)
    for i in range(-2, int(h/.12)+3): bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0, i*.12, 0), plane_no=(0, 1, 0))
    for v in bm.verts: b = a+yon*(v.co.y-h*.36)/r; v.co = (x-yon*v.co.x, r*C(b), r*S(b))
    bm.normal_update(); n = sum((f.normal.y*f.calc_center_median().y+f.normal.z*f.calc_center_median().z)*f.calc_area() for f in bm.faces)
    if n < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(mat_(m)); [setattr(p, 'material_index', 0) for p in me.polygons]
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    l = me.uv_layers.new(name='UV0').data
    for i in range(len(l)): l[i].uv = (0, 0)
    return o
def serit(r, x, w, m='IS_Turuncu'): silindir(r, x+w/2, x-w/2, m, 72, 1.)
