"""El yazısı: kurşun kalem, sayfanın kendi dokusuna tutunur. Oyunun kullandığı maske ve bakılacak ön izleme aynı koddan çıkar.
Kanal R: yazı, G: üstünü çizme, B: satır sırası (0-15) x 16. Yazılar tek tek harf harf konur: aynı harf iki kere aynı değildir.
Yazı tipleri SIL OFL (fontsource): Sedgwick Ave (Eddie), Kalam (oyuncu), Just Me Again Down Here (Earl), Mansalva (Walt), Indie Flower (Evi), Shantell Sans (gazeteci)."""
import cv2, numpy as np, math
from PIL import Image, ImageDraw, ImageFont
K = '/home/claude/aether9/Kaynak_Varliklar/Florida/Defter/'
def egri(a, e, r):      # el titremesi ve bastırma: harfin kendi biçimi her seferinde biraz değişir (yalnız döndürmek yetmez, göz yazı tipini yakalar)
    h, w = a.shape; g = lambda n: cv2.resize(r.normal(0, 1, (n+2, n+2)).astype('f'), (w, h), interpolation=cv2.INTER_CUBIC); X, Y = np.meshgrid(np.arange(w, dtype='f'), np.arange(h, dtype='f')); n = max(3, int(h/e*2.2))
    a = cv2.remap(a, X+g(n)*e*.021, Y+g(n)*e*.018, cv2.INTER_LINEAR); u = cv2.GaussianBlur(a, (0, 0), e*.012); kal = g(n)*.13; return np.clip((u-.5+kal)*3.2+.5, 0, 1)*np.clip(1.04+.16*g(n), .74, 1.25)*(u > .02)
def satir(metin, font, px, tohum):      # bir satırın maskesi, 2 kat büyük; geri: maske, taban çizgisi, genişlik
    k = 2; F = ImageFont.truetype(K+'yazi/%s.ttf' % font, int(px*k)); r = np.random.default_rng(tohum); up, dn = int(px*k*1.25), int(px*k*.55); W = int(F.getlength(metin)*1.1+px*k*2); M = np.zeros((up+dn, W), 'f'); x = px*k*.5; egim = r.normal(0, .004)
    for i, h in enumerate(metin):
        h = h if h != '0' or font != 'sedgwick-ave' else 'O'; ad = F.getlength(metin[i:i+2])-F.getlength(metin[i+1:i+2]) if i+1 < len(metin) else F.getlength(h)
        if h != ' ':
            c = Image.new('L', (int(ad+px*k*1.6), up+dn), 0); ImageDraw.Draw(c).text((px*k*.8, up), h, font=F, fill=255, anchor='ls'); a = np.asarray(c).astype('f')/255; o = 1+r.normal(0, .018); R = cv2.getRotationMatrix2D((px*k*.8, up), r.normal(0, 1.1), o); R[1, 0] += r.normal(0, .015); a = cv2.warpAffine(a, R, (a.shape[1], a.shape[0]), flags=cv2.INTER_LINEAR); a = egri(a, px*k, r)
            y = int(round(r.normal(0, px*k*.010)+egim*x)); x0 = int(round(x-px*k*.8+r.normal(0, px*k*.008))); a = np.roll(a, y, 0)*(1+r.normal(0, .07)); s0, s1 = max(0, x0), min(W, x0+a.shape[1]); M[:, s0:s1] = np.maximum(M[:, s0:s1], a[:, s0-x0:s1-x0])
        x += ad*(1+r.normal(0, .012))
    M = M[:, :int(x+px*k*.5)]; return cv2.resize(M, (M.shape[1]//k, M.shape[0]//k), interpolation=cv2.INTER_AREA), up//k, px*.5
def sayfa(w, h, satirlar, tohum=1):      # satirlar: (x, y, metin, font, px); geri: h x w x 3 (R yazı, G çizik, B sıra)
    O = np.zeros((h, w, 3), 'f')
    for i, (x, y, t, f, px) in enumerate(satirlar):
        if not t: continue
        m, tb, sol = satir(t, f, px, tohum*100+i); x0, y0 = int(x-sol), int(y-tb); hh, ww = min(m.shape[0], h-y0), min(m.shape[1], w-x0); a = O[y0:y0+hh, x0:x0+ww]; a[..., 0] = np.maximum(a[..., 0], m[:hh, :ww]); r = np.random.default_rng(tohum*1000+i)
        g = Image.new('L', (w, h), 0); d = ImageDraw.Draw(g); xa, xb = x-px*.25, x+m.shape[1]-2*sol+px*.25; P = [(xa+(xb-xa)*u, y-px*.27+px*.10*math.sin(u*3+r.uniform(0, 3))-px*.10*u+r.normal(0, px*.006)) for u in np.linspace(0, 1, 14)]; d.line(P, fill=255, width=max(3, int(px*.075)), joint='curve'); O[..., 1] = np.maximum(O[..., 1], cv2.GaussianBlur(np.asarray(g).astype('f')/255, (0, 0), .7))
        yb = int(y-px*1.05), int(y+px*.48); O[max(0, yb[0]):yb[1], :, 2] = (i+.5)/16.
    return np.clip(O, 0, 1)
def kalem(sf, O, goster=99, cizik=(), renk=(52, 50, 54), koyu=.88):      # ön izleme: oyunun malzemesindeki hesabın aynısı
    h, w = sf.shape[:2]; g = cv2.cvtColor(sf, cv2.COLOR_BGR2GRAY).astype('f'); d = g-cv2.GaussianBlur(g, (0, 0), 3); d /= d.std()+1e-3; rg = np.random.default_rng(2); t = cv2.GaussianBlur(rg.normal(0, 1, (h, w)).astype('f'), (0, 0), .8); t /= t.std(); b = cv2.GaussianBlur(rg.normal(0, 1, (h, w)).astype('f'), (0, 0), 28); b /= b.std(); s = np.floor(O[..., 2]*16)
    m = O[..., 0]*(s < goster); m = np.maximum(m, O[..., 1]*np.isin(s, cizik)); a = np.clip(m*koyu*(1+.10*b)-np.clip(.24*(.6*t-.5*d)+.02, 0, .6)-np.clip(.20*t-.12, 0, .45), 0, 1)[..., None]; a *= (m > .02)[..., None]; iz = cv2.GaussianBlur(m, (0, 0), 1.6); yon = (np.roll(iz, 1, 0)-np.roll(iz, -1, 0))[..., None]; sf = sf*(1+.10*yon)
    return np.clip(sf*(1-a)+np.float32(renk)[::-1]*a, 0, 255).astype('uint8')
