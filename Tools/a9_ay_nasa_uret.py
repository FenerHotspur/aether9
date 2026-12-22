# Gerçek Ay dokuları: NASA SVS "CGI Moon Kit" (https://svs.gsfc.nasa.gov/4720) -> yörünge küresi dokuları.
#   Girdi : Kaynak_Varliklar/09_Yorunge/NASA/lroc_color_16bit_srgb_8k.tif (LROC renk), LDEM_16.IMG (PDS LOLA GDR, http://imbrium.mit.edu/DATA/LOLA_GDR/CYLINDRICAL/IMG/)
#   Çıktı : T_A9_Ay_Albedo.jpg (8192x4096), T_A9_Ay_Normal.png (4096x2048) aynı adlarla -> a9_o1_ay_kur.py ile içe aktarılır.
# Kaynak: NASA's Scientific Visualization Studio; veri LRO / LROC (ASU) ve LOLA. Kaynak TIFF'ler depoya konmaz (büyük).
import os, sys
import numpy as np, cv2
D = sys.argv[1]; OUT = sys.argv[2]
col = cv2.imread(os.path.join(D, "lroc_color_16bit_srgb_8k.tif"), cv2.IMREAD_UNCHANGED)
h = np.fromfile(os.path.join(D, "LDEM_16.IMG"), "<i2").reshape(2880, 5760)
h = np.roll(h, 2880, 1)      # LDEM 0..360 derece; renk haritasının ortası 0 derece
print(col.shape, col.dtype, h.shape, h.dtype, h.min(), h.max())
W, H = 8192, 4096
c = cv2.resize(col, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 65535.0
# Eski malzeme parlaklığıyla aynı ortalama (poz ayarı korunur)
m = float(c.mean()); hedef = float(sys.argv[3]) if len(sys.argv) > 3 else 0.50
c = np.clip(c * (hedef / m), 0, 1)
c = c * 0.6 + c.mean(2, keepdims=True) * 0.4      # renk oranı abartılı veride hafif kısılır (göz nötr griye yakın görür)
cv2.imwrite(os.path.join(OUT, "T_A9_Ay_Albedo.jpg"), (c * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
W, H = 4096, 2048
# LOLA: yarım metre birim. Eğim gerçek yarıçapa göre; abartı katsayısı görünürlük için (aşağıda kayıtlı).
z = cv2.resize(h.astype(np.float32) * 0.5, (W, H), interpolation=cv2.INTER_CUBIC)
R = 1737400.0; ABARTI = 2.2
z = cv2.GaussianBlur(z, (0, 0), 0.8, borderType=cv2.BORDER_REFLECT)
zx = np.concatenate([z[:, -1:], z, z[:, :1]], 1)
lat = (np.pi / 2 - (np.arange(H) + 0.5) / H * np.pi).astype(np.float32)[:, None]
dx = 2 * np.pi * R / W * np.maximum(np.cos(lat), 0.05); dy = np.pi * R / H
gx = (zx[:, 2:] - zx[:, :-2]) / (2 * dx) * ABARTI
gy = np.gradient(z, axis=0) / dy * ABARTI
n = np.sqrt(gx * gx + gy * gy + 1)
nx, ny, nz = -gx / n, -gy / n, 1 / n     # UE (DirectX): yeşil aşağı
img = np.dstack([nz, ny, nx]) * 0.5 + 0.5  # BGR
cv2.imwrite(os.path.join(OUT, "T_A9_Ay_Normal.png"), (img * 255 + 0.5).astype(np.uint8))
print("tamam", m)
