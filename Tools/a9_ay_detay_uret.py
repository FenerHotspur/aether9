# Ay küresinin yakın ayrıntısı: döşenebilir 2048 krater alanı. R,G = eğim (dh/dx, dh/dy; 0,5 = düz, tam ölçek ±0,6), B = parlaklık (0,5 = değişmez).
# Krater boyları gerçek yüzeydeki gibi: N(>D) ~ D^-2 (denge dağılımı); tazeler derin ve keskin (derinlik/çap ~0,2), eskiler sığ ve yumuşak.
#   python3 Tools/a9_ay_detay_uret.py Kaynak_Varliklar/09_Yorunge/T_A9_Ay_Egim.png
import sys, numpy as np, cv2
N = 2048; r = np.random.default_rng(1969)
H = np.zeros((N, N), np.float32); A = np.zeros((N, N), np.float32)
f = np.fft.fftfreq(N)*N; k = np.hypot(*np.meshgrid(f, f)); k[0, 0] = 1
g = np.fft.ifft2(np.fft.fft2(r.normal(size=(N, N)))*k**-1.9).real; g = (g-g.mean())/g.std(); H += (g*2.6).astype(np.float32)      # yumuşak tepeler (piksel)
L = []; Dmin, Dmax = 7., 330.
n = 5200; u = r.random(n); D = (Dmin**-2-u*(Dmin**-2-Dmax**-2))**-.5; D = np.sort(D)[::-1]
for d in D:
    yas = r.random()**.34                      # 0 taze, 1 eski
    if d < 40: yas = max(yas, .5)
    R = d/2; der = d*(.19*(1-yas)**1.6+.018); ker = der*.23; w = int(R*2.6)+2; cx, cy = r.random(2)*N; ix, iy = int(cx), int(cy)
    q = np.arange(-w, w+1); X, Y = np.meshgrid(q-(cx-ix), q-(cy-iy)); a = r.random()*6.283; e = 1+.10*r.random(); X2 = (X*np.cos(a)+Y*np.sin(a))*e; Y2 = -X*np.sin(a)+Y*np.cos(a)
    th = np.arctan2(Y2, X2); t = np.hypot(X2, Y2)/R*(1+.022*np.sin(th*2+a*7)+.012*np.sin(th*5+a*3)); t = np.sqrt(t*t+.0004); ke = .06+.22*yas
    ic = -der+(der+ker*1.9)*np.clip(t, 0, 1.6)**2.1; dis = ker*1.25*np.exp(-np.maximum(t-1, -.6)*2.6)*np.clip((2.6-t)/1.2, 0, 1)
    q_ = max(ker*(.22+.9*yas), 1e-3); h = -q_*np.logaddexp(-ic/q_, -dis/q_)     # iki yüzeyin yumuşak en küçüğü: sırt yuvarlak
    iyx = np.ix_((iy+q) % N, (ix+q) % N)
    ez = np.clip((1.02-t)/.15, 0, 1)*(1-yas*.75)     # taze krater altındaki eskiyi siler
    H[iyx] = H[iyx]*(1-ez*.8)+h
    if yas < .22: A[iyx] += (np.exp(-np.maximum(t-.6, 0)*1.5)*(.55+.45*np.clip(np.sin(th*11+a*9)*.6+.6, 0, 1))*(1-yas/.22)*.5).astype(np.float32)
H = cv2.copyMakeBorder(H, 16, 16, 16, 16, cv2.BORDER_WRAP); H = cv2.GaussianBlur(H, (0, 0), 1.1)[16:-16, 16:-16]
gx = (np.roll(H, -1, 1)-np.roll(H, 1, 1))*.5; gy = (np.roll(H, -1, 0)-np.roll(H, 1, 0))*.5
print('egim rms %.3f  %%99 %.3f' % (np.hypot(gx, gy).std(), np.percentile(np.hypot(gx, gy), 99)))
ton = np.fft.ifft2(np.fft.fft2(r.normal(size=(N, N)))*k**-1.2).real; ton /= ton.std()
B = np.clip(.5+.055*ton+.16*np.clip(A, 0, 1.6), 0, 1)
R_ = np.clip(gx/1.2+.5, 0, 1); G_ = np.clip(gy/1.2+.5, 0, 1)
cv2.imwrite(sys.argv[1], (np.dstack([B, G_, R_])*255+.5).astype(np.uint8))
if len(sys.argv) > 2:
    s = np.array([-.75, -.35, .56]); s /= np.linalg.norm(s); n_ = np.dstack([-gx, -gy, np.ones_like(gx)]); n_ /= np.linalg.norm(n_, axis=2, keepdims=True); cv2.imwrite(sys.argv[2], np.clip((n_@s)*(.6+.8*B)*210, 0, 255).astype(np.uint8))
