# 14. filmde araç konduktan sonra motorlar yeniden yanıyordu: iki memenin altı, sönük oldukları son andaki zeminle örtülür. Asıl dosya değişmez.
# python3 a9_film_alev.py <giriş.mp4> <çıkış.mp4>
import cv2, numpy as np, subprocess, sys
g, c = sys.argv[1:3]; v = cv2.VideoCapture(g); F = []
while True:
    ok, f = v.read()
    if not ok: break
    F.append(f)
T0 = 177; TEMIZ = F[T0 - 1].astype(np.float32)            # 7,4 sn
m = np.zeros((720, 1280), np.float32); [cv2.rectangle(m, a, b, 1., -1) for a, b in (((512, 449), (598, 548)), ((708, 449), (800, 548)))]
m = cv2.GaussianBlur(m, (0, 0), 5); m[:448] = 0; m = m[..., None]
dis = (cv2.dilate((m[..., 0] > .02).astype(np.uint8), np.ones((61, 61))) > 0) & (m[..., 0] < .01); dis[:470] = False
o = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1280x720", "-r", "24", "-i", "-", "-i", g, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "10", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "copy", c], stdin=subprocess.PIPE)
for i, f in enumerate(F):
    if i >= T0:
        x = f.astype(np.float32); k = x[dis].mean(0) / TEMIZ[dis].mean(0); a = min(1., (i - T0 + 1) / 3.); f = (x * (1 - m * a) + np.clip(TEMIZ * k, 0, 255) * m * a).astype(np.uint8)
    o.stdin.write(f.tobytes())
o.stdin.close(); o.wait(); print(len(F))
