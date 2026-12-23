# Görev merkezinin dokuları: T_OC_Pano (mantar + dört oyun içi fotoğraf) ve T_OC_Etiket (tuşlar, göstergeler, etiketler, defter). Hepsi bu projede üretildi.
#   python3 Tools/a9_oc_doku.py Kaynak_Varliklar/Operations
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; rng = np.random.default_rng(1969); os.makedirs(OUT+'/Dokular', exist_ok=True)
# ---- mantar: iki boy tane, koyu lekeler
def tane(n, h, w, r0, r1, a, b):
    I = np.zeros((h, w), np.float32)
    for _ in range(n):
        x, y = rng.integers(0, w), rng.integers(0, h); r = rng.uniform(r0, r1); v = float(rng.uniform(a, b)); e = (max(1, int(r)), max(1, int(r*rng.uniform(.5, 1)))); an = float(rng.uniform(0, 180))
        for dx in (-w, 0, w): cv2.ellipse(I, (int(x+dx), int(y)), e, an, 0, 360, v, -1, cv2.LINE_AA)
    return I
h, w = 576, 1024; k = tane(26000, h, w, 2, 5, -.5, .5)*.6+tane(5000, h, w, 1, 3, -1, .2)*.7+rng.normal(0, .12, (h, w)).astype(np.float32); k = cv2.GaussianBlur(k, (0, 0), .55)
buy = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 60); buy /= np.abs(buy).max()
C = np.array([158, 110, 66], np.float32)[None, None]*(1+.24*k[..., None]+.07*buy[..., None]); C[..., 2] *= 1-.10*k
P = Image.new('RGB', (1024, 1024), (90, 62, 38)); P.paste(Image.fromarray(np.clip(C, 0, 255).astype(np.uint8)), (0, 0))
for i in range(4):
    f = Image.open('%s/Foto/foto_%d.jpg' % (OUT, i)).convert('RGB').resize((512, 224*512//512 if 0 else 384), Image.LANCZOS); a = np.asarray(f, np.float32)
    # baskı: hafif yükseltilmiş siyah, sıcak ton
    a = 16+a*.93; a *= np.array([1.02, 1., .93]); f = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((256, 192), Image.LANCZOS); P.paste(f, (i*256, 640))
P.save(OUT+'/Dokular/T_OC_Pano.png')
# ---- etiketler: 1024 kare, 64'lük hücreler (16x16)
F = lambda b, s: ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans%s-Regular.ttf' % b if b == 'Narrow' else '/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf' % b, s)
S = 2; A = Image.new('RGB', (1024*S, 1024*S), (30, 30, 30)); d = ImageDraw.Draw(A)
def yaz(x, y, t, s, c, b='Bold', a='mm'): d.text((x*S, y*S), t, font=F(b, int(s*S)), fill=c, anchor=a)
KR, KY = (226, 220, 204), (58, 56, 54)
TUS = list('1234567890')+['-', '=', 'DEL', 'TAB']+list('QWERTYUIOP')+['[', ']', 'RTN', 'CTL']+list('ASDFGHJKL')+[';', "'", 'SHF']+list('ZXCVBNM')+[',', '.', '/', 'SHF', 'ESC', '^', '(', ')', '7', '8', '9', '4', '5', '6', '1', '2']
for i in range(64):   # satır 0-3: tuş yüzleri
    x, y = (i % 16)*64, i//16*64; d.rectangle([x*S, y*S, (x+64)*S, (y+64)*S], fill=KY); d.rounded_rectangle([(x+5)*S, (y+4)*S, (x+59)*S, (y+56)*S], 9*S, fill=(70, 68, 65)); t = TUS[i] if i < len(TUS) else ''; yaz(x+32, y+29, t, 26 if len(t) == 1 else 15, KR)
def saat(i, ad, b, renk=(238, 230, 206)):   # satır 4-7: 256'lık göstergeler
    import math
    x, y = i*256, 256; d.rectangle([x*S, y*S, (x+256)*S, (y+256)*S], fill=renk); cx, cy, r = x+128, y+190, 150
    for q in range(41):
        a = math.radians(138-q*2.4); r0 = r-(20 if q % 10 == 0 else 13 if q % 5 == 0 else 8); d.line([(cx+r0*math.cos(a))*S, (cy-r0*math.sin(a))*S, (cx+r*math.cos(a))*S, (cy-r*math.sin(a))*S], fill=(26, 24, 22), width=(4 if q % 10 == 0 else 2)*S//1)
        if q % 10 == 0: yaz(cx+(r-36)*math.cos(a), cy-(r-36)*math.sin(a), str(int(b*q/40)), 17, (26, 24, 22), 'Regular')
    d.arc([(cx-r+4)*S, (cy-r+4)*S, (cx+r-4)*S, (cy+r-4)*S], 306, 322, fill=(150, 26, 18), width=7*S); yaz(cx, cy-58, ad, 19, (26, 24, 22)); d.rectangle([x*S, (y+206)*S, (x+256)*S, (y+256)*S], fill=(24, 24, 24))
[saat(i, *q) for i, q in enumerate((('VOLTS', 40), ('CABIN KPA', 60), ('AMPERES', 20), ('OXYGEN %', 100)))]
# satır 8-9: levhalar (256x64)
for i, (t, u) in enumerate((('AETHER9', 'NAVIGATION COMPUTER  MODEL 2'), ('OPS-01', 'FIRST LUNAR WORKSTATION'), ('CAUTION', 'KEEP HATCH SEALED'), ('CIRCUIT 4', '28 V DC'), ('PRINTER', ''), ('VENT', 'DO NOT COVER'), ('EMERGENCY AIR', '30 MINUTES'), ('AETHER9', 'FIELD EQUIPMENT  42 KG'))):
    x, y = (i % 4)*256, 512+i//4*64; z = (188, 40, 30) if t == 'CAUTION' else (206, 202, 190); d.rectangle([x*S, y*S, (x+256)*S, (y+64)*S], fill=z); yaz(x+128, y+(24 if u else 32), t, 26, (245, 240, 228) if t == 'CAUTION' else (34, 34, 34)); yaz(x+128, y+48, u, 13, (245, 240, 228) if t == 'CAUTION' else (60, 60, 60), 'Regular')
# satır 10-13: defterin iki sayfası, el yazısı (Hershey), 512x256
from HersheyFonts import HersheyFonts
H = HersheyFonts(); H.load_default_font('futural')
def el(x, y, t, s, c, w=1.):
    for a, b in H.lines_for_text(t): j = rng.normal(0, .35, 4); d.line([(x+a[0]*s+j[0])*S, (y+a[1]*s+j[1])*S, (x+b[0]*s+j[2])*S, (y+b[1]*s+j[3])*S], fill=c, width=max(1, int(1.3*w*S)))
d.rectangle([0, 640*S, 512*S, 896*S], fill=(222, 212, 186))
for q in range(11): d.line([0, (668+q*21)*S, 512*S, (668+q*21)*S], fill=(168, 182, 196), width=S)
d.rectangle([252*S, 640*S, 260*S, 896*S], fill=(176, 164, 136))
for i, t in enumerate(('Moon: 384400 km', 'one turn 27.32 days', '360 / 27.32 = 13.18', '3 days: 39.5 deg', 'half ellipse: 5 days', 'faster = more fuel', '', 'ask Tomas for tea')): el(14, 660+i*27, t, .62, (44, 52, 104))
for i, t in enumerate(('v2 = mu ( 2/r - 1/a )', 'r = 6563   a = 195500', 'v = 10.93 km/s', '10.93 - 7.79 = 3.14')): el(268, 660+i*30, t, .55, (50, 50, 54))
d.ellipse([300*S, 800*S, 344*S, 844*S], outline=(50, 50, 54), width=2*S); d.arc([316*S, 792*S, 486*S, 852*S], 0, 360, fill=(50, 50, 54), width=2*S); d.ellipse([474*S, 812*S, 494*S, 832*S], outline=(150, 30, 24), width=2*S)
# sağ: yazıcı kâğıdı ve kitap sırtları
d.rectangle([512*S, 640*S, 768*S, 896*S], fill=(232, 228, 212)); mono = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 11*S)
for i in range(17): d.rectangle([512*S, (640+i*30)*S, 768*S, (640+i*30+15)*S], fill=(222, 230, 214)) if 640+i*30 < 880 else None
for i, t in enumerate(('AETHER9 NAV COMPUTER', 'SELF TEST ........ OK', 'MEMORY ........... OK', 'EARTH MU  398600.44', 'MOON  MU    4902.80', 'SUN   MU  1.32712E11', 'PLANET TABLES .... OK', 'READY')): d.text(((524)*S, (648+i*28)*S), t, font=mono, fill=(52, 50, 60))
for i, (t, c) in enumerate((('CELESTIAL MECHANICS', (92, 40, 26)), ('TABLES OF THE MOON', (70, 58, 34)), ('ROCKET PROPULSION', (34, 46, 58)))): y = 640+i*64; d.rectangle([768*S, y*S, 1024*S, (y+64)*S], fill=c); d.line([786*S, y*S, 786*S, (y+64)*S], fill=(190, 160, 90), width=3*S); d.line([1006*S, y*S, 1006*S, (y+64)*S], fill=(190, 160, 90), width=3*S); yaz(896, y+32, t, 17, (206, 176, 104))
d.rectangle([768*S, 832*S, 1024*S, 896*S], fill=(214, 208, 190))   # kitap sayfası kenarı
[d.line([768*S, (834+q*3)*S, 1024*S, (834+q*3)*S], fill=(186, 178, 158), width=S) for q in range(21)]
# alt: sandık yazısı, çizim masası kâğıdı
d.rectangle([0, 896*S, 512*S, 1024*S], fill=(150, 144, 112)); yaz(256, 936, 'AETHER9', 54, (44, 44, 38)); yaz(256, 990, 'LUNAR SURFACE EQUIPMENT   THIS SIDE UP', 20, (44, 44, 38))
d.rectangle([512*S, 896*S, 1024*S, 1024*S], fill=(226, 221, 204))
A = A.resize((1024, 1024), Image.LANCZOS); a = np.asarray(A, np.float32); n = cv2.GaussianBlur(rng.normal(0, 1, (1024, 1024)).astype(np.float32), (0, 0), 1.2); a *= 1+.05*n[..., None]; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(OUT+'/Dokular/T_OC_Etiket.png')
