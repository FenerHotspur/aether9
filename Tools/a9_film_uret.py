# Dokuz Gemini videosu -> anlatımlı AETHER9 filmleri. Asıl dosyalar değişmez (Kaynak_Varliklar/Filmler/Asil + SHA256.txt).
#   Anlatıcı : Kokoro-82M (Apache-2.0), açılış filmiyle aynı ses karışımı. Müzik: burada sentezlenir. Ortam: videonun kendi sesi (kısık).
#   Marka    : sağ altta amblem + AETHER9 (sahibinin 22 Aralık 17:28 isteği). Görüntülerin Gemini ile üretildiği oyunun Credits sayfasında ve dosya bilgisinde yazar.
#   Çıktı    : Content/Movies/A9_Film_0N.mp4 (anlatımlı), A9_Klip_0N.mp4 (sessiz, aynı marka)
# Kullanım: python a9_film_uret.py <kokoro.onnx> <voices.bin>
import sys, os, json, subprocess
import numpy as np, soundfile as sf
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K = os.path.join(P, "Kaynak_Varliklar", "Filmler"); M = os.path.join(P, "Content", "Movies")
_s = open(os.path.join(P, "Tools", "a9_prolog_ses.py"), encoding="utf-8").read()
_s = _s.replace('OUT = sys.argv[3]; os.makedirs(OUT, exist_ok=True); ', 'OUT = "."; ')
exec(_s[:_s.index("Z = []\n")])
from kokoro_onnx import Kokoro
KO = Kokoro(sys.argv[1], sys.argv[2]); ANL = KO.get_voice_style("bm_lewis") * .5 + KO.get_voice_style("am_onyx") * .5
SN = 10.0; L = int(SN * SR); T = np.arange(L) / SR
# ad, asıl dosya, başlık, kullanım, ortam kazancı (dB), [(sn, metin, hız)], [(sn, telsiz metni)], müzik
F = [
 ("65f12e0e", "FIRST LIGHT", -4, [(1.3, "Dawn finds the edge of the world.", .80), (4.3, "Below it, great storms turn without a sound.", .80), (8.0, "This is home.", .78)], [], "safak"),
 ("a4c5e4fc", "THE PAD", -6, [(.7, "Dawn, at the edge of the sea.", .82), (3.3, "Cold vapour drifts from the lines.", .82), (6.1, "The rocket is ready.", .80), (8.1, "For now, it waits.", .80)], [], "rampa"),
 ("08bc0ad0", "THE ROOM", -3, [(.35, "Paper. Pencils. Green light on glass.", .92), (4.65, "Every number is read by someone.", .88), (8.75, "And again.", .92)], [], "oda"),
 ("85c68b5c", "THE SEAL", 5, [(.9, "He checks the seal himself.", .82), (3.6, "Then he checks it again.", .82), (6.2, "Out there, small things decide who comes home.", .84)], [], "conta"),
 ("e568e463", "ALONE", -8, [(.9, "A small machine, alone in the dark.", .82), (4.0, "Beside it, the Moon, half in shadow.", .82), (7.2, "Nothing here forgives haste.", .82)], [], "yalniz"),
 ("2dbdaa00", "THE GROUND", -11, [(.8, "No wind has ever crossed this ground.", .82), (3.9, "Every stone lies where it fell.", .82), (6.9, "And ahead, the ground drops away.", .82)], [], "zemin"),
 ("20e44f41", "ORBIT", -8, [(.8, "Lunar orbit.", .78), (2.6, "The craters pass below, one after another.", .82), (5.8, "From here, every choice belongs to the crew.", .84)], [(8.75, "Nine, Houston. We read you.")], "yorunge"),
 ("febfad9c", "EARTHRISE", -8, [(.9, "Beyond a silent crater, something blue begins to rise.", .80), (5.6, "The longer you look, the smaller every distance becomes.", .82)], [], "dunya"),
 ("1451cd22", "DUST AND LIGHT", 4, [(.8, "There was only the dark.", .78), (3.3, "And in the dark, a little dust, holding a little light.", .80), (8.0, "We followed it.", .78)], [], "toz")]
def soyle(metin, hiz, ses=ANL):
    s, sr = KO.create(metin, voice=ses, speed=hiz, lang="en-us"); a = np.where(np.abs(s) > .012)[0]; s = s[max(a[0] - 500, 0):a[-1] + 1800]
    return resample_poly(s.astype(float), 2, 1) / np.abs(s).max()
def anlatici(s):
    s = hp(s, 55); s = s + .45 * lp(s, 190) + .10 * hp(s, 4200); s = np.tanh(1.5 * s) / np.tanh(1.5); env = np.sqrt(lp(s * s, 12).clip(1e-9)); s *= np.clip((.16 / (env + .02)) ** .35, .5, 1.7)
    s = lp(s, 11000); g = int(.02 * SR); s[:g] *= np.linspace(0, 1, g); s[-g * 4:] *= np.linspace(1, 0, g * 4); return s / np.sqrt((s[np.abs(s) > .02] ** 2).mean())
def telsiz(s):
    y = bp(s, 420, 2700, 4); y /= np.abs(y).max(); y = np.tanh(3.2 * y); y = bp(y, 380, 3000) ; y += .06 * bp(rng.standard_normal(len(y)), 500, 2600); return y / np.sqrt((y ** 2).mean())
IR = oda(1.0, 3000, 5); GEN = oda(3.6, 2200, 11)
def muzik(tur):
    m = np.zeros((L, 2)); u = np.zeros((L, 2)); rg = np.random.default_rng(abs(hash(tur)) % 1000 if False else sum(map(ord, tur)))
    def ek(x, k, pan=0., r=.6):
        a = (pan + 1) * np.pi / 4; s = np.stack([x * np.cos(a), x * np.sin(a)], 1) * k; m[:] += s; u[:] += s * r
    def zf(a, b, g, c): return np.clip((T - a) / g, 0, 1) ** 1.5 * np.clip((b - T) / c, 0, 1) ** 1.5
    def yay(nt, a, b, kes, k, g=2.5, c=2.5):
        for f in nt:
            for d, pan in ((-.003, -.6), (.0009, .1), (.0036, .6)):
                ph = np.cumsum(f * (1 + d + .0006 * np.sin(2 * np.pi * (.1 + rg.random() * .1) * T))) / SR + rg.random(); ek(lp(2 * (ph % 1) - 1, kes, 4) * zf(a, b, g, c), k / len(nt), pan)
    def alt(f, k): ek((np.sin(2 * np.pi * f * T) + .3 * np.sin(4 * np.pi * f * T)) * zf(-.5, 10.6, 1.5, 1.5), k, 0, .1)
    def can(f, t0, k):
        t = np.clip(T - t0, 0, None); ek(sum(a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * d) for h, a, d in ((1, 1, .8), (2.01, .35, 1.4), (3.02, .14, 2.4))) * np.minimum(t / .006, 1) * (T >= t0), k, rg.uniform(-.4, .4), 1.8)
    G = {"safak": lambda: (alt(36.71, .06), yay((73.4, 110, 146.8), -.5, 6, 420, .07), yay((92.5, 146.8, 220, 293.7), 4, 10.6, 900, .085), can(587.3, 1.1, .02), can(740, 7.8, .02)),
         "rampa": lambda: (alt(43.65, .05), yay((87.3, 130.8), 0, 10.6, 420, .05, 3), can(440, 5.9, .014)),
         "oda": lambda: (alt(49, .035), yay((98, 146.8), 1, 10.6, 360, .030, 3)),
         "conta": lambda: (alt(34.65, .07), yay((69.3, 103.8), 0, 7, 340, .045), yay((61.7, 92.5, 146.8), 5.6, 10.6, 520, .06), can(554.4, 6, .014)),
         "yalniz": lambda: (alt(36.71, .06), yay((146.8, 220), .5, 10.6, 420, .038, 4), can(587.3, .7, .02), can(523.3, 6.9, .018)),
         "zemin": lambda: (alt(32.7, .06), yay((65.4, 98, 155.6), 0, 10.6, 380, .050, 3), can(466.2, 6.7, .016)),
         "yorunge": lambda: (alt(36.71, .06), yay((73.4, 110, 164.8), -.5, 6, 560, .065), yay((87.3, 130.8, 220, 261.6), 4.5, 10.6, 820, .072), can(659.3, 2.4, .016)),
         "dunya": lambda: (alt(36.71, .06), yay((73.4, 110, 146.8), -.5, 5, 480, .055), yay((73.4, 146.8, 185, 220, 293.7), 2.2, 10.6, 1200, .105, 4.5, 1.6), can(880, 1.3, .018), can(740, 5.4, .02)),
         "toz": lambda: (alt(30.87, .05), yay((123.5, 185), 0, 9.4, 320, .032, 4, 2), can(493.9, .6, .018), can(587.3, 3.1, .016), can(740, 7.8, .018))}
    G[tur](); m += rev(u, GEN, .55)[:L]; return m
def hafta(dosya):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", dosya, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout; x = np.frombuffer(r, np.float32).reshape(-1, 2).astype(float)[:L]; return np.pad(x, ((0, L - len(x)), (0, 0)))
# ---- marka katmanı: dolu amblem (ufuk yayı + kehribar yıldız, oyunun logosundaki motif) ve altında AETHER9.
#   Amblem, videodaki dört köşeli üretici işaretinin (x 1135-1184, y 575-624) üstünü tam örter; altındaki görüntü silinmez ya da boyanmaz.
CX, CY, RR = 1159.5, 599.5, 36.0
def amblem(S, boy):      # S: ölçek, boy: (w, h), merkez CX,CY; RGBA (önceden çarpılmamış)
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new("RGBA", (int(boy[0] * S), int(boy[1] * S)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    return im, d
def ciz(d, cx, cy, S, R=RR):
    d.ellipse([(cx - R) * S, (cy - R) * S, (cx + R) * S, (cy + R) * S], fill=(9, 11, 14, 255))
    d.ellipse([(cx - R + 1.2) * S, (cy - R + 1.2) * S, (cx + R - 1.2) * S, (cy + R - 1.2) * S], outline=(214, 208, 192, 255), width=int(1.5 * S))
    q = 44.0; yc = cy + 5 + q      # ufuk yayı
    a = np.degrees(np.arcsin(25.0 / q)); d.arc([(cx - q) * S, (yc - q) * S, (cx + q) * S, (yc + q) * S], 270 - a, 270 + a, fill=(214, 208, 192, 255), width=int(1.7 * S))
    yy = cy + 4.6
    for w, h in ((2.3, 19.0), (13.0, 2.0)): d.polygon([(cx * S, (yy - h) * S), ((cx + w) * S, yy * S), (cx * S, (yy + h * .72) * S), ((cx - w) * S, yy * S)] if h > w else [((cx - w) * S, yy * S), (cx * S, (yy - h) * S), ((cx + w) * S, yy * S), (cx * S, (yy + h) * S)], fill=(240, 163, 58, 255))
def marka():
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    S = 4; im, d = amblem(S, (1280, 720)); ciz(d, CX, CY, S)
    ft = ImageFont.truetype(os.path.join(P, "Content", "Slate", "Fonts", "Archivo-Medium.ttf"), 22 * S); W = [ft.getlength(q) for q in "AETHER9"]; ara = 6.4 * S; top = sum(W) + ara * 6; x = CX * S - top / 2
    for q, w in zip("AETHER9", W): d.text((x, 663 * S), q, fill=(238, 231, 214, 250), font=ft, anchor="ls"); x += w + ara
    a = np.asarray(im, float); a[..., :3] *= a[..., 3:] / 255; k = np.asarray([cv for cv in range(1)]); a = a.reshape(720, S, 1280, S, 4).mean((1, 3)); al = a[..., 3] / 255
    m = Image.fromarray((al * 255).astype(np.uint8)); G1 = np.asarray(m.filter(ImageFilter.GaussianBlur(7)), float) / 255; G2 = np.asarray(m.filter(ImageFilter.GaussianBlur(1.8)), float) / 255
    sh = 1 - (1 - np.clip(G1 * .85, 0, 1)) * (1 - G2 * .55); o = al + sh * (1 - al); rgb = a[..., :3] / np.maximum(o, 1e-6)[..., None]
    Image.fromarray(np.dstack([rgb, o * 255]).clip(0, 255).round().astype(np.uint8), "RGBA").save(os.path.join(K, "A9_Marka_1280x720.png"))
    im2 = Image.new("RGBA", (256, 256), (0, 0, 0, 0)); d2 = ImageDraw.Draw(im2); B = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0)); ciz(ImageDraw.Draw(B), 38, 38, 1024 / 76)
    b = np.asarray(B, float).copy(); b[..., :3] *= b[..., 3:] / 255; b = b.reshape(256, 4, 256, 4, 4).mean((1, 3)); b[..., :3] = b[..., :3] / np.maximum(b[..., 3:] / 255, 1e-6)
    os.makedirs(os.path.join(P, "Kaynak_Varliklar", "Cinematics", "Dokular"), exist_ok=True); Image.fromarray(b.clip(0, 255).round().astype(np.uint8), "RGBA").save(os.path.join(P, "Kaynak_Varliklar", "Cinematics", "Dokular", "T_A9_Amblem.png"))
if __name__ == "__main__":
    marka(); os.makedirs(os.path.join(K, "Ses"), exist_ok=True); os.makedirs(M, exist_ok=True); R = []
    for i, (kod, ad, db, sat, tel, tur) in enumerate(F, 1):
        asil = os.path.join(K, "Asil", "gemini_generated_video_%s.mp4" % kod); v = np.zeros((L, 2)); duck = np.ones(L); Z = []
        for t0, metin, hiz in sat:
            s = anlatici(soyle(metin, hiz)); son = t0 + len(s) / SR; Z.append(dict(bas=t0, son=round(son, 2), metin=metin)); a = int(t0 * SR); n = min(len(s), L - a); st = np.stack([s, s], 1); v[a:a + n] += st[:n]; w = rev(st, IR, .05); n2 = min(len(w), L - a); v[a:a + n2] += w[:n2]
            duck *= 1 - .45 * np.clip((T - t0 + .3) / .3, 0, 1) * np.clip((son + .5 - T) / .5, 0, 1)
        for x, y in zip(Z, Z[1:]): assert x["son"] <= y["bas"] - .12, (ad, x, y)
        assert Z[-1]["son"] <= 9.85, (ad, Z[-1])
        r = np.zeros((L, 2)); TZ = []
        for t0, metin in tel:
            s = telsiz(soyle(metin, 1.12, KO.get_voice_style("am_adam"))); q = int(.12 * SR); tt = np.arange(q) / SR; b = np.sin(2 * np.pi * 2525 * tt) * np.minimum(1, np.minimum(tt, .12 - tt) / .006); s = np.concatenate([b * .8, s])
            a = int(t0 * SR); n = min(len(s), L - a); r[a:a + n] += np.stack([s[:n]] * 2, 1) * [.9, 1.0]; TZ.append(dict(bas=t0, metin=metin))
        ses = .126 * v; ort = hafta(asil) * 10 ** (db / 20) * duck[:, None]; mz = muzik(tur) * 1.0 * duck[:, None]; mix = ses + ort + mz + r * .040
        g = int(.25 * SR); mix[:g] *= np.linspace(0, 1, g)[:, None]; mix[-g:] *= np.linspace(1, 0, g)[:, None]; mix = np.tanh(mix * 1.25) / 1.25
        for ek, x in (("Anlatici", ses), ("Muzik", mz), ("Karisim", mix)): sf.write(os.path.join(K, "Ses", "A9_Film_%02d_%s.wav" % (i, ek)), np.clip(x, -1, 1), SR, subtype="PCM_16")
        wav = os.path.join(K, "Ses", "A9_Film_%02d_Karisim.wav" % i); cik = os.path.join(M, "A9_Film_%02d.mp4" % i)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", asil, "-i", os.path.join(K, "A9_Marka_1280x720.png"), "-i", wav, "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v];[2:a]loudnorm=I=-18:TP=-2:LRA=9,aresample=48000[a]", "-map", "[v]", "-map", "[a]", "-r", "24", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-profile:v", "high", "-g", "24", "-bf", "2", "-c:a", "aac", "-b:a", "224k", "-movflags", "+faststart", "-metadata", "title=AETHER9 - " + ad, "-metadata", "comment=Pictures generated with Google Gemini; voice synthetic (Kokoro); music and edit by the AETHER9 project", cik], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", asil, "-i", os.path.join(K, "A9_Marka_1280x720.png"), "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]", "-map", "[v]", "-an", "-r", "24", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high", "-g", "24", "-bf", "2", "-movflags", "+faststart", os.path.join(M, "A9_Klip_%02d.mp4" % i)], check=True)
        R.append(dict(no=i, ad=ad, asil=os.path.basename(asil), film=os.path.basename(cik), satir=Z, telsiz=TZ, ses_uste_dB=round(float(20 * np.log10(np.sqrt((ses[np.abs(ses[:, 0]) > .02] ** 2).mean()) / np.sqrt(((ort + mz)[np.abs(ses[:, 0]) > .02] ** 2).mean()))), 1)))
        print(i, ad, R[-1]["ses_uste_dB"], [(z["bas"], z["son"]) for z in Z])
    json.dump(R, open(os.path.join(K, "filmler.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
