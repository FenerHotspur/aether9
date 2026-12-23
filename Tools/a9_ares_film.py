# PROJECT ARES GATE, ilk bakış: sahibinin Gemini çekimlerinden kısa film. Kaynak: Kaynak_Varliklar/Filmler/Asil (değişmez), metin: Documentation/ARES_GATE_FILM_BIBLE.md
#   Ses: anlatıcı Kokoro (Apache-2.0), müzik burada sentezlenir. Çekimlerin kendi sesi kullanılmaz: boşlukta ses yoktur.
#   İlk saniyelerde "oynanış değildir" yazar. Kullanım: python a9_ares_film.py <kokoro.onnx> <voices.bin>
import os, sys
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "a9_film_uret.py"), encoding="utf-8").read(); _s = _s[:_s.index('if __name__ == "__main__"')]
_s = _s.replace("SN = 10.0", "SN = 50.0").replace("* zf(-.5, 10.6, 1.5, 1.5), k, 0, .1)", "* zf(-.5, SN - .4, 3, 3), k, 0, .1)").replace("rg = np.random.default_rng(abs(hash(tur)) % 1000 if False else sum(map(ord, tur)))", "rg = np.random.default_rng(210)").replace("    G[tur]();", "    tur(alt, yay, can);")
exec(compile(_s, "a9_film_uret", "exec"))
from PIL import Image, ImageDraw, ImageFont
A = lambda k: os.path.join(K, "Asil", "gemini_ares_%s.mp4" % k)
# (dosya, baş, son, önceki plana geçiş sn; 0 = kesme)
P_ = [("us", 0, 12.4, 0), ("delme", 0, 9.96, 0), ("tersane", 0, 10.3, 0), ("tersane", 12.3, 19.9, .8), ("us", 14.6, 19.9, 0)]
SOZ = [(3.2, "We came here to leave footprints.", .80), (8.4, "Then we stayed.", .78), (13.7, "And in a place the Sun has never touched,", .82), (16.75, "we found water.", .78), (18.9, "Water to drink. Water to breathe. Water to burn.", .84), (25.2, "Piece by piece, we built a ship", .80), (27.75, "that will never touch the ground.", .80), (40.3, "The Moon was never the end of the road.", .80), (45.7, "It is where the road begins.", .76)]
v = np.zeros((L, 2)); duck = np.ones(L); Z = []
for t0, metin, hiz in SOZ:
    s = anlatici(soyle(metin, hiz)); son = t0 + len(s) / SR; Z.append((t0, round(son, 2), metin)); a = int(t0 * SR); n = min(len(s), L - a); st = np.stack([s, s], 1); v[a:a+n] += st[:n]; w = rev(st, IR, .05); n = min(len(w), L - a); v[a:a+n] += w[:n]
    duck *= 1 - .40 * np.clip((T - t0 + .3) / .3, 0, 1) * np.clip((son + .5 - T) / .5, 0, 1)
print(Z)
for x, y in zip(Z, Z[1:]): assert x[1] <= y[0] - .05, (x, y)
def beste(alt, yay, can):   # re minör: boşluk, su, tersane, dönüş
    alt(36.71, .06); yay((73.4, 110), 1, 13, 340, .045, 4, 2.5); can(293.7, 3.0, .022); can(440, 8.3, .020)
    yay((61.7, 92.5, 146.8), 12.2, 23.4, 380, .050, 3, 3); can(554.4, 17.9, .018); can(740, 22.2, .014)
    yay((73.4, 110, 146.8, 174.6), 22.2, 33, 620, .068, 3.5, 3); yay((58.3, 116.5, 174.6, 233.1, 293.7), 29.8, 40.6, 1000, .090, 4, 2.5); can(587.3, 30.2, .016)
    yay((55, 110, 164.8, 220), 39.2, 45.6, 640, .060, 2, 2.5); yay((73.4, 146.8, 220, 293.7), 44.4, 49.4, 900, .070, 1.6, 3); can(293.7, 45.2, .024); can(587.3, 47.9, .014)
mz = muzik(beste) * duck[:, None]; mix = .126 * v + mz; g = int(.3 * SR); mix[:g] *= np.linspace(0, 1, g)[:, None]; g = int(1.5 * SR); mix[-g:] *= np.linspace(1, 0, g)[:, None]
wav = os.path.join(K, "Ses", "A9_Film_10_Karisim.wav"); sf.write(wav, np.tanh(mix * 1.25) / 1.25, SR, subtype="PCM_16")
F_ = lambda ad, b: ImageFont.truetype(os.path.join(P, "Content", "Slate", "Fonts", ad), b)
import glob
def yaz(d, x, y, m, ft, ara, renk, orta=False):
    W = [ft.getlength(q) for q in m]; x -= (sum(W) + ara * (len(m) - 1)) / 2 if orta else 0
    for q, w in zip(m, W): d.text((x, y), q, font=ft, fill=renk, anchor="ls"); x += w + ara
et = Image.new("RGBA", (1280, 720)); d = ImageDraw.Draw(et); ft = F_("Archivo-Medium.ttf", 19)
yaz(d, 65, 65, "CONCEPT FILM. NOT GAMEPLAY.", ft, 2.2, (0, 0, 0, 160)); yaz(d, 64, 64, "CONCEPT FILM. NOT GAMEPLAY.", ft, 2.2, (238, 231, 214, 235)); et.save("/tmp/ag/et.png")
kt = Image.new("RGB", (1280, 720), (0, 0, 0)); d = ImageDraw.Draw(kt); yaz(d, 640, 352, "PROJECT ARES GATE", F_("Archivo-Medium.ttf", 52), 11, (238, 231, 214), True); yaz(d, 640, 398, "THE FUTURE AETHER9 IS WORKING TOWARD", F_("Archivo-Medium.ttf", 18), 3.4, (190, 184, 168), True); kt.save("/tmp/ag/kt.png")
gir = []; fc = []
for i, (k, a, b, _) in enumerate(P_): gir += ["-ss", str(a), "-t", str(b - a), "-i", A(k)]; fc.append("[%d:v]fps=24,setsar=1,settb=1/24,setpts=PTS-STARTPTS,format=yuv420p[p%d]" % (i, i))
n = len(P_); gir += ["-i", os.path.join(K, "A9_Marka_1280x720.png"), "-loop", "1", "-t", "7", "-i", "/tmp/ag/et.png", "-loop", "1", "-framerate", "24", "-t", "7", "-i", "/tmp/ag/kt.png", "-i", wav]
fc += ["[p0][p1][p2]concat=n=3:v=1[c0]", "[c0]fps=24,setsar=1,settb=1/24[c1]", "[c1][p3]xfade=transition=fade:duration=0.8:offset=%.3f[c2]" % (12.4 + 9.96 + 10.3 - .85), "[c2]fps=24,setsar=1,settb=1/24[c3]", "[c3][p4]concat=n=2:v=1[c4]", "[c4][%d:v]overlay=0:0:format=auto[c5]" % n,
       "[%d:v]format=rgba,fade=in:st=0.6:d=0.6:alpha=1,fade=out:st=5.4:d=0.8:alpha=1[e]" % (n + 1), "[c5][e]overlay=0:0:eof_action=pass,format=yuv420p,fade=in:st=0:d=1.2,fade=out:st=43.6:d=1.1,fps=24,setsar=1,settb=1/24[c6]",
       "[%d:v]format=yuv420p,fade=in:st=0.3:d=1.0,fade=out:st=4.0:d=0.8,fps=24,setsar=1,settb=1/24[t]" % (n + 2), "[c6][t]concat=n=2:v=1[v]", "[%d:a]loudnorm=I=-18:TP=-2:LRA=11,aresample=48000[a]" % (n + 3)]
cik = os.path.join(M, "A9_Film_10.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y"] + gir + ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-t", "50", "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-profile:v", "high", "-g", "24", "-bf", "2", "-c:a", "aac", "-b:a", "224k", "-movflags", "+faststart", "-metadata", "title=AETHER9 - PROJECT ARES GATE", "-metadata", "comment=Concept film, not gameplay. Pictures generated with Google Gemini, directed by Alpis Bayram; voice synthetic (Kokoro); music and edit by the AETHER9 project", cik], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "22.4", "-t", "10", "-i", cik, "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high", "-g", "24", "-bf", "2", "-movflags", "+faststart", os.path.join(M, "A9_Klip_10.mp4")], check=True)
