"""Defterlerin dokuları: sahibin resimlerinden (Defter/sahip). python3 Tools/defter/doku.py [ad]
Kap (2048x2048): sol üst ön kapak, sağ üst arka kapak, altta sırt ve yaprak kenarı. A: pürüz. Sayfa (2048x2048): açık çift sayfa, resimdeki kalın gölge hafifletilir (gerçek gölgeyi oyunun ışığı verir). A: pürüz.
Yazi_<dil>: R yazı, G üstünü çizme; kurşun kalemin kâğıda tutunması burada hesaplanır."""
import sys, os; sys.path.insert(0, '/home/claude/aether9/Tools/defter')
from yazi import *
from kisiler import KISI, YAZI
from kroki import kroki
S = K+'sahip/'; C_ = K+'cikti/'; os.makedirs(C_, exist_ok=True); N = 2048
def kes(a, x0, y0, x1, y1, w, h): return cv2.resize(a[y0:y1, x0:x1], (w, h), interpolation=cv2.INTER_CUBIC if w > x1-x0 else cv2.INTER_AREA)
def pay(a, w):      # sayfayı gerçek oranına getirir: iki kenar ve orta aynen kalır, yalnız boş yer sıkışır
    h, W = a.shape[:2]; k = W/2; hd = w/2; u = np.arange(w)-hd+.5; s = np.sign(u); t = np.abs(u); ic, dis = .16*k, .30*k; orta = hd-ic-dis; X = np.where(t < ic, t, np.where(t > hd-dis, k-(hd-t), ic+(t-ic)/orta*(k-ic-dis))); X = k+s*X-.5; return cv2.remap(a, np.tile(X.astype('f'), (h, 1)), np.tile(np.arange(h, dtype='f')[:, None], (1, w)), cv2.INTER_CUBIC)
def ort(a, b, m, y=14): m = cv2.GaussianBlur(m.astype('f'), (0, 0), y/3)[..., None]; return (a*(1-m)+b*m).astype('uint8')
def dik(a, b, m):      # Poisson: yama, çevresinin tonuna uyar; kapağın kenarına değen yama için resim yansıtılarak büyütülür
    ke = np.zeros(m.shape, bool); ke[:, :44] = ke[:, -44:] = True; ke[:44] = ke[-44:] = True; ms = m & ke; g = lambda v: cv2.GaussianBlur(v.astype('f'), (0, 0), 3); a = np.where(ms[..., None], b, a).astype('uint8') if ms.any() else a; p = 40; A, B_ = [cv2.copyMakeBorder(v, p, p, p, p, cv2.BORDER_REFLECT_101) for v in (a, b)]; Mk = cv2.copyMakeBorder(m.astype('uint8')*255, p, p, p, p, cv2.BORDER_REPLICATE); Mk[:4] = Mk[-4:] = 0; Mk[:, :4] = Mk[:, -4:] = 0; y, x = np.nonzero(Mk); c = ((int(x.min())+int(x.max())+1)//2, (int(y.min())+int(y.max())+1)//2); return cv2.seamlessClone(B_, A, Mk, c, cv2.NORMAL_CLONE)[p:-p, p:-p]
def temiz(ad, kap):      # resimde kapağın üstünde duran lastik, bağ ve kalem: ayrı parçadır, kapağa basılı kalmaz. Altı, aynı kapağın temiz yerinden doldurulur
    on, ar = kap[:1536, :1024].copy(), kap[:1536, 1024:].copy(); y, x = np.mgrid[0:1536, 0:1024]
    if ad == 'Earl':
        ar = dik(ar, np.roll(ar, -215, 0), (y > 676) & (y < 872)); ay = ar[:, ::-1]; kx = 838-(y-215)*.182; on = dik(on, ay, ((x-kx > -34) & (x-kx < 190) & (y > 190) & (y < 1420)) | ((y > 676) & (y < 872)))      # parmak izleri kalemin solunda bütün kalır
    if ad == 'Oyuncu':
        ar = ort(ar, np.roll(ar, -330, 0), (y > 590+38*np.sin(x*.011)) & (y < 930+30*np.sin(x*.017+1.)), 60); on = ar[:, ::-1].copy()
    if ad == 'Walt':
        ay = ar[:, ::-1]; on = ort(on, ay, (x < 560) & (y > 60) & (y < 1430))
    if ad == 'Evi': on = ort(on, np.roll(np.roll(on, 118, 1), -560, 0), (x > 850) & (x < 985) & (y > 210) & (y < 800), 10); on = ort(on, np.roll(on, 118, 1), (x > 850) & (x < 985) & (y >= 790) & (y < 1380), 10)
    kap[:1536, :1024], kap[:1536, 1024:] = on, ar
def yap(ad):
    q = KISI[ad]; a = cv2.imread(S+q['resim']); P = cv2.imread(S+q['sayfa']); H = P.shape[0]; en, boy, kal = q['olcu']
    x0, y0, x1, y1 = q['on']; kap = np.zeros((N, N, 3), 'uint8'); kap[:1536, :1024] = kes(a, x0, y0, x1, y1, 1024, 1536); x0, y0, x1, y1 = q['arka']; kap[:1536, 1024:] = kes(a, x0, y0, x1, y1, 1024, 1536)
    temiz(ad, kap); x0, y0, x1, y1 = q['sirt']; s = a[y0:y1, x0:x1]; s = s if q.get('sirtdik') else cv2.rotate(s, cv2.ROTATE_90_CLOCKWISE); kap[1536:1792] = cv2.resize(cv2.rotate(s, cv2.ROTATE_90_COUNTERCLOCKWISE), (N, 256), interpolation=cv2.INTER_CUBIC)
    if ad == 'Earl':      # lastik sırtta da ayrı parçadır
        z = kap[1536:1792].copy(); u = np.mgrid[0:256, 0:N][1]; kap[1536:1792] = dik(z, np.roll(z, 330, 1), (u > 905) & (u < 1090))
    r = np.random.default_rng(7); x0, y0, x1, y1 = q['kenar']; e = np.ones((256, N, 3), 'f')*(np.median(a[y0:y1, x0:x1].reshape(-1, 3), 0).astype('f') if x1 else np.median(P.reshape(-1, 3), 0).astype('f')*.90)*(1+.05*cv2.resize(r.normal(0, 1, (3, 14)).astype('f'), (N, 256), interpolation=cv2.INTER_CUBIC))[..., None]; L = np.cumsum(r.normal(0, 1, 256)); lif = (r.normal(0, 1, (256, 1))*np.ones((1, N))+cv2.resize(r.normal(0, 1, (256, 40)).astype('f'), (N, 256))*.6); e = cv2.GaussianBlur(e, (0, 0), 9)*(1+.075*lif[..., None]); kap[1792:] = np.clip(e, 0, 255)
    g = cv2.cvtColor(kap, 6).astype('f'); hf = g-cv2.GaussianBlur(g, (0, 0), 6); pr = np.clip(q['puruz']+hf*.006, .25, .97); pr[1792:] = .9; cv2.imwrite(C_+'T_DF_%s_Kap.png' % ad, np.dstack([kap, (pr*255).astype('uint8')]))
    sayfa_yap(ad, q)
def sayfa_yap(ad, q):
    P = cv2.imread(S+q['sayfa']); H = P.shape[0]; en, boy, _ = q['olcu']
    if 'kagit' in q: en, boy = q['kagit'][1]-q['kagit'][0], q['kagit'][3]-q['kagit'][2]
    w = int(H*2*en/boy); k = q.get('kirp', 0); P = P[k:H-k, k:P.shape[1]-k]; p = P[:, P.shape[1]//2-w//2:P.shape[1]//2+w//2] if q.get('kareli') else pay(P, w)
    p = cv2.resize(p, (N, N), interpolation=cv2.INTER_CUBIC).astype('f'); P0 = p.copy(); kr = cv2.GaussianBlur(p, (0, 0), 60); ort = np.median(p.reshape(-1, 3), 0); p = p*(1-.55*(1-np.clip(ort/np.maximum(kr, 1), .7, 1.6)*1.0))if 0 else p*np.power(ort/np.maximum(kr, 1), .45); p = np.clip(p, 0, 255) if not q.get('duz') else P0
    cv2.imwrite(C_+'T_DF_%s_Sayfa.png' % ad, np.dstack([p, np.full((N, N), 225, 'f')]).astype('uint8'))
    if q.get('kurdele'):      # kurdelenin iki kenarı, sayfanın payı olarak (model.py ayrı şerit yapar)
        yes = (p[..., 1]-p[..., 2] > 34) & (p[..., 1] < 170); yes = cv2.morphologyEx(yes.astype('uint8'), cv2.MORPH_OPEN, np.ones((9, 9))); y_ = np.linspace(4, N-5, 60).astype(int); np.save(C_+'kurdele_%s.npy' % ad, np.array([[y/N, np.where(yes[y])[0].min()/N, np.where(yes[y])[0].max()/N] for y in y_ if yes[y].any()]))
    gr = cv2.cvtColor(p.astype('uint8'), 6).astype('f'); d = gr-cv2.GaussianBlur(gr, (0, 0), 3); d /= d.std()+1e-3; rg = np.random.default_rng(2); t = cv2.GaussianBlur(rg.normal(0, 1, (N, N)).astype('f'), (0, 0), .9); t /= t.std(); b = cv2.GaussianBlur(rg.normal(0, 1, (N, N)).astype('f'), (0, 0), 30); b /= b.std()
    for di, D in enumerate(('EN', 'DA', 'TR')):
        # yazı gerçek oranda çizilir, sonra kare dokuya basılır
        W2 = 2600; H2 = int(W2*boy/(2*en)); L = YAZI[ad]; ara = q['ara']; ust = q['ust']; yer = W2*(.5-q['sol']-.022); en1 = max(satir(l[di], q['font'], 100, 1)[0].shape[1] for l in L if l[di])-100; px = int(min(q['px'], 100*(yer-20)/en1))
        O = sayfa(W2, H2, [(int(W2*(.5+q['sol'])), int(H2*(ust+ara*i)), l[di], q['font'], px) for i, l in enumerate(L)], 11+di)
        en_ = max(satir(l[di], q['font'], px, 1)[0].shape[1] for l in L if l[di]); 
        if en_ > W2*(.5-q['sol']-.03)+px: print('TAŞIYOR', ad, D, en_, W2*(.5-q['sol']-.03))
        print(ad, D, 'punto', px)
        O = cv2.resize(O, (N, N), interpolation=cv2.INTER_AREA); o = []
        for c in (0, 1): m = O[..., c]; o.append(np.clip((m*1.08*(1+.08*b)-np.clip(.20*(.6*t-.5*d)+.02, 0, .5)-np.clip(.16*t-.11, 0, .35))*(m > .02), 0, 1))
        kr_ = np.zeros((N, N), 'f'); ks = kroki(ad, di, W2, H2, q)      # B: sol sayfadaki yol krokisi
        if ks is not None: m = np.zeros((H2, W2), 'f'); m[:, :W2//2] = ks; m = cv2.resize(m, (N, N), interpolation=cv2.INTER_AREA); kr_ = np.clip((m*1.0*(1+.08*b)-np.clip(.24*(.6*t-.5*d)+.02, 0, .5)-np.clip(.18*t-.11, 0, .35))*(m > .02), 0, 1)
        cv2.imwrite(C_+'T_DF_%s_Yazi_%s.png' % (ad, D), (np.dstack([kr_, o[1], o[0]])*255).astype('uint8'))
    print(ad, 'tamam', w, H)
if __name__ == '__main__':
    for ad in (sys.argv[1:] or KISI): yap(ad)
