"""Sol sayfadaki yol krokisi: kişinin kendi eliyle, gerçek yolun üstünden (A9Recovery.cpp Way, A9PaperRound.cpp Homes; metre, y güneye). Oran bilerek serbesttir: insan kroki çizer.
kroki(ad, dil, W2, H2, en) -> W2/2 x H2 maske (0-1)."""
import math, cv2, numpy as np
from yazi import satir
WAY = [(-620, -1312.5), (-704, -1294), (-728, -1282), (-848, -1279), (-865, -1262), (-865, -948), (-848, -930), (-400, -931), (60, -935), (140, -912), (158, -850), (146, -770), (160, -749.5), (740, -741.5), (784, -738.6), (800, -755), (800.5, -786), (784, -805), (745, -806)]
D = lambda *a: a      # (EN, DA, TR)
RIHTIM, EV, KAPI, GARAJ, BUR = D('quay', 'kaj', 'rıhtım'), D('home', 'hjem', 'ev'), D('gate', 'port', 'kapı'), D('garage', 'værksted', 'garaj'), D('HERE', 'HER', 'BURADA')
KROKI = {
 'Earl': dict(yol=[(-560, -815), (-564, -927), (-848, -930), (-865, -948), (-865, -1262), (-848, -1279), (-728, -1282), (-640, -1296)], su=-1350, kutu=[(-560, -790, 34, EV, 0, 74)], carpi=[(-600, -1306, D('crane', 'kran', 'vinç'), 60, 62)]),
 'Eddie': dict(yol=WAY, su=-1370, kutu=[(745, -837, 60, D('BAY 3',)*3, -14, -62)], carpi=[], yaz=[(-520, -1205, RIHTIM), (610, -640, KAPI), (-330, -850, D('slow!', 'langsomt!', 'yavaş!'))], cizgi=[[(735, -770), (735, -705)]]),
 'Walt': dict(yol=[(-898, -1030), (-866, -1028), (-865, -948), (-848, -930), (-400, -931), (60, -935), (140, -912), (158, -850), (146, -770), (160, -749.5), (740, -741.5), (800, -755), (784, -805)], su=None, kutu=[(-930, -1040, 40, GARAJ, 60, -70), (745, -837, 60, D('BAY 3',)*3, -14, -62)], carpi=[(-60, -933, D('Eddie',)*3, 0, -80)]),
 'Gazeteci': dict(yol=[(-350, -1262), (-350, -935), (-564, -929), (-561, -826)], su=-1330, kutu=[(-400, -1170, 26, D('1',)*3, -34, 0), (-300, -1052, 26, D('2',)*3, 36, 0), (-478, -880, 26, D('3',)*3, 34, 26), (-560, -792, 30, D('4  Earl',)*3, 0, 52)], carpi=[])}
class K_:
    def __init__(s, w, h, r, px): s.O = np.zeros((h, w), 'f'); s.r = r; s.px = px
    def ciz(s, P, kal=1., koyu=.92):      # titrek kalem çizgisi: eşit aralık, yavaş sapma, bastırma değişir
        P = np.array(P, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(4, int(L[-1]/7)); u = np.linspace(0, L[-1], n); Q = np.stack([np.interp(u, L, P[:, k]) for k in (0, 1)], 1); m = max(3, n//14); g = lambda: np.interp(np.arange(n), np.linspace(0, n-1, m+1), s.r.normal(0, 1, m+1)); a = s.px*.055
        for k in (0, 1): Q[:, k] = cv2.GaussianBlur(Q[:, k].astype('f')[:, None], (1, 0) if 0 else (1, 9), 2.2)[:, 0]+g()*a; Q[[0, -1]] = Q[[1, -2]]
        b = np.clip(.95+.16*g(), .6, 1.15); M = np.zeros_like(s.O)
        for i in range(n-1): cv2.line(M, tuple(np.int32(Q[i]*8)), tuple(np.int32(Q[i+1]*8)), float(b[i]*koyu), max(2, int(round(s.px*.062*kal*(.8+.35*b[i])))), cv2.LINE_AA, 3)
        s.O = np.maximum(s.O, cv2.GaussianBlur(M, (0, 0), .8))
    def yaz(s, x, y, t, font, px, th):      # x, y: yazının ortası, taban
        m, tb, sol = satir(t, font, px, th); h, w = s.O.shape; x0 = int(np.clip(x-m.shape[1]/2, 4, w-m.shape[1]-4)); y0 = int(np.clip(y-tb, 2, h-m.shape[0]-2)); a = s.O[y0:y0+m.shape[0], x0:x0+m.shape[1]]; np.maximum(a, m[:a.shape[0], :a.shape[1]]*.95, out=a)
def kroki(ad, di, W2, H2, q):
    k = KROKI.get(ad)
    if not k: return None
    w, h = W2//2, H2; r = np.random.default_rng(sum(map(ord, ad))); px = q['px']*0+W2*.030; S = K_(w, h, r, px*1.5); font = q['font']; yb = {'just-me-again-down-here': 1.75, 'mansalva': 1.05, 'shantell-sans': .95}.get(font, 1.)
    A = np.array(k['yol']+[(x, y) for x, y, *_ in k['kutu']+k['carpi']], float); lo, hi = A.min(0), A.max(0); alan = (.13*w, .20*h, .84*w, .66*h); sx = (alan[2]-alan[0])/max(hi[0]-lo[0], 1); sy = min((alan[3]-alan[1])/max(hi[1]-lo[1], 1), sx*2.1); oy = alan[1]+((alan[3]-alan[1])-(hi[1]-lo[1])*sy)/2; T = lambda p: (alan[0]+(p[0]-lo[0])*sx, oy+(p[1]-lo[1])*sy)
    Q = [T(p) for p in k['yol']]; S.ciz(Q, 1.25); a, b = np.array(Q[-2]), np.array(Q[-1]); d = (b-a)/max(np.linalg.norm(b-a), 1e-6); n = np.array([-d[1], d[0]]); [S.ciz([b, b-d*px*.75+n*px*.42*s_], 1.1) for s_ in (-1, 1)]
    if k['su'] is not None:
        for j in range(3): y = T((0, k['su']))[1]-j*px*.62; u = np.linspace(alan[0]+j*px*1.2, alan[0]+(alan[2]-alan[0])*(.62-j*.08), 60); S.ciz(np.stack([u, y+np.sin(u/px*2.4+j)*px*.13], 1), .75, .7)
    m1 = lambda v: v*px/40.
    for x, y, b_, t, dx, dy in k['kutu']:
        c = np.array(T((x, y))); z = max(px*.55, b_*sx*.5) if b_ else px*.5; S.ciz([c+(-z, -z*.8), c+(z, -z*.8), c+(z, z*.8), c+(-z, z*.8), c+(-z, -z*.86)], 1.)
        if t: S.yaz(c[0]+m1(dx), c[1]+m1(dy)+px*.3, t[di], font, int(px*1.15*yb), 700+int(abs(x)))
    for x, y, t, dx, dy in k['carpi']: c = np.array(T((x, y))); z = px*.5; S.ciz([c-z, c+z], 1.5); S.ciz([c+(z, -z), c+(-z, z)], 1.5); S.yaz(c[0]+m1(dx), c[1]+m1(dy)+px*.3, t[di], font, int(px*1.15*yb), 800+int(abs(x)))
    for x, y, t in k.get('yaz', []): c = T((x, y)); S.yaz(c[0], c[1], t[di], font, int(px*1.05*yb), 900+int(abs(x)))
    for L in k.get('cizgi', []): S.ciz([T(p) for p in L], 1.1)
    c = np.array((w*.80, h*.115)); S.ciz([c+(0, px*1.2), c-(0, px*.9)], .9); [S.ciz([c-(0, px*.9), c+(s_*px*.36, -px*.25)], .9) for s_ in (-1, 1)]; S.yaz(c[0], c[1]-px*1.05, 'N', font, int(px*yb), 5); return np.clip(S.O, 0, 1)
