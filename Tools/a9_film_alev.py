# 14. film: sahibin 25 Aralık 10:58 tarihli düzeltilmiş videosu 20 saniyedir; ilk 10 saniyenin sonunda ve devamının başında motorlar hâlâ yeniden yanar.
# Motorların sönük olduğu iki bölüm birleştirilir: 0-7,4 sn (konuş) ve 14,4 sn sonrası (toz inmiş, motorlar soğuk). Görüntüye bir şey boyanmaz. Asıl dosya değişmez.
# python3 a9_film_alev.py <giriş.mp4> <çıkış.mp4>
import cv2, numpy as np, subprocess, sys
g, c = sys.argv[1:3]; v = cv2.VideoCapture(g); F = []
while True:
    ok, f = v.read()
    if not ok: break
    F.append(f)
A, B, G, N = 153, 346, 24, 240                 # geçişin ilk karesi, ikinci bölümün ilk karesi, geçiş boyu, toplam
O = F[:A]                                      # zaman geçişi: bir saniyelik yumuşak karışma
for i in range(A, N):
    a = np.clip((i - A + 1) / G, 0, 1); a = a * a * (3 - 2 * a); b = F[B + i - A]; O.append(cv2.addWeighted(F[min(i, A + G)], 1 - a, b, a, 0) if a < 1 else b)
ta, tb, tg = A / 24, B / 24, G / 24
o = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1280x720", "-r", "24", "-i", "-", "-i", g, "-filter_complex", "[1:a]atrim=0:%f,asetpts=PTS-STARTPTS[a];[1:a]atrim=%f,asetpts=PTS-STARTPTS[b];[a][b]acrossfade=d=%f[c]" % (ta + tg, tb, tg), "-map", "0:v", "-map", "[c]", "-t", "10", "-c:v", "libx264", "-crf", "10", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", c], stdin=subprocess.PIPE)
for f in O: o.stdin.write(f.tobytes())
o.stdin.close(); o.wait(); print(len(O))
