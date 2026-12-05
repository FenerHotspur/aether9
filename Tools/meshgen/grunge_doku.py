# Aether-9: T_A9_Asinma (1024², döşenebilir, doğrusal maske). FFT ile süzülmüş gürültü -> kenarlarda dikişsiz.
#  R: fırçalanmış metal çizgileri (U yönünde uzun, V'de ince)   G: parmak izi / leke (düşük frekans + ince halkalar)
#  B: boya kopması gürültüsü (orta frekans fBm)                  A: ince toz zerreleri (seyrek nokta)
import sys, numpy as np
from PIL import Image
N = 1024; rng = np.random.default_rng(1969)
fx = np.fft.fftfreq(N)[None, :] * N; fy = np.fft.fftfreq(N)[:, None] * N
def filt(sx, sy, power=None):
    w = rng.standard_normal((N, N))
    if power is None:
        H = np.exp(-(fx / sx) ** 2 - (fy / sy) ** 2)
    else:
        f = np.sqrt(fx ** 2 + fy ** 2) + 1e-6; H = f ** -power; H[0, 0] = 0
    o = np.real(np.fft.ifft2(np.fft.fft2(w) * H)); o -= o.mean(); return o / (o.std() + 1e-9)
def norm(a, lo=None, hi=None):
    lo = np.percentile(a, 1) if lo is None else lo; hi = np.percentile(a, 99) if hi is None else hi
    return np.clip((a - lo) / (hi - lo), 0, 1)
R = norm(filt(3, 260) * 0.75 + filt(1.5, 70) * 0.35 + filt(6, 500) * 0.25)              # fırça çizgileri
blob = filt(10, 10) * 0.8 + filt(24, 24) * 0.4
y, x = np.mgrid[0:N, 0:N] / N
prints = np.zeros((N, N))
for _ in range(14):                                                                         # parmak izi lekeleri
    cx, cy, s = rng.random(), rng.random(), rng.uniform(0.02, 0.045)
    dx = (x - cx + 0.5) % 1 - 0.5; dy = (y - cy + 0.5) % 1 - 0.5
    rr = np.sqrt(dx ** 2 / 1.4 + dy ** 2)
    prints += np.exp(-(rr / s) ** 4) * (0.5 + 0.5 * np.sin(rr * 2 * np.pi / 0.0032 + rng.random() * 6))
G = norm(norm(blob) * 0.75 + np.clip(prints, 0, 1) * 0.55)
B = norm(filt(None, None, 1.15) * 0.8 + filt(40, 40) * 0.35)                               # kopma
sp = rng.random((N, N)); A = (sp > 0.9965).astype(float)
A = np.clip(np.real(np.fft.ifft2(np.fft.fft2(A) * np.exp(-(fx ** 2 + fy ** 2) / (2 * 160.0 ** 2)))) * 6, 0, 1)
A = np.clip(A * 0.85 + norm(filt(30, 30)) * 0.15, 0, 1)
img = (np.stack([R, G, B, A], -1) * 255 + 0.5).astype(np.uint8)
Image.fromarray(img, "RGBA").save(sys.argv[1])
Image.fromarray(img[:, :, :3], "RGB").resize((512, 512)).save("/tmp/grunge_rgb.png")
print("ok", img.shape)
