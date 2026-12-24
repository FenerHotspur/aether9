# Kokpitteki aile fotoğrafları: 1957 baskısı, on iki yıl cepte taşınmış. Kat izi, yırtık köşe, solma, leke, bant.
# Kaynak kareler Gemini ile üretildi (yöneten: Alpis Bayram); kişiler kurgudur (Marlow ailesi). Yüzlere dokunulmaz.
#   python3 Tools/a9_foto_eskit.py <gülen.jpg> <poz.jpg> <çıktı.png>     2048x2048 atlas, alfa = kâğıdın kendisi
import sys, numpy as np, cv2, math
G = np.random.default_rng(1957); A = np.zeros((2048, 2048, 4), np.uint8)
def gur(h, w, n, s=0):
    g = np.random.default_rng(s); o = np.zeros((h, w), np.float32); a = 1.; t = 0
    for i in range(5): k = n*2**i; o += a*cv2.resize(g.random((max(2, int(k*h/w)+2), k+2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= .55
    return o/t
def cizgi(h, w, p, q, sap, s):
    """kıvrımlı kat izi: noktaların çizgiye uzaklığı (piksel) ve hangi yanda"""
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32); d = np.array(q, np.float32)-p; L = np.hypot(*d); d /= L
    t = (X-p[0])*d[0]+(Y-p[1])*d[1]; k = gur(1, 512, 14, s)[0]-.5; k2 = np.interp(np.clip(t/L, 0, 1)*511, np.arange(512), k).astype(np.float32); return (X-p[0])*-d[1]+(Y-p[1])*d[0]+k2*sap
def bas(yol, tohum, kat, yirtik, W=1500, H=1010, ken=46):
    im = cv2.imread(yol).astype(np.float32)/255; h, w = im.shape[:2]; ih, iw = H-2*ken, W-2*ken; r = max(iw/w, ih/h); im = cv2.resize(im, None, fx=r, fy=r, interpolation=cv2.INTER_AREA); y0 = (im.shape[0]-ih)//2; x0 = (im.shape[1]-iw)//2; im = im[y0:y0+ih, x0:x0+iw]
    # solma: siyah kalkar, mavi-yeşil boya önce gider, sıcak ve morumsu kalır
    gr = im.mean(2, keepdims=True); im = gr+(im-gr)*.66; im = .115+im*.80; im *= np.array([.80, .925, 1.03], np.float32); im = cv2.GaussianBlur(im, (0, 0), .9)
    im += (gur(ih, iw, 600, tohum)[..., None]-.5)*.05
    K = np.full((H, W, 3), (.70, .80, .855), np.float32); K *= (.93+.11*gur(H, W, 30, tohum+1))[..., None]; K[ken:-ken, ken:-ken] = im
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32); kd = np.minimum(np.minimum(X, W-X), np.minimum(Y, H-Y)); n1, n2 = gur(H, W, 7, tohum+2), gur(H, W, 90, tohum+3)
    K *= (1-.26*np.clip(1-kd/170, 0, 1)**1.5*(.5+n1))[..., None]*np.array([.90, .97, 1.], np.float32)**(np.clip(1-kd/260, 0, 1)[..., None])   # kenarda el kiri, sararma
    kagit = np.array([.80, .875, .91], np.float32); alt = np.array([.60, .71, .79], np.float32)
    def soy(m, renk): K[:] = K*(1-m[..., None])+renk*m[..., None]
    for i, (p, q, guc) in enumerate(kat):
        d = cizgi(H, W, np.array(p, np.float32)*(W, H), np.array(q, np.float32)*(W, H), 13, tohum*10+i); a = np.abs(d)
        K[:] = K*(1+(.10*np.exp(-np.clip(d, 0, None)/26)*(d > 0)-.15*np.exp(-np.clip(-d, 0, None)/30)*(d <= 0))[..., None]*guc)   # katın bir yanı ışık, öbürü gölge
        g = 1.3+5.5*np.clip(n2*2.3-.78, 0, 1)*guc+(n1-.35)*2; soy(np.clip(g-a+.6, 0, 1), kagit); K[:] = K*(1-.25*np.exp(-((a-g-1.5)/1.6)**2)[..., None]*guc)
        # kattan dökülen emülsiyon
        soy(np.clip((gur(H, W, 130, tohum*7+i)-.665)*22, 0, 1)*np.exp(-a/20)*guc, kagit)
    for i in range(26):                                                                    # çizikler
        x, y = G.random(2)*(W, H); a = G.normal(.3, .6); L = G.exponential(130); m = np.zeros((H, W), np.uint8); cv2.line(m, (int(x), int(y)), (int(x+L*math.cos(a)), int(y+L*math.sin(a))), 255, 1, cv2.LINE_AA); soy(m.astype(np.float32)/255*G.uniform(.2, .6), kagit)
    for cx, cy, rr, k in ((.86, .86, 150, .34), (.12, .20, 95, .20)):                       # kahve halkası ve parmak lekesi
        d = np.hypot(X-cx*W, (Y-cy*H)*1.04)+(n1-.5)*26; K *= (1-k*np.exp(-((d-rr)/7)**2)*(.4+n1)-k*.22*(d < rr))[..., None]*np.array([.90, .97, 1.], np.float32)**(np.exp(-((d-rr)/9)**2)[..., None])
    soy(np.clip((n2-.70)*18, 0, 1)*np.clip(1-kd/60, 0, 1), kagit)
    M = np.ones((H, W), np.float32); M *= np.clip(kd-3-5*np.clip(n2-.5, 0, 1)*2-7*np.clip(gur(H, W, 26, tohum+5)-.62, 0, 1)*4, 0, 1)
    # köşeler: biri kopuk, ikisi ezilip yuvarlanmış; bir kenardan içeri yırtık
    for i, (cx, cy, a, b) in enumerate(yirtik):
        u = np.abs(X-cx*W)/a+np.abs(Y-cy*H)/b-1+(gur(H, W, 16, tohum+20+i)-.5)*.42+(n2-.5)*.10; soy(np.clip(1-np.abs(u-.035)*22, 0, 1), kagit); soy(np.clip((.15-u)*9, 0, 1)*(n2 > .42), kagit); M *= np.clip(u*60, 0, 1)
    d = cizgi(H, W, np.array((W*1.0, H*.30), np.float32), np.array((W*.80, H*.375), np.float32), 26, tohum+40); t = np.clip((X/W-.835)/.165, 0, 1); g = t*7; soy((np.clip(g+5-np.abs(d), 0, 1)*(t > 0)), kagit); M *= 1-np.clip(g-np.abs(d), 0, 1)*(t > 0)
    return (np.clip(K, 0, 1)*255).astype(np.uint8), (M*255).astype(np.uint8)
def koy(x, y, K, M): h, w = M.shape; A[y:y+h, x:x+w, :3] = K; A[y:y+h, x:x+w, 3] = M
koy(0, 0, *bas(sys.argv[1], 3, [((.412, -.02), (.405, 1.02), 1.), ((-.02, .470), (1.02, .482), .85), ((.80, 1.02), (1.02, .74), .7)], [(0, 1, 175, 130), (1, 0, 62, 50), (0, 0, 34, 30)]))
koy(0, 1024, *bas(sys.argv[2], 8, [((-.02, .478), (1.02, .465), 1.), ((-.02, .22), (.20, -.02), .7)], [(1, 1, 150, 165), (0, 0, 60, 46), (1, 0, 30, 30)]))
def bant(x, y, w, h, s):
    n = gur(h, w, 40, s); Y, X = np.mgrid[0:h, 0:w]; dok = .5+.5*np.sin(X*1.35)*np.sin(Y*1.35); k = np.array([.42, .44, .44], np.float32)[None, None]*(.72+.32*n+.10*dok)[..., None]; k = k*(1-np.clip((gur(h, w, 9, s+1)-.55)*4, 0, 1)[..., None]*.4)
    for i in range(7): xx = int(np.random.default_rng(s+i).random()*w); k[:, max(0, xx-1):xx+2] *= 1.28
    uc = 9*np.abs(((Y*.17+gur(h, w, 60, s+3)*2) % 1)-.5)*2; m = np.clip(np.minimum(X, w-X)-3-uc, 0, 1)*np.clip(np.minimum(Y, h-Y)-1, 0, 1); koy(x, y, (np.clip(k, 0, 1)*255).astype(np.uint8), (m*255).astype(np.uint8))
bant(1530, 40, 470, 170, 1); bant(1530, 260, 420, 170, 5); bant(1530, 480, 380, 160, 9)
# arka yüz: sarı kâğıt
K = np.full((900, 480, 3), (.60, .73, .81), np.float32)*(.86+.2*gur(900, 480, 20, 77))[..., None]; koy(1540, 1080, (np.clip(K, 0, 1)*255).astype(np.uint8), np.full((900, 480), 255, np.uint8))
# saydam yerde renk taşsın (mip kenarı kararmasın)
B = A[..., :3].astype(np.float32); m = (A[..., 3:] > 0).astype(np.float32); b = cv2.GaussianBlur(B*m, (0, 0), 8)/np.maximum(cv2.GaussianBlur(m, (0, 0), 8), 1e-3).reshape(2048, 2048, 1); A[..., :3] = np.where(m > 0, B, np.clip(b, 0, 255)).astype(np.uint8)
cv2.imwrite(sys.argv[3], A)
