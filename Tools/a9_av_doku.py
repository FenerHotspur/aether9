# Araç kaplaması dokuları (4K). Tamamı bu betikte üretilir; gerçek kurum adı, bayrak ya da amblem yoktur.
#   python3 Tools/a9_av_doku.py Kaynak_Varliklar/Vehicles/Dokular
# T_AV_Kaplama_N / _M: 4 x 4 m döşenir, 1 mm / piksel: panel ekleri, perçin sıraları, servis kapakları, hafif dalgalanma. T_AV_Yazi: tek kanal, yazı ve uyarı işaretleri.
import sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
O = sys.argv[1]; N = 4096; r = np.random.default_rng(1969); MM = N/4000.
h = np.zeros((N, N), np.float32); ao = np.ones((N, N), np.float32); kir = np.zeros((N, N), np.float32)
def gur(f, s):   # döşenebilir gürültü
    g = r.standard_normal((f, f)).astype(np.float32); g = np.pad(g, 2, mode='wrap'); b = cv2.resize(g, (round(N*(f+4)/f),)*2, interpolation=cv2.INTER_CUBIC); k = round(2*N/f); return b[k:k+N, k:k+N]*s
h += gur(6, .35) + gur(14, .16) + gur(40, .04)                       # sac gerginliği (mm)
def cizgi(eks, p, gen, der):
    a = np.arange(N)/MM; d = np.minimum(np.abs(a-p), 4000-np.abs(a-p)); v = np.exp(-(d/gen)**4)*der; k = np.exp(-(d/(gen*5))**2)
    global h, ao, kir
    if eks: h -= v[None, :]; ao *= (1-.55*np.exp(-(d/(gen*1.6))**2))[None, :]; kir += (.35*k)[None, :]
    else: h -= v[:, None]; ao *= (1-.55*np.exp(-(d/(gen*1.6))**2))[:, None]; kir += (.35*k)[:, None]
for y in (0, 1000, 2000, 3000): cizgi(0, y, 2.6, 1.8)
for x in (0, 1333, 2667): cizgi(1, x, 2.6, 1.8)
def percin(X, Y, R=4.2, H=1.3):
    s = int(R*3*MM)+2; q = np.mgrid[-s:s+1, -s:s+1]/MM; d = np.hypot(q[0], q[1]); b = (np.clip(1-(d/R)**2, 0, 1)**.5*H).astype(np.float32); a = (1-.35*np.exp(-((d-R)/1.6)**2)).astype(np.float32)
    for x, y in zip(X, Y):
        iy = (np.arange(-s, s+1)+int(y*MM)) % N; ix = (np.arange(-s, s+1)+int(x*MM)) % N; w = np.ix_(iy, ix); h[w] += b; ao[w] *= a
t = np.arange(0, 4000, 40)
for y in (0, 1000, 2000, 3000):
    for o in (-28, 28): percin(t, np.full(len(t), y+o))
for x in (0, 1333, 2667):
    for o in (-28, 28): percin(np.full(len(t), x+o), t+20)
for y in (500, 1500, 2500, 3500): percin(np.arange(0, 4000, 80), np.full(50, y), 3.2, .8)        # iç kuşak punta sırası
for (x, y, w, k) in ((620, 330, 300, 380), (2150, 2380, 420, 260), (3250, 1400, 240, 240), (1000, 3400, 340, 220)):   # servis kapakları
    c = np.zeros((N, N), np.uint8); cv2.rectangle(c, (int((x-w/2)*MM), int((y-k/2)*MM)), (int((x+w/2)*MM), int((y+k/2)*MM)), 255, -1); c = cv2.GaussianBlur(cv2.morphologyEx(c, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))), (0, 0), 1.6).astype(np.float32)/255; e = np.abs(cv2.GaussianBlur(c, (0, 0), 1.5)-cv2.GaussianBlur(c, (0, 0), 4))
    h += c*1.5; ao *= 1-np.clip(e*2.2, 0, .6); kir += cv2.GaussianBlur(e, (0, 0), 14)*1.2
    nn = 7; percin([x-w/2+22+(w-44)*i/(nn-1) for i in range(nn)]*2, [y-k/2+22]*nn+[y+k/2-22]*nn, 5, 1.1); percin([x-w/2+22]*5+[x+w/2-22]*5, [y-k/2+22+(k-44)*i/6 for i in range(1, 6)]*2, 5, 1.1)
gx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*MM*.5; gy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*MM*.5; n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
Image.fromarray(((n*.5+.5)*255+.5).astype(np.uint8)).save(O+'/T_AV_Kaplama_N.png')
ak = np.zeros((N, N), np.float32)    # aşağı akan is ve yağmur izi
for _ in range(700): x = r.integers(0, N); y = r.integers(0, N); L = int(r.uniform(150, 900)); w = r.uniform(1.5, 9); yy = (y+np.arange(L)) % N; xs = np.arange(-24, 25); ak[np.ix_(yy, (x+xs) % N)] += (np.exp(-(xs/w)**2)[None, :]*np.linspace(1, 0, L)[:, None]**1.4*r.uniform(.05, .28)).astype(np.float32)
puruz = np.clip(.5 + gur(20, .07) + gur(90, .05) + gur(400, .03), 0, 1); M = np.dstack([puruz, np.clip(ao, 0, 1), np.clip(kir*.6 + ak + gur(9, .05), 0, 1)])
M = cv2.resize(M, (2048, 2048), interpolation=cv2.INTER_AREA); Image.fromarray((M*255).astype(np.uint8)).save(O+'/T_AV_Kaplama_M.png')
# ---- yazı sayfası: 8 sütun x 8 satır hücre (512 px). Malzeme hücreyi silindir üstünde yerine koyar.
Y = Image.new('L', (N, N), 0); d = ImageDraw.Draw(Y); F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/barlowcondensed/BarlowCondensed-SemiBold.ttf', s) if FB else ImageFont.truetype('Content/Slate/Fonts/Archivo-Medium.ttf', s)
import os; FB = os.path.exists('/usr/share/fonts/truetype/google-fonts/ofl/barlowcondensed/BarlowCondensed-SemiBold.ttf')
def yaz(x, y, w, k, L, s, hiza='mm', ara=1.15):
    f = F(s); y0 = y+k/2-(len(L)-1)*s*ara/2
    for i, q in enumerate(L):
        while d.textlength(q, font=f) > w*.92: s = int(s*.94); f = F(s)
    for i, q in enumerate(L): d.text((x+w/2, y0+i*s*ara), q, font=f, fill=255, anchor='mm')
def dik(x, y, w, k, T):          # harfler alt alta
    s = int(min(k/len(T)*1.18, w*1.25)); f = F(s)
    for i, c in enumerate(T): d.text((x+w/2, y+k*(i+.5)/len(T)), c, font=f, fill=255, anchor='mm')
yaz(512, 0, 1024, 512, ['AETHER 9'], 330); yaz(1536, 0, 512, 512, ['9'], 520); yaz(2048, 0, 512, 512, ['I'], 460); yaz(2560, 0, 512, 512, ['II'], 460); yaz(3072, 0, 512, 512, ['III'], 460); yaz(3584, 0, 512, 512, ['IV'], 460)
T = [['LOX', 'FILL AND DRAIN'], ['FUEL', 'FILL AND DRAIN'], ['DANGER', 'PRESSURIZED LINE'], ['NO STEP'], ['HOIST POINT', '4,500 KG'], ['UMBILICAL', 'PLATE 3'], ['RELEASE', 'PULL PIN BEFORE FLIGHT'], ['VENT', 'KEEP CLEAR'], ['GROUND HERE'], ['ACCESS PANEL', 'INSTRUMENT UNIT'], ['RESCUE', 'CUT HERE'], ['HATCH', 'TURN TO OPEN'], ['DO NOT PAINT'], ['SERIAL A9-103'], ['STAGE ALIGNMENT', '+Z'], ['HYDRAULIC', 'SUPPLY']]
for i, q in enumerate(T):
    x = 512+(i % 7)*512; y = 512+(i//7)*512; d.rounded_rectangle([x+36, y+96, x+476, y+416], 26, outline=255, width=9); yaz(x+36, y+96, 440, 320, q, 108 if len(q) == 1 else 88)
for i in range(7):      # uyarı şeridi, ok, hizalama işareti
    x = 512+i*512; y = 2048
    if i < 3:
        for j in range(-6, 14): d.polygon([(x+j*64, y+170), (x+j*64+32, y+170), (x+j*64+32+170, y+342), (x+j*64+170, y+342)], fill=255)
    d.rectangle([x, y, x+20, y+511], fill=0)
d.rectangle([512+3*512, 2048, 512+7*512, 2559], fill=0)
x = 2048; y = 2048; d.polygon([(x+256, y+60), (x+400, y+230), (x+310, y+230), (x+310, y+450), (x+202, y+450), (x+202, y+230), (x+112, y+230)], fill=255)
x = 2560; d.ellipse([x+76, y+76, x+436, y+436], outline=255, width=16); d.pieslice([x+76, y+76, x+436, y+436], 0, 90, fill=255); d.pieslice([x+76, y+76, x+436, y+436], 180, 270, fill=255)
d.rectangle([0, 0, 511, 4095], fill=0); dik(0, 0, 512, 4096, 'AETHER9'); Y.save(O+'/T_AV_Yazi.png'); print('tamam', FB)
