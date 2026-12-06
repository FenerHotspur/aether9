# Procedural lunar textures for the Aether-9 orbital sphere (no third-party imagery).
# Cikti: calisma klasorune T_A9_Ay_{Albedo,Normal,Detay}.png  ->  Kaynak_Varliklar/09_Yorunge/ altina kopyalanir. Gerekir: numpy, Pillow.
import os
import numpy as np
from PIL import Image
rng = np.random.default_rng(1969)
W, H = 2048, 1024
lon = (np.arange(W) + 0.5) / W * 2 * np.pi
lat = np.pi / 2 - (np.arange(H) + 0.5) / H * np.pi
LON, LAT = np.meshgrid(lon, lat)
X = np.cos(LAT) * np.cos(LON); Y = np.cos(LAT) * np.sin(LON); Z = np.sin(LAT)

def sph_noise(octaves, seed, base=2.0, pers=0.5):
    r = np.random.default_rng(seed); out = np.zeros((H, W), np.float32); amp = 1.0; f = base; tot = 0
    for _ in range(octaves):
        acc = np.zeros((H, W), np.float32)
        for _ in range(6):
            d = r.normal(size=3); d /= np.linalg.norm(d); ph = r.uniform(0, 6.28)
            d2 = r.normal(size=3); d2 /= np.linalg.norm(d2)
            acc += np.sin(f * (X * d[0] + Y * d[1] + Z * d[2]) + ph + 1.7 * np.sin(f * 0.6 * (X * d2[0] + Y * d2[1] + Z * d2[2])))
        out += amp * acc / 6; tot += amp; amp *= pers; f *= 2.03
    return out / tot

height = np.zeros((H, W), np.float32)
alb = np.full((H, W), 0.0, np.float32)
# maria: low-frequency dark basins
m = sph_noise(4, 11, base=1.6, pers=0.55)
maria = np.clip((m - 0.16) * 5.0, 0, 1) ** 1.2
high = sph_noise(6, 23, base=5.0, pers=0.6)
fine = sph_noise(5, 37, base=40.0, pers=0.65)
alb = 0.60 + 0.07 * high + 0.05 * fine
alb = alb * (1 - 0.58 * maria)
height += -0.25 * maria + 0.20 * high + 0.05 * fine

def crater(clon, clat, rad, depth, ray=0.0):
    # angular radius rad (radians). Work in a lat/lon window.
    dl = rad * 2.6
    r0 = int(max(0, (np.pi / 2 - (clat + dl)) / np.pi * H)); r1 = int(min(H, (np.pi / 2 - (clat - dl)) / np.pi * H) + 1)
    if r1 <= r0: return
    coslat = max(np.cos(clat), 0.05); dlon = min(dl / coslat, np.pi)
    c0 = int((clon - dlon) / (2 * np.pi) * W); c1 = int((clon + dlon) / (2 * np.pi) * W) + 1
    cols = np.arange(c0, c1) % W
    la = LAT[r0:r1][:, cols]; lo = LON[r0:r1][:, cols]
    cx, cy, cz = np.cos(clat) * np.cos(clon), np.cos(clat) * np.sin(clon), np.sin(clat)
    dot = np.clip(np.cos(la) * np.cos(lo) * cx + np.cos(la) * np.sin(lo) * cy + np.sin(la) * cz, -1, 1)
    d = np.arccos(dot) / rad
    bowl = np.where(d < 1, (d * d - 1) * depth, 0)
    rim = depth * 0.45 * np.exp(-((d - 1.0) / 0.22) ** 2)
    ej = depth * 0.10 * np.exp(-np.clip(d - 1, 0, None) / 0.6) * (d >= 1)
    hh = bowl + rim + ej
    blk = height[r0:r1]; blk[:, cols] += hh.astype(np.float32)
    a = np.where(d < 0.9, -0.012, 0) + 0.018 * np.exp(-((d - 1.0) / 0.2) ** 2)
    if ray > 0:
        ang = np.arctan2(la - clat, (lo - clon + np.pi) % (2 * np.pi) - np.pi)
        rays = (0.5 + 0.5 * np.sin(ang * rng.integers(9, 15) + rng.uniform(0, 6))) ** 3
        a = a + ray * rays * np.exp(-np.clip(d - 1, 0, None) / 0.9) * (d >= 1) * (d < 2.5)
    ab = alb[r0:r1]; ab[:, cols] += a.astype(np.float32)

N = 9000
for i in range(N):
    u = rng.uniform(); rad = np.radians(0.12 + 6.5 * (1 - u) ** 16 + 0.9 * (1 - u) ** 4)   # many small, few large
    clat = np.arcsin(rng.uniform(-1, 1)); clon = rng.uniform(0, 2 * np.pi)
    depth = 0.10 + 0.25 * min(rad / np.radians(2.0), 1.0)
    mi = maria[min(int((np.pi/2-clat)/np.pi*H),H-1), min(int(clon/(2*np.pi)*W),W-1)]
    if mi > 0.5 and rng.uniform() < 0.75: continue
    crater(clon, clat, rad, depth * rng.uniform(0.6, 1.1), ray=(0.16 if rng.uniform() < 0.012 and rad < np.radians(1.5) else 0.0))

alb = np.clip(alb, 0.05, 1.0)
# normal map from height (equirect; account for cos(lat) in x)
hx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / np.clip(np.cos(LAT), 0.08, 1)
hy = np.zeros_like(height); hy[1:-1] = height[2:] - height[:-2]
S = 4.5
nx = -hx * S; ny = -hy * S; nz = np.ones_like(nx)   # +Y up in texture space (rows go down -> lat decreasing)
l = np.sqrt(nx * nx + ny * ny + nz * nz); nx /= l; ny /= l; nz /= l
nrm = np.stack([(nx * 0.5 + 0.5), (ny * 0.5 + 0.5), (nz * 0.5 + 0.5)], -1)
Image.fromarray((np.clip(nrm, 0, 1) * 255).astype(np.uint8)).save("T_A9_Ay_Normal.png")
# slightly warm grey regolith
g = alb ** 1.1
rgb = np.stack([g * 1.00, g * 0.985, g * 0.955], -1)
Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).save("T_A9_Ay_Albedo.png")

# tileable 512 detail (mean 0.5, dusuk genlik): seyrek kucuk kraterler + genis bantli gurultu (dosemede duzenli desen olusmasin)
D = 512; yy, xx = np.mgrid[0:D, 0:D].astype(np.float32); det = np.zeros((D, D), np.float32)
r2 = np.random.default_rng(57)
for i in range(160):
    cx, cy = r2.uniform(0, D, 2); rr = 1.5 + 34 * (1 - r2.uniform()) ** 5
    dx = (xx - cx + D / 2) % D - D / 2; dy = (yy - cy + D / 2) % D - D / 2
    d = np.sqrt(dx * dx + dy * dy) / rr
    det += (np.where(d < 1, (d * d - 1) * 0.5, 0) + 0.35 * np.exp(-((d - 1) / 0.25) ** 2) * (1 + 0.6 * (-dx / (rr * d + 1e-3)))) * r2.uniform(0.3, 1.0)
n = np.zeros((D, D), np.float32)
for k in range(60):
    fx, fy = r2.integers(-24, 25, 2)
    if fx == 0 and fy == 0: continue
    n += np.cos(2 * np.pi * (fx * xx + fy * yy) / D + r2.uniform(0, 6.28)) / (1 + np.hypot(fx, fy)) ** 0.8
det = (det - det.mean()) / det.std() * 0.6 + (n - n.mean()) / n.std() * 0.8
det = np.clip(0.5 + 0.055 * det, 0, 1)
Image.fromarray((det * 255).astype(np.uint8)).save("T_A9_Ay_Detay.png")
print("ok", alb.mean(), det.mean())
