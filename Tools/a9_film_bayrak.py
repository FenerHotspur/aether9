# 12. filmdeki ülke bayrağını siler (oyunda gerçek devlet işareti yoktur). Asıl dosya değişmez. Bayrağın yeri anahtar karelerden, çevredeki boyayla doldurulur.
import cv2, numpy as np, subprocess, sys
g, c = sys.argv[1:3]; v = cv2.VideoCapture(g); F = []
while True:
    ok, f = v.read()
    if not ok: break
    F.append(f)
N = np.arange(len(F)); an = (0, 48, 96, 144, 192, 239); KU = [np.interp(N, an, q) for q in ((413, 399, 386, 367, 348, 329), (252, 247, 240, 235, 226, 219), (50, 53, 57, 61, 66, 71), (16, 17, 19, 20, 22, 24))]      # elle ölçülen anahtar kareler: x, y, en, boy
o = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1280x720", "-r", "24", "-i", "-", "-i", g, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "10", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "copy", c], stdin=subprocess.PIPE); rg = np.random.default_rng(3); gr = rg.normal(0, 1.6, (720, 1280, 1))
for f, X, Y, W, H in zip(F, *KU):
    a, b, w, h = int(round(X)) - 4, int(round(Y)) - 4, int(round(W)) + 9, int(round(H)) + 9; m = np.zeros((720, 1280), np.uint8); cv2.rectangle(m, (a, b), (a + w, b + h), 255, -1); q = cv2.inpaint(f[b - 40:b + h + 40, a - 40:a + w + 40], m[b - 40:b + h + 40, a - 40:a + w + 40], 5, cv2.INPAINT_TELEA); z = f.copy(); z[b - 40:b + h + 40, a - 40:a + w + 40] = q
    s = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None] / 255.; o.stdin.write((f * (1 - s) + (z + gr) * s).clip(0, 255).astype(np.uint8).tobytes())
o.stdin.close(); o.wait()
