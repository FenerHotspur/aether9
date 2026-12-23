# Aether9 simge standardı: bütün istasyonların ortak işaret dili. Bu projede çizildi; başka bir yapımın simgesi kullanılmadı.
# Kurallar Documentation/SYMBOL_STANDARD.md içinde. 100 x 100 ızgara, çizgi 7,5, köşe 13.
#   python3 Tools/a9_simge.py <çıktı.png>   -> tanıtım tablosu
import math
TAU = 2*math.pi
SIYAH, KREM = (.050, .050, .048), (.80, .765, .65)
# Yer: harf, ad, vurgu rengi
YER = {'meridian': ('M', 'MERIDIAN', (.74, .25, .05)), 'itv': ('T', 'ITV 01', (.16, .33, .47)), 'ops': ('H', 'OPS 01', (.20, .38, .26)), 'ay': ('L', 'MOON BASE', (.78, .53, .07)), 'ufuk': ('D', 'DARK HORIZON', (.36, .33, .42)), 'mars': ('A', 'ARES GATE', (.56, .13, .06))}
# ad: (sınıf, İngilizce adı) ; sınıf: kare yer, daire sistem, ucgen tehlike
LISTE = [
 ('port', 'kare', 'PORT'), ('kilit', 'kare', 'AIRLOCK'), ('komuta', 'kare', 'COMMAND'), ('uyku', 'kare', 'QUARTERS'), ('yemek', 'kare', 'MESS'), ('saglik', 'kare', 'MEDICAL'), ('spor', 'kare', 'GYM'), ('kargo', 'kare', 'CARGO'),
 ('atolye', 'kare', 'WORKSHOP'), ('lab', 'kare', 'LABORATORY'), ('bahce', 'kare', 'GARDEN'), ('fabrika', 'kare', 'FURNACE'), ('garaj', 'kare', 'GARAGE'), ('inis', 'kare', 'LANDING PAD'), ('kubbe', 'kare', 'EARTH VIEW'), ('siginak', 'kare', 'STORM SHELTER'),
 ('mektup', 'kare', 'LETTERS'), ('arsiv', 'kare', 'ARCHIVE'), ('elbise', 'kare', 'SUITS'), ('banyo', 'kare', 'WASHROOM'), ('aybase', 'kare', 'MOON BASE'), ('marsa', 'kare', 'MARS'), ('meridian', 'kare', 'MERIDIAN'), ('merdiven', 'kare', 'LADDER'),
 ('yakit', 'daire', 'PROPELLANT'), ('oksijen', 'daire', 'OXYGEN'), ('su', 'daire', 'WATER'), ('filtre', 'daire', 'FILTER'), ('pompa', 'daire', 'PUMP'), ('guc', 'daire', 'POWER'), ('pil', 'daire', 'BATTERY'), ('radyator', 'daire', 'RADIATOR'),
 ('motor', 'daire', 'ENGINE'), ('telsiz', 'daire', 'RADIO'), ('radar', 'daire', 'RADAR'), ('bilgisayar', 'daire', 'COMPUTER'), ('matkap', 'daire', 'DRILL'), ('tutamak', 'daire', 'HANDHOLD'), ('sondur', 'daire', 'EXTINGUISHER'), ('acil', 'daire', 'EMERGENCY AIR'),
 ('sicak', 'ucgen', 'HOT'), ('isinim', 'ucgen', 'RADIATION'), ('basinc', 'ucgen', 'PRESSURE'), ('elektrik', 'ucgen', 'HIGH VOLTAGE'), ('ates', 'ucgen', 'FIRE'), ('bosluk', 'ucgen', 'VACUUM'), ('ezilme', 'ucgen', 'CRUSH'), ('toz', 'ucgen', 'DUST')]
SINIF = {a: s for a, s, _ in LISTE}
def levha_yolu(c, sinif, ek=0.):
    c.new_path()
    if sinif == 'daire': c.arc(50, 50, 50-ek, 0, TAU)
    elif sinif == 'ucgen':
        r = 11; P = [(50, 3+ek*1.6), (98-ek*1.5, 90-ek*.8), (2+ek*1.5, 90-ek*.8)]
        for i in range(3):
            a, b, d = P[i-1], P[i], P[(i+1) % 3]; u = [(q[0]-b[0], q[1]-b[1]) for q in (a, d)]; n = [math.hypot(*v) for v in u]; p, q = [(b[0]+v[0]/m*r*1.5, b[1]+v[1]/m*r*1.5) for v, m in zip(u, n)]
            c.line_to(*p); c.curve_to(p[0]+(b[0]-p[0])*.62, p[1]+(b[1]-p[1])*.62, q[0]+(b[0]-q[0])*.62, q[1]+(b[1]-q[1])*.62, *q)
    else:
        r = 13-ek*.6; a, b = ek, 100-ek; c.arc(a+r, a+r, r, math.pi, 1.5*math.pi); c.arc(b-r, a+r, r, 1.5*math.pi, 0); c.arc(b-r, b-r, r, 0, .5*math.pi); c.arc(a+r, b-r, r, .5*math.pi, math.pi)
    c.close_path()
def ciz(c, ad, x, y, s, koyu=SIYAH, acik=KREM, hava=True, zemin=True):
    """hava: dolu levha (nefes alınır) / çerçeve levha (kask gerekir). zemin: altta kalın çizgi."""
    sinif = SINIF[ad]; c.save(); c.translate(x, y); c.scale(s/100, s/100); c.set_line_join(1)
    if hava: levha_yolu(c, sinif); c.set_source_rgb(*koyu); c.fill(); q, z = acik, koyu
    else: levha_yolu(c, sinif); c.set_source_rgb(*koyu); c.fill(); levha_yolu(c, sinif, 7); c.set_source_rgb(*acik); c.fill(); q, z = koyu, acik
    if sinif == 'kare' and zemin: c.rectangle(12, 86, 76, 4.5); c.set_source_rgb(*q); c.fill()
    # çizim alanı: karede zemin çizgisinin üstü, üçgende ağırlık merkezi, dairede orta
    if sinif == 'ucgen': c.translate(50, 61); c.scale(.56, .56); c.translate(-50, -50)
    elif sinif == 'daire': c.translate(50, 50); c.scale(.86, .86); c.translate(-50, -50)
    elif zemin: c.translate(50, 46); c.scale(.90, .90); c.translate(-50, -50)
    K = 7.5
    def renk(r): c.set_source_rgb(*(r or q))
    def L(a, b, d, e, k=K, r=None): c.new_path(); c.move_to(a, b); c.line_to(d, e); renk(r); c.set_line_width(k); c.stroke()
    def D(a, b, r_, r=None): c.new_path(); c.arc(a, b, r_, 0, TAU); renk(r); c.fill()
    def Y(a, b, r_, o=0., p=TAU, k=K, r=None): c.new_path(); c.arc(a, b, r_, o, p); renk(r); c.set_line_width(k); c.stroke()
    def P(*v, r=None): c.new_path(); [c.line_to(*u) for u in v]; c.close_path(); renk(r); c.fill()
    def B(a, b, w, h, r_=0, r=None):
        c.new_path()
        if r_: c.arc(a+r_, b+r_, r_, math.pi, 1.5*math.pi); c.arc(a+w-r_, b+r_, r_, 1.5*math.pi, 0); c.arc(a+w-r_, b+h-r_, r_, 0, .5*math.pi); c.arc(a+r_, b+h-r_, r_, .5*math.pi, math.pi); c.close_path()
        else: c.rectangle(a, b, w, h)
        renk(r); c.fill()
    def E(a, b, rx, ry, aci=0, k=K, dolu=False, r=None): c.save(); c.translate(a, b); c.rotate(aci); c.scale(rx, ry); c.new_path(); c.arc(0, 0, 1, 0, TAU); c.restore(); renk(r); c.set_line_width(k); c.fill() if dolu else c.stroke()
    def EG(*v, k=K, dolu=False, r=None): c.new_path(); c.move_to(*v[0]); [c.curve_to(*w) for w in v[1:]]; renk(r); c.set_line_width(k); (c.close_path(), c.fill()) if dolu else c.stroke()
    def damla(a, b, h, r=None): EG((a, b-h*.62), (a+h*.10, b-h*.30, a+h*.36, b-h*.12, a+h*.36, b+h*.14), (a+h*.36, b+h*.52, a-h*.36, b+h*.52, a-h*.36, b+h*.14), (a-h*.36, b-h*.12, a-h*.10, b-h*.30, a, b-h*.62), dolu=True, r=r)
    def adam(a, b, h, r=None): D(a, b-h*.36, h*.13, r); B(a-h*.16, b-h*.20, h*.32, h*.66, h*.12, r)
    if ad == 'port': Y(46, 50, 30, .62, TAU-.62, 9); L(46, 50, 74, 50, 9); P((70, 34), (92, 50), (70, 66))
    elif ad == 'kilit': B(12, 16, 9, 68); B(79, 16, 9, 68); adam(50, 52, 62)
    elif ad == 'komuta': D(50, 50, 13); E(50, 50, 40, 16, -.45); D(84, 32, 7)
    elif ad == 'uyku': D(25, 44, 10); B(40, 37, 48, 17, 8); L(12, 68, 88, 68, 8)
    elif ad == 'yemek': c.new_path(); c.arc(50, 48, 34, 0, math.pi); c.close_path(); renk(None); c.fill(); [EG((34+16*k, 40), (28+16*k, 33, 40+16*k, 27, 34+16*k, 18), k=5.5) for k in range(3)]
    elif ad == 'saglik': B(40, 14, 20, 72, 3); B(14, 40, 72, 20, 3)
    elif ad == 'spor': L(18, 50, 82, 50, 9); [B(a, 26, 11, 48, 3) for a in (20, 69)]; [B(a, 36, 8, 28, 3) for a in (9, 83)]
    elif ad == 'kargo': B(16, 22, 68, 58, 4); L(16, 42, 84, 42, 5, z); L(50, 22, 50, 42, 5, z)
    elif ad == 'atolye': P(*[(50+37*math.cos(math.pi/3*k), 50+37*math.sin(math.pi/3*k)) for k in range(6)]); D(50, 50, 16, z)
    elif ad == 'lab': P((40, 14), (60, 14), (60, 40), (84, 80), (16, 80), (40, 40)); P((34, 60), (66, 60), (73, 72), (27, 72), r=z)
    elif ad == 'bahce': L(50, 86, 50, 40, 7); EG((50, 58), (18, 58, 14, 40, 14, 26), (36, 26, 50, 36, 50, 58), dolu=True); EG((50, 46), (50, 26, 64, 14, 86, 14), (86, 34, 72, 46, 50, 46), dolu=True)
    elif ad == 'fabrika': P((14, 82), (14, 40), (36, 24), (36, 40), (58, 24), (58, 40), (86, 40), (86, 82)); damla(50, 66, 28, z)
    elif ad == 'garaj': B(14, 40, 72, 14, 5); L(64, 40, 64, 20, 6); L(56, 20, 80, 20, 7); [D(a, 70, 12) for a in (24, 50, 76)]
    elif ad == 'inis': P((50, 58), (30, 30), (70, 30)); L(50, 12, 50, 34, 10); E(50, 72, 38, 11)
    elif ad == 'kubbe': c.new_path(); c.arc(50, 68, 38, math.pi, TAU); renk(None); c.set_line_width(8); c.stroke(); L(8, 70, 92, 70, 8); D(50, 54, 13)
    elif ad == 'siginak': P((50, 10), (86, 24), (86, 52), (50, 90), (14, 52), (14, 24)); adam(50, 52, 46, z)
    elif ad == 'mektup': B(12, 24, 76, 54, 4); EG((14, 28), (30, 46, 42, 56, 50, 56), (58, 56, 70, 46, 86, 28), k=6, r=z)
    elif ad == 'arsiv': [B(18, 16+k*24, 64, 19, 3) for k in range(3)]; [B(42, 23+k*24, 16, 5, r=z) for k in range(3)]
    elif ad == 'elbise': D(50, 28, 19); B(38, 20, 24, 15, 6, z); B(24, 50, 52, 38, 12); B(39, 58, 22, 14, 2, z)
    elif ad == 'banyo': L(16, 20, 60, 20, 8); L(56, 20, 56, 32, 8); B(38, 32, 36, 9, 3); [damla(a, b, 17) for a, b in ((40, 60), (56, 70), (72, 60))]
    elif ad == 'aybase': D(50, 50, 38); D(64, 40, 30, z); c.new_path(); c.arc(64, 62, 17, math.pi, TAU); c.close_path(); renk(None); c.fill()
    elif ad == 'marsa': D(50, 50, 28); [L(18, b, 82, b, 4.5, z) for b in (42, 56)]; D(84, 22, 6); D(16, 74, 4.5)
    elif ad == 'meridian': Y(50, 50, 37); L(50, 12, 50, 88); E(50, 50, 18, 37)
    elif ad == 'merdiven': [L(a, 12, a, 88, 8) for a in (30, 70)]; [L(30, 24+17*k, 70, 24+17*k, 7) for k in range(4)]
    elif ad == 'yakit': damla(50, 52, 74); L(37, 62, 63, 62, 7, z)
    elif ad == 'oksijen': Y(33, 50, 19, k=9); Y(67, 50, 19, k=9)
    elif ad == 'su': [EG((14, b), (26, b-14, 38, b-14, 50, b), (62, b+14, 74, b+14, 86, b), k=8.5) for b in (30, 50, 70)]
    elif ad == 'filtre': [L(20, 22+k*14, 80, 22+k*14, 6.5) for k in range(5)]
    elif ad == 'pompa': P((30, 16), (84, 50), (30, 84)); B(14, 16, 9, 68)
    elif ad == 'guc': P((58, 8), (22, 56), (46, 56), (40, 92), (78, 42), (54, 42))
    elif ad == 'pil': B(14, 28, 66, 44, 5); B(80, 41, 8, 18); [B(23+k*18, 36, 11, 28, r=z) for k in range(3)]
    elif ad == 'radyator': [EG((22+28*k, 84), (4+28*k, 62, 40+28*k, 38, 22+28*k, 16), k=8.5) for k in range(3)]
    elif ad == 'motor': P((40, 12), (60, 12), (62, 32), (78, 62), (22, 62), (38, 32)); P((32, 68), (68, 68), (50, 96))
    elif ad == 'telsiz': D(26, 74, 9); [Y(26, 74, r_, -1.5708, 0, 9) for r_ in (26, 44, 62)]
    elif ad == 'radar': Y(50, 50, 38, k=6); Y(50, 50, 20, k=6); L(50, 50, 78, 24, 7); D(50, 50, 6)
    elif ad == 'bilgisayar': B(12, 16, 76, 56, 6); B(22, 26, 56, 36, 3, z); L(30, 54, 44, 38, 6); L(44, 38, 56, 50, 6); L(56, 50, 70, 34, 6); L(30, 84, 70, 84, 8)
    elif ad == 'matkap': P((26, 14), (74, 14), (50, 92)); [L(18, 34+k*16, 82, 24+k*16, 5.5, z) for k in range(4)]
    elif ad == 'tutamak': c.new_path(); c.move_to(20, 82); c.line_to(20, 40); c.curve_to(20, 22, 26, 18, 40, 18); c.line_to(60, 18); c.curve_to(74, 18, 80, 22, 80, 40); c.line_to(80, 82); renk(None); c.set_line_width(12); c.stroke(); [B(a, 78, 26, 9) for a in (7, 67)]
    elif ad == 'sondur': B(36, 34, 30, 56, 8); L(51, 34, 51, 18, 8); L(38, 16, 66, 16, 8); EG((40, 18), (20, 18, 18, 34, 18, 52), k=7); B(36, 54, 30, 8, r=z)
    elif ad == 'acil': EG((18, 24), (18, 74, 30, 86, 50, 86), (70, 86, 82, 74, 82, 24), (66, 34, 34, 34, 18, 24), dolu=True); D(50, 60, 12, z); L(50, 60, 50, 86, 5, z)
    elif ad == 'sicak': [EG((22+28*k, 90), (6+28*k, 70, 38+28*k, 54, 22+28*k, 30+(-20 if k == 1 else 6)), k=11) for k in range(3)]
    elif ad == 'isinim':
        D(50, 54, 11)
        for k in range(3): a = -1.5708+TAU/3*k+TAU/6; c.new_path(); c.arc(50, 54, 46, a-.5, a+.5); c.arc_negative(50, 54, 19, a+.5, a-.5); c.close_path(); renk(None); c.fill()
    elif ad == 'basinc': [P((50+s_*8, 50), (50+s_*30, 26), (50+s_*30, 74)) for s_ in (-1, 1)]; [L(50+s_*30, 50, 50+s_*48, 50, 13) for s_ in (-1, 1)]; L(50, 8, 50, 92, 9)
    elif ad == 'elektrik': P((60, 0), (16, 58), (46, 58), (36, 102), (84, 40), (54, 40))
    elif ad == 'ates': EG((52, -2), (62, 24, 90, 40, 86, 68), (84, 90, 66, 98, 50, 98), (30, 98, 14, 86, 14, 64), (14, 48, 26, 42, 28, 26), (38, 32, 40, 42, 42, 48), (52, 36, 54, 18, 52, -2), dolu=True); damla(51, 76, 30, z)
    elif ad == 'bosluk': Y(50, 58, 30, k=10); L(22, 90, 78, 26, 10)
    elif ad == 'ezilme': L(26, 14, 74, 14, 11); L(4, 94, 96, 94, 11); P((50, 54), (34, 28), (66, 28)); P((50, 60), (34, 84), (66, 84))
    elif ad == 'toz': [D(a, b, r_) for a, b, r_ in ((16, 84, 11), (46, 86, 9), (80, 82, 12), (34, 58, 9), (64, 52, 11), (50, 24, 7), (46, 40, 4), (62, 74, 4))]
    c.restore()
def genis(c, t, x, y, b, renk, hiza=0, ara=.16, kalin=.055):
    """Yer adları: Michroma, kalınlığı çizgiyle artırılır (ince hali eskiyince okunmuyor)."""
    c.select_font_face('Michroma'); c.set_font_size(b); w = sum(c.text_extents(h)[4]+ara*b for h in t)-ara*b; x -= w/2 if hiza == 0 else (w if hiza > 0 else 0); c.set_source_rgb(*renk); c.set_line_join(1); c.set_line_width(b*kalin)
    for h in t: c.move_to(x, y); c.text_path(h); c.fill_preserve(); c.stroke(); x += c.text_extents(h)[4]+ara*b
    return w
def dar(c, t, x, y, b, renk, hiza=0, ara=.03):
    """Kod ve talimat: Barlow Condensed."""
    c.select_font_face('Barlow Condensed SemiBold'); c.set_font_size(b); w = sum(c.text_extents(h)[4]+ara*b for h in t)-ara*b; x -= w/2 if hiza == 0 else (w if hiza > 0 else 0); c.set_source_rgb(*renk)
    for h in t: c.move_to(x, y); c.show_text(h); x += c.text_extents(h)[4]+ara*b
    return w
if __name__ == '__main__':
    import sys, cairocffi as cairo
    W, H = 2160, 2700; s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); c.set_source_rgb(*KREM); c.paint(); M = 110
    genis(c, 'AETHER9', M, 168, 58, SIYAH, -1); genis(c, 'SYMBOL STANDARD', W-M, 168, 26, SIYAH, 1); c.rectangle(M, 208, W-2*M, 6); c.fill()
    for i, (ad, sinif, t) in enumerate(LISTE):
        x, y = M+(i % 8)*247, 262+(i//8)*262; ciz(c, ad, x+20, y, 170, hava=ad not in ('garaj', 'inis', 'merdiven', 'radyator', 'motor', 'matkap', 'bosluk', 'toz'), zemin=ad not in ('port', 'komuta', 'uyku', 'kubbe', 'meridian', 'kargo')); dar(c, t, x+105, y+212, 27, SIYAH, ara=.06)
    y = 1868; c.set_source_rgb(*SIYAH); c.rectangle(M, y, W-2*M, 4); c.fill(); K = [('kilit', True, True, 'AIR INSIDE'), ('kilit', False, True, 'NO AIR'), ('uyku', True, True, 'FLOOR'), ('uyku', True, False, 'WEIGHTLESS')]
    for i, (ad, h, z, t) in enumerate(K): x = M+20+i*494; ciz(c, ad, x, y+46, 150, hava=h, zemin=z); dar(c, t, x+178, y+134, 38, SIYAH, -1, .05)
    y = 2140; c.set_source_rgb(*SIYAH); c.rectangle(M, y, W-2*M, 4); c.fill()
    for i, (k, (h, t, q)) in enumerate(YER.items()):
        x, yy = M+(i % 3)*660, y+46+(i//3)*230; c.set_source_rgb(*q); c.rectangle(x, yy, 22, 184); c.fill(); dar(c, h, x+92, yy+150, 190, SIYAH); genis(c, t, x+170, yy+112, 30 if len(t) < 11 else 25, SIYAH, -1)
    s.write_to_png(sys.argv[1])
