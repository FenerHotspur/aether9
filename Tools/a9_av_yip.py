# Gövde yıpranması: 2048, 4 m döşeme, T_AV_Kaplama_* ile AYNI yerleşim (panel çizgileri T_AV_Kaplama_M'den okunur, kopmalar ve akıntılar oradan başlar).
# R boya kopması (eşiklenir), G çizik, B çelik cıvatadan aşağı inen kahverengi akıntı. v aşağı (kuyruğa) artar.
#   python3 Tools/a9_av_yip.py Kaynak_Varliklar/Vehicles/Dokular
import sys, os, numpy as np, cv2
D = sys.argv[1]; N = 2048; r = np.random.default_rng(77)
M = cv2.resize(cv2.imread(D+'/T_AV_Kaplama_M.png'), (N, N), interpolation=cv2.INTER_AREA).astype(np.float32)/255
cizgi = np.clip((np.median(M[..., 1])-M[..., 1])*4, 0, 1)
f = np.fft.fftfreq(N)*N; kx, ky = np.meshgrid(f, f)
def gur(us, ax=1., ay=1.):
    k = np.hypot(kx*ax, ky*ay); k[0, 0] = 1; g = np.fft.ifft2(np.fft.fft2(r.normal(size=(N, N)))*np.where(k < 1, 0, k**-us)).real; return ((g-g.mean())/g.std()).astype(np.float32)
def sar(a, s): b = 64; return cv2.GaussianBlur(cv2.copyMakeBorder(a, b, b, b, b, cv2.BORDER_WRAP), (0, 0), s)[b:-b, b:-b]
yakin = np.clip(sar(cizgi, 9)*5, 0, 1); n1 = gur(1.55); n2 = gur(1.0)
R = np.clip(.5+.17*(n1*.75+n2*.35)+.26*yakin-.13, 0, 1)
G = np.zeros((N, N), np.float32)
for i in range(620):      # çoğu kısa ve gövde boyunca, birkaçı uzun
    L = r.exponential(70)+12 if i > 40 else r.uniform(300, 900); a = r.normal(1.57, .5) if r.random() < .6 else r.uniform(0, 3.14); x, y = r.random(2)*N; e = r.normal(0, .0009)
    t = np.linspace(-L/2, L/2, max(int(L/5), 3)); X = x+np.cos(a)*t-np.sin(a)*e*t*t; Y = y+np.sin(a)*t+np.cos(a)*e*t*t; g = float(r.uniform(.25, 1))
    for ox in (-N, 0, N):
        for oy in (-N, 0, N):
            P = np.stack([X+ox, Y+oy], 1)
            if P[:, 0].max() < 0 or P[:, 0].min() > N or P[:, 1].max() < 0 or P[:, 1].min() > N: continue
            cv2.polylines(G, [(P*16).astype(np.int32).reshape(-1, 1, 2)], False, g, 2 if r.random() < .12 else 1, cv2.LINE_AA, 4)
G *= np.clip(.55+.6*gur(1.3), 0, 1)
B = np.zeros((N, N), np.float32); ys, xs = np.nonzero(cizgi > .5); s = r.choice(len(ys), 150)
for i in s:
    L = int(min(r.exponential(230)+40, 1100)); w = r.uniform(2.5, 9); g = r.uniform(.3, 1); t = np.arange(L); m = np.cumsum(r.normal(0, .12, L)); W = int(w*3+8); q = np.arange(-W, W+1)
    A = g*np.exp(-t/(L*.42))[:, None]*np.exp(-((q[None]-m[:, None])/(w*(1-.55*t/L))[:, None])**2)*np.clip(1-(t/L)**4, 0, 1)[:, None]
    I = np.ix_((ys[i]+t) % N, (xs[i]+q) % N); B[I] = np.maximum(B[I], A)
B = np.clip(B*(.75+.35*gur(1.0, .25, 1.))+.10*yakin*np.clip(n1, 0, 1), 0, 1)
cv2.imwrite(D+'/T_AV_Yipranma.png', (np.dstack([B, np.clip(G, 0, 1), R])*255+.5).astype(np.uint8)); print('kop > .62: %.3f' % (R > .62).mean(), 'ciz %.3f akinti %.3f' % (G.mean(), B.mean()))
if len(sys.argv) > 2:
    c = np.array([.72, .75, .76])[None, None]*np.ones((N, N, 1)); c *= (1-(1-M[..., 1:2])*.8); k = np.clip((R-.60)/.05, 0, 1)[..., None]
    c = c*(1-B[..., None]*.8)+c*np.array([.17, .30, .50])*B[..., None]*.8; k2 = np.maximum(k, G[..., None]*.5); c = c*(1-k2)+.36*k2; cv2.imwrite(sys.argv[2], cv2.resize((np.clip(c, 0, 1)**.4545*255).astype(np.uint8), (1000, 1000), interpolation=cv2.INTER_AREA))
