# Aether9 armalari: isleme (nakis) gorunumlu gorev armalari, atolye parcalari, metal rozetler, madalyalar ve ucus tulumu cizimi.
# Hepsi bu betigin kendi cizimidir: gercek bir kurumun armasi, muhru ya da logosu kopyalanmaz.
# Kullanim: python3 a9_kr_arma.py <cikti klasoru>
import sys, math, numpy as np, cv2, cairocffi as C
OUT = sys.argv[1]; N = 512; CELL = 256
rng = np.random.default_rng(1969)
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
NOISE = cv2.GaussianBlur(rng.random((N, N)).astype(np.float32), (0, 0), 1.1); NOISE = (NOISE - NOISE.mean()) / NOISE.std()
def hexc(h): return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32) / 255
P = dict(gece='141c33', lacivert='22376b', mavi='3f6da6', gok='86b2d0', beyaz='ece7da', krem='d9cba6', altin='d2a03a', turuncu='cf6a2c', kirmizi='a8322c', bordo='6b2430', yesil='4d7350', zeytin='6a6a3c', gri='8d9197', koyu='3b4048', siyah='16181c', kum='b69b6e', mor='4a3a66', ay='b9b6ad', aykoyu='8f8c85')
_t = {}
def thread(a, per=4.6):
    k = (round(a), per)
    if k not in _t:
        r = math.radians(a); u = xx * math.cos(r) + yy * math.sin(r); v = -xx * math.sin(r) + yy * math.cos(r)
        s = np.sin(2 * math.pi * (u / per + 0.10 * np.sin(v / 23.0)))
        _t[k] = 0.90 + 0.115 * s + 0.030 * NOISE + 0.035 * np.sin(v / 11.0 + 2.1 * np.floor(u / per))
    return _t[k]
def mask(draw):
    s = C.ImageSurface(C.FORMAT_A8, N, N); c = C.Context(s); c.translate(N / 2, N / 2); c.scale(N / 2 * 0.97, N / 2 * 0.97); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND)
    draw(c); s.flush(); return np.frombuffer(s.get_data(), np.uint8).reshape(N, s.get_stride())[:, :N].astype(np.float32) / 255
class Kumas:
    def __init__(k): k.rgb = np.zeros((N, N, 3), np.float32); k.a = np.zeros((N, N), np.float32); k.clip = None
    def kat(k, m, col, ang=35, raise_=1.0, clip=True, tex=None):
        if clip and k.clip is not None: m = m * k.clip
        h = cv2.GaussianBlur(m, (0, 0), 2.6); gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)
        bev = np.clip(-(gx * 0.7 + gy) * 0.55 * raise_, -0.42, 0.42)
        sh = cv2.GaussianBlur(np.roll(m, (4, 3), (0, 1)), (0, 0), 3.0) * 0.45 * raise_ * (1 - m)
        if k.clip is not None and clip: sh = sh * k.clip
        k.rgb *= (1 - sh)[..., None]
        t = thread(ang) if tex is None else tex
        c = hexc(P.get(col, col))[None, None] * (t + bev)[..., None]
        k.rgb = k.rgb * (1 - m[..., None]) + c * m[..., None]; k.a = np.maximum(k.a, m)
# ------------------------------------------------------------ sekiller
def poly(c, pts, r=0.0):
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
def shape(c, s, k=1.0):
    c.save(); c.scale(k, k)
    if s == 'daire': c.arc(0, 0, 0.98, 0, 7)
    elif s == 'kalkan': c.move_to(-0.84, -0.86); c.curve_to(-0.4, -0.98, 0.4, -0.98, 0.84, -0.86); c.curve_to(0.92, 0.1, 0.62, 0.66, 0, 0.98); c.curve_to(-0.62, 0.66, -0.92, 0.1, -0.84, -0.86); c.close_path()
    elif s == 'ucgen': c.move_to(0, -0.98); c.curve_to(0.16, -0.98, 0.98, 0.52, 0.93, 0.72); c.curve_to(0.86, 0.92, -0.86, 0.92, -0.93, 0.72); c.curve_to(-0.98, 0.52, -0.16, -0.98, 0, -0.98); c.close_path()
    elif s == 'alti': poly(c, [(0.97 * math.sin(math.radians(60 * i)), -0.97 * math.cos(math.radians(60 * i))) for i in range(6)])
    elif s == 'oval': c.save(); c.scale(0.98, 0.74); c.arc(0, 0, 1, 0, 7); c.restore()
    elif s == 'kemer': c.move_to(-0.82, 0.92); c.line_to(-0.82, -0.12); c.arc(0, -0.12, 0.82, math.pi, 0); c.line_to(0.82, 0.92); c.close_path()
    c.restore()
SEKIL = ['daire', 'kalkan', 'ucgen', 'alti', 'oval', 'kemer']
def F(f):
    def d(c): f(c); c.fill()
    return mask(d)
def ST(f, w):
    def d(c): c.set_line_width(w); f(c); c.stroke()
    return mask(d)
def border_tex():
    a = np.arctan2(yy - N / 2, xx - N / 2); s = np.sin(a * 118 + 0.4 * NOISE); return 0.88 + 0.17 * s + 0.03 * NOISE
BT = border_tex()
def zemin(sekil, renk, kenar):
    k = Kumas(); full = F(lambda c: shape(c, sekil)); ic = F(lambda c: shape(c, sekil, 0.905))
    k.clip = full; k.kat(full, renk, 30, 0.2); k.ic = ic; k.kenar = (full, ic, kenar); k.clip = ic; return k
def bitir(k):
    full, ic, kenar = k.kenar; k.clip = None; k.kat(np.clip(full - ic, 0, 1), kenar, 0, 1.6, tex=BT); k.a = full; return k
# ------------------------------------------------------------ yazi
def yay(txt, r, top=True, px=0.135, sp=0.018, cy=0.0):
    def d(c):
        c.select_font_face('Liberation Sans', C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD); c.set_font_size(px)
        w = [c.text_extents(ch)[4] + sp for ch in txt]; tot = sum(w) / r; a = -tot / 2
        for ch, wi in zip(txt, w):
            m = a + wi / 2 / r; c.save()
            if top: c.translate(r * math.sin(m), cy - r * math.cos(m)); c.rotate(m)
            else: c.translate(-r * math.sin(-m), cy + r * math.cos(m)); c.rotate(-m)
            c.move_to(-(wi - sp) / 2, 0 if top else px * 0.72); c.text_path(ch); c.fill(); c.restore(); a += wi / r
    return mask(d)
def duz(txt, y, px=0.13, sp=0.015, x=0.0):
    def d(c):
        c.select_font_face('Liberation Sans', C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD); c.set_font_size(px)
        w = [c.text_extents(ch)[4] + sp for ch in txt]; at = x - sum(w) / 2
        for ch, wi in zip(txt, w): c.move_to(at, y); c.text_path(ch); c.fill(); at += wi
    return mask(d)
# ------------------------------------------------------------ resim ogeleri
def yildiz(c, x, y, r, n=4, q=0.36):
    for i in range(n * 2):
        a = math.pi * i / n; R = r if i % 2 == 0 else r * q; (c.move_to if i == 0 else c.line_to)(x + R * math.sin(a), y - R * math.cos(a))
    c.close_path()
def yildizlar(k, seed, n=9, renk='beyaz', box=(-0.8, -0.75, 0.8, 0.2)):
    r = np.random.default_rng(seed); k.kat(F(lambda c: [yildiz(c, r.uniform(box[0], box[2]), r.uniform(box[1], box[3]), r.uniform(0.022, 0.052)) for _ in range(n)]), renk, 60, 0.6)
def ay(k, x, y, r, seed=1, karanlik=True):
    k.kat(F(lambda c: c.arc(x, y, r, 0, 7)), 'ay', 50); q = np.random.default_rng(seed); al = []
    for _ in range(11):
        a, d = q.uniform(0, 7), math.sqrt(q.uniform(0, 1)) * r * 0.8; al.append((x + d * math.cos(a), y + d * math.sin(a), r * q.uniform(0.05, 0.17)))
    dm = F(lambda c: c.arc(x, y, r, 0, 7)); k.kat(F(lambda c: [(c.new_sub_path(), c.arc(a, b, s, 0, 7)) for a, b, s in al]) * dm, 'aykoyu', 110, 0.7)
    if karanlik: k.rgb *= (1 - 0.42 * dm * np.clip(((xx - N / 2) / (N / 2) - x) / r * 0.9 + 0.15, 0, 1))[..., None]
def dunya(k, x, y, r, seed=3):
    dm = F(lambda c: c.arc(x, y, r, 0, 7)); k.kat(dm, 'mavi', 15); q = np.random.default_rng(seed)
    def kara(c):
        for _ in range(5):
            a, d, s = q.uniform(0, 7), q.uniform(0.1, 0.8) * r, r * q.uniform(0.2, 0.42); cx, cy = x + d * math.cos(a), y + d * math.sin(a)
            for i in range(9): R = s * q.uniform(0.55, 1.1); (c.move_to if i == 0 else c.line_to)(cx + R * math.cos(i * 0.7), cy + R * math.sin(i * 0.7))
            c.close_path()
    k.kat(F(kara) * dm, 'yesil', 70, 0.6)
    def bulut(c):
        for i in range(5): X, Y, L = x + r * q.uniform(-0.7, 0.3), y + r * (-0.62 + i * 0.31), r * q.uniform(0.35, 0.7); c.move_to(X, Y); c.curve_to(X + L * 0.3, Y - r * 0.09, X + L * 0.7, Y + r * 0.09, X + L, Y)
    k.kat(ST(bulut, r * 0.085) * dm, 'beyaz', 0, 0.6)
def yorunge(k, x, y, a, b, ang, w=0.028, renk='altin', bas=0, son=6.283):
    def d(c): c.save(); c.translate(x, y); c.rotate(ang); c.scale(a, b); c.arc(0, 0, 1, bas, son); c.restore()
    k.kat(ST(d, w), renk, 45)
def roket(k, x, y, s, ang=0, alev=True):
    def T(f):
        def g(c): c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s); f(c); c.restore()
        return g
    if alev: k.kat(F(T(lambda c: poly(c, [(-0.11, 0.62), (0.11, 0.62), (0.05, 0.92), (0, 1.12), (-0.05, 0.92)]))), 'turuncu', 0); k.kat(F(T(lambda c: poly(c, [(-0.05, 0.62), (0.05, 0.62), (0, 0.88)]))), 'altin', 0)
    k.kat(F(T(lambda c: poly(c, [(-0.16, 0.6), (-0.30, 0.72), (-0.16, 0.30)]) or poly(c, [(0.16, 0.6), (0.30, 0.72), (0.16, 0.30)]))), 'kirmizi', 20)
    k.kat(F(T(lambda c: c.rectangle(-0.16, -0.05, 0.32, 0.67))), 'beyaz', 90); k.kat(F(T(lambda c: c.rectangle(-0.11, -0.45, 0.22, 0.42))), 'beyaz', 90)
    k.kat(F(T(lambda c: c.rectangle(-0.16, 0.12, 0.32, 0.07) or c.rectangle(-0.11, -0.12, 0.22, 0.06))), 'koyu', 0)
    k.kat(F(T(lambda c: poly(c, [(-0.11, -0.45), (0.11, -0.45), (0.03, -0.72), (-0.03, -0.72)]))), 'gri', 90)
def kapsul(k, x, y, s, ang=0, renk='gri'):
    def T(f):
        def g(c): c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s); f(c); c.restore()
        return g
    k.kat(F(T(lambda c: poly(c, [(-0.17, -0.42), (0.17, -0.42), (0.5, 0.28), (-0.5, 0.28)]))), renk, 90)
    k.kat(F(T(lambda c: (c.move_to(-0.5, 0.28), c.curve_to(-0.3, 0.44, 0.3, 0.44, 0.5, 0.28), c.close_path()))), 'bordo', 0); k.kat(F(T(lambda c: c.arc(0, -0.05, 0.09, 0, 7))), 'gece', 0)
def inisci(k, x, y, s, alev=False):
    def T(f):
        def g(c): c.save(); c.translate(x, y); c.scale(s, s); f(c); c.restore()
        return g
    if alev: k.kat(F(T(lambda c: poly(c, [(-0.10, 0.34), (0.10, 0.34), (0, 0.80)]))), 'turuncu', 0)
    k.kat(ST(T(lambda c: [(c.move_to(q * 0.30, 0.12), c.line_to(q * 0.62, 0.58), c.move_to(q * 0.52, 0.60), c.line_to(q * 0.74, 0.60), c.move_to(q * 0.34, 0.30), c.line_to(q * 0.55, 0.44)) for q in (-1, 1)]), 0.05 * s), 'krem', 45)
    k.kat(F(T(lambda c: poly(c, [(-0.40, 0.04), (0.40, 0.04), (0.40, 0.32), (-0.40, 0.32)]))), 'altin', 20)
    k.kat(F(T(lambda c: poly(c, [(-0.28, 0.02), (-0.36, -0.20), (-0.20, -0.46), (0.20, -0.46), (0.36, -0.20), (0.28, 0.02)]))), 'beyaz', 90)
    k.kat(F(T(lambda c: poly(c, [(-0.22, -0.18), (-0.06, -0.18), (-0.10, -0.32), (-0.19, -0.32)]) or poly(c, [(0.22, -0.18), (0.06, -0.18), (0.10, -0.32), (0.19, -0.32)]))), 'gece', 0)
def ufuk(k, y, renk='ay', e=0.10): k.kat(F(lambda c: (c.move_to(-1.1, 1.1), c.line_to(-1.1, y + e), c.curve_to(-0.4, y - e, 0.4, y - e, 1.1, y + e), c.line_to(1.1, 1.1), c.close_path())), renk, 8)
def parasut(k, x, y, s, renkler=('turuncu', 'beyaz')):
    k.kat(ST(lambda c: [(c.move_to(x + q * s * 0.5, y), c.line_to(x, y + s * 0.95)) for q in (-1, -0.4, 0.4, 1)], 0.014), 'krem', 0)
    for i in range(5):
        a0, a1 = math.pi + i * math.pi / 5, math.pi + (i + 1) * math.pi / 5; k.kat(F(lambda c: (c.move_to(x, y), c.arc(x, y, s * 0.55, a0, a1), c.close_path())), renkler[i % 2], 90)
def dalga(k, y, renk='mavi', acik='gok'):
    k.kat(F(lambda c: c.rectangle(-1.1, y, 2.2, 1.2)), renk, 5)
    for j in range(3): k.kat(ST(lambda c: [(c.new_sub_path(), c.arc(-0.95 + i * 0.27 + (j % 2) * 0.13, y + 0.10 + j * 0.15, 0.13, 0.4, 2.74)) for i in range(8)], 0.026), acik, 20)
def fener(k, pts): k.kat(ST(lambda c: [(c.move_to(x, y), c.line_to(x, y - 0.20)) for x, y in pts], 0.026), 'krem', 0); k.kat(F(lambda c: [yildiz(c, x, y - 0.23, 0.075, 6, 0.5) for x, y in pts]), 'turuncu', 0)
def kubbe(k, x, y, r):
    k.kat(F(lambda c: (c.arc(x, y, r, math.pi, 0), c.close_path())), 'krem', 0); k.kat(ST(lambda c: [(c.new_sub_path(), c.move_to(x - math.sqrt(max(r * r - (r * t) ** 2, 0)), y - r * t), c.line_to(x + math.sqrt(max(r * r - (r * t) ** 2, 0)), y - r * t)) for t in (0.25, 0.5, 0.75)], 0.012), 'kum', 0)
    k.kat(F(lambda c: c.rectangle(x - r * 0.18, y - r * 0.42, r * 0.36, r * 0.42)), 'koyu', 90)
def canak(k, x, y, s, ang=-0.7):
    def T(f):
        def g(c): c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s); f(c); c.restore()
        return g
    k.kat(ST(lambda c: (c.move_to(x, y), c.line_to(x, y + s * 0.8), c.move_to(x - s * 0.3, y + s * 0.8), c.line_to(x + s * 0.3, y + s * 0.8)), 0.05 * s + 0.01), 'gri', 0)
    k.kat(F(T(lambda c: (c.arc(0, -0.1, 0.55, 0, math.pi), c.close_path()))), 'beyaz', 90); k.kat(ST(T(lambda c: (c.move_to(0, -0.1), c.line_to(0, -0.5))), 0.03), 'gri', 0)
def istasyon(k, x, y, s):
    k.kat(F(lambda c: [c.rectangle(x + q * s * 0.95 - s * 0.32, y - s * 0.20, s * 0.64, s * 0.40) for q in (-1, 1)]), 'lacivert', 90); k.kat(ST(lambda c: [(c.move_to(x + q * s * 0.95 - s * 0.32 + i * s * 0.16, y - s * 0.20), c.line_to(x + q * s * 0.95 - s * 0.32 + i * s * 0.16, y + s * 0.20)) for q in (-1, 1) for i in range(5)], 0.010), 'altin', 0)
    k.kat(F(lambda c: c.rectangle(x - s * 0.7, y - s * 0.05, s * 1.4, s * 0.10)), 'gri', 0); k.kat(F(lambda c: c.rectangle(x - s * 0.17, y - s * 0.62, s * 0.34, s * 1.24)), 'beyaz', 90); k.kat(F(lambda c: c.rectangle(x - s * 0.17, y - s * 0.14, s * 0.34, s * 0.08) or c.rectangle(x - s * 0.17, y + s * 0.30, s * 0.34, s * 0.08)), 'kirmizi', 0)
def ok(k, p0, p1, p2, renk='kirmizi', w=0.05):
    k.kat(ST(lambda c: (c.move_to(*p0), c.curve_to(*p1, *p1, *p2)), w), renk, 45); a = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    k.kat(F(lambda c: poly(c, [(p2[0] + 0.13 * math.cos(a), p2[1] + 0.13 * math.sin(a)), (p2[0] + 0.09 * math.cos(a + 2.0), p2[1] + 0.09 * math.sin(a + 2.0)), (p2[0] + 0.09 * math.cos(a - 2.0), p2[1] + 0.09 * math.sin(a - 2.0))])), renk, 45)
def isinlar(k, x, y, renk, n=14, r0=0.2, r1=1.6): k.kat(F(lambda c: [poly(c, [(x + r0 * math.cos(a - 0.03), y + r0 * math.sin(a - 0.03)), (x + r1 * math.cos(a - 0.09), y + r1 * math.sin(a - 0.09)), (x + r1 * math.cos(a + 0.09), y + r1 * math.sin(a + 0.09)), (x + r0 * math.cos(a + 0.03), y + r0 * math.sin(a + 0.03))]) for a in [2 * math.pi * i / n for i in range(n)]]), renk, 45, 0.4)
def plazma(k, x, y, s, ang):
    def T(f):
        def g(c): c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s); f(c); c.restore()
        return g
    for w, r in ((1.0, 'kirmizi'), (0.72, 'turuncu'), (0.42, 'altin')): k.kat(F(T(lambda c: (c.move_to(-0.62 * w, 0.30), c.curve_to(-0.5 * w, 0.75 * w + 0.1, 0.5 * w, 0.75 * w + 0.1, 0.62 * w, 0.30), c.curve_to(0.5 * w, -0.4, 0.2 * w, -1.0 - w * 0.6, 0, -1.3 - w * 0.6), c.curve_to(-0.2 * w, -1.0 - w * 0.6, -0.5 * w, -0.4, -0.62 * w, 0.30), c.close_path()))), r, 90, 0.7)
# ------------------------------------------------------------ gorev armalari: (kimlik, sekil, zemin, kenar, ciz, ust yazi, alt yazi)
def A(f): return f
def d_exp(k): yildizlar(k, 2, 8); dunya(k, -0.46, 0.30, 0.34); ay(k, 0.44, -0.24, 0.27, 5); yorunge(k, 0, 0.02, 0.80, 0.42, -0.55, 0.030); roket(k, 0.02, 0.02, 0.34, 0.75, False)
def d_mh(k): yildizlar(k, 4, 7); ay(k, -0.38, -0.12, 0.34, 7); dunya(k, 0.42, 0.20, 0.26, 5); ok(k, (-0.30, 0.42), (0.02, 0.62), (0.20, 0.44), 'turuncu')
def d_pu(k): isinlar(k, 0, 0.05, 'lacivert', 16); k.kat(F(lambda c: c.arc(0, 0.05, 0.40, 0, 7)), 'koyu', 0); k.kat(ST(lambda c: c.arc(0, 0.05, 0.40, 0, 7), 0.05), 'altin', 0); k.kat(ST(lambda c: (c.arc(0, 0.07, 0.19, -0.95, 4.09)), 0.07), 'yesil', 0); k.kat(ST(lambda c: (c.move_to(0, -0.20), c.line_to(0, 0.06)), 0.07), 'yesil', 0)
def d_de(k): yildizlar(k, 6, 9, box=(-0.8, -0.7, 0.8, -0.1)); ufuk(k, 0.46); ok(k, (-0.70, -0.42), (-0.05, -0.42), (-0.02, 0.0), 'altin', 0.034); inisci(k, 0.02, 0.06, 0.44, True)
def d_ap(k): ufuk(k, 0.52); yildizlar(k, 8, 6, box=(-0.7, -0.7, 0.7, -0.3)); k.kat(ST(lambda c: [(c.move_to(-0.62 + i * 0.17, 0.50), c.line_to(-0.16 + i * 0.045, -0.30)) for i in range(8)], 0.016), 'altin', 0, 0.5); inisci(k, 0, -0.06, 0.42, True)
def d_re(k): plazma(k, 0.02, 0.10, 0.50, 0.62); kapsul(k, 0.05, 0.10, 0.52, 0.62)
def d_st(k): dunya(k, 0, 1.02, 0.82, 9); yildizlar(k, 10, 8, box=(-0.8, -0.7, 0.8, 0.0)); istasyon(k, 0, -0.08, 0.50)
def d_dh(k): yildizlar(k, 12, 12, box=(-0.7, -0.75, 0.7, 0.3)); ay(k, 0, 0.16, 0.50, 11, True); k.rgb *= (1 - 0.72 * F(lambda c: c.arc(0.10, 0.12, 0.50, 0, 7)) * k.ic)[..., None]; k.kat(ST(lambda c: c.arc(0, 0.16, 0.50, 1.7, 4.2), 0.035), 'altin', 0); canak(k, 0.12, 0.08, 0.34)
def d_pp(k): ufuk(k, 0.30, 'aykoyu', 0.02); k.kat(ST(lambda c: [(c.new_sub_path(), c.save(), c.translate(0, 0.42), c.scale(1, 0.42), c.arc(0, 0, r, 0, 7), c.restore()) for r in (0.18, 0.38, 0.58)], 0.03), 'kirmizi', 0); fener(k, [(-0.56, 0.42), (0.56, 0.42), (-0.30, 0.66), (0.30, 0.66)]); inisci(k, 0, -0.10, 0.40, True)
def d_sk(k): k.kat(F(lambda c: c.arc(0, 0.06, 0.44, 0, 7)), 'beyaz', 0); k.kat(ST(lambda c: [(c.move_to(0.36 * math.cos(a), 0.10 + 0.36 * math.sin(a)), c.line_to(0.42 * math.cos(a), 0.10 + 0.42 * math.sin(a))) for a in [math.pi + i * math.pi / 8 for i in range(9)]], 0.03), 'koyu', 0); k.kat(F(lambda c: (c.move_to(0, 0.10), c.arc(0, 0.10, 0.36, math.pi, math.pi * 1.25), c.close_path())), 'kirmizi', 0); k.kat(ST(lambda c: (c.move_to(0, 0.10), c.line_to(-0.31, -0.02)), 0.045), 'siyah', 0); k.kat(duz('E', 0.38, 0.16, x=-0.22) + duz('F', 0.38, 0.16, x=0.22), 'koyu', 0)
def d_ra(k): yildizlar(k, 14, 5, box=(-0.7, -0.6, 0.7, -0.2)); canak(k, 0, 0.06, 0.62, -0.5); k.kat(ST(lambda c: (c.move_to(-0.55, 0.62), c.line_to(0.55, -0.48)), 0.085), 'kirmizi', 45)
def d_sp(k): k.kat(ST(lambda c: [(c.move_to(-0.9, -0.55 + i * 0.12), c.curve_to(-0.2, -0.5 + i * 0.13, 0.2, 0.1 + i * 0.1, 0.35, 0.9)) for i in (0, 4)], 0.02), 'krem', 0); plazma(k, 0.08, 0.16, 0.42, 0.30); kapsul(k, 0.09, 0.16, 0.44, 0.30)
def d_sh(k): dunya(k, 0, 1.12, 0.92, 21); ok(k, (-0.78, 0.12), (0.0, 0.36), (0.58, -0.20), 'altin', 0.034); kapsul(k, -0.10, 0.02, 0.38, 1.2)
def d_tm(k): dalga(k, 0.52); parasut(k, -0.30, -0.12, 0.52); parasut(k, 0.30, -0.12, 0.52); kapsul(k, 0, 0.32, 0.30)
def d_fc(k): isinlar(k, 0, 0.9, 'turuncu', 22, 0.1, 2.0); k.kat(F(lambda c: c.rectangle(-1, 0.62, 2, 0.5)), 'koyu', 0); roket(k, 0, -0.06, 0.60)
def d_lf(k): dalga(k, 0.46); parasut(k, 0, -0.18, 0.78); kapsul(k, 0, 0.26, 0.38)
def d_ha(k): plazma(k, 0, 0.18, 0.62, 0); kapsul(k, 0, 0.18, 0.62)
def d_cc(k): yildizlar(k, 16, 9); kapsul(k, -0.34, 0.06, 0.52, 1.57); kapsul(k, 0.34, 0.06, 0.52, -1.57, 'beyaz'); k.kat(F(lambda c: yildiz(c, 0, 0.06, 0.16, 8, 0.4)), 'altin', 0)
def d_db(k): k.kat(F(lambda c: poly(c, [(0.10, -0.55), (-0.32, 0.12), (-0.04, 0.12), (-0.14, 0.62), (0.34, -0.10), (0.05, -0.10), (0.26, -0.55)])), 'altin', 30, 1.4)
def d_sg(k): ufuk(k, 0.38); fener(k, [(-0.50, 0.50), (0.50, 0.50)]); inisci(k, 0, 0.02, 0.50); k.kat(F(lambda c: [(c.new_sub_path(), c.arc(x, 0.44, 0.07, 0, 7)) for x in (-0.30, -0.20, 0.20, 0.30)]), 'krem', 0, 0.5)
def d_bm(k): yildizlar(k, 18, 8); dunya(k, 0.52, -0.40, 0.16, 7); ay(k, -0.06, 0.12, 0.46, 13); yorunge(k, -0.06, 0.12, 0.66, 0.24, -0.35, 0.034, 'altin', -0.2, 3.3); kapsul(k, -0.66, 0.36, 0.20, -1.2)
def d_ua(k): ufuk(k, 0.52); yildizlar(k, 20, 8, box=(-0.7, -0.6, 0.7, 0)); dunya(k, 0.46, -0.36, 0.17, 5); ok(k, (-0.02, 0.36), (-0.02, 0.0), (0.22, -0.34), 'turuncu'); inisci(k, -0.05, 0.36, 0.30)
def d_dp(k): yildizlar(k, 22, 7, box=(-0.7, -0.7, 0.7, -0.2)); k.kat(F(lambda c: poly(c, [(-1, 0.38), (-0.62, -0.10), (-0.30, 0.24), (-0.05, -0.02), (0.22, 0.32), (0.6, 0.0), (1, 0.4), (1, 1), (-1, 1)])), 'gri', 60); ufuk(k, 0.50); k.kat(F(lambda c: poly(c, [(0.30, 0.52), (0.55, 0.50), (0.46, 0.70), (0.66, 1.0), (0.34, 1.0)])), 'koyu', 20); inisci(k, -0.12, 0.12, 0.40, False)
def d_b1(k): ufuk(k, 0.34); yildizlar(k, 24, 7, box=(-0.7, -0.7, 0.7, -0.1)); dunya(k, 0.42, -0.42, 0.15, 5); kubbe(k, 0, 0.44, 0.42)
def d_b2(k): ufuk(k, 0.30); yildizlar(k, 26, 7, box=(-0.7, -0.7, 0.7, -0.1)); [kubbe(k, x, y, r) for x, y, r in ((-0.44, 0.40, 0.24), (0.42, 0.38, 0.26), (0, 0.54, 0.32))]; canak(k, 0.02, -0.06, 0.26); k.kat(ST(lambda c: c.arc(0, 0.62, 0.92, 3.6, 5.82), 0.035), 'altin', 0)
def d_ge(k): k.kat(F(lambda c: poly(c, [(-0.40, -0.18), (0.05, -0.44), (0.46, -0.14), (0.38, 0.34), (-0.10, 0.52), (-0.46, 0.26)])), 'gri', 20); k.kat(F(lambda c: poly(c, [(0.05, -0.44), (0.46, -0.14), (0.02, 0.04)])), 'ay', 70); k.kat(F(lambda c: poly(c, [(0.02, 0.04), (0.46, -0.14), (0.38, 0.34), (-0.10, 0.52)])), 'koyu', 120); k.kat(F(lambda c: [yildiz(c, x, y, 0.07, 4, 0.3) for x, y in ((-0.2, -0.05), (0.18, 0.24), (0.14, -0.2))]), 'altin', 0)
def d_wk(k): isinlar(k, 0, 0.0, 'bordo', 14); k.kat(F(lambda c: poly(c, [(-0.40, -0.26), (0.40, -0.26), (0.26, 0.30), (-0.26, 0.30)])), 'koyu', 90); k.kat(F(lambda c: (c.save(), c.translate(0, -0.26), c.scale(1, 0.24), c.arc(0, 0, 0.40, 0, 7), c.restore())), 'turuncu', 0); k.kat(F(lambda c: (c.save(), c.translate(0, -0.26), c.scale(1, 0.24), c.arc(0, 0, 0.26, 0, 7), c.restore())), 'altin', 0); k.kat(F(lambda c: [poly(c, [(x - 0.13, 0.62), (x + 0.13, 0.62), (x + 0.09, 0.46), (x - 0.09, 0.46)]) for x in (-0.30, 0, 0.30)]), 'gri', 0)
def d_op(k): k.kat(ST(lambda c: [(c.move_to(-0.9, y), c.line_to(0.9, y)) for y in np.arange(-0.6, 0.7, 0.2)] + [(c.move_to(x, -0.9), c.line_to(x, 0.9)) for x in np.arange(-0.6, 0.7, 0.2)], 0.010), 'mavi', 0, 0.3); dunya(k, -0.40, 0.26, 0.20); ay(k, 0.42, -0.28, 0.15, 3); ok(k, (-0.20, 0.26), (0.36, 0.30), (0.42, -0.02), 'altin', 0.034); k.kat(ST(lambda c: (c.move_to(-0.36, -0.42), c.line_to(-0.08, -0.42), c.move_to(-0.22, -0.56), c.line_to(-0.22, -0.28)), 0.04), 'beyaz', 0)
def d_vs(k): ufuk(k, 0.44); dunya(k, 0.34, -0.30, 0.18, 5); k.kat(F(lambda c: [(c.save(), c.translate(x, y), c.rotate(0.15), c.scale(1, 1.9), c.new_sub_path(), c.arc(0, 0, 0.065, 0, 7), c.restore()) for x, y in ((-0.45, 0.80), (-0.24, 0.66), (-0.12, 0.88), (0.06, 0.60), (0.20, 0.78))]), 'koyu', 0, 0.6); k.kat(ST(lambda c: (c.move_to(-0.22, 0.52), c.line_to(-0.22, -0.34)), 0.03), 'krem', 0); k.kat(F(lambda c: c.rectangle(-0.21, -0.34, 0.36, 0.22)), 'turuncu', 0)
ARMA = [
 ('Expedition', 'daire', 'gece', 'altin', d_exp, 'THE COMPLETE EXPEDITION', 'AETHER9'), ('MoonHome', 'oval', 'lacivert', 'krem', d_mh, 'MOON AND HOME', ''), ('PowerUp', 'alti', 'gece', 'turuncu', d_pu, 'COLD COCKPIT', ''),
 ('Descent', 'daire', 'gece', 'gri', d_de, 'LUNAR DESCENT', ''), ('Approach', 'ucgen', 'lacivert', 'altin', d_ap, '', 'FINAL APPROACH'), ('Return', 'daire', 'bordo', 'altin', d_re, 'EARTH RETURN', ''),
 ('Station', 'oval', 'gece', 'gok', d_st, 'MERIDIAN STATION', ''), ('DarkHorizon', 'kalkan', 'siyah', 'altin', d_dh, 'DARK HORIZON', ''), ('Pinpoint', 'daire', 'lacivert', 'kirmizi', d_pp, 'PINPOINT', ''),
 ('ShortTanks', 'alti', 'turuncu', 'koyu', d_sk, 'SHORT TANKS', ''), ('RadarOut', 'daire', 'koyu', 'kirmizi', d_ra, 'RADAR SILENCE', ''), ('Steep', 'ucgen', 'gece', 'kirmizi', d_sp, '', 'STEEP'),
 ('Shallow', 'oval', 'gece', 'altin', d_sh, 'SHALLOW CORRIDOR', ''), ('TwoMains', 'daire', 'gok', 'turuncu', d_tm, 'TWO GOOD MAINS', ''), ('CFirstOrbit', 'kemer', 'lacivert', 'krem', d_fc, 'FIRST CLIMB', ''),
 ('CReturn', 'kemer', 'gok', 'lacivert', d_lf, 'THE LONG FALL', ''), ('CSteep', 'kalkan', 'gece', 'turuncu', d_ha, 'HEAVY AIR', ''), ('CDocking', 'oval', 'lacivert', 'altin', d_cc, 'CLOSE COMPANY', ''),
 ('CEmergency', 'alti', 'siyah', 'altin', d_db, 'DARK BUS', ''), ('CSoft', 'daire', 'zeytin', 'krem', d_sg, 'SOFT GROUND', ''), ('CFarSide', 'daire', 'siyah', 'krem', d_bm, 'BEHIND THE MOON', ''),
 ('CRehearsal', 'kalkan', 'lacivert', 'gri', d_ua, 'UP AGAIN', ''), ('CLanding', 'daire', 'mor', 'altin', d_dp, 'DOWN TO THE PLAIN', ''), ('Base1', 'kemer', 'gece', 'kum', d_b1, 'FIRST SHELTER', ''),
 ('Base2', 'daire', 'gece', 'altin', d_b2, 'TEN BUILDINGS', 'MOONBASE'), ('Geology', 'alti', 'yesil', 'krem', d_ge, 'LUNAR SURVEY', ''), ('Plant', 'kalkan', 'kirmizi', 'gri', d_wk, 'LUNAR METAL', ''),
 ('Ops', 'daire', 'lacivert', 'krem', d_op, 'FLIGHT PLANS', 'OPS-01'), ('Career', 'kalkan', 'bordo', 'altin', None, 'TWELVE YEARS', '1957 - 1969'), ('Traces', 'oval', 'koyu', 'krem', d_vs, 'OLD SIGNALS', '')]
def d_ca(k):
    dunya(k, -0.36, 0.42, 0.24, 3); ay(k, 0.38, -0.20, 0.20, 9); ok(k, (-0.30, 0.14), (-0.22, -0.30), (0.10, -0.26), 'altin', 0.034)
    k.kat(F(lambda c: [yildiz(c, 0.62 * math.sin(a), 0.02 - 0.62 * math.cos(a), 0.055, 5, 0.42) for a in [2.45 + i * 0.27 for i in range(6)]]), 'krem', 0)
def arma(t):
    id_, s, z, ke, f, ust, alt = t; k = zemin(s, z, ke); (f or d_ca)(k); yc = 'krem' if z not in ('gok',) else 'gece'
    if ke in ('krem',) and z == 'zeytin': yc = 'krem'
    if ust:
        r = {'daire': 0.70, 'oval': 1.25, 'alti': 1.5, 'kalkan': 1.9, 'kemer': 0.60, 'ucgen': 1}[s]; cy = {'oval': 0.80, 'alti': 0.98, 'kalkan': 1.22, 'kemer': -0.10}.get(s, 0.0); px = 0.135 if len(ust) < 14 else (0.118 if len(ust) < 18 else 0.10)
        if s == 'alti': px = 0.115
        m = yay(ust, r, True, px, cy=cy); k.kat(cv2.dilate(m, np.ones((17, 17))), z, 30, 0.15); k.kat(m, yc, 90, 1.2)
    if alt:
        if s == 'ucgen' or s == 'kalkan': m = duz(alt, 0.70 if s == 'ucgen' else 0.46, 0.125 if s == 'ucgen' else 0.115, x=0 if s == 'ucgen' else 0.14)
        else: m = yay(alt, 0.70, False, 0.125)
        k.kat(cv2.dilate(m, np.ones((17, 17))), z, 30, 0.15); k.kat(m, yc, 90, 1.2)
    return bitir(k)
def cell(rgb, a):
    im = np.dstack([np.clip(rgb, 0, 1) ** 1.0, a]); im[..., :3] = im[..., :3] * (a[..., None] > 0.002)
    pm = np.dstack([im[..., :3] * a[..., None], a]); s = cv2.resize(pm, (CELL, CELL), interpolation=cv2.INTER_AREA); al = s[..., 3:4]; c = np.where(al > 1e-3, s[..., :3] / np.maximum(al, 1e-3), 0)
    # saydam yerler komsu renkle dolar: dokuda koyu kenar olmaz
    k = cv2.GaussianBlur(np.dstack([c * al, al]), (0, 0), 6); fill = k[..., :3] / np.maximum(k[..., 3:4], 1e-3); c = np.where(al > 0.02, c, fill)
    return (np.clip(np.dstack([c, al]), 0, 1) * 255 + 0.5).astype(np.uint8)
# ------------------------------------------------------------ atolye: beyaz parcalar (oyunda boyanir)
def beyaz(m, tex, raise_=1.0):
    k = Kumas(); k.kat(m, 'ffffff', 0, raise_, False, tex); k.a = m; return cell(k.rgb * 0.94, m)
SIMGE = ['ay', 'dunya', 'inisci', 'roket', 'kapsul', 'yildiz', 'yorunge', 'parasut', 'kubbe', 'canak', 'simsek', 'kaya']
def simge(n):
    f = {'yildiz': lambda c: yildiz(c, 0, 0, 0.55, 5, 0.40), 'simsek': lambda c: poly(c, [(0.12, -0.6), (-0.36, 0.12), (-0.05, 0.12), (-0.16, 0.66), (0.38, -0.12), (0.05, -0.12), (0.28, -0.6)])}
    if n in f: return beyaz(F(f[n]), thread(45), 1.3)
    k = Kumas()
    {'ay': lambda: ay(k, 0, 0, 0.55, 5, False), 'dunya': lambda: dunya(k, 0, 0, 0.55), 'inisci': lambda: inisci(k, 0, -0.04, 0.82), 'roket': lambda: roket(k, 0, -0.10, 0.62), 'kapsul': lambda: kapsul(k, 0, 0.04, 0.95), 'yorunge': lambda: (yorunge(k, 0, 0, 0.62, 0.24, -0.5, 0.05), yorunge(k, 0, 0, 0.62, 0.24, 0.5, 0.05), k.kat(F(lambda c: c.arc(0, 0, 0.13, 0, 7)), 'beyaz')), 'parasut': lambda: (parasut(k, 0, -0.16, 0.95), kapsul(k, 0, 0.52, 0.26)), 'kubbe': lambda: kubbe(k, 0, 0.30, 0.55), 'canak': lambda: canak(k, 0, 0.0, 0.78), 'kaya': lambda: d_ge(k)}[n]()
    g = cv2.cvtColor(np.clip(k.rgb, 0, 1).astype(np.float32), cv2.COLOR_RGB2GRAY); g = 0.42 + 0.62 * g / max(1e-3, np.percentile(g[k.a > 0.5], 96)); return cell(np.dstack([g] * 3), k.a)
# ------------------------------------------------------------ metal rozetler
def metal(layers, renk):
    """layers: (maske, yukseklik). Kabartmadan isik; renk: altin, gumus, bronz."""
    h = np.zeros((N, N), np.float32); a = np.zeros((N, N), np.float32)
    for m, z in layers: d = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5); b = np.clip(d / 11, 0, 1); h = np.maximum(h, 0) * (1 - m * 0) + m * (np.sqrt(np.clip(2 * b - b * b, 0, 1)) * abs(z)) * np.sign(z); a = np.maximum(a, m)
    h = cv2.GaussianBlur(h.astype(np.float32), (0, 0), 1.6) * 11; gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8; nz = 1 / np.sqrt(gx * gx + gy * gy + 1); nx, ny = -gx * nz, -gy * nz
    e = 0.5 - 0.5 * ny + 0.18 * nx; ramp = np.interp(e + 0.02 * NOISE, [0, 0.18, 0.36, 0.47, 0.55, 0.68, 0.84, 1.0], [0.10, 0.22, 0.50, 0.62, 0.66, 0.92, 1.10, 1.30]).astype(np.float32); spec = np.clip(nx * -0.45 + ny * -0.55 + nz * 0.70, 0, 1) ** 22 * 0.55
    base = {'altin': (0.86, 0.63, 0.26), 'gumus': (0.76, 0.78, 0.80), 'bronz': (0.66, 0.42, 0.26)}[renk]; ao = 1 - 0.35 * np.clip(cv2.GaussianBlur(h, (0, 0), 9) - h, 0, 6) / 6
    return np.dstack([np.clip(c * ramp * ao + spec * (0.6 + 0.4 * c), 0, 1) for c in base]), a
def kanat(c, n=5, s=1.0):
    for q in (-1, 1):
        for i in range(n): y = -0.16 + i * 0.075; L = (0.94 - i * 0.12) * s; c.move_to(q * 0.16, y); c.curve_to(q * 0.4, y - 0.10, q * (L - 0.15), y - 0.10, q * L, y - 0.02); c.curve_to(q * (L - 0.1), y + 0.07, q * 0.4, y + 0.05, q * 0.16, y + 0.075); c.close_path()
def dis(c, r, n=16, d=0.05):
    for i in range(n * 2): a = math.pi * i / n; R = r + (d if i % 2 else 0); (c.move_to if i == 0 else c.line_to)(R * math.cos(a), R * math.sin(a))
    c.close_path()
def sekil(n):
    g = {'yildiz5': lambda c: yildiz(c, 0, 0, 0.26, 5, 0.42), 'halka': lambda c: (c.arc(0, 0, 0.26, 0, 7), c.new_sub_path(), c.arc_negative(0, 0, 0.19, 0, -7)), 'pervane': lambda c: [(c.save(), c.rotate(a), c.move_to(0, 0), c.curve_to(0.10, -0.10, 0.07, -0.25, 0, -0.28), c.curve_to(-0.07, -0.25, -0.10, -0.10, 0, 0), c.close_path(), c.restore()) for a in (0, 2.094, 4.189)],
     'pusula': lambda c: yildiz(c, 0, 0, 0.30, 4, 0.26), 'ufukc': lambda c: (c.arc(0, 0, 0.24, 0.15, math.pi - 0.15), c.close_path()), 'roketc': lambda c: poly(c, [(0, -0.32), (0.08, -0.12), (0.08, 0.14), (0.16, 0.26), (0, 0.20), (-0.16, 0.26), (-0.08, 0.14), (-0.08, -0.12)]),
     'ayc': lambda c: (c.arc(0, 0, 0.26, 0.6, 5.7), c.curve_to(0.02, -0.12, 0.02, 0.12, 0.26 * math.cos(0.6), 0.26 * math.sin(0.6)), c.close_path()), 'kask': lambda c: (c.arc(0, -0.02, 0.24, 2.6, 6.82), c.line_to(0.18, 0.22), c.line_to(-0.18, 0.22), c.close_path()), 'ucyildiz': lambda c: [yildiz(c, x, y, 0.13, 5, 0.42) for x, y in ((0, -0.15), (-0.16, 0.10), (0.16, 0.10))],
     'cekic': lambda c: (c.save(), c.rotate(0.7), c.rectangle(-0.035, -0.18, 0.07, 0.48), c.rectangle(-0.16, -0.28, 0.32, 0.13), c.restore()), 'kubbec': lambda c: (c.arc(0, 0.12, 0.26, math.pi, 0), c.close_path()), 'canakc': lambda c: (c.save(), c.rotate(-0.6), c.arc(0, -0.06, 0.24, 0, math.pi), c.close_path(), c.restore(), c.rectangle(-0.03, 0.08, 0.06, 0.22)), 'disli': lambda c: dis(c, 0.22, 10, 0.06), 'artı': lambda c: (c.rectangle(-0.05, -0.24, 0.10, 0.48), c.rectangle(-0.24, -0.05, 0.48, 0.10)), 'gezegen': lambda c: c.arc(0, 0, 0.18, 0, 7)}
    return F(g[n])
def rozet(tur, s, renk):
    daire = F(lambda c: c.arc(0, 0, 0.36, 0, 7)); ic = F(lambda c: c.arc(0, 0, 0.30, 0, 7)); L = []
    if tur.startswith('kanat'): L.append((F(lambda c: kanat(c, int(tur[-1]))), 0.55))
    if tur == 'kalkan': L.append((F(lambda c: shape(c, 'kalkan', 0.62)), 0.6)); L.append((F(lambda c: shape(c, 'kalkan', 0.52)), 0.25))
    elif tur == 'alti': L.append((F(lambda c: shape(c, 'alti', 0.60)), 0.6)); L.append((F(lambda c: shape(c, 'alti', 0.50)), 0.25))
    elif tur == 'dis': L.append((F(lambda c: dis(c, 0.50, 18, 0.06)), 0.6)); L.append((F(lambda c: c.arc(0, 0, 0.42, 0, 7)), 0.25))
    else: L.append((daire, 0.7)); L.append((ic, 0.28))
    L.append((sekil(s), 0.95)); return cell(*metal(L, renk))
ROZET = [('Student', 'halka', 'pervane', 'bronz'), ('Private', 'kanat2', 'pervane', 'bronz'), ('Instrument', 'kanat3', 'ufukc', 'gumus'), ('Commercial', 'kanat4', 'pusula', 'gumus'), ('Advanced', 'kanat5', 'yildiz5', 'gumus'), ('Spacecraft', 'kanat5', 'roketc', 'altin'),
 ('Candidate', 'halka', 'yildiz5', 'gumus'), ('EvaQual', 'kalkan', 'kask', 'gumus'), ('Specialist', 'alti', 'cekic', 'gumus'), ('FlightReady', 'kanat3', 'ayc', 'altin'), ('Veteran', 'kanat5', 'ucyildiz', 'altin'),
 ('SiteEngineer', 'dis', 'cekic', 'bronz'), ('FieldGeologist', 'alti', 'pusula', 'bronz'), ('BaseChief', 'dis', 'kubbec', 'altin'),
 ('Planner', 'halka', 'canakc', 'bronz'), ('Metallurgist', 'dis', 'disli', 'gumus'), ('Dynamics', 'alti', 'artı', 'gumus'), ('Director', 'kalkan', 'canakc', 'altin'),
 ('MarsPlanner', 'halka', 'gezegen', 'bronz'), ('MarsLogistics', 'dis', 'gezegen', 'gumus')]
def madalya(serit, s, renk, bicim):
    L = [(F(lambda c: (c.arc(0, 0.38, 0.40, 0, 7))), 0.6), (F(lambda c: c.arc(0, 0.38, 0.33, 0, 7)), 0.22)] if bicim == 0 else [(F(lambda c: (c.save(), c.translate(0, 0.38), yildiz(c, 0, 0, 0.55, bicim, 0.55), c.restore())), 0.6), (F(lambda c: c.arc(0, 0.38, 0.27, 0, 7)), 0.25)]
    m = sekil(s); M = np.float32([[1, 0, 0], [0, 1, 0.38 * N / 2 * 0.97]]); L.append((cv2.warpAffine(m, M, (N, N)), 0.95)); L.append((ST(lambda c: c.arc(0, -0.11, 0.07, 0, 7), 0.035), 0.5)); rgb, a = metal(L, renk)
    k = Kumas(); kum = F(lambda c: poly(c, [(-0.34, -0.92), (0.34, -0.92), (0.34, -0.34), (0, -0.14), (-0.34, -0.34)])); k.clip = kum; n = len(serit)
    for i, r in enumerate(serit): k.kat(F(lambda c: c.rectangle(-0.34 + 0.68 * i / n, -1, 0.68 / n + 0.004, 1)), r, 90, 0.1)
    k.clip = None; c = rgb * a[..., None] + k.rgb * (1 - a[..., None]); return cell(c, np.maximum(a, kum))
def bar(serit):
    k = Kumas(); kum = F(lambda c: c.rectangle(-0.92, -0.26, 1.84, 0.52)); k.clip = kum; n = len(serit)
    for i, r in enumerate(serit): k.kat(F(lambda c: c.rectangle(-0.92 + 1.84 * i / n, -0.3, 1.84 / n + 0.004, 0.6)), r, 90, 0.1)
    k.a = kum; return cell(k.rgb * (1 - 0.25 * np.clip((yy / N - 0.5) * 3, -1, 1))[..., None], kum)
MADALYA = [('Safety', ['beyaz', 'yesil', 'yesil', 'yesil', 'beyaz'], 'artı', 'bronz', 0), ('Service', ['lacivert', 'altin', 'lacivert', 'altin', 'lacivert'], 'roketc', 'altin', 5), ('LunarMedal', ['gri', 'beyaz', 'siyah', 'beyaz', 'gri'], 'ayc', 'gumus', 0), ('EvaMedal', ['turuncu', 'beyaz', 'turuncu'], 'kask', 'gumus', 8), ('Discovery', ['mor', 'altin', 'mor', 'altin', 'mor'], 'pusula', 'altin', 0), ('Founder', ['kum', 'koyu', 'kum', 'koyu', 'kum'], 'kubbec', 'altin', 6)]
# ------------------------------------------------------------ ucus tulumu: gri kumas (oyunda boyanir)
def tulum():
    W, H = 1024, 1024; s = C.ImageSurface(C.FORMAT_A8, W, H); c = C.Context(s)
    def yol(pts): c.move_to(*pts[0]); [c.curve_to(*pts[i], *pts[i + 1], *pts[i + 2]) for i in range(1, len(pts) - 2, 3)]; c.close_path()
    def al(f): s2 = C.ImageSurface(C.FORMAT_A8, W, H); c2 = C.Context(s2); c2.set_line_cap(C.LINE_CAP_ROUND); f(c2); s2.flush(); return np.frombuffer(s2.get_data(), np.uint8).reshape(H, s2.get_stride())[:, :W].astype(np.float32) / 255
    def govde(q): q.move_to(400, 120); q.curve_to(440, 150, 584, 150, 624, 120); q.curve_to(700, 140, 760, 165, 790, 215); q.curve_to(800, 330, 770, 600, 775, 1030); q.line_to(249, 1030); q.curve_to(254, 600, 224, 330, 234, 215); q.curve_to(264, 165, 324, 140, 400, 120); q.close_path(); q.fill()
    def kol(q, k):
        X = lambda x: x if k < 0 else W - x
        q.move_to(X(262), 178); q.curve_to(X(170), 215, X(120), 330, X(92), 520); q.curve_to(X(70), 690, X(52), 850, X(40), 1030); q.line_to(X(190), 1030); q.curve_to(X(205), 850, X(235), 640, X(262), 470); q.close_path(); q.fill()
    G = al(govde); KL = al(lambda q: kol(q, -1)); KR = al(lambda q: kol(q, 1)); a = np.maximum(np.maximum(G, KL), KR); Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    n = np.zeros((H, W), np.float32)
    for f, g in ((150, 1.0), (70, 0.6), (34, 0.3)): r = cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), f * 0.35, sigmaY=f); n += g * (r - r.mean()) / r.std()
    h = n * 0.05; sh = np.ones((H, W), np.float32) * 0.80
    dG = cv2.distanceTransform((G > 0.5).astype(np.uint8), cv2.DIST_L2, 5); sh += 0.10 * np.clip(dG / 170, 0, 1) - 0.05
    for K in (KL, KR): d = cv2.distanceTransform((K > 0.5).astype(np.uint8), cv2.DIST_L2, 5); m = K * (1 - G); sh = sh * (1 - m) + m * (0.60 + 0.24 * np.clip(d / 70, 0, 1))
    gy = cv2.Sobel(cv2.GaussianBlur(h, (0, 0), 3), cv2.CV_32F, 1, 0, ksize=5); sh += np.clip(gy * 0.20, -0.09, 0.09); dik = 1 + 0.018 * np.sin((X + Y) * 1.9) + 0.02 * cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.8)
    kiris = np.zeros((H, W), np.float32)
    for x0, y0, x1, y1, w in ((255, 470, 330, 610, 26), (770, 470, 694, 610, 26), (300, 860, 450, 800, 30), (724, 860, 574, 800, 30), (110, 560, 205, 600, 20), (914, 560, 819, 600, 20), (95, 640, 200, 650, 18), (929, 640, 824, 650, 18)): kiris += cv2.GaussianBlur(al(lambda q: (q.set_line_width(w), q.move_to(x0, y0), q.curve_to((x0 + x1) / 2, y0 - 12, (x0 + x1) / 2, y1 + 12, x1, y1), q.stroke())), (0, 0), 11)
    sh -= 0.13 * kiris; sh += 0.08 * np.roll(kiris, -20, 0); rgb = np.dstack([sh * dik] * 3)
    def dikis(f, w=2.2, k=0.30): m = al(lambda q: (q.set_line_width(w), q.set_dash([9, 5]), f(q), q.stroke())); rgb[:] = rgb * (1 - k * m)[..., None]
    def cizgi(f, w, v, b=0.0): m = al(lambda q: (q.set_line_width(w), f(q), q.stroke())); m = cv2.GaussianBlur(m, (0, 0), b) if b else m; rgb[:] = rgb * (1 - m[..., None]) + v * m[..., None]
    cizgi(lambda q: (q.move_to(512, 150), q.line_to(512, 1024)), 40, 0.70); cizgi(lambda q: (q.move_to(512, 150), q.line_to(512, 1024)), 9, 0.34); m = al(lambda q: (q.set_line_width(9), q.set_dash([3, 3]), q.move_to(512, 150), q.line_to(512, 1024), q.stroke())); rgb[:] = rgb * (1 - m[..., None]) + 0.92 * m[..., None]
    [dikis(lambda q, x=x: (q.move_to(x, 150), q.line_to(x, 1024))) for x in (490, 534)]; [dikis(lambda q, k=k: (q.move_to(512 + k * 250, 200), q.curve_to(512 + k * 262, 330, 512 + k * 250, 420, 512 + k * 248, 480)), 2.6, 0.4) for k in (-1, 1)]
    for k in (-1, 1): dikis(lambda q: (q.rectangle(512 + k * 150 - 92, 700, 184, 200))); cizgi(lambda q: (q.move_to(512 + k * 150 - 84, 716), q.line_to(512 + k * 150 + 84, 716)), 7, 0.40)
    yaka = al(lambda q: (q.move_to(388, 118), q.curve_to(430, 60, 594, 60, 636, 118), q.curve_to(600, 176, 560, 190, 512, 196), q.curve_to(464, 190, 424, 176, 388, 118), q.close_path(), q.fill())); ic = al(lambda q: (q.move_to(424, 112), q.curve_to(460, 82, 564, 82, 600, 112), q.curve_to(570, 146, 540, 156, 512, 160), q.curve_to(484, 156, 454, 146, 424, 112), q.close_path(), q.fill()))
    rgb[:] = rgb * (1 - yaka[..., None]) + (0.86 * dik)[..., None] * yaka[..., None]; rgb[:] = rgb * (1 - ic[..., None]) + 0.20 * ic[..., None]; a = np.maximum(a, yaka); dikis(lambda q: (q.move_to(396, 122), q.curve_to(430, 180, 594, 180, 628, 122)))
    e = a - cv2.erode(a, np.ones((5, 5))); rgb *= (1 - 0.35 * cv2.GaussianBlur(e, (0, 0), 2))[..., None]
    return (np.clip(np.dstack([rgb, a]), 0, 1) * 255).astype(np.uint8)
def yaz(ad, im): cv2.imwrite(f'{OUT}/{ad}.png', cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA))
def atlas(cells, w, h): A_ = np.zeros((h * CELL, w * CELL, 4), np.uint8); [A_.__setitem__((slice((i // w) * CELL, (i // w + 1) * CELL), slice((i % w) * CELL, (i % w + 1) * CELL)), c) for i, c in enumerate(cells)]; return A_
if __name__ == '__main__':
    H1 = []
    for t in ARMA: k = arma(t); H1.append(cell(k.rgb, k.a))
    H1 += [np.zeros((CELL, CELL, 4), np.uint8)] * (32 - len(H1))
    for s in SEKIL: m = F(lambda c: shape(c, s)); H1.append(beyaz(m, thread(30), 0.2))
    for s in SEKIL: m = np.clip(F(lambda c: shape(c, s)) - F(lambda c: shape(c, s, 0.905)), 0, 1); H1.append(beyaz(m, BT, 1.6))
    H1 += [simge(n) for n in SIMGE]; yaz('T_KR_Arma', atlas(H1, 8, 8))
    H2 = [rozet(t, s, r) for _, t, s, r in ROZET] + [madalya(b, s, r, f) for _, b, s, r, f in MADALYA] + [bar(b) for _, b, *_ in MADALYA]; yaz('T_KR_Rozet', atlas(H2, 8, 4)); yaz('T_KR_Tulum', tulum())
    print('arma', len(ARMA), 'rozet', len(ROZET), 'madalya', len(MADALYA), 'atlas2', len(H2))
