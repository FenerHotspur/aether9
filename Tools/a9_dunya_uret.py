# Dünya dokuları (gerçek NASA verisi) -> Kaynak_Varliklar/Dunya/T_A9_Dunya_{Yuzey,Maske}.jpg
#   bmng_200407_21600.jpg    : Blue Marble Next Generation, Temmuz 2004, topografya + batimetri (NASA Earth Observatory, Reto Stöckli)
#   blackmarble_2016_3km.jpg : Black Marble 2016 gri (NASA Earth Observatory, Joshua Stevens / Miguel Román)
#   cloud_2048.jpg           : Blue Marble: Clouds 2002 (NASA GSFC, MODIS). 8192'lik asıl dosya NASA sunucusunda artık açılmıyor (404/yönlendirme).
# Yuzey (sRGB)  : bulutsuz yüzey 8192x4096
# Maske (doğrusal): R şehir ışığı (1969 için kısılmış, yalnız büyük merkezler), G bulut, B okyanus
import os, sys
import numpy as np, cv2
D, OUT = sys.argv[1:3]
W, H = 8192, 4096
s = cv2.resize(cv2.imread(os.path.join(D, "bmng_200407_21600.jpg")), (W, H), interpolation=cv2.INTER_AREA)
f = s.astype(np.float32) / 255; b, g, r = f[..., 0], f[..., 1], f[..., 2]
# okyanus: mavi baskın ve koyu; kutup buzu ve kara dışarıda
sea = np.clip((b - np.maximum(r, g * 0.93)) * 14, 0, 1) * np.clip((0.62 - r) * 8, 0, 1)
sea = cv2.GaussianBlur(cv2.morphologyEx((sea * 255).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3))), (0, 0), 0.8)
# batimetri kabartısı uzaydan görünmez: açık denizi sakinleştir (kıyı sığlıkları kalır)
sm = cv2.GaussianBlur(cv2.resize(s, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 5); sm = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
k = (sea.astype(np.float32) / 255 * 0.75)[..., None] * np.clip((0.40 - b) * 6, 0, 1)[..., None]
f = f * (1 - k) + (sm * 0.55 + np.array([0.20, 0.10, 0.035], np.float32) * 0.45) * k
cv2.imwrite(os.path.join(OUT, "T_A9_Dunya_Yuzey.jpg"), (np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
n = cv2.imread(os.path.join(D, "blackmarble_2016_3km.jpg"), 0); n = cv2.resize(n, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
bg = float(np.median(n)); n = np.clip((n - bg - 0.16) / (1 - bg - 0.16), 0, 1) ** 1.6
c = cv2.resize(cv2.imread(os.path.join(D, "cloud_2048.jpg"), 0), (W, H), interpolation=cv2.INTER_CUBIC)
cv2.imwrite(os.path.join(OUT, "T_A9_Dunya_Maske.jpg"), np.dstack([sea, c, (n * 255 + 0.5).astype(np.uint8)]), [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
print("bulut ort", c.mean() / 255, "deniz", sea.mean() / 255, "isik", n.mean())
