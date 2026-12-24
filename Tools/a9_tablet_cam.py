# Tablet camının üstündeki çizik, parmak izi, toz ve yansıma: saydam beyaz. python3 Tools/a9_tablet_cam.py <çıktı.png>
import sys, math, random, numpy as np, cairocffi as c, cv2
W, H = 1024, 620; random.seed(4); np.random.seed(4)
s = c.ImageSurface(c.FORMAT_A8, W, H); x = c.Context(s); x.set_line_cap(1)
for i in range(150):                                        # ince çizik, çoğu aynı yöne
    a = random.gauss(-.6, .5); L = random.expovariate(1/70); px, py = random.random()*W, random.random()*H; x.move_to(px, py); x.curve_to(px+L*.3*math.cos(a), py+L*.3*math.sin(a)+random.uniform(-3, 3), px+L*.7*math.cos(a), py+L*.7*math.sin(a), px+L*math.cos(a+.08), py+L*math.sin(a+.08)); x.set_line_width(random.uniform(.4, 1.1)); x.set_source_rgba(1, 1, 1, random.uniform(.05, .22)); x.stroke()
for i in range(3):                                          # derin çizik
    a = random.uniform(-1, -.2); px, py = random.uniform(.55, .95)*W, random.uniform(.1, .9)*H; x.move_to(px, py); x.line_to(px+120*math.cos(a), py+120*math.sin(a)); x.set_line_width(1.5); x.set_source_rgba(1, 1, 1, .34); x.stroke()
for i in range(420): x.arc(random.random()*W, random.random()*H, random.uniform(.4, 1.3), 0, 7); x.set_source_rgba(1, 1, 1, random.uniform(.08, .35)); x.fill()
# çatlak: sağ üstte bir darbe; dalları kenara koşar, aralarında kısa yaylar. Her dalın bir yanı parlak, öbür yanı koyu.
ix, iy = .955*W, .900*H; Dal = []
def yol(px, py, a, L, k):
    P = [(px, py)]; t = 0
    while t < L: d = random.uniform(14, 46); a += random.gauss(0, .16); px += d*math.cos(a); py += d*math.sin(a); P.append((px, py)); t += d; (random.random() < .10*k and Dal.append(yol(px, py, a+random.choice((-1, 1))*random.uniform(.4, .8), L*.35, k*.4)))
    return P
for i, L in enumerate((880, 210, 520, 150, 700, 260, 340, 120, 180, 150, 130)): Dal.append(yol(ix, iy, -2.72-i*.571+random.uniform(-.12, .12), L, 1))
K_ = c.ImageSurface(c.FORMAT_A8, W, H); kx_ = c.Context(K_)
def ciz_(P, q, w, al, o=0.):
    for (x0, y0), (x1, y1) in zip(P, P[1:]): q.move_to(x0+o, y0+o); q.line_to(x1+o, y1+o); q.set_line_width(max(.5, w*random.uniform(.5, 1.5))); q.set_source_rgba(1, 1, 1, min(1, al*random.uniform(.35, 1.3))); q.stroke()
for P in Dal: ciz_(P, kx_, 1.5, .80); ciz_(P, x, 1.5, .80, 1.7)
for r in (26, 47, 86, 150):                                  # yaylar
    a = random.random()*6
    while a < 12: b_ = a+random.uniform(.3, .9); ciz_([(ix+r*random.uniform(.93, 1.07)*math.cos(a+(b_-a)*q/5), iy+r*random.uniform(.93, 1.07)*math.sin(a+(b_-a)*q/5)) for q in range(6)], x, 1.0, .5 if r < 100 else .28); a = b_+random.uniform(.1, 1.6)
for i in range(26):                                          # darbe yerinde ezilmiş kırıntı
    r, a = random.uniform(0, 24), random.random()*7; q = random.uniform(3, 9); x.move_to(ix+r*math.cos(a), iy+r*math.sin(a))
    for _ in range(3): x.line_to(ix+r*math.cos(a)+random.uniform(-q, q), iy+r*math.sin(a)+random.uniform(-q, q))
    x.close_path(); x.set_source_rgba(1, 1, 1, random.uniform(.10, .42)); x.fill()
[ (kx_.arc(ix, iy, 9, 0, 7), kx_.set_source_rgba(1,1,1,.35), kx_.fill()) for _ in (0,) ]; K_.flush(); KARA = np.frombuffer(K_.get_data(), np.uint8).reshape(H, K_.get_stride())[:, :W].astype(np.float32)/255
s.flush(); A = np.frombuffer(s.get_data(), np.uint8).reshape(H, s.get_stride())[:, :W].astype(np.float32)/255
n = cv2.resize(np.random.rand(12, 16).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
A += np.clip(n-.45, 0, 1)*.055
for cx, cy, r, d in ((.86, .84, 34, .5), (.93, .70, 30, .2), (.10, .88, 32, -.5)):   # parmak izi
    u, v = X-cx*W, Y-cy*H; p, q = u*math.cos(d)+v*math.sin(d), -u*math.sin(d)+v*math.cos(d); rr = np.sqrt((p/r)**2+(q/(r*1.35))**2); A += np.clip(1-rr, 0, 1)**.5*(.5+.5*np.sin(np.sqrt(p*p+(q*.75+9)**2)*1.25+n*5))*.10
b = (X*.55+Y)/H; A += np.clip(1-np.abs(b-.42)/.20, 0, 1)*.022+np.clip(1-np.abs(b-.74)/.05, 0, 1)*.014        # pencere yansıması
kx = np.minimum(X, W-X); ky = np.minimum(Y, H-Y); r = 34; ko = np.clip((r-np.hypot(np.clip(r-kx, 0, None), np.clip(r-ky, 0, None)))+.5, 0, 1); A = np.clip(A, 0, .80)*ko; KARA *= ko
o = np.zeros((H, W, 4), np.uint8); T = 1-(1-A)*(1-KARA*.85); o[..., :3] = (np.array([214, 232, 240])[None, None]*(A/np.maximum(T, 1e-3))[..., None]).astype(np.uint8); o[..., 3] = (T*255).astype(np.uint8); cv2.imwrite(sys.argv[1], o)
# pencere yansıması: eğik iki göz, ara çubuk; camdan büyük, oyunda kaydırılır
R = np.zeros((1024, 1024), np.float32)
for P, g in (([(230, 210), (470, 170), (560, 640), (330, 700)], .20), ([(500, 165), (690, 135), (770, 590), (592, 634)], .15), ([(120, 760), (900, 560), (910, 585), (125, 795)], .05)): q = np.zeros_like(R); cv2.fillPoly(q, [np.array(P, np.int32)], 1.); R = np.maximum(R, q*g)
YY, XX = np.mgrid[0:1024, 0:1024].astype(np.float32)/1024; R *= .45+.75*(1-YY); R = cv2.GaussianBlur(R, (0, 0), 7); R += .035*np.clip(1-np.abs(XX*.7+YY-1.02)/.09, 0, 1); R = np.clip(R, 0, 1)
o = np.zeros((1024, 1024, 4), np.uint8); o[..., :3] = (255, 246, 232); o[..., 3] = (R*255).astype(np.uint8); cv2.imwrite(sys.argv[2], o)
