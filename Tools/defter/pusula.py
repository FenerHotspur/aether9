"""Cep pusulası (sahibin resmi: Defter/sahip/12_cep_pusulasi.jpg). python3 Tools/defter/pusula.py doku | yap | ses | bak <çıktı.jpg>
Ölçü cm: gövde çapı 5,0; eksen kadranın ortası, üst +z, kuzey +y. Kapak menteşesi y=+2,74, z=0,86. Boya, pirinç, iğne ve bilezik resimdendir; kadranın dereceleri yeniden yazılır (resimde sıra yanlıştı).
Gerçekte olduğu gibi: iğne mıknatıslı, mavi ucu kuzeyi gösterir; bileziğin kırmızı işareti kerterize çevrilir; pusula, iğne N'nin üstüne gelene kadar elde döndürülür."""
import sys; ARG = sys.argv[:]
import math, os, cv2, numpy as np
R = '/home/claude/aether9/'; D = R+'Kaynak_Varliklar/Florida/Defter/'; CI = D+'cikti/'; N = 2048
RES = lambda: cv2.imread(D+'sahip/12_cep_pusulasi.jpg')
YER = dict(kapak=(0, 0, 700), sirt=(700, 0, 700), ic=(1400, 0, 640), kadran=(0, 1024, 1024), bilezik=(1024, 1024, 1024))      # x, y, boy
SER = dict(govde=(0, 710, 1024, 130), kapakyan=(0, 850, 1024, 60), tirtil=(0, 920, 1024, 60), igne=(1040, 710, 1000, 110), kol=(1040, 830, 200, 180), mil=(1250, 830, 300, 90), pirinc=(1250, 930, 90, 90), koyu=(1350, 930, 90, 90), boya=(1450, 930, 90, 90))
def doku():
    from PIL import Image, ImageDraw, ImageFont
    a = RES(); A = np.zeros((N, N, 4), 'f'); A[..., 3] = 140
    def kare(ad, cx, cy, r, w=.0):
        x, y, b = YER[ad]; r *= 1+w; M = np.float32([[2*r/b, 0, cx-r], [0, 2*r/b, cy-r]]); t = cv2.warpAffine(a, M, (b, b), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP).astype('f'); t = np.clip(t+.7*(t-cv2.GaussianBlur(t, (0, 0), 1.8)), 0, 255); return t
    def koy(ad, t, puruz):
        if ad in YER: x, y, b = YER[ad]; w = h = b
        else: x, y, w, h = SER[ad]
        A[y:y+h, x:x+w, :3] = t; A[y:y+h, x:x+w, 3] = puruz
    pirinc = lambda t: np.clip((t[..., 2]-t[..., 0]-42)/40, 0, 1)*np.clip((t.mean(2)-70)/50, 0, 1)      # sarıya çalan parlak yer: boyası kalkmış metal
    for ad, c in (('kapak', (388, 305, 184)), ('sirt', (1602, 308, 184)), ('ic', (2203.5, 190, 111))): t = kare(ad, *c); koy(ad, t, 150-70*pirinc(t))
    def serit(ad, x0, y0, x1, y1):
        x, y, w, h = SER[ad]; p = a[y0:y1, x0:x1].astype('f'); p = p/cv2.GaussianBlur(p.mean(2), (0, 0), 40)[..., None]*p.mean(); p = np.concatenate([p, p[:, ::-1]], 1); koy(ad, np.clip(cv2.resize(p, (w, h), interpolation=cv2.INTER_CUBIC), 0, 255), 130)
    serit('govde', 850, 299, 1130, 366); serit('kapakyan', 850, 237, 1130, 262)
    x, y, w, h = SER['tirtil']; p = a[264:281, 940:1060].astype('f'); koy('tirtil', cv2.resize(np.concatenate([p, p[:, ::-1]], 1), (w, h), interpolation=cv2.INTER_CUBIC), 95)
    # iğne: resimde 45 derece yatık; düzeltilir. Mavi çelik uç kuzeydir, öteki uç taşlanmış çıplak çelik
    P0, P1 = np.float32([1148, 876]), np.float32([1430, 577]); e = (P1-P0)/np.linalg.norm(P1-P0); n_ = np.float32([-e[1], e[0]]); L = np.linalg.norm(P1-P0); x, y, w, h = SER['igne']; s = L/w; O = P0-n_*s*h/2; M = np.float32([[e[0]*s, n_[0]*s, O[0]], [e[1]*s, n_[1]*s, O[1]]]); t = cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP).astype('f')
    g = t.mean(2, keepdims=True); m = np.clip((np.arange(w)-w*.40)/14, 0, 1)[None, :, None]; mavi = np.clip(t*np.float32([1.28, 1., .84])*1.05, 0, 255); cel = np.clip(np.repeat(cv2.GaussianBlur(g, (0, 0), 1.)[..., None], 3, 2)*np.float32([1.0, 1.02, 1.03])*1.0+62, 0, 215); koy('igne', cel*(1-m)+mavi*m, 85)
    q = a[82:166, 354:422]; x, y, w, h = SER['kol']; koy('kol', cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC), 145); x, y, w, h = SER['mil']; koy('mil', cv2.resize(a[88:120, 322:456], (w, h), interpolation=cv2.INTER_CUBIC), 120)
    gr = np.random.default_rng(3).normal(0, 1, (90, 90)).astype('f'); gr = cv2.GaussianBlur(gr, (0, 0), 2)[..., None]; gr /= gr.std()
    for ad, c, p in (('pirinc', (74, 112, 132), 85), ('koyu', (26, 32, 34), 170), ('boya', (62, 92, 92), 150)): koy(ad, np.clip(np.float32(c)*(1+.09*gr), 0, 255), p)
    # bilezik: resimdeki halka; içi koyu
    t = kare('bilezik', 1847, 725.5, 188.5); yy, xx = np.mgrid[0:1024, 0:1024]; rr = np.hypot(xx-511.5, yy-511.5)/512; t[rr < .79] = (30, 38, 38); koy('bilezik', t, 140-60*pirinc(t))
    # kadran: resmin eskimiş madeni, mürekkebi silinir, dereceler doğru sırayla yazılır
    t = kare('kadran', 731, 726.5, 186.5); g = t.mean(2); yer = cv2.medianBlur(np.clip(g, 0, 255).astype('uint8'), 61).astype('f'); ink = ((yer-g > 13) & (rr < .925) & (rr > .16)).astype('uint8'); ink = cv2.dilate(ink, np.ones((7, 7), 'uint8')); b = cv2.inpaint(np.clip(t, 0, 255).astype('uint8'), ink, 9, cv2.INPAINT_TELEA).astype('f')
    acik = b.copy(); k2 = cv2.GaussianBlur(b, (0, 0), 16); r2 = np.random.default_rng(12); pol = cv2.GaussianBlur(r2.normal(0, 1, (1024, 1400)).astype('f'), (0, 0), sigmaX=60, sigmaY=.8); pol /= pol.std(); th = (np.arctan2(yy-511.5, xx-511.5)/(2*math.pi)+.5)*1399; fir = cv2.remap(pol, th.astype('f'), (rr*900).clip(0, 1023).astype('f'), cv2.INTER_LINEAR); lk = cv2.GaussianBlur(r2.normal(0, 1, (1024, 1024)).astype('f'), (0, 0), 5); lk /= lk.std(); lk = np.clip(lk-2.0, 0, 1)
    ic = np.clip((.90-rr)/.03, 0, 1)*np.clip((rr-.165)/.02, 0, 1); b = b*(1-ic[..., None])+(k2*(1+.022*fir)[..., None]*(1-.22*lk)[..., None])*ic[..., None]; b *= (1-.10*np.clip((rr-.55)/.4, 0, 1))[..., None]
    sc = 3; im = Image.new('L', (1024*sc, 1024*sc), 0); d = ImageDraw.Draw(im); c = 511.5*sc; F = lambda q, bo='Bold': ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf' % bo, int(q*sc))
    for i in range(0, 360, 2): a_ = math.radians(i); u, v = math.sin(a_), -math.cos(a_); r0 = .895; r1 = .80 if i % 30 == 0 else .835 if i % 10 == 0 else .862; d.line([c+u*r0*512*sc, c+v*r0*512*sc, c+u*r1*512*sc, c+v*r1*512*sc], fill=255, width=int((3.4 if i % 30 == 0 else 2.6 if i % 10 == 0 else 1.7)*sc))
    d.ellipse([c-.895*512*sc, c-.895*512*sc, c+.895*512*sc, c+.895*512*sc], outline=255, width=int(2.4*sc))
    def yaz(s, a_, r_, f):
        w_ = Image.new('L', (240*sc, 160*sc), 0); ImageDraw.Draw(w_).text((120*sc, 80*sc), s, font=f, fill=255, anchor='mm'); w_ = w_.rotate(-a_, resample=Image.BICUBIC, expand=True); u, v = math.sin(math.radians(a_)), -math.cos(math.radians(a_)); X, Y = int(c+u*r_*512*sc-w_.width/2), int(c+v*r_*512*sc-w_.height/2); im.paste(255, (X, Y), w_)
    for i in range(0, 360, 30): yaz(str(i), i, .715, F(44, 'Bold'))
    for s, a_ in zip('NESW', (0, 90, 180, 270)): yaz(s, a_, .49, F(118))
    for a_ in range(45, 360, 90): u, v = math.sin(math.radians(a_)), -math.cos(math.radians(a_)); d.line([c+u*.36*512*sc, c+v*.36*512*sc, c+u*.56*512*sc, c+v*.56*512*sc], fill=255, width=int(3*sc))
    mu = np.array(im.resize((1024, 1024), Image.LANCZOS)).astype('f')/255; as_ = cv2.GaussianBlur(r2.normal(0, 1, (1024, 1024)).astype('f'), (0, 0), 2.2); as_ /= as_.std(); mu = cv2.GaussianBlur(mu, (0, 0), .7)*(.90-.30*np.clip(as_-1.1, 0, 1)); b = b*(1-mu[..., None])+np.float32([34, 36, 38])*mu[..., None]; koy('kadran', b, 120+60*mu)
    os.makedirs(CI, exist_ok=True); cv2.imwrite(CI+'T_PS_Pusula.png', np.clip(A, 0, 255).astype('uint8'))
    # cam: çizikler (üçüncü kutu); siyah zemin, toplanan ışık
    k = a[1010:1370, 1850:2140].astype('f').mean(2); k = k-cv2.GaussianBlur(k, (0, 0), 5); k = np.clip(k-5, 0, 60)/40; k = np.concatenate([k, k[:, ::-1]], 1); k = cv2.resize(k, (512, 512), interpolation=cv2.INTER_AREA); cv2.imwrite(CI+'T_PS_Cizik.png', np.clip(np.dstack([k]*3)*255, 0, 255).astype('uint8')); print('doku tamam')
if ARG[1] == 'doku': doku(); sys.exit()
if ARG[1] == 'ses':      # bilezik tıkı: kamyonetin gerçek düğme kaydından, inceltilmiş ve kısaltılmış
    import scipy.io.wavfile as wf, scipy.signal as ss
    for i, f in enumerate(('SW_MP_Tik', 'SW_MP_Tik_2', 'SW_MP_Tik_3')):
        h, x = wf.read(R+'Kaynak_Varliklar/Florida/Kamyonet/ses/%s.wav' % f); x = x.astype('f'); x = x.mean(1) if x.ndim > 1 else x; x = ss.resample(x, int(len(x)/1.7)); x = ss.sosfilt(ss.butter(2, 900, 'hp', fs=h, output='sos'), x); p = int(np.argmax(np.abs(x))); x = x[max(p-int(.004*h), 0):p+int(.11*h)]; x *= np.minimum(1, np.linspace(6, 0, len(x))); x[:60] *= np.linspace(0, 1, 60); x = x/np.abs(x).max()*.5; wf.write(D+'ses/SW_DF_Tik_%d.wav' % (i+1), h, (x*32767).astype('int16')); print(f, h, len(x)/h)
    sys.exit()
sys.argv = ['model.py', 'pusula']; src = open(R+'Tools/defter/model.py').read(); exec(src[:src.index("bpy.ops.wm.read_factory_settings")])
TAU = 2*math.pi
def kare_uv(ad, x, y, r, ters=False): X, Y, b = YER[ad]; u = .5+(-x if ters else x)/r*.5; v = .5-y/r*.5; return np.stack([(X+1+u*(b-2))/N, 1-(Y+1+v*(b-2))/N], -1)
def ser_uv(ad, s, t): X, Y, w, h = SER[ad]; return np.stack([(X+1+np.clip(s, 0, 1)*(w-2))/N, 1-(Y+1+np.clip(t, 0, 1)*(h-2))/N], -1)
def donel(A, prof, uv, n=72, golge=None, a0=0., a1=TAU, ters=False):      # prof: (r, z) dizisi, dıştan içe / alttan üste; uv(aci, r, z, k) -> dizi
    a = np.linspace(a0, a1, n+1); pr = np.array(prof, float); r, z = pr[:, 0][None], pr[:, 1][None]; AA = a[:, None]+0*r; P = np.stack([r*np.cos(AA), r*np.sin(AA), z+0*AA], -1); s = np.r_[0, np.cumsum(np.hypot(np.diff(pr[:, 0]), np.diff(pr[:, 1])))]; s = s/max(s[-1], 1e-6); C = np.ones(P.shape[:2]) if golge is None else np.tile(np.array(golge, float)[None], (n+1, 1)); A.izgara(P, uv(AA, r+0*AA, z+0*AA, s[None]+0*AA), C, 0, ters)
def boru(A, P, r, uv, n=10, kapak=True):
    P = np.array(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0]); G = []
    for p, t in zip(P, T): b = np.cross(t, up); b /= np.linalg.norm(b); c = np.cross(b, t); G.append([p+r*(math.cos(q)*b+math.sin(q)*c) for q in np.linspace(0, TAU, n+1)])
    G = np.array(G); S, K_ = np.meshgrid(np.linspace(0, 1, len(P)), np.linspace(0, 1, n+1), indexing='ij'); A.izgara(G, uv(S, K_), np.ones(S.shape), 0, False)
    if kapak:
        for i, t in ((0, True), (-1, False)): m = np.stack([np.tile(P[i], (n+1, 1)), G[i]], 0); A.izgara(m, uv(np.zeros((2, n+1))+.5, np.zeros((2, n+1))+.5), np.ones((2, n+1)), 0, t)
def kutu(A, c, b, uv, pah=.03):      # köşesi kırık kutu
    c, b = np.array(c, float), np.array(b, float)/2
    for ax in range(3):
        for s in (-1, 1):
            i, j = [(1, 2), (2, 0), (0, 1)][ax]; t = np.array([-1, -1, 1, 1.]); q = np.array([-1, 1.]); P = np.zeros((4, 4, 3)); vi = np.array([-b[i], -b[i]+pah, b[i]-pah, b[i]]); vj = np.array([-b[j], -b[j]+pah, b[j]-pah, b[j]])
            for y in range(4):
                for x in range(4): P[y, x, i] = vi[x]; P[y, x, j] = vj[y]; P[y, x, ax] = s*(b[ax]-(pah*.6 if x in (0, 3) or y in (0, 3) else 0))
            U, W_ = np.meshgrid(np.linspace(.02, .98, 4), np.linspace(.02, .98, 4)); A.izgara(P+c, uv(U, W_), np.ones((4, 4)), 0, s < 0)
def parcalar():
    O = {}; YS = lambda ad: (lambda a, r, z, k: ser_uv(ad, np.abs(((a/TAU*2) % 2)-1), 1-k))
    # gövde: taban (sırt resmi), yan, üst ağız, içerideki çukur ve kadranın oturduğu duvar
    A = M(); donel(A, [(0, 0), (1.55, 0), (1.62, .03), (2.30, .03), (2.44, .06)], lambda a, r, z, k: kare_uv('sirt', r*np.cos(a), r*np.sin(a), 2.5, True), ters=False); donel(A, [(2.44, .06), (2.50, .12), (2.50, .74), (2.47, .80)], YS('govde')); donel(A, [(2.47, .80), (2.42, .83), (2.36, .83), (2.33, .80)], lambda a, r, z, k: ser_uv('pirinc', .5+.3*np.sin(a*9), k)); donel(A, [(2.33, .80), (2.31, .60)], lambda a, r, z, k: ser_uv('koyu', .5+.3*np.sin(a*7), k), golge=[.9, .5])
    for s in (-1, 1): kutu(A, (s*.62, 2.62, .62), (.30, .42, .50), lambda u, v: ser_uv('kol', u, v))      # menteşenin alt kulakları
    boru(A, [(x, 2.74, .86) for x in np.linspace(-.86, .86, 7)], .135, lambda s, k: ser_uv('mil', s, k), 14)
    kutu(A, (0, -2.58, .40), (.62, .24, .56), lambda u, v: ser_uv('kol', u, v)); boru(A, [(-.40, -2.74, .42), (.40, -2.74, .42)], .055, lambda s, k: ser_uv('pirinc', s, k), 9)
    boru(A, [(.52*math.cos(t), -3.16+.46*math.sin(t), .42-.10*(1-math.sin(t))*.5) for t in np.linspace(0, TAU, 33)], .055, lambda s, k: ser_uv('pirinc', .5+.4*np.sin(s*20), k), 9, False)
    for t in (90, 210, 330): pass
    O['SM_PS_Govde'] = A
    # kadran
    A = M(); donel(A, [(2.31, .60), (.36, .60)], lambda a, r, z, k: kare_uv('kadran', r*np.cos(a), r*np.sin(a), 2.33), golge=[.62, 1.]) if 0 else None
    for r0, r1, g0, g1 in ((2.31, 2.16, .55, .92), (2.16, .5, .92, 1.), (.5, .30, 1., .7)): donel(A, [(r0, .60), (r1, .60)], lambda a, r, z, k: kare_uv('kadran', r*np.cos(a), r*np.sin(a), 2.33), golge=[g0, g1])
    donel(A, [(.30, .60), (.28, .635), (.17, .645), (.09, .655), (.05, .72), (0, .745)], lambda a, r, z, k: ser_uv('pirinc', .5+.3*np.cos(a), .2+.6*k)); O['SM_PS_Kadran'] = A
    # iğne: +y ucu mavi. Orta göbek pirinç, ağzı kubbeli
    A = M(); y = np.array([-1.86, -1.2, -.52, -.26, 0, .26, .52, 1.2, 1.86]); w = np.array([.006, .085, .175, .20, .20, .20, .175, .085, .006]); s_ = (y+1.86)/3.72; ix = lambda W_, S_: ser_uv('igne', S_, .5+W_/3.72*1000/110)
    for z, t in ((.765, False), (.745, True)): xs = np.linspace(-1, 1, 5); X = w[:, None]*xs[None]; A.izgara(np.stack([X, np.tile(y[:, None], (1, 5)), z+.012*(1-xs[None]**2)*(1 if not t else 0)+0*X], -1), ix(X, np.tile(s_[:, None], (1, 5))), np.full(X.shape, 1. if not t else .5), 0, not t)
    for sg in (-1, 1): X = np.stack([sg*w, sg*w], 1); Z = np.stack([np.full(9, .745), np.full(9, .765)], 1); A.izgara(np.stack([X, np.stack([y, y], 1), Z], -1), ix(X*.9, np.stack([s_, s_], 1)), np.full(X.shape, .8), 0, sg < 0)
    donel(A, [(.215, .765), (.205, .79), (.15, .80), (.13, .79), (.09, .80), (.05, .825), (0, .83)], lambda a, r, z, k: ser_uv('pirinc', .5+.3*np.cos(a), .15+.7*k), 28); O['SM_PS_Igne'] = A
    # bilezik: dönen halka; kırmızı işaret +y'de. Yanı tırtıllı
    A = M(); bz = lambda a, r, z, k: kare_uv('bilezik', r*np.cos(a), r*np.sin(a), 2.62)
    n = 180; a = np.linspace(0, TAU, 2*n+1); di = np.where(np.arange(2*n+1) % 2 == 0, 2.60, 2.545); P = np.stack([np.stack([di*np.cos(a), di*np.sin(a), 0*a+z], -1) for z in (.83, 1.00)], 1); A.izgara(P, np.stack([ser_uv('tirtil', np.abs(((a/TAU*6) % 2)-1), np.full(len(a), q)) for q in (.95, .05)], 1), np.ones(P.shape[:2]), 0, False)
    P = np.stack([np.stack([di*np.cos(a), di*np.sin(a), 0*a+1.0], -1), np.stack([2.49*np.cos(a), 2.49*np.sin(a), 0*a+1.03], -1)], 1); A.izgara(P, np.stack([kare_uv('bilezik', q*np.cos(a), q*np.sin(a), 2.62) for q in (2.53, 2.49)], 1), np.ones(P.shape[:2]), 0, False); donel(A, [(2.49, 1.03), (2.11, 1.03)], bz, 96); donel(A, [(2.11, 1.03), (2.09, 1.01), (2.08, .88)], lambda a, r, z, k: ser_uv('koyu', .5+0*r, k), 96, golge=[1, .9, .55]); donel(A, [(2.40, .83), (2.56, .83)], lambda a, r, z, k: ser_uv('koyu', .5+0*r, k)); O['SM_PS_Bilezik'] = A
    # kapak: ekseni menteşe mili. Kapalıyken gövdenin üstünde (dışı yukarı); model kapalı duruşta kurulur, y ve z mile göre
    A = M(); T_ = np.array([0, -2.74, .0]); ko = len(A.v); donel(A, [(2.62, .02), (2.62, .20), (2.58, .27), (2.46, .31), (1.9, .325), (1.0, .32), (0, .32)], lambda a, r, z, k: np.where((z[..., None] < .21) & (r[..., None] > 2.6), ser_uv('kapakyan', np.abs(((a/TAU*2) % 2)-1), 1-np.clip(z/.21, 0, 1)), kare_uv('kapak', r*np.cos(a), r*np.sin(a), 2.62)))
    donel(A, [(2.62, .02), (2.55, .02), (2.54, .20), (2.44, .25), (0, .26)], lambda a, r, z, k: kare_uv('ic', r*np.cos(a), r*np.sin(a), 2.66, True), golge=[.9, .8, .55, .75, 1.], ters=True)
    A.v[ko:] = [[p[0]+T_[0], p[1]+T_[1], p[2]+T_[2]] for p in A.v[ko:]]
    boru(A, [(x, 0, 0) for x in np.linspace(-.44, .44, 5)], .175, lambda s, k: ser_uv('mil', .2+.6*s, k), 14); kutu(A, (0, -.34, .20), (.86, .60, .10), lambda u, v: ser_uv('kol', u, v)); kutu(A, (0, -5.36, .10), (.56, .10, .42), lambda u, v: ser_uv('kol', u, v)); O['SM_PS_Kapak'] = A
    A = M(); donel(A, [(2.12, .93), (1.4, .955), (.7, .967), (0, .97)], lambda a, r, z, k: np.stack([.5+r*np.cos(a)/4.3, .5+r*np.sin(a)/4.3], -1), 48); O['SM_PS_Cam'] = A
    return O
bpy.ops.wm.read_factory_settings(use_empty=True)
if ARG[1] == 'yap':
    for n, A in parcalar().items():
        o = A.yap(n); o.data.materials.append(bpy.data.materials.get('Pusula') or bpy.data.materials.new('Pusula')); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=CI+n+'.fbx', use_selection=True, axis_forward='-Y', axis_up='Z', global_scale=.01, apply_unit_scale=False, apply_scale_options='FBX_SCALE_NONE', mesh_smooth_type='FACE', bake_anim=False, path_mode='STRIP', colors_type='LINEAR'); print(n, sum(len(p.vertices)-2 for p in o.data.polygons))
else:
    from mathutils import Matrix, Vector
    def mal(n, f): m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(CI+f); i.image.alpha_mode = 'CHANNEL_PACKED'; t.links.new(i.outputs[0], b.inputs[0]); t.links.new(i.outputs[1], b.inputs['Roughness']); return m
    mp = mal('P', 'T_PS_Pusula.png')
    for k, (kap, dx) in enumerate(((180., -3.4), (0., 3.4))):
        for n, A in parcalar().items():
            if n.endswith('Cam'): continue
            o = A.yap(n+str(k)); o.data.materials.append(mp); X = Matrix.Translation((dx, -2.6 if k == 0 else 0, 0)); o.matrix_world = X@(Matrix.Translation((0, 2.74, .86))@Matrix.Rotation(math.radians(-kap if 0 else kap), 4, 'X') if n.endswith('Kapak') else Matrix.Rotation(math.radians(-24), 4, 'Z') if n.endswith('Igne') else Matrix.Rotation(math.radians(-50), 4, 'Z') if n.endswith('Bilezik') else Matrix())
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .60, .68, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
    l = bpy.data.lights.new('g', 'SUN'); l.energy = 3.2; l.angle = .02; g = bpy.data.objects.new('g', l); g.rotation_euler = (math.radians(40), 0, math.radians(35)); sc.collection.objects.link(g); c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.angle = math.radians(36); co.location = (0, -9, 20); co.rotation_euler = (Vector((0, -.2, 0))-co.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -.05)); sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.resolution_x = 1300; sc.render.resolution_y = 900; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.filepath = ARG[2]; bpy.ops.render.render(write_still=True)
