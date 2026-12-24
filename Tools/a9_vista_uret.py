# İstasyondan görünen Dünya şeridi: Kennedy'den (28,6 K 80,65 B) doğuya giden büyük çemberin altı, 40 030 km x 4 913 km, gerçek uydu görüntüsü (Tools/a9_vista_indir.py).
#   python3 Tools/a9_vista_uret.py <Saved/Vista> Kaynak_Varliklar/Dunya/Vista
# T_A9_Vista_0..3.jpg 8192x4096 (her biri 10 007 km), T_A9_VistaGece.png 8192x1024 (şehir ışıkları), T_A9_VistaIz.png 2048x2048 (250 m bulut ayrıntısı: R küme, G tül)
import sys, os, numpy as np, cv2
G, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True); W, H = 8192, 4096; R = 6371.; D = np.pi/180
la, lo = 28.6*D, -80.65*D; p0 = np.array([np.cos(la)*np.cos(lo), np.cos(la)*np.sin(lo), np.sin(la)]); dogu = np.array([-np.sin(lo), np.cos(lo), 0.]); guney = -np.array([-np.sin(la)*np.cos(lo), -np.sin(la)*np.sin(lo), np.cos(la)])
TX, TY = 3640, 3094; B = np.vstack([np.hstack([cv2.imread(f'{G}/d_{s}_{r}.jpg') for s in range(9)]) for r in (2, 1, 0)]); B = cv2.resize(B, (32600, 9237), interpolation=cv2.INTER_AREA); BH, BW = B.shape[:2]; print('mozaik', B.shape)   # OpenCV sınırı 32767
NG = np.hstack([cv2.imread(f'{G}/g_{s}.jpg', 0) for s in range(3)]); NH, NW = NG.shape
def boylam(c, w, h):
    f = ((np.arange(w)+.5)/w+c)*2*np.pi/4; ps = (((np.arange(h)+.5)/h-.5)*4913./R)[:, None]; P = [((p0[k]*np.cos(f)+dogu[k]*np.sin(f))[None]*np.cos(ps)+guney[k]*np.sin(ps)).astype(np.float32) for k in range(3)]
    return np.arcsin(np.clip(P[2], -1, 1))/D, np.arctan2(P[1], P[0])/D
def ornek(I, lat, lon, h, w):
    big = cv2.copyMakeBorder(I, 0, 0, 0, 8, cv2.BORDER_WRAP); return cv2.remap(big, ((lon+180)/360*w-.5).astype(np.float32), ((51-lat)/102*h-.5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
KARA = cv2.imread('Kaynak_Varliklar/Dunya/T_A9_Dunya_Maske.jpg')
for c in range(4):
    lat, lon = boylam(c, W, H); S = ornek(B, lat, lon, BH, BW).astype(np.float32)/255
    su = cv2.remap(KARA[:, :, 0], ((lon+180)/360*8192-.5).astype(np.float32), ((90-lat)/180*4096-.5).astype(np.float32), cv2.INTER_LINEAR).astype(np.float32)/255   # maske B kanalı: deniz
    # Uydu geçişinin kendi güneş parıltısı ve puslu perdesi: yalnız denizde, yerel en koyu değer çıkarılır (gerçek parıltıyı oyun, kendi güneşinden çizer)
    l = S.min(2); k = cv2.resize(l, (W//8, H//8), interpolation=cv2.INTER_AREA); k = cv2.erode(k, np.ones((13, 13))); k = cv2.GaussianBlur(k, (0, 0), 9); k = np.minimum(cv2.resize(k, (W, H)), .45)*su
    S = np.clip((S-k[:, :, None])/(1-k[:, :, None]*.9), 0, 1); t = S.min(2); acik = np.clip(1-t/.22, 0, 1)*su
    S = S*(1-acik[:, :, None]*.55)+np.array([.235, .105, .030], np.float32)*(acik*.55+.10*acik)[:, :, None]       # temiz deniz: derin mavi (BGR)
    cv2.imwrite(f'{O}/T_A9_Vista_{c}.jpg', (np.clip(S, 0, 1)*255+.5).astype(np.uint8), [1, 94]); print(c, 'tamam', flush=True)
E = np.hstack([ornek(NG, *boylam(c, 2048, 1024), NH, NW) for c in range(4)]); cv2.imwrite(f'{O}/T_A9_VistaGece.png', np.clip((E.astype(np.float32)-52)*1.25, 0, 255).astype(np.uint8))
def iz(n, s0):
    i = cv2.imread(f'{G}/k_{n}.jpg').astype(np.float32).min(2)/255; b = cv2.GaussianBlur(i, (0, 0), s0); h = i-b; return np.clip(.5+h/(h.std()*6), 0, 1)
Z = np.zeros((2048, 2048, 3), np.uint8); Z[:, :, 2] = iz(1, 22)*255; Z[:, :, 1] = iz(2, 30)*255; cv2.imwrite(f'{O}/T_A9_VistaIz.png', Z)
