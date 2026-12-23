# Ortak kaplama dokuları (2048, döşenir): kırışık folyo ve boyalı panel. Tamamı bu projede üretildi.
#   python3 Tools/a9_kp_doku.py Kaynak_Varliklar/Kaplama
# T_KP_Folyo_N  : DirectX normal, 100 cm.   T_KP_Folyo_M : R pürüz, G kat izi, B bant
# T_KP_Panel_N  : DirectX normal, 240 cm.   T_KP_Panel_M : R pürüz, G ek yeri gölgesi, B aşınma ve kir
import sys, os, numpy as np, cv2
O = sys.argv[1] + '/Dokular'; os.makedirs(O, exist_ok=True); N = 2048; rng = np.random.default_rng(957)
def sar(a, s): p = int(s*3)+2; return cv2.GaussianBlur(np.pad(a, p, mode='wrap'), (0, 0), s)[p:-p, p:-p]
def gurultu(s): a = sar(rng.standard_normal((N, N)).astype(np.float32), s); return a/a.std()
def hucre(sayi):
    """döşenen Voronoi: her piksele en yakın tohumun numarası"""
    P = 256; b = np.ones((N+2*P, N+2*P), np.uint8); t = rng.integers(0, N, (sayi, 2)); et = {}
    for i, (x, y) in enumerate(t):
        for dx in (-N, 0, N):
            for dy in (-N, 0, N):
                X, Y = x+dx+P, y+dy+P
                if 0 <= X < N+2*P and 0 <= Y < N+2*P: b[Y, X] = 0; et[(Y, X)] = i
    _, l = cv2.distanceTransformWithLabels(b, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    m = np.zeros(l.max()+1, np.int32)
    for (Y, X), i in et.items(): m[l[Y, X]] = i
    return m[l][P:-P, P:-P]
def yaz(ad, nx, ny):
    z = np.sqrt(np.maximum(0, 1-np.clip(nx*nx+ny*ny, 0, .95))); a = np.stack([z, ny, nx], -1)*.5+.5   # BGR
    cv2.imwrite(O+'/'+ad+'.png', (np.clip(a, 0, 1)*255+.5).astype(np.uint8))
def maske(ad, r, g, b): cv2.imwrite(O+'/'+ad+'.png', (np.clip(np.stack([b, g, r], -1), 0, 1)*255+.5).astype(np.uint8))
def egim(h, k): return (np.roll(h, 1, 1)-np.roll(h, -1, 1))*k, (np.roll(h, 1, 0)-np.roll(h, -1, 0))*k
# ---- folyo: üç boyda düz yüzeycik. Gerçek yalıtım folyosu yumuşak dalga değil, keskin kırıktır.
nx = np.zeros((N, N), np.float32); ny = nx.copy(); kat = nx.copy()
wx, wy = gurultu(75)*11, gurultu(75)*11; Y, X = np.mgrid[0:N, 0:N].astype(np.float32); X = (X+wx) % N; Y = (Y+wy) % N
for sayi, guc, yum in ((90, .20, 3.), (620, .22, 1.6), (4200, .13, 1.)):
    l = hucre(sayi); l = cv2.remap(np.pad(l, 1, mode='wrap').astype(np.float32), X+1, Y+1, cv2.INTER_NEAREST).astype(np.int32); t = rng.normal(0, guc, (sayi, 2)).astype(np.float32)
    a, b = t[l, 0], t[l, 1]; nx += sar(a, yum); ny += sar(b, yum); kat = np.maximum(kat, sar(((l != np.roll(l, 1, 0)) | (l != np.roll(l, 1, 1))).astype(np.float32), 1.2)*(.4+guc*2))
yy = np.mgrid[0:N, 0:N][0]; bant = (np.abs(yy-N//2) < 50).astype(np.float32); bant = sar(bant, 1.2); nx *= 1-.72*bant; ny *= 1-.72*bant; hx, hy = egim(bant, .5); ny += hy
yaz('T_KP_Folyo_N', nx, ny); maske('T_KP_Folyo_M', .5+.16*gurultu(22)+.10*gurultu(3), np.clip(kat*1.6, 0, 1), bant)
# ---- panel: 240 x 240 cm, düzensiz ama tekrarlanabilir bölünme; ek yeri 6 mm, perçin 9 mm, hafif esneme
h = np.zeros((N, N), np.float32); ek = h.copy(); per = h.copy(); ton = h.copy(); pc = N/240.
kesY = [0, 74, 150, 240]; kesX = {0: (0, 96, 170, 240), 1: (0, 52, 148, 240), 2: (0, 120, 188, 240)}
def cizgi(x0, y0, x1, y1): cv2.rectangle(ek, (int(x0*pc)-2, int(y0*pc)-2), (int(x1*pc)+2, int(y1*pc)+2), 1., -1)
for r in range(3):
    y0, y1 = kesY[r], kesY[r+1]; cizgi(0, y0, 240, y0)
    if r == 0: cizgi(0, 240, 240, 240)
    for x0, x1 in zip(kesX[r], kesX[r][1:]):
        cizgi(x0, y0, x0, y1)
        if x0 == 0: cizgi(240, y0, 240, y1)
        ton[int(y0*pc):int(y1*pc), int(x0*pc):int(x1*pc)] = rng.uniform(-1, 1)
        w, hh = x1-x0, y1-y0; nxr, nyr = max(3, round(w/11)), max(3, round(hh/11))
        for i in range(nxr+1):
            for y in (y0+3.2, y1-3.2): cv2.circle(per, (int((x0+3.2+(w-6.4)*i/nxr)*pc), int(y*pc)), 4, 1., -1, cv2.LINE_AA)
        for i in range(1, nyr):
            for x in (x0+3.2, x1-3.2): cv2.circle(per, (int(x*pc), int((y0+3.2+(hh-6.4)*i/nyr)*pc)), 4, 1., -1, cv2.LINE_AA)
        # sac esnemesi: perçinler arası çok hafif yastık
        xs = np.linspace(0, np.pi, int(x1*pc)-int(x0*pc), dtype=np.float32); ys = np.linspace(0, np.pi, int(y1*pc)-int(y0*pc), dtype=np.float32); h[int(y0*pc):int(y1*pc), int(x0*pc):int(x1*pc)] += np.sqrt(np.clip(np.outer(np.sin(ys), np.sin(xs)), 0, 1))*rng.uniform(.5, 1.2)*5
# bir servis kapağı ve yuvarlak ağız
def cerceve(x, y, w, hh): cv2.rectangle(ek, (int(x*pc), int(y*pc)), (int((x+w)*pc), int((y+hh)*pc)), 1., 4); [cv2.circle(per, (int((x+a)*pc), int((y+b)*pc)), 7, 1., -1, cv2.LINE_AA) for a in (4, w-4) for b in (4, hh-4)]
cerceve(70, 92, 44, 34); cv2.circle(ek, (int(214*pc), int(196*pc)), int(11*pc), 1., 4); [cv2.circle(per, (int((214+8.5*np.cos(a))*pc), int((196+8.5*np.sin(a))*pc)), 4, 1., -1, cv2.LINE_AA) for a in np.arange(6)*np.pi/3]
ek_ = sar(ek, .9); H = h-ek_*3.0+sar(per, .8)*1.5+gurultu(1.1)*.05+gurultu(60)*.7; ax, ay = egim(H, .30)
yaz('T_KP_Panel_N', np.clip(ax, -.8, .8), np.clip(ay, -.8, .8))
# kir: ek yerlerinden aşağı akan ince iz + kenar aşınması
ak = ek+per*.7; iz = np.zeros_like(ak); s = ak.copy()
for i in range(7): s = np.maximum(s*.55, np.roll(s, 2**i, 0)*.86*(1 if i < 6 else .5)); iz = np.maximum(iz, s*(.5**(i*.35)))
iz = sar(iz.astype(np.float32), 1.5)*np.clip(.45+.45*gurultu(9)+.25*gurultu(2.5), 0, 1); kenar = sar(ek, 5)*np.clip(gurultu(4)-.6, 0, 1)
maske('T_KP_Panel_M', .5+.09*ton+.07*gurultu(30)+.05*gurultu(2)+.18*np.clip(iz, 0, 1), 1-np.clip(ek_*.9+sar(ek+per*.5, 6)*.30, 0, 1), np.clip(iz*.8+kenar*1.2+.10*np.clip(gurultu(70), 0, 2), 0, 1))
print('tamam')
# ---- giysi kumaşı: 60 cm. İnce dokuma, dikiş hatları, eklem çevresinde yatay kırışık
X = np.mgrid[0:N, 0:N][1].astype(np.float32); Y = np.mgrid[0:N, 0:N][0].astype(np.float32); f = 2*np.pi/N
dok = np.sin(X*f*340)*np.sin(Y*f*340); wv = gurultu(26)*18
kir = np.zeros((N, N), np.float32)
for a, g in ((9, 1.), (17, .6), (31, .35)): kir += g*np.sin((Y+wv*1.6+gurultu(60)*14)*f*a+gurultu(90)*1.4)*np.clip(.5+.5*gurultu(110), 0, 1.4)
dik = np.zeros((N, N), np.float32)
for y in (300, 1330): dik[y-3:y+3, :] = 1; dik[y+26:y+29, ::1] = (np.sin(X[y+26:y+29]*f*150) > -.3)
for x in (512, 1536): dik[:, x-3:x+3] = 1; dik[:, x+26:x+29] = (np.sin(Y[:, x+26:x+29]*f*150) > -.3)
H = kir*3.2+dok*.22-sar(dik, 1.)*2.4+gurultu(5)*.25; ax, ay = egim(H, .34); yaz('T_KP_Kumas_N', np.clip(ax, -.75, .75), np.clip(ay, -.75, .75))
maske('T_KP_Kumas_M', .5+.05*gurultu(40)+.04*dok, 1-np.clip(sar(dik, 1.6)*.55+np.clip(-sar(kir, 3)*.10, 0, .3), 0, 1), np.clip(.12+.18*gurultu(50)+.25*sar(dik, 5), 0, 1))
print('kumaş')
