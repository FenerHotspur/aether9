# Araç yenileme modelleri. Roketin ana gövdesi NASA 3D Resources "Saturn V" (telifsiz) geometrisidir; motorlar, kablo kanalları, ayırma halkaları, itici kanatçıklar,
# kaçış kulesi, komuta modülü ayrıntıları bu betikte üretilir. Eski SM_ED_* / SM_ER_* dosyaları değişmez; yükseklikler ve merkezler onlarla aynıdır.
#   python3 Tools/a9_av_mesh.py Kaynak_Varliklar/Vehicles     metre, +Z yukarı
import sys, math, os, random
OUT = os.path.abspath(sys.argv[1]); BURA = os.path.dirname(os.path.abspath(__file__)); ED = os.path.join(BURA, '../Kaynak_Varliklar/EarthSide')
_y = open(os.path.join(BURA, 'a9_yasayan_ay_mesh.py'), encoding='utf-8').read().split('# ---- ay aracı gövdesi')[0].replace("sys.argv = [sys.argv[0], OUT + '/Modeller/', '-']", "sys.argv = [sys.argv[0], OUT + '/Modeller', '-']")
sys.argv = [sys.argv[0], OUT]; exec(_y); O = OUT + '/Modeller'
_e = open(os.path.join(BURA, 'a9_ed_mesh_uret.py'), encoding='utf-8').read(); N = os.path.abspath(ED) + '/NASA/'
exec(_e[_e.index('def getir('):_e.index('R1 = .631*K')].replace("'ED_", "'AV_"))
R1 = .631*K; R3 = .438*K; BY, SI, KR, GU, NO, KY, FO = 'AV_Beyaz', 'AV_Siyah', 'AV_Krem', 'AV_Gumus', 'AV_Nozul', 'AV_Koyu', 'EX_Folyo'
def halka(r, z, w=.10, h=.16, m=GU): lathe('hk%d' % random.randrange(9**9), [(r*.965, z-h/2, 0), (r+w, z-h/2+.02, .2), (r+w, z+h/2-.02, .8), (r*.965, z+h/2, 1)], 72, [m])
def civata(r, z, n, m=GU, s=.035):
    for i in range(n): a = 2*pi*i/n; k((r*C(a), r*S(a), z), (s*1.4, s, s), m, rz=a)
def kanal(r, a, z0, z1, w=.42, d=.26, m=BY):
    """kablo kanalı: iki ucu pahlı kutu"""
    c, s = C(a), S(a); V = []; F = []
    for z, q in ((z0, 0), (z0+.5, 1), (z1-.5, 1), (z1, 0)):
        for o, e in ((-w/2, -.05), (-w/2*.8, d*q), (w/2*.8, d*q), (w/2, -.05)): R = r+e; V.append((R*c-o*s, R*s+o*c, z))
    for j in range(3): F += [(j*4+i, j*4+i+1, j*4+i+5, j*4+i+4) for i in range(3)]
    mesh('kn%d' % random.randrange(9**9), V, F, [[(0, 0)]*4 for _ in F], 0, [m], smooth=False)
    for j in range(max(1, int((z1-z0)/2.2))): z = z0+1.0+j*2.2; k(((r+d*.5)*c, (r+d*.5)*s, z), (d+.09, w+.10, .07), GU, rz=a) if z < z1-.6 else None
def j2(x, y, z, q=1.):
    """üst kademe motoru: soğutma borulu çan, turbo pompalar, egzoz halkası, kardan"""
    prof = [(.19, 0, 0), (.15, -.18, .1), (.22, -.42, .2), (.42, -.85, .4), (.66, -1.45, .6), (.86, -2.05, .8), (.99, -2.62, 1), (.965, -2.62, 1), (.64, -1.45, .6), (.2, -.42, .2)]
    lathe('can%d' % random.randrange(9**9), [(r*q, zz*q, v) for r, zz, v in prof], 48, [NO], x0=(x, y, z))
    for zz, r in ((-.60, .31), (-1.0, .485), (-1.45, .665), (-1.9, .815), (-2.3, .925), (-2.6, .985)): torus('b%d' % random.randrange(9**9), r*q, .022*q, 48, 6, [GU], z+zz*q, c=(x, y))
    torus('eg%d' % random.randrange(9**9), .60*q, .085*q, 40, 8, [NO], z-1.12*q, c=(x, y))
    for a, r, L in ((.4, .20, .85), (3.4, .24, .70)):
        X, Y_ = x+.52*q*C(a), y+.52*q*S(a); boru((X, Y_, z-.05*q), (X, Y_, z-.05*q-L*q), r*q, GU, 18); boru((X, Y_, z-.25*q), (x+.15*q*C(a), y+.15*q*S(a), z-.2*q), .07*q, GU, 10); boru((X, Y_, z-.75*q), (x+.62*q*C(a+.5), y+.62*q*S(a+.5), z-1.1*q), .06*q, NO, 10); halkaR = None
    for a in (1.7, 2.3, 4.6, 5.3): boru((x+.10*q*C(a), y+.10*q*S(a), z+.30*q), (x+.55*q*C(a+.2), y+.55*q*S(a+.2), z-1.05*q), .028*q, GU, 8)
    boru((x, y, z+.55*q), (x, y, z-.05*q), .16*q, KY, 16)
def ullage(r, a, z, m=BY):
    c, s = C(a), S(a); lathe('ul%d' % random.randrange(9**9), [(.0001, .85, 0), (.10, .62, .2), (.15, .2, .5), (.15, -.75, .8), (.11, -.80, .9), (.14, -1.0, 1), (.08, -.95, 1)], 16, [m], x0=((r+.17)*c, (r+.17)*s, z)); k(((r+.05)*c, (r+.05)*s, z-.2), (.16, .12, .9), GU, rz=a)
def arka(r, m=.45):
    """kademenin arkası: iç duvar, yakıt tankının alt kubbesi, motor taşıyıcı koni, helyum küreleri. Yüzler arkaya bakar; yoksa gövde arkadan içi boş görünür."""
    q = r*.962; t = r*.46
    # yaz() yüzleri dışa çevirir: açık bir kapak ters döner. Bu yüzden kapalı, ince bir kabuk çizilir.
    ic = [(.0001, .42), (m, .42), (t, 1.25), (t*1.02, 1.30), (q*.72, 1.42), (q*.90, 1.62), (q*.985, 1.95), (q*.985, .02)]; dis = [(q, .02), (q, 2.05), (q*.90, 1.72), (q*.72, 1.52), (t, 1.40), (m, .55), (.0001, .55)]
    lathe('arka', [(x, z, j/14) for j, (x, z) in enumerate(ic+dis)], 72, [BY])
    for i in range(12): a = 2*pi*i/12; boru((m*C(a), m*S(a), .40), (t*C(a), t*S(a), 1.22), .045, GU, 8)
    for i in range(24): a = 2*pi*i/24; boru((q*.985*C(a), q*.985*S(a), .10), (q*.985*C(a), q*.985*S(a), 1.85), .035, GU, 6)
    torus('ark', q*.80, .07, 64, 8, [GU], 1.30)
    for i in range(8):
        a = 2*pi*i/8+.25; R = q*.76; x, y = R*C(a), R*S(a); lathe('he%d' % i, [(.0001, -.34, 0), (.17, -.29, .2), (.29, -.17, .35), (.34, 0, .5), (.29, .17, .65), (.17, .29, .8), (.0001, .34, 1)], 20, [FO if i % 2 else GU], x0=(x, y, 1.05))
def ekle(ad, a, b, r, alt=True, ust=True):
    o = getir('Saturn_V', K, SV, KAY); z0, z1 = (a+.14)*K, (b+.14)*K
    if a > 0: kes(o, z0, True)
    if b < 12: kes(o, z1, False)
    if a > 0:
        for v in o.data.vertices: v.co.z -= z0
    return z1-(z0 if a > 0 else 0)
# ---- birinci kademe: NASA motorları ve kanatçıklar kalır; kanal, halka, tesisat eklenir
h = ekle('1', -1, 4.85, R1); kapak('ust', R1*.985, h-.5, GU, False)
for a in (.35, pi/2+.35, pi+.35, 3*pi/2+.35): kanal(R1, a, 6.6, 39.5)
for z in (6.2, 13.4, 19.6, 26.8, 33.4, 41.9): halka(R1, z, .06, .14, BY if z > 7 else GU)
civata(R1+.05, 42.1, 96); [k(((R1+.10)*C(a), (R1+.10)*S(a), z), (.22, .8, .55), GU, rz=a) for a, z in ((.9, 8.0), (2.5, 21.0), (4.1, 28.4), (5.6, 34.6))]; yaz('SM_AV_Kademe1')
# ---- ikinci kademe
h = ekle('2', 4.86, 8.44, R1); arka(R1, .9); kapak('ust', R1*.985, h-.5, GU, False); print('h2', h)
for x, y in [(0, 0)]+[(2.7*C(a), 2.7*S(a)) for a in (pi/4, 3*pi/4, 5*pi/4, 7*pi/4)]: j2(x, y, .5, .97)
for i in range(8): ullage(R1, 2*pi*i/8+.2, 1.7)
for a in (.62, 2.71, 4.8): kanal(R1, a, 2.2, h-7.5 if h > 12 else h-1)
for z in (.25, 3.4, 9.5, 15.6, 21.8): halka(R1, z, .07, .15, GU if z < 1 else BY)
civata(R1+.06, .42, 96)
for i in range(4): a = i*pi/2+pi/4; boru((2.7*C(a), 2.7*S(a), 1.2), (.4*C(a), .4*S(a), 1.6), .17, GU, 14)
yaz('SM_AV_Kademe2')
# ---- üçüncü kademe
h = ekle('3', 8.45, 10.2, R3); arka(R3); kapak('ust', R3*.985, h-.5, GU, False); j2(0, 0, .5, 1.); print('h3', h)
for a in (.9, 3.6): kanal(R3, a, 1.6, h-2.0, .36, .22)
for i in range(2): ullage(R3, i*pi+.2, 1.6)
for a in (1.7, 1.7+pi):         # yardımcı itki podları
    c, s = C(a), S(a); k(((R3+.22)*c, (R3+.22)*s, 1.7), (.5, .75, 1.7), BY, rz=a); lathe('pb%.1f' % a, [(.0001, .5, 0), (.25, .35, .5), (.30, 0, 1)], 16, [BY], x0=((R3+.22)*c, (R3+.22)*s, 2.55)); [lathe('pn%.1f%d' % (a, e), [(.05, 0, 0), (.11, -.24, 1), (.09, -.24, 1), (.03, 0, 0)], 14, [NO], x0=((R3+.25)*c-e*.2*s, (R3+.25)*s+e*.2*c, .85)) for e in (-1, 0, 1)]
for z in (.2, 2.7, 6.4, 10.2, 13.6): halka(R3, z, .05, .12, GU if z < 1 else BY)
civata(R3+.05, .36, 64); yaz('SM_AV_Kademe3')
# ---- iniş aracı kaplaması (dört kanat, menteşeler)
h = ekle('4', 10.21, 11.0, R3); r1 = 1.96
def rr(z): return R3+(r1-R3)*min(1, max(0, z/h))
for i in range(4):
    a = i*pi/2+pi/4; boru(((R3+.03)*C(a), (R3+.03)*S(a), .1), ((r1+.05)*C(a), (r1+.05)*S(a), h-.05), .045, GU, 8)
    for z in (1.0, 1.35, 1.7): k(((rr(z)+.05)*C(a+pi/4), (rr(z)+.05)*S(a+pi/4), z), (.12, .5, .16), GU, rz=a+pi/4)
halka(R3, .08, .05, .14); halka(r1, h-.06, .05, .12); civata(r1+.05, h-.1, 48, s=.028); yaz('SM_AV_Adaptor')
# ---- servis modülü (roket üstünde)
h = ekle('5', 11.01, 11.385, 1.96); print('h5', h); r = 1.965; yeni()
lathe('sm', [(r, 0, 0), (r, h-.45, .8), (r*.995, h-.40, .85), (r*.97, h, 1)], 72, ['AV_Aluminyum'])
for i in range(2): a = i*pi+.5; mesh('rad%d' % i, [((r+.012)*C(a+e*.9/8), (r+.012)*S(a+e*.9/8), z) for z in (.5, h-.7) for e in range(9)], [(e, e+1, e+10, e+9) for e in range(8)], [[(0, 0)]*4]*8, 0, [BY])
for i in range(4):
    a = i*pi/2+pi/4; c, s = C(a), S(a); k(((r+.05)*c, (r+.05)*s, h-.95), (.12, .55, .75), 'AV_Aluminyum', rz=a); k(((r+.16)*c, (r+.16)*s, h-.95), (.18, .24, .24), KY, rz=a)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        p = Vector(((r+.18)*c, (r+.18)*s, h-.95)); d = Vector((-s*dx, c*dx, dz)); boru(p+d*.10, p+d*.24, .045, NO, 14); boru(p+d*.24, p+d*.36, .075, NO, 14)
kanal(r, 2.2, .1, h-.1, .3, .14, 'AV_Aluminyum'); halka(r, .04, .04, .1); halka(r, h-.42, .03, .08); civata(r+.03, .12, 48, s=.025); yaz('SM_AV_Gemi')
# ---- kapsül koruma örtüsü + kaçış kulesi + motor (12,4 m)
yeni(); lathe('ortu', [(1.97, 0, 0), (1.99, .06, .05), (.52, 3.15, .9), (.44, 3.30, 1)], 72, [BY]); mesh('cam', [], [], [], 0, [CA_]) if False else None
for a, w in ((0, .34), (.62, .22), (-.62, .22)): z = 1.62; rq = 1.99-(1.99-.52)*(z-.06)/3.09; k((rq*C(a), rq*S(a), z), (.05, w, .30), 'EX_Cam', rz=a, ry=-.445); k((rq*C(a)-.01, rq*S(a), z), (.045, w+.10, .40), GU, rz=a, ry=-.445)
for i in range(4):
    a = i*pi/2+pi/4; c, s = C(a), S(a); boru((.62*c, .62*s, 3.0), (.36*c, .36*s, 6.2), .045, SI, 10); a2 = a+pi/2; q = [(.62-.26*t, 3.0+3.2*t) for t in (0, .33, .66, 1)]
    for j, (r0, z0) in enumerate(q): boru((r0*c, r0*s, z0), (r0*C(a2), r0*S(a2), z0), .028, SI, 8); j < 3 and boru((r0*c, r0*s, z0), (q[j+1][0]*C(a2), q[j+1][0]*S(a2), q[j+1][1]), .022, SI, 8)
    lathe('kn%d' % i, [(.09, 0, 0), (.22, -.42, 1), (.20, -.42, 1), (.05, 0, 0)], 18, [NO], x0=(.34*c, .34*s, 6.35)); [o for o in bpy.data.objects if o.name == 'kn%d' % i][0].rotation_euler = (0, 0, 0)
lathe('mot', [(.0001, 6.2, 0), (.33, 6.22, 0), (.33, 10.6, .7), (.30, 10.75, .75), (.30, 11.6, .85), (.20, 12.0, .9), (.04, 12.6, 1), (.0001, 12.65, 1)], 36, [BY]); halka(.33, 7.4, .02, .06, SI); halka(.33, 9.2, .02, .06, SI); halka(.30, 11.0, .015, .3, SI); boru((0, 0, 12.6), (0, 0, 13.4), .018, GU)
for a in (0, pi): k((.34*C(a), .34*S(a), 11.4), (.04, .5, .5), BY, rz=a)
yaz('SM_AV_KacisKulesi')
# ---- komuta modülü ayrıntı parçası: eski gövdenin (yanma malzemesi) üstüne oturur
yeni(); RB = 1.956; H = 2.95; RT = .42
def koni(z): return RB+(RT-RB)*max(0, z-.05)/(H-.05)
eg = math.atan2(RB-RT, H-.05)
def yama(a, z, w, hh, d, m, ic=None):
    r = koni(z)+.004; k((r*C(a), r*S(a), z), (d, w, hh), m, rz=a, ry=-eg)
for a, z, w, hh in ((0, 1.30, .36, .34), (.60, 1.38, .30, .30), (-.60, 1.38, .30, .30), (1.35, 1.15, .27, .27), (-1.35, 1.15, .27, .27)): yama(a, z, w+.10, hh+.10, .035, GU); yama(a, z, w, hh, .05, 'EX_Cam')
yama(0, .72, .92, .52, .022, GU); [yama(a, .72, .05, .10, .07, KY) for a in (-.27, .27)]
for a in (.32, -.32): r = koni(1.1)+.05; boru((koni(.55)*C(a)*1.03, koni(.55)*S(a)*1.03, .55), (koni(1.9)*C(a)*1.05, koni(1.9)*S(a)*1.05, 1.9), .014, GU)
for a, z in ((pi/2, .38), (-pi/2, .38), (pi/2+.22, .38), (-pi/2-.22, .38), (pi, .38), (pi+.16, .38), (0, 2.45), (.25, 2.45)):
    r = koni(z); o = lathe('rc%d' % random.randrange(9**9), [(.085, .012, 0), (.055, -.03, .5), (.0001, -.04, 1)], 20, [NO]); o.rotation_euler = (0, pi/2-eg, a); o.location = ((r+.004)*C(a), (r+.004)*S(a), z)
yama(2.2, .28, .34, .34, .10, KY); torus('hk', RB+.004, .012, 72, 6, [KY], .06); torus('ht', koni(2.55)+.004, .010, 48, 6, [KY], 2.55)
lathe('tun', [(.40, 2.99, 0), (.40, 3.24, .5), (.36, 3.26, .6), (.36, 3.05, .7), (.0001, 3.05, 1)], 32, [GU]); [boru((.38*C(a), .38*S(a), 3.24), (.10*C(a), .10*S(a), 3.62), .014, GU) for a in (0, 2.09, 4.19)]; lathe('uc', [(.0001, 3.58, 0), (.06, 3.60, 0), (.045, 3.72, .7), (.0001, 3.76, 1)], 16, [GU])
yaz('SM_AV_KapsulEk')
# ================================================= kurtarma: helikopter (dönem tipi orta sınıf deniz kurtarma, kurgu işaretler), rotor, gemi
HB, HG, HR, HD = 'Heli_Body', 'Heli_Glass', 'Heli_Rotor', 'Heli_Dark'
yeni(); mt = [HB, HG, HR, HD]
loft('g', [(6.72, .06, .08, -.40, .9), (6.6, .22, .26, -.36, .9), (6.3, .75, .62, -.25, .85), (5.9, .95, .86, -.16, .82), (5.6, 1.05, 1.0, -.1, .8), (4.6, 1.1, 1.25, .1, .72), (2, 1.1, 1.3, .12, .68), (-2.5, 1.1, 1.28, .14, .7), (-4.2, .9, .95, .42, .8), (-6, .55, .58, .75, .9), (-9.2, .28, .36, 1.05, 1), (-10.2, .2, .3, 1.2, 1)], 40, mt)
loft('hull', [(5.9, .10, .1, -1.0, 1), (5.4, .45, .28, -1.12, .9), (4, .85, .42, -1.2, .8), (.8, .92, .44, -1.22, .8), (.79, .88, .30, -1.18, .8), (-2, .85, .34, -1.16, .9), (-4, .2, .2, -.8, 1)], 28, mt)
loft('motor', [(3.5, .40, .24, 1.55, .9), (3, .8, .5, 1.6, .85), (0, .85, .56, 1.65, .8), (-1.6, .62, .44, 1.55, .9), (-2.8, .22, .18, 1.35, 1)], 28, mt)
for s in (-1, 1):
    dondur('gir%d' % s, [(.17, 0, 0), (.27, .04, .3), (.27, -.5, .6), (.16, -.2, 1)], 24, [HD], 'x', (3.35, s*.42, 1.68)); dondur('egz%d' % s, [(.19, -.3, 0), (.23, .16, .8), (.20, .16, .9), (.16, -.2, 1)], 20, [NO], 'x', (.4, s*.98, 1.66)); [o for o in bpy.data.objects if o.name == 'egz%d' % s][0].rotation_euler = (s*-pi/2*.8, 0, 0)
# kokpit camları: çerçeveli paneller
loft('cam', [(6.30, .72, .31, .18, .8), (5.9, .955, .435, .38, .75), (5.2, 1.095, .52, .55, .7), (4.75, 1.115, .48, .62, .7)], 32, mt, 1)
for s in (-1, 0, 1):      # cam çıtaları
    P_ = [(6.31, s*.42, .47), (5.9, s*.56, .80), (5.2, s*.66, 1.07), (4.75, s*.70, 1.10)]
    for p, q in zip(P_, P_[1:]): boru(p, q, .026, HB, 6)
for s in (-1, 1):
    for x in (4.55, 2.9, 1.3, -.4, -1.7): k((x, s*1.085, .52), (.50, .05, .46), HD); k((x, s*1.10, .52), (.42, .05, .38), HG)
    loft('sp%d' % s, [(2.1, .04, .04, -.92, 1), (1.9, .18, .18, -.9, 1), (1.4, .32, .34, -.9, 1), (-.4, .32, .34, -.9, 1), (-1.0, .16, .17, -.9, 1), (-1.2, .03, .03, -.9, 1)], 20, mt).location = (0, s*1.75, 0)
    boru((.9, s*.95, -.35), (.9, s*1.75, -.75), .07, HB); boru((.2, s*.95, -.6), (.2, s*1.75, -.85), .05, HB); boru((.9, s*1.75, -.95), (.9, s*1.75, -1.35), .05, GU)
    for e in (-.16, .16): dondur('tk%d%.1f' % (s, e), [(.10, -.09, 0), (.30, -.10, .1), (.34, -.04, .3), (.34, .04, .6), (.30, .10, .9), (.10, .09, 1)], 22, [HD], 'y', (.9, s*1.75+e, -1.36))
    boru((-1.0, s*1.13, 1.05), (4.2, s*1.13, 1.05), .018, GU); [boru((x, s*1.08, 1.05), (x, s*1.13, 1.05), .015, GU) for x in (-1, 1, 3, 4.2)]
    k((5.2, s*.98, -.55), (.05, .10, .10), GU)
k((-.2, 1.12, .02), (1.65, .05, 1.72), HD); k((-1.95, 1.15, .02), (1.60, .06, 1.72), HB); k((-1.95, 1.19, .35), (.5, .03, .4), HG)      # açık sürgülü kapı
boru((.65, .9, 1.25), (.65, 1.75, 1.32), .055, HB); dondur('vinc', [(.0001, -.16, 0), (.13, -.16, 0), (.13, .16, 1), (.0001, .16, 1)], 16, [GU], 'x', (.65, 1.7, 1.22)); boru((.65, 1.7, 1.1), (.65, 1.7, .5), .008, HD); torus('kanca', .16, .03, 16, 6, [HD], .34, c=(.65, 1.7))
V = [(-9.6, .09, 1.25), (-10.9, .05, 1.3), (-11.35, .04, 3.35), (-10.75, .07, 3.35)]; mesh('fin', V+[(x, -y, z) for x, y, z in V], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (3, 2, 6, 7), (2, 1, 5, 6)], [[(0, 0)]*4]*5, 0, [HB], smooth=False)
k((-10.75, -.85, 3.0), (.75, 1.7, .09), HB); k((-10.4, 0, .95), (.5, .12, .5), HB); boru((-9.0, 0, .7), (-9.15, 0, .15), .05, GU); dondur('kt', [(.05, -.07, 0), (.17, -.07, .2), (.17, .07, .8), (.05, .07, 1)], 16, [HD], 'y', (-9.2, 0, .12))
lathe('mil', [(.34, 1.95, 0), (.26, 2.25, .3), (.16, 2.35, .4), (.16, 2.95, 1)], 20, [HD], x0=(.6, 0, 0)); [boru((.6+.30*C(a), .30*S(a), 2.12), (.6+.24*C(a), .24*S(a), 2.75), .022, GU) for a in (0, 1.26, 2.51, 3.77, 5.03)]
dondur('tm', [(.0001, -.1, 0), (.13, -.1, 0), (.13, .16, 1), (.0001, .16, 1)], 16, [HD], 'y', (-10.95, .30, 2.75))
for i in range(5): a = 2*pi*i/5; k((-10.95+.80*C(a), .40, 2.75+.80*S(a)), (1.45, .03, .20), HR, ry=-a)
boru((3.0, 0, 2.1), (2.8, 0, 2.6), .012, GU); boru((-3.5, 0, 1.5), (-8.2, 0, 1.75), .006, GU); boru((-3.5, 0, 1.2), (-3.5, 0, 1.6), .02, HB); boru((6.6, .1, -.4), (7.5, .1, -.4), .015, GU); k((1.6, 0, -1.68), (.14, .14, .08), 'EX_Turuncu')
yaz('SM_AV_Helikopter')
yeni()
for i in range(5):
    a = 2*pi*i/5; n = 14; V = []; F = []
    for j in range(n+1):
        t = j/n; r = 1.15+8.0*t; w = .23; tw = math.radians(9-8*t); dz = .16*t*t
        for x, z in ((w, 0), (w*.55, .035), (-w*.2, .03), (-w, .002), (-w*.2, -.018), (w*.6, -.022)): X = r; Y_ = x*C(tw)-z*S(tw); Z = x*S(tw)+z*C(tw)+dz; V.append((X*C(a)-Y_*S(a), X*S(a)+Y_*C(a), Z))
    for j in range(n): F += [(j*6+q, j*6+(q+1) % 6, (j+1)*6+(q+1) % 6, (j+1)*6+q) for q in range(6)]
    F.append(tuple(n*6+q for q in range(6))); mesh('pal%d' % i, V, F, [[(0, 0)]*len(f) for f in F], 0, [HR]); boru((.25*C(a), .25*S(a), 0), (1.25*C(a), 1.25*S(a), 0), .07, HD, 12); boru((.35*C(a+.25), .35*S(a+.25), -.12), (.95*C(a+.18), .95*S(a+.18), -.02), .025, GU)
lathe('gob', [(.0001, .22, 0), (.20, .20, .2), (.34, .08, .5), (.34, -.10, .7), (.16, -.2, 1)], 24, [HD]); yaz('SM_AV_Rotor')
# uçak gemisi: 1,6 km uzaktan görülür
yeni(); SH, SD = 'Ship_Hull', 'Ship_Deck'
loft('h', [(137, .4, 5, 11, 1), (128, 4, 7.5, 9, .9), (110, 8.5, 9, 7, .8), (60, 14.5, 10, 6, .6), (-110, 15.2, 10, 6, .5), (-134, 13, 8, 8, .5)], 28, [SH])
V = [(134, 5, 0), (128, 10, 0), (60, 15.5, 0), (48, 23, 0), (-62, 24, 0), (-80, 16, 0), (-133, 15, 0), (-133, -15, 0), (-60, -21, 0), (40, -21, 0), (56, -16, 0), (128, -10, 0), (134, -5, 0)]
m_ = len(V); mesh('gv', [(x, y, 18.2) for x, y, _ in V]+[(x, y*.97, 16.6) for x, y, _ in V], [tuple(range(m_))]+[(i, i+m_, (i+1) % m_+m_, (i+1) % m_) for i in range(m_)], [[(0, 0)]*m_]+[[(0, 0)]*4]*m_, [0]+[1]*m_, [SD, SH], smooth=False)
for x in range(-120, 121, 12): [k((x, s*(14.6 if abs(x) > 60 else 17.5), 14.4), (9, 2.2, 2.2), SH) for s in (-1, 1)]
k((10, -17.5, 23), (40, 7.5, 9.6), SH); k((14, -17.5, 31), (26, 7, 6.5), SH); k((17, -17.5, 36.5), (13, 9.5, 4.2), SH); k((17, -17.5, 37.2), (13.3, 9.8, 1.2), HD); k((-3, -17.5, 34), (10, 6.2, 13), SH, ry=.08); k((-3, -17.5, 40.7), (10.4, 6.6, .8), HD)
for z in (26, 29.4, 33): k((12, -17.5, z), (34 if z < 30 else 24, 8.4, .25), SD)
for a in range(3): b = 2*pi*a/3; boru((12+2.2*C(b), -17.5+2.2*S(b), 38), (12+.3*C(b), -17.5+.3*S(b), 62), .22, SH)
for z, w in ((46, 9), (52, 7), (57, 4.5)): boru((12, -17.5-w/2, z), (12, -17.5+w/2, z), .14, SH)
k((13.5, -17.5, 49), (.5, 9, 3.4), SH, rz=.5); k((8, -17.5, 43), (.5, 6, 6), SH, rz=-.7); boru((12, -17.5, 62), (12, -17.5, 70), .08, SH)
for s in (-1, 1):
    for i in range(7): x = 95-i*32; boru((x, s*(13 if abs(x) > 60 else 19), 15.6), (x, s*(16 if abs(x) > 60 else 25.5), 15.6), .12, SH); boru((x, s*(16 if abs(x) > 60 else 25.5), 15.6), (x, s*(16 if abs(x) > 60 else 25.5), 18.8), .07, SH)
for i in range(6):   # güvertede kanadı katlı uçaklar
    x, y = -112+i*13, 7.5; lathe('ug%d' % i, [(.0001, -6.5, 0), (.7, -5, .1), (.95, 0, .5), (.8, 4.5, .8), (.35, 6.5, 1), (.0001, 6.9, 1)], 12, [SH]); o = [q for q in bpy.data.objects if q.name == 'ug%d' % i][0]; o.rotation_euler = (0, pi/2, .45); o.location = (x, y, 20.4); k((x, y, 20.2), (3.2, 6, .25), SH, rz=.45); k((x-5.2, y-2.5, 22), (2, .18, 2.6), SH, rz=.45); [boru((x+dx, y+dy, 18.2), (x+dx, y+dy, 19.8), .12, HD, 6) for dx, dy in ((3.6, 1.7), (-1, 1.4), (-.2, -1.7))]
k((0, -.5, 18.24), (250, .5, .05), 'EX_Beyaz'); k((0, 3.6, 18.24), (180, .35, .05), 'EX_Beyaz', rz=.09); yaz('SM_AV_KurtarmaGemisi')
# ---- mürettebat minibüsü: yuvarlak hatlı 1960'lar aktarma aracı (rampada yakından görülür)
AVT = _e[_e.index('def teker('):_e.index('def kabin(')]; exec(AVT)
yeni(); BYZ, PN, KYU, LA, MV = 'ED_Beyaz', 'ED_Pencere', 'ED_Koyu', 'ED_Lamba', 'ED_Mavi'
for x in (1.75, -1.65):
    for s in (-1, 1): teker(x, s*.80, .40, .24); dondur('jt%.1f%d' % (x, s), [(.0001, .13, 0), (.11, .13, 0), (.20, .10, .6), (.23, .12, 1)], 20, ['ED_Gumus'], 'y', (x, s*.80, .40)); [q for q in bpy.data.objects if q.name == 'jt%.1f%d' % (x, s)][0].rotation_euler = (-s*pi/2, 0, 0)
loft('gv', [(2.72, .70, .42, .92, .45), (2.62, .90, .62, 1.02, .35), (2.35, .98, .70, 1.14, .30), (1.95, 1.0, 1.02, 1.38, .28), (1.6, 1.0, 1.10, 1.45, .26), (-2.45, 1.0, 1.10, 1.45, .26), (-2.70, .94, 1.0, 1.42, .32), (-2.76, .80, .84, 1.40, .4)], 36, [BYZ])
for s in (-1, 1):
    for x, w in ((1.35, .72), (.42, .92), (-.62, .92), (-1.66, .92)): k((x, s*.985, 1.92), (w+.07, .05, .60), 'ED_Gumus'); k((x, s*1.0, 1.92), (w, .05, .53), PN)
    k((0, s*1.0, 1.28), (4.7, .04, .11), MV); k((0, s*1.0, 1.10), (4.7, .03, .03), 'ED_Gumus'); k((2.05, s*1.16, 1.72), (.08, .16, .24), KYU); boru((1.9, s*1.0, 1.62), (2.05, s*1.12, 1.68), .015, 'ED_Gumus')
    dondur('far%d' % s, [(.0001, .06, 0), (.10, .05, .5), (.125, 0, 1)], 18, [LA], 'x', (2.66, s*.66, 1.02)); k((-2.74, s*.72, 1.12), (.05, .12, .24), 'ED_Kirmizi'); k((.42, s*1.02, 1.42), (.16, .03, .03), 'ED_Gumus')
mesh('oc', [(2.665, -.76, 1.60), (2.665, .76, 1.60), (2.07, .84, 2.33), (2.07, -.84, 2.33)], [(0, 1, 2, 3)], [[(0, 0)]*4], 0, [PN], smooth=False); [boru(p, q, .022, KYU, 6) for p, q in (((2.67, -.76, 1.60), (2.67, .76, 1.60)), ((2.075, -.84, 2.33), (2.075, .84, 2.33)), ((2.67, -.76, 1.60), (2.075, -.84, 2.33)), ((2.67, .76, 1.60), (2.075, .84, 2.33)), ((2.67, 0, 1.60), (2.075, 0, 2.33)))]
k((2.74, 0, .62), (.14, 1.9, .20), 'ED_Gumus'); k((-2.78, 0, .62), (.12, 1.9, .20), 'ED_Gumus'); k((2.70, 0, .92), (.05, .85, .24), KYU); k((-2.77, 0, 1.92), (.04, 1.35, .52), PN); k((-.4, 0, 2.60), (2.4, .9, .10), 'ED_Gumus'); lathe('ik', [(.13, 2.62, 0), (.11, 2.78, .8), (.0001, 2.80, 1)], 18, ['ED_Turuncu'], x0=(1.2, 0, 0)); k((0, 0, .48), (4.6, 1.5, .16), KYU); yaz('SM_AV_Minibus')
