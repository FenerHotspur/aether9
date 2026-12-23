# Meridian İstasyonu panoları, 4096x4096, 8x8 hücre. Tamamı bu projede çizildi (yazı tipleri: Michroma, Barlow Condensed, Share Tech Mono; SIL OFL 1.1).
#   T_IS_Pano (renk)  T_IS_Pano_I (ışık)  T_IS_Pano_M (R pürüz, G metal)  T_IS_Pano_N (kabartma)
# Düzen: tam simetri, krem emaye, siyah gömme, tek vurgu rengi. Yıpranma nedenli: tuş çevresi silinir, vida paslanır, kenar soyulur, cam parmak izi tutar.
#   python3 Tools/a9_is_doku.py Kaynak_Varliklar/Station
import sys, os, math, random, json
import cairocffi as cairo, numpy as np, cv2
O = sys.argv[1] + '/Dokular'; os.makedirs(O, exist_ok=True); N = 4096; H = 512; random.seed(68); rng = np.random.default_rng(68)
def yuzey(r):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, N, N); c = cairo.Context(s); c.set_source_rgb(*r); c.paint(); return s, c
SR, R = yuzey((.42, .43, .40)); SI, I = yuzey((0, 0, 0)); SH, Y = yuzey((.5, .5, .5)); SM, M = yuzey((.52, 0, 0))   # M: R pürüz, G metal, B "ovulma" kaynağı
KREM, KOYU, SIYAH, KAHVE = (.70, .665, .56), (.115, .12, .115), (.030, .031, .032), (.36, .35, .31)
TURUNCU, KIRMIZI, YESIL, KEHRIBAR, MURE = (.70, .235, .045), (.52, .045, .03), (.40, 1., .52), (1., .56, .13), (.085, .08, .07)
def yol(c, x, y, w, h, r):
    c.new_path(); r = min(r, w/2, h/2)
    if r > 0: c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.arc(x+w-r, y+r, r, 1.5*math.pi, 0); c.arc(x+w-r, y+h-r, r, 0, .5*math.pi); c.arc(x+r, y+h-r, r, .5*math.pi, math.pi); c.close_path()
    else: c.rectangle(x, y, w, h)
def dik(c, x, y, w, h, q, r=0, ciz=0):
    yol(c, x, y, w, h, r); c.set_source_rgb(*q)
    if ciz: c.set_line_width(ciz); c.stroke()
    else: c.fill()
def dai(c, x, y, r, q, ciz=0):
    c.new_path(); c.arc(x, y, r, 0, 7); c.set_source_rgb(*q)
    if ciz: c.set_line_width(ciz); c.stroke()
    else: c.fill()
def cizgi(c, x, y, a, b, q, k): c.new_path(); c.move_to(x, y); c.line_to(a, b); c.set_source_rgb(*q); c.set_line_width(k); c.stroke()
def yazi(c, t, x, y, b, q, hiza=0, tip='Barlow Condensed SemiBold', kalin=True, ara=0.):
    c.select_font_face(tip, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(b); c.set_source_rgb(*q)
    w = sum(c.text_extents(h)[4]+ara for h in t)-ara; x -= w/2 if hiza == 0 else (w if hiza > 0 else 0)
    for h in t: c.move_to(x, y); c.show_text(h); x += c.text_extents(h)[4]+ara
def baslik(t, x, y, b=15, q=MURE, hiza=0): yazi(R, t, x, y, b, q, hiza, 'Michroma', ara=b*.18)
def grad(c, x, y, w, h, r, ust, alt):
    g = cairo.LinearGradient(0, y, 0, y+h); g.add_color_stop_rgb(0, *ust); g.add_color_stop_rgb(1, *alt); yol(c, x, y, w, h, r); c.set_source(g); c.fill()
def tx(q, k): return tuple(min(1, v*k) for v in q)
VIDA = []; TUS = []; CAM = []; PANO = []
def vida(x, y, r=8):
    dai(R, x, y, r+3, (.10, .10, .09)); dai(R, x, y, r, (.43, .42, .40)); dai(M, x, y, r, (.45, .9, 0)); dai(Y, x, y, r+3, (.42,)*3); dai(Y, x, y, r, (.56,)*3); a = random.random()*3.14
    for k in (0, math.pi/2): cizgi(R, x-r*.65*math.cos(a+k), y-r*.65*math.sin(a+k), x+r*.65*math.cos(a+k), y+r*.65*math.sin(a+k), (.08, .08, .08), 2.6); cizgi(Y, x-r*.65*math.cos(a+k), y-r*.65*math.sin(a+k), x+r*.65*math.cos(a+k), y+r*.65*math.sin(a+k), (.38,)*3, 2.6)
    VIDA.append((x, y, r))
def levha(x, y, w=H, h=H, renk=KREM):
    dik(R, x, y, w, h, tx(renk, .55)); dik(R, x+5, y+5, w-10, h-10, renk, 12); dik(Y, x, y, w, h, (.40,)*3); dik(Y, x+5, y+5, w-10, h-10, (.5,)*3, 12)
    for a in (x+22, x+w-22):
        for b in (y+22, y+h-22): vida(a, b)
    PANO.append((x, y, w, h, renk))
def gomme(x, y, w, h, r=10, q=SIYAH):
    dik(R, x-5, y-5, w+10, h+10, (.33, .325, .30), r+5); dik(M, x-5, y-5, w+10, h+10, (.42, .75, 0), r+5); dik(Y, x-5, y-5, w+10, h+10, (.55,)*3, r+5); dik(R, x, y, w, h, q, r); dik(Y, x, y, w, h, (.40,)*3, r); dik(M, x, y, w, h, (.60, 0, 0), r)
def tus(x, y, w, h, ad, q=(.60, .575, .49), yan=None, yz=None, b=None, alt=''):
    """kalın basmalı tuş: kovan, etek, yüz"""
    dik(R, x-4, y-4, w+8, h+8, (.018,)*3, 7); dik(Y, x-4, y-4, w+8, h+8, (.34,)*3, 7); grad(R, x, y, w, h, 6, tx(q, .78), tx(q, .40)); dik(Y, x, y, w, h, (.50,)*3, 6)
    yy = yan if yan else q; grad(R, x+5, y+4, w-10, h-13, 5, tx(yy, 1.06 if not yan else .92), tx(yy, .90 if not yan else .74)); dik(Y, x+5, y+4, w-10, h-13, (.64,)*3, 5); dik(M, x, y, w, h, (.46, 0, 0), 6)
    b = b or min(h*.44, 25); yz = yz or (MURE if sum(yy) > .9 else (.62, .60, .52)); yazi(R, ad, x+w/2, y+(h-9)/2+4+b*.34-(b*.35 if alt else 0), b, yz, ara=b*.05)
    if alt: yazi(R, alt, x+w/2, y+(h-9)/2+4+b*.95, b*.62, yz, kalin=False)
    if yan: grad(I, x+5, y+4, w-10, h-13, 5, tx(yan, .62), tx(yan, .34)); yazi(I, ad, x+w/2, y+(h-9)/2+4+b*.34, b, (0, 0, 0), ara=b*.05)
    TUS.append((x+w/2, y+h/2, max(w, h)*.62))
def kol(x, y, ad, on=True, b=1.):
    """ağır mandal"""
    dai(R, x, y, 21*b, (.05,)*3); dai(R, x, y, 18*b, (.36, .355, .33)); dai(M, x, y, 18*b, (.38, .9, 0)); dai(Y, x, y, 18*b, (.60,)*3); dai(R, x, y, 11*b, (.03,)*3); d = -1 if on else 1
    for c, q, k in ((R, (.07,)*3, 19), (R, (.55, .54, .50), 14), (Y, (.78,)*3, 15), (M, (.36, .9, 0), 14)): c.set_line_cap(1); cizgi(c, x, y+d*2*b, x, y+d*28*b, q, k*b); c.set_line_cap(0)
    dai(R, x, y+d*28*b, 9*b, (.68, .67, .62)); yazi(R, ad, x, y-46*b, 16*b, MURE, ara=.8); TUS.append((x, y, 34*b))
def lamba(x, y, w, h, ad, renk, yan=True):
    dik(R, x-5, y-5, w+10, h+10, (.02,)*3, 5); dik(Y, x-5, y-5, w+10, h+10, (.40,)*3, 5); q = tx(renk, .74 if yan else .13); grad(R, x, y, w, h, 3, q, tx(q, .72)); dik(Y, x, y, w, h, (.54,)*3, 3); dik(M, x, y, w, h, (.24, 0, 0), 3)
    b = min(h*.52, 24); yazi(R, ad, x+w/2, y+h/2+b*.35, b, (.015,)*3 if yan else tx(renk, .42), ara=1)
    if yan: grad(I, x, y, w, h, 3, tx(renk, .78), tx(renk, .50)); yazi(I, ad, x+w/2, y+h/2+b*.35, b, (0, 0, 0), ara=1)
def yuz(x, y, r, lo, hi, kir):
    dai(R, x, y, r+13, (.07,)*3); dai(R, x, y, r+10, (.29, .285, .265)); dai(M, x, y, r+10, (.36, .85, 0)); dai(Y, x, y, r+13, (.42,)*3); dai(Y, x, y, r+10, (.66,)*3); dai(R, x, y, r+2, (.012,)*3); dai(R, x, y, r, (.040, .040, .038)); dai(M, x, y, r+2, (.16, 0, 0)); dai(Y, x, y, r+2, (.44,)*3)
    g = cairo.RadialGradient(x, y, r*.2, x, y, r); g.add_color_stop_rgb(0, .035, .030, .018); g.add_color_stop_rgb(1, .115, .092, .052); I.new_path(); I.arc(x, y, r, 0, 7); I.set_source(g); I.fill()
    for i in range(41):
        a = math.radians(135+270*i/40); bu = i % 4 == 0; or_ = i % 2 == 0
        if not or_ and r < 80: continue
        for c, q in ((R, (.80, .765, .65)), (I, (.55, .49, .36))):
            if kir and i > 33: q = (KIRMIZI if c is R else (.55, .07, .03))
            cizgi(c, x+r*(.76 if bu else .84)*math.cos(a), y+r*(.76 if bu else .84)*math.sin(a), x+r*.93*math.cos(a), y+r*.93*math.sin(a), q, r*(.045 if bu else .018))
    for c, q in ((R, (.80, .765, .65)), (I, (.45, .40, .30))): yazi(c, lo, x-r*.44, y+r*.86, r*.21, q); yazi(c, hi, x+r*.44, y+r*.86, r*.21, q)
    CAM.append((x, y, r))
def ibre(x, y, r, ad, v, lo='0', hi='100', kir=True):
    yuz(x, y, r, lo, hi, kir); a = math.radians(135+270*v)
    for c, q in ((R, (.88, .42, .12)), (I, (.75, .30, .06))): c.new_path(); c.move_to(x+r*.86*math.cos(a), y+r*.86*math.sin(a)); [c.line_to(x+r*k*math.cos(a+s), y+r*k*math.sin(a+s)) for k, s in ((.055, 1.57), (.24, 3.02), (.24, 3.26), (.055, -1.57))]; c.close_path(); c.set_source_rgb(*q); c.fill()
    dai(R, x, y, r*.11, (.16,)*3); dai(Y, x, y, r*.11, (.6,)*3); yazi(R, ad, x, y+r*.52, r*.20, (.80, .765, .65), ara=1); yazi(I, ad, x, y+r*.52, r*.20, (.40, .36, .27), ara=1)
CRT = []
def crt(x, y, w, h, ciz, renk=YESIL):
    dik(R, x-24, y-24, w+48, h+48, (.055, .055, .052), 34); dik(Y, x-24, y-24, w+48, h+48, (.68,)*3, 34); dik(M, x-24, y-24, w+48, h+48, (.55, 0, 0), 34); dik(Y, x-10, y-10, w+20, h+20, (.52,)*3, 30); dik(R, x-10, y-10, w+20, h+20, (.018,)*3, 30); dik(Y, x, y, w, h, (.46,)*3, 26)
    dik(R, x, y, w, h, tx(renk, .028), 26); dik(I, x, y, w, h, tx(renk, .030), 26); dik(M, x, y, w, h, (.10, 0, 0), 26); I.save(); yol(I, x, y, w, h, 26); I.clip(); ciz(I, x, y, w, h, renk); I.restore(); CRT.append((x, y, w, h))
def satir(L, b=None):
    def f(c, x, y, w, h, q):
        s = b or h/(len(L)+1.4)*.80
        for i, t in enumerate(L):
            a, _, d = t.partition('|'); yy = y+h*.5+(i-(len(L)-1)/2)*s*1.25+s*.34; yazi(c, a, x+w*.09, yy, s, tx(q, .9), -1, 'Share Tech Mono', False); yazi(c, d, x+w*.91, yy, s, tx(q, .9), 1, 'Share Tech Mono', False)
    return f
AD = {}
def hucre(i, ad, g=1): AD[ad] = (i, g); return (i % 8)*H, (i//8)*H
def ust(x, w, y, t, no, q=MURE):
    """başlık: solda numara, ortada ad, ince çizgi"""
    baslik(t, x+w/2, y+44, 17, q); cizgi(R, x+48, y+60, x+w-48, y+60, q, 2); yazi(R, no, x+50, y+48, 24, q, -1); yazi(R, 'MER', x+w-50, y+48, 24, q, 1)
def sira(n, x0, x1, w): return [x0+(x1-x0-w)*k/(n-1) for k in range(n)]
# 0-1 komuta: ortada ekran, iki yanda aynı iki gösterge
x, y = hucre(0, 'komuta', 2); levha(x, y, 2*H); ust(x, 2*H, y, 'ATTITUDE AND ORBIT', '01')
def yorunge(c, x, y, w, h, q):
    a, b = x+w*.5, y+h*.46; dai(c, a, b, h*.21, tx(q, .55), 2.5); c.save(); c.translate(a, b); c.rotate(-.45); c.scale(1, .42); c.new_path(); c.arc(0, 0, h*.40, 0, 7); c.restore(); c.set_source_rgb(*q); c.set_line_width(2.5); c.stroke(); yazi(c, '400 KM', x+w*.08, y+h*.90, h*.10, q, -1, 'Share Tech Mono', False); yazi(c, '28.5 DEG', x+w*.92, y+h*.90, h*.10, q, 1, 'Share Tech Mono', False)
crt(x+372, y+102, 280, 196, yorunge); [ibre(x+a, y+186, 64, t, v, lo, hi, False) for a, t, v, lo, hi in ((112, 'ALT KM', .5, '200', '600'), (266, 'RATE', .5, '-1', '+1'), (758, 'BUS V', .55, '20', '32'), (912, 'GYRO', .62, '0', '100'))]
[tus(a, y+336, 104, 62, t, yan=q) for a, (t, q) in zip(sira(8, x+48, x+2*H-48, 104), (('GYRO 1', None), ('GYRO 2', None), ('HOLD', YESIL), ('STAR', None), ('SUN', None), ('MAIN BUS', YESIL), ('PORT 1', None), ('PORT 2', None)))]
[tus(a, y+414, 104, 46, t, (.17, .17, .16)) for a, t in zip(sira(8, x+48, x+2*H-48, 104), ('A1', 'A2', 'A3', 'A4', 'B1', 'B2', 'B3', 'B4'))]
# 2-3 haberleşme
x, y = hucre(2, 'telsiz', 2); levha(x, y, 2*H, renk=KAHVE); KR = (.72, .69, .59); ust(x, 2*H, y, 'COMMUNICATIONS', '02', KR); gomme(x+212, y+94, 600, 128, 8)
for k_ in range(49):
    b = k_ % 6 == 0
    for c, q in ((R, (.80, .765, .65)), (I, (.62, .42, .16))): cizgi(c, x+236+k_*11.5, y+206, x+236+k_*11.5, y+(150 if b else 178), q, 3.4 if b else 1.8)
for k_, t in enumerate(('88', '92', '96', '100', '104', '108', '112', '116', '120')): yazi(R, t, x+236+k_*69, y+136, 22, (.80, .765, .65)); yazi(I, t, x+236+k_*69, y+136, 22, (.62, .42, .16))
[dik(c, x+509, y+100, 6, 116, q) for c, q in ((R, KIRMIZI), (I, (.9, .10, .04)))]; [ibre(a, y+158, 66, t, .55, '0', '10') for a, t in ((x+122, 'EARTH'), (x+902, 'MOON'))]
gomme(x+52, y+262, 400, 196, 8)
for k_ in range(40): a, b = x+78+(k_ % 10)*38.6, y+288+(k_//10)*48; dai(R, a, b, 13, (.40, .39, .35)); dai(M, a, b, 13, (.35, .9, 0)); dai(Y, a, b, 13, (.54,)*3); dai(R, a, b, 7, (.008,)*3); dai(Y, a, b, 7, (.25,)*3)
for (a, b), (c_, d), q in (((0, 0), (4, 2), (.42, .06, .04)), ((2, 3), (7, 1), (.52, .50, .44)), ((9, 0), (6, 3), (.09, .09, .09))):   # takılı kordonlar
    x0, y0, x1, y1 = x+78+a*38.6, y+288+b*48, x+78+c_*38.6, y+288+d*48
    for c, k, r_ in ((R, 11, (.01,)*3), (R, 8, q), (Y, 9, (.72,)*3)): c.new_path(); c.move_to(x0, y0); c.curve_to(x0+16, y0+70, x1-16, y1+70, x1, y1); c.set_source_rgb(*r_); c.set_line_width(k); c.stroke()
    for a, b in ((x0, y0), (x1, y1)): dai(R, a, b, 11, tx(q, .8)); dai(Y, a, b, 11, (.75,)*3)
[tus(x+490+(k_ % 4)*122, y+262+(k_//4)*70, 112, 58, t, yan=q) for k_, (t, q) in enumerate((('EARTH', YESIL), ('MOON', None), ('SHIP', None), ('CARGO', None), ('SEND', None), ('HEAR', YESIL), ('TONE', None), ('TAPE', None)))]; [lamba(x+494+k_*163, y+418, 148, 38, t, q, k_ == 0) for k_, (t, q) in enumerate((('CARRIER', YESIL), ('CALL', KEHRIBAR), ('NO SIGNAL', (1, .12, .06))))]
# 4-5 yakıt (yalnız resim), 40-41 canlı yakıt panosu: göstergeler, yuvalar ve lambalar A9OrbitalStation::FuelPanel ile aynı yerde
def yakit(i, ad, canli):
    x, y = hucre(i, ad, 2); levha(x, y, 2*H); dik(R, x+5, y+66, 2*H-10, 10, TURUNCU); ust(x, 2*H, y, 'PROPELLANT TRANSFER', '03'); ADL = ('DEPOT FUEL', 'DEPOT OXID', 'SHIP FUEL', 'SHIP OXID')
    for k_, t in enumerate(ADL):
        (yuz(x+125+k_*200, y+165, 84, '0', '100', False), yazi(R, t, x+125+k_*200, y+165+44, 15, (.80, .765, .65)), yazi(I, t, x+125+k_*200, y+165+44, 15, (.40, .36, .27))) if canli else ibre(x+125+k_*200, y+165, 84, t, (.66, .64, .31, .30)[k_], kir=False)
    (yuz(x+915, y+165, 78, '0', '20', False), yazi(R, 'LINE BAR', x+915, y+206, 15, (.80, .765, .65))) if canli else ibre(x+915, y+165, 78, 'LINE BAR', .1, '0', '20')
    for k_ in range(4):   # boru şeması: yakıt turuncu, oksitleyici siyah
        q = TURUNCU if k_ % 2 == 0 else MURE; cizgi(R, x+125+k_*200, y+272, x+125+k_*200, y+318, q, 9); cizgi(R, x+80+k_*200, y+318, x+215+k_*200, y+318, q, 9)
    if canli:
        for k_, t in enumerate(('VALVE A', 'VALVE B', 'PUMP A', 'PUMP B', 'PURGE', 'SHIP LINE')):
            a, b = x+90+k_*130, y+430; dik(R, a-50, b-92, 100, 150, (.60, .57, .48), 8); dik(R, a-50, b-92, 100, 150, MURE, 8, 2); dai(R, a, b, 22, (.05,)*3); dai(R, a, b, 19, (.38, .37, .34)); dai(M, a, b, 19, (.38, .9, 0)); dai(Y, a, b, 19, (.62,)*3); dai(R, a, b, 11, (.02,)*3); yazi(R, t, a, b-68, 19, MURE); yazi(R, 'ON', a+34, b-22, 14, MURE); yazi(R, 'OFF', a+34, b+34, 14, MURE); TUS.append((a, b, 44))
    else: [tus(a, y+372, 118, 74, t) for a, t in zip(sira(6, x+48, x+820, 118), ('VALVE A', 'VALVE B', 'PUMP A', 'PUMP B', 'PURGE', 'VENT'))]
    [lamba(x+850, y+290+k_*50, 140, 36, t, q, False) for k_, (t, q) in enumerate(LMB)]
LMB = (('LINE SEALED', YESIL), ('TRANSFER', KEHRIBAR), ('SHIP FULL', YESIL)); yakit(4, 'yakit', False)
# 6-7 yaşam
x, y = hucre(6, 'yasam', 2); levha(x, y, 2*H); ust(x, 2*H, y, 'AIR AND WATER', '04'); [ibre(x+112+k_*200, y+172, 82, t, v, '0', hi) for k_, (t, v, hi) in enumerate((('CABIN KPA', .60, '60'), ('OXYGEN', .52, '40'), ('CO2', .18, '1'), ('WATER', .74, '100'), ('CABIN C', .48, '40')))]
[tus(a, y+300, 104, 62, t, yan=q) for a, (t, q) in zip(sira(8, x+48, x+2*H-48, 104), (('FAN 1', YESIL), ('FAN 2', YESIL), ('FAN 3', None), ('BED A', YESIL), ('BED B', None), ('OXYGEN', None), ('WATER', YESIL), ('HEAT', YESIL)))]; [tus(a, y+382, 224, 76, t, (.17, .17, .16), b=22) for a, t in zip(sira(4, x+48, x+2*H-48, 224), ('AIR', 'CLEAN', 'DRINK', 'WARM'))]
def kucuk(i, ad, t, no, renk=KREM, q=MURE): x, y = hucre(i, ad); levha(x, y, renk=renk); ust(x, H, y, t, no, q); return x, y
x, y = kucuk(8, 'crt1', 'RADAR', '05')
def radar(c, x, y, w, h, q):
    a, b = x+w/2, y+h/2; [dai(c, a, b, h*k, tx(q, .55), 2.2) for k in (.14, .27, .40)]; cizgi(c, a-h*.44, b, a+h*.44, b, tx(q, .4), 1.6); cizgi(c, a, b-h*.44, a, b+h*.44, tx(q, .4), 1.6); dik(c, a-9, b-9, 18, 18, q, 2, 3); yazi(c, 'P1', x+w*.08, y+h*.16, 26, q, -1, 'Share Tech Mono', False); yazi(c, 'LATCHED', x+w*.95, y+h*.95, 26, q, 1, 'Share Tech Mono', False)
crt(x+82, y+106, 348, 262, radar); [tus(a, y+414, 92, 58, t) for a, t in zip(sira(4, x+48, x+H-48, 92), ('POWER', 'GAIN', 'RANGE', 'TILT'))]
x, y = kucuk(9, 'crt2', 'TRACKING', '06')
def iz(c, x, y, w, h, q):
    [cizgi(c, x+w*k/8, y+h*.10, x+w*k/8, y+h*.74, tx(q, .22), 1.4) for k in range(1, 8)]; [cizgi(c, x+w*.06, y+h*k, x+w*.94, y+h*k, tx(q, .22), 1.4) for k in (.10, .26, .42, .58, .74)]
    for f in (0, 1.1): c.new_path(); [c.line_to(x+w*(.06+.88*k/60), y+h*(.42+.25*math.sin(k/60*6.283+f))) for k in range(61)]; c.set_source_rgb(*tx(q, .95 if f == 0 else .5)); c.set_line_width(3); c.stroke()
    [dik(c, x+w*a-5, y+h*b-5, 10, 10, q) for a, b in ((.22, .30), (.55, .52), (.78, .24))]; yazi(c, 'STN 4   STN 7   STN 9', x+w/2, y+h*.92, 25, q, 0, 'Share Tech Mono', False)
crt(x+82, y+106, 348, 262, iz, KEHRIBAR); [tus(a, y+414, 92, 58, t) for a, t in zip(sira(4, x+48, x+H-48, 92), ('POWER', 'STN', 'MAP', 'PRINT'))]
x, y = kucuk(10, 'sigorta', 'BREAKERS', '07', KOYU, KR := (.66, .63, .54))
for k_ in range(24):
    a, b = x+84+(k_ % 6)*68.8, y+112+(k_//6)*98; cik = k_ in (9, 20); dai(R, a, b, 25, (.015,)*3); dai(R, a, b, 22, (.36, .35, .32)); dai(M, a, b, 22, (.38, .9, 0)); dai(Y, a, b, 22, (.58,)*3); dai(R, a, b, 15, (.02,)*3)
    if cik: dai(R, a, b, 15, (.70, .68, .60)); dai(R, a, b, 11, (.03,)*3)
    dai(R, a, b, 11 if cik else 13, (.055,)*3); dai(Y, a, b, 13, (.82 if cik else .70,)*3); yazi(R, '%02d' % (k_+1), a, b+45, 19, KR); TUS.append((a, b, 30))
x, y = kucuk(11, 'vana', 'MANIFOLD', '08'); dik(R, x+5, y+66, H-10, 10, TURUNCU); [ibre(x+142+(k_ % 2)*228, y+168+(k_//2)*180, 72, 'BAR %d' % (k_+1), (.42, .42, .40, .41)[k_], '0', '20') for k_ in range(4)]; yazi(R, 'DO NOT OPEN UNDER PRESSURE', x+H/2, y+474, 24, KIRMIZI, ara=1.5)
# 12 saat: altı tambur penceresi boş; rakamları malzeme hücre 43'teki şeritten, oyunun saatinden koyar
x, y = kucuk(12, 'saat', 'STATION TIME', '09'); gomme(x+44, y+118, 424, 150, 12); SAAT = [58, 118, 200, 260, 342, 402]
[(dik(R, x+a, y+136, 54, 114, (.05,)*3, 5), dik(Y, x+a, y+136, 54, 114, (.5,)*3, 5)) for a in SAAT]; [(dai(R, x+a, y+b, 6, KEHRIBAR), dai(I, x+a, y+b, 6, tx(KEHRIBAR, .7))) for a in (186, 328) for b in (172, 214)]
for a, t in ((115, 'HOURS'), (257, 'MINUTES'), (399, 'SECONDS')): yazi(R, t, x+a, y+302, 22, MURE, ara=2)
cizgi(R, x+48, y+326, x+H-48, y+326, MURE, 2); [tus(a, y+356, 124, 84, t, yan=q, b=22) for a, (t, q) in zip(sira(3, x+48, x+H-48, 124), (('DAY', None), ('STATION', KEHRIBAR), ('EARTH', None)))]
x, y = kucuk(13, 'mutfak', 'GALLEY', '10')
for k_, t in enumerate(('BREAKFAST', 'LUNCH', 'DINNER', 'DRINKS', 'FRUIT', 'BREAD', 'TRAYS', 'TOWELS', 'WASTE')):
    a, b = x+46+(k_ % 3)*143, y+84+(k_//3)*132; dik(R, a, b, 134, 122, (.10, .10, .09), 9); dik(Y, a, b, 134, 122, (.38,)*3, 9); q = TURUNCU if t == 'WASTE' else (.62, .59, .49); grad(R, a+4, b+4, 126, 114, 7, tx(q, 1.05), tx(q, .88)); dik(Y, a+4, b+4, 126, 114, (.58,)*3, 7); yazi(R, '%d' % (k_+1), a+16, b+42, 38, MURE, -1); yazi(R, t, a+67, b+72, 21, MURE, ara=1); dik(R, a+37, b+88, 60, 14, (.03,)*3, 7); dik(Y, a+37, b+88, 60, 14, (.36,)*3, 7); TUS.append((a+67, b+92, 50))
x, y = kucuk(14, 'alarm', 'WARNING', '11', KOYU, KR); KZ = (1., .13, .06); [lamba(x+48+(k_ % 2)*213, y+88+(k_//2)*65, 203, 50, t, q, t == 'POWER GOOD') for k_, (t, q) in enumerate((('PRESSURE', KZ), ('POWER GOOD', YESIL), ('FIRE', KZ), ('GYRO', KEHRIBAR), ('CO2 HIGH', KZ), ('PORT OPEN', KEHRIBAR), ('FUEL LEAK', KZ), ('RADIO', KEHRIBAR), ('SUN STORM', KZ), ('HEAT', KEHRIBAR), ('CREW CALL', KEHRIBAR), ('TEST', (.8, .76, .64))))]
x, y = kucuk(15, 'kilit', 'AIRLOCK', '12'); ibre(x+256, y+196, 108, 'KPA', .62, '0', '60', False); [kol(x+a, y+414, t, on, 1.15) for a, t, on in ((108, 'INNER', True), (256, 'VALVE', False), (404, 'OUTER', True))]
# 16-31 levhalar: simge ve kod yan yana, ince çizgi, ad
serit_pay = lambda s: 12 if s else 0
def simge(ad, x, y, s, zemin, yz):
    """Meridian simge dili: koyu kare içinde tek şekil, 100 birimlik ızgara, çizgi 8. Bu projede çizildi."""
    dik(R, x, y, s, s, yz, 26); dik(Y, x, y, s, s, (.53,)*3, 26); c = R; c.save(); c.translate(x, y); c.scale(s/100, s/100); q = zemin; K = 7.5; TAU = 2*math.pi
    def yay(cx, cy, r, a, b, k=K): c.new_path(); c.arc(cx, cy, r, a, b); c.set_source_rgb(*q); c.set_line_width(k); c.stroke()
    def cok(*p): c.new_path(); [c.line_to(*v) for v in p]; c.close_path(); c.set_source_rgb(*q); c.fill()
    L = lambda a, b, d, e, k=K: cizgi(c, a, b, d, e, q, k); D = lambda a, b, r: dai(c, a, b, r, q)
    if ad == 't_port': yay(50, 50, 29, .75, TAU-.75); L(50, 50, 78, 50); cok((74, 38), (90, 50), (74, 62))                       # açık halka ve giriş oku
    elif ad == 't_komuta': D(50, 50, 11); c.save(); c.translate(50, 50); c.rotate(-.5); c.scale(1, .42); yay(0, 0, 35, 0, TAU, 9); c.restore(); D(79, 33, 6)
    elif ad == 't_yasam': D(26, 46, 9); dik(c, 40, 40, 44, 15, q, 7); L(14, 68, 86, 68)                                          # yatan insan
    elif ad == 't_yakit': c.new_path(); c.move_to(50, 14); c.curve_to(56, 34, 74, 46, 74, 62); c.arc(50, 62, 24, 0, math.pi); c.curve_to(26, 46, 44, 34, 50, 14); c.set_source_rgb(*q); c.fill(); cizgi(c, 34, 64, 66, 64, yz, 6)
    elif ad == 't_kargo': dik(c, 20, 26, 60, 50, q, 5); cizgi(c, 20, 44, 80, 44, yz, 5); cizgi(c, 50, 26, 50, 44, yz, 5)
    elif ad == 't_atolye': cok(*[(50+33*math.cos(math.pi/3*k), 50+33*math.sin(math.pi/3*k)) for k in range(6)]); dai(c, 50, 50, 14, yz)
    elif ad == 't_kupola': yay(50, 62, 32, math.pi, TAU); L(14, 64, 86, 64); D(50, 52, 10)                                         # kubbe altında dünya
    elif ad == 't_acil': dik(c, 42, 18, 16, 64, q, 2); dik(c, 18, 42, 64, 16, q, 2)
    elif ad == 'e_yuk1': [L(22, 26+k*12, 78, 26+k*12, 5.5) for k in range(5)]
    elif ad == 'e_yuk2': yay(50, 50, 30, 0, TAU); cok((40, 34), (68, 50), (40, 66))
    elif ad == 'e_yuk3': c.new_path(); c.arc(50, 48, 31, 0, math.pi); c.close_path(); c.set_source_rgb(*q); c.fill(); [D(32+18*k, 34, 5) for k in range(3)]
    elif ad == 'e_yuk4': D(50, 46, 29); dai(c, 62, 38, 25, yz); L(16, 84, 84, 84)
    elif ad == 'e_yuk5': cok((32, 18), (68, 18), (50, 84)); [cizgi(c, 26, 30+k*15, 74, 22+k*15, yz, 5) for k in range(4)]
    elif ad == 'e_oksijen': yay(35, 50, 17, 0, TAU); yay(65, 50, 17, 0, TAU)
    elif ad == 'e_dikkat':
        for k in range(3): u = 28+k*22; c.new_path(); c.move_to(u, 78); c.curve_to(u-14, 62, u+14, 40, u, 20); c.set_source_rgb(*q); c.set_line_width(K); c.stroke()
    elif ad == 'e_meridian':
        yay(50, 50, 32, 0, TAU); L(50, 16, 50, 84); c.save(); c.translate(50, 50); c.scale(.48, 1); yay(0, 0, 32, 0, TAU, 9); c.restore()
    c.restore()
def tabela(i, ad, kod, t, alt, zemin=KREM, yz=MURE, serit=None):
    x, y = hucre(i, ad); levha(x, y, renk=zemin); serit and dik(R, x+5, y+5, 34, H-10, serit)
    kod == 'M' or yazi(R, kod, x+374+serit_pay(serit)/2, y+(238 if len(kod) < 3 else 218), 212 if len(kod) < 3 else 152, yz); simge(ad, x+(50+serit_pay(serit) if kod != 'M' else 155), y+66, 202, zemin, yz); cizgi(R, x+64, y+292, x+H-64, y+292, yz, 5); baslik(t, x+H/2, y+356, 40 if len(t) < 8 else (32 if len(t) < 10 else 27), yz); yazi(R, alt, x+H/2, y+424, 34, yz, ara=3)
for i, a in enumerate((('t_port', 'P1', 'PORT', 'SHIP THIS WAY'), ('t_komuta', 'C2', 'COMMAND', 'RADIO AND ORBIT'), ('t_yasam', 'Q3', 'QUARTERS', 'SLEEP AND FOOD'), ('t_yakit', 'F4', 'PROPELLANT', 'NO OPEN FLAME', TURUNCU), ('t_kargo', 'K5', 'CARGO', 'KEEP PATH CLEAR'), ('t_atolye', 'W6', 'WORKSHOP', 'TIE DOWN TOOLS'), ('t_kupola', 'V7', 'EARTH VIEW', 'CLOSE COVER AFTER USE'), ('t_acil', '60', 'EMERGENCY', 'MINUTES OF OXYGEN', KIRMIZI, (.78, .74, .64)))): tabela(16+i, *a)
for i, a in enumerate((('e_yuk1', 'A14', 'FILTERS', 'KEEP DRY'), ('e_yuk2', 'B07', 'PUMPS', 'SPARE'), ('e_yuk3', 'C22', 'FOOD', '30 DAYS'), ('e_yuk4', 'M03', 'MOON BASE', 'THIS WAY UP', KREM, MURE, TURUNCU), ('e_yuk5', 'M08', 'DRILL PARTS', 'HEAVY', KREM, MURE, TURUNCU), ('e_oksijen', 'O2', 'OXYGEN', '250 BAR', KREM, MURE, (.07, .19, .13)), ('e_dikkat', '!', 'HOT PIPE', 'DO NOT TOUCH', (.66, .42, .04)), ('e_meridian', 'M', 'MERIDIAN', 'ORBITAL STATION'))): tabela(24+i, *a)
x, y = hucre(32, 'gunes'); dik(R, x, y, H, H, (.55, .52, .44)); [dik(R, x+4+a*64, y+4+b*64, 56, 56, (.030+.012*random.random(), .045, .13+.03*random.random()), 6) for a in range(8) for b in range(8)]; [dik(R, x+4+a*64+g, y+4+b*64, 2, 56, (.45, .45, .42)) for a in range(8) for b in range(8) for g in (18, 37)]; dik(M, x, y, H, H, (.25, 0, 0))
x, y = hucre(33, 'izgara'); levha(x, y); [(dik(R, x+50, y+52+k_*27, H-100, 15, (.012,)*3, 7), dik(Y, x+50, y+52+k_*27, H-100, 15, (.25,)*3, 7)) for k_ in range(15)]
x, y = hucre(34, 'serit'); dik(R, x, y, H, H, (.56, .37, .045)); R.save(); R.rectangle(x, y, H, H); R.clip()
for k_ in range(9): R.new_path(); [R.line_to(*p) for p in ((x+k_*128, y), (x+k_*128+64, y), (x+k_*128+64-H, y+H), (x+k_*128-H, y+H))]; R.close_path(); R.set_source_rgb(.035, .035, .033); R.fill()
R.restore(); PANO.append((x, y, H, H, (.56, .37, .045)))
for i, ad, q, t in ((35, 'kapak', KREM, '21'), (36, 'kapak2', KAHVE, '22')):
    x, y = hucre(i, ad); levha(x, y, renk=q); dik(Y, x+34, y+34, H-68, H-68, (.56,)*3, 14); dik(R, x+34, y+34, H-68, H-68, tx(q, .45), 14, 3); gomme(x+176, y+222, 160, 68, 16); dik(R, x+190, y+240, 132, 26, (.40, .39, .36), 13); dik(M, x+190, y+240, 132, 26, (.34, .9, 0), 13); dik(Y, x+190, y+240, 132, 26, (.66,)*3, 13); yazi(R, t, x+66, y+104, 58, MURE, -1); TUS.append((x+256, y+256, 95))
yakit(40, 'yakit2', True)
x, y = hucre(42, 'yanik'); [lamba(x+20, y+20+k_*50, 140, 36, t, q, True) for k_, (t, q) in enumerate(LMB)]
# 43: saat tamburunun rakamları, 10 x (50 x 114)
x, y = hucre(43, 'rakam'); dik(R, x, y, H, 120, (.05,)*3)
for k_ in range(10):
    for c, q in ((R, (.86, .80, .64)), (I, (.86, .47, .11))): yazi(c, str(k_), x+25+k_*50, y+92, 98, q, 0, 'Barlow Condensed SemiBold')
# ---- yıpranma ----
def al(s): return np.frombuffer(s.get_data(), np.uint8).reshape(N, N, 4)[:, :, 2::-1].copy()   # RGB
A, L, YK, MT = al(SR), al(SI), al(SH)[:, :, 0], al(SM)
def gurultu(w, h, *okt):
    s = np.zeros((h, w), np.float32); t = 0
    for i, k in enumerate(okt): g = 2.**-i; s += g*cv2.resize(rng.random((max(2, h//k+2), max(2, w//k+2))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); t += g
    return s/t
yum = lambda a, b, v: np.clip((v-a)/(b-a), 0, 1)
for px, py, w, h, renk in PANO:
    s = (slice(py, py+h), slice(px, px+w)); a = A[s].astype(np.float32)/255; m = MT[s].astype(np.float32)/255; yk = YK[s].astype(np.float32); X, V = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); buyuk, ince, cok = gurultu(w, h, 170, 80, 40), gurultu(w, h, 34, 15, 7), gurultu(w, h, 6, 3, 2)
    boya = 1-m[:, :, 1:2]; acik = yum(.10, .35, a.mean(2, keepdims=True))
    a *= 1-boya*acik*(1-np.array([.99, .90, .68], np.float32))*(yum(.35, .75, buyuk)*.85+.15)[:, :, None]                      # sararma
    kir = yum(.45, .8, buyuk*.6+ince*.4)*.38+yum(60, 0, np.minimum(np.minimum(X, w-X), np.minimum(V, h-V)))*.42*(.4+ince); 
    kab = cv2.absdiff(cv2.GaussianBlur(yk, (0, 0), 7), yk)/40; kir = np.clip(kir+np.clip(kab, 0, .55)*(.5+ince), 0, .85); a *= 1-kir[:, :, None]*np.array([.62, .68, .76], np.float32)                            # köşede, çıkıntı dibinde kir
    # tuşların çevresinde el teması: boya parlar, yazı silinir
    ov = np.zeros((h, w), np.float32)
    for tx_, ty, r in TUS:
        if px <= tx_ < px+w and py <= ty < py+h: q = random.random()**2; ov = np.maximum(ov, q*np.exp(-(((X-tx_+px+random.uniform(-.3, .3)*r)/r)**2+((V-ty+py+random.uniform(-.2, .4)*r)/r)**2)*1.6))
    sil = np.clip(yum(.54, .66, ince*.55+cok*.2+ov*.42)*ov*1.25, 0, 1)[:, :, None]*boya; a = a*(1-sil*.72)+np.array([.47, .43, .35], np.float32)*sil*.72
    # soyulma: kenar, köşe ve vida çevresi; altında çelik, çevresinde pas
    ken = np.minimum(np.minimum(X, w-X), np.minimum(V, h-V)); et = np.exp(-ken/12)*.33+np.exp(-np.hypot(np.minimum(X, w-X), np.minimum(V, h-V))/60)*.20
    vd = np.full((h, w), 1e3, np.float32); ak = np.zeros((h, w), np.float32)
    for vx, vy, r in VIDA:
        if px <= vx < px+w and py <= vy < py+h:
            d = np.hypot(X-vx+px, V-vy+py); vd = np.minimum(vd, d); uz = random.uniform(50, 230); gen = r*random.uniform(.8, 1.5); dy = V-vy+py; ak = np.maximum(ak, random.uniform(.35, .95)*np.exp(-((X-vx+px+(ince-.5)*10)/gen)**2)*yum(-2, 6, dy)*np.exp(-np.maximum(dy, 0)/uz))
    et += np.exp(-np.maximum(vd-10, 0)/9)*.30; so = yum(.655, .69, ince*.42+cok*.22+buyuk*.14+et*.80); pas = np.clip(cv2.GaussianBlur(so, (0, 0), 5)*1.5-so*.25, 0, 1)*(.45+ince*.8); pas = np.clip(np.maximum(pas, ak*(.55+cok*.7))+np.exp(-np.maximum(vd-8, 0)/6)*.6*yum(.35, .6, ince), 0, 1)
    pr = np.stack([.30+.16*ince, .125+.07*ince, .045+.02*cok], 2); a = a*(1-pas[:, :, None]*.80)+pr*pas[:, :, None]*.80; ce = np.stack([.17+.16*cok]*3, 2)*np.array([1.05, .98, .90], np.float32); so3 = so[:, :, None]*boya; pasli = yum(.40, .62, ince)[:, :, None]; a = a*(1-so3)+(ce*(1-pasli)+pr*.75*pasli)*so3
    # çizikler
    c = np.zeros((h, w), np.uint8)
    for _ in range(int(60*w/H)): p = rng.random(2)*[w, h]; an = rng.normal(0, .5)+(1.57 if rng.random() < .25 else 0); u = rng.exponential(38)+6; cv2.line(c, (int(p[0]), int(p[1])), (int(p[0]+u*math.cos(an)), int(p[1]+u*math.sin(an))), int(rng.integers(50, 210)), 1, cv2.LINE_AA)
    c = c.astype(np.float32)[:, :, None]/255; a = a*(1-c*.6)+np.array([.50, .47, .41], np.float32)*c*.6*(.4+acik*.6)
    m[:, :, 0] = np.clip(m[:, :, 0]+.30*kir+.35*pas-.16*ov+.10*(cok-.5), .06, .95); m[:, :, 1] = np.clip(m[:, :, 1]*(1-pas*.8)+so*(1-pasli[:, :, 0])*.75, 0, 1); yk -= so*7+c[:, :, 0]*3
    A[s] = (np.clip(a, 0, 1)*255).astype(np.uint8); MT[s] = (np.clip(m, 0, 1)*255).astype(np.uint8); YK[s] = np.clip(yk, 0, 255).astype(np.uint8); l = L[s].astype(np.float32); l *= 1-np.clip(kir*.5+pas*.6+so*.5, 0, .9)[:, :, None]; L[s] = l.astype(np.uint8)
# ekranlar: fosfor yayılması, tarama çizgisi, kenar kararması, parmak izi ve toz
def parmak(w, h, n):
    f = np.zeros((h, w), np.float32); X, V = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    for _ in range(n):
        cx, cy, a = rng.random()*w, rng.random()*h, rng.random()*3; u, v = (X-cx)*math.cos(a)+(V-cy)*math.sin(a), -(X-cx)*math.sin(a)+(V-cy)*math.cos(a); f = np.maximum(f, np.exp(-((u/11)**2+(v/16)**2)**2)*(.55+.45*np.sin(np.hypot(u, v*.7+9)*1.9))*rng.uniform(.3, 1))
    return f
for x, y, w, h in CRT:
    s = (slice(y, y+h), slice(x, x+w)); l = L[s].astype(np.float32); X, V = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h)); l = l*.92+cv2.GaussianBlur(l, (0, 0), 3)*.9+cv2.GaussianBlur(l, (0, 0), 16)*.9; l *= ((.72+.28*np.cos(np.arange(h)*math.pi*2/4))[:, None]*(1-.55*(X**4+V**4)/2-.25*(X*X+V*V)/2))[:, :, None]
    toz = gurultu(w, h, 60, 20, 8); iz_ = parmak(w, h, 9); l = l*(1-.25*iz_[:, :, None])+(toz*7*yum(.2, 1, V)+iz_*5)[:, :, None]; L[s] = np.clip(l, 0, 255).astype(np.uint8); a = A[s].astype(np.float32); A[s] = np.clip(a+(toz*13*(1+np.maximum(X**4, V**4))+iz_*14)[:, :, None]*np.array([1, .95, .8]), 0, 255).astype(np.uint8); m = MT[s].astype(np.float32); m[:, :, 0] = np.clip(m[:, :, 0]+iz_*95+toz*40, 0, 255); MT[s] = m.astype(np.uint8)
for x, y, r in CAM:
    r = int(r); x, y = int(x), int(y); s = (slice(y-r, y+r), slice(x-r, x+r)); X, V = np.meshgrid(np.linspace(-1, 1, 2*r), np.linspace(-1, 1, 2*r)); d = (np.hypot(X, V) < .98).astype(np.float32); t = gurultu(2*r, 2*r, 40, 14, 5)*d; ip = parmak(2*r, 2*r, 2)*d; A[s] = np.clip(A[s]+(t*15*(1+V)+ip*12)[:, :, None]*np.array([1, .94, .78]), 0, 255).astype(np.uint8); m = MT[s].astype(np.float32); m[:, :, 0] = np.clip(m[:, :, 0]+ip*85+t*45, 0, 255); MT[s] = m.astype(np.uint8)
MT[:, :, 2] = 0; f = cv2.GaussianBlur(YK, (0, 0), 1.6).astype(np.float32); gx, gy = cv2.Sobel(f, cv2.CV_32F, 1, 0, scale=1/8)*.12, cv2.Sobel(f, cv2.CV_32F, 0, 1, scale=1/8)*.12; z = 1/np.sqrt(gx*gx+gy*gy+1); NR = np.stack([-gx*z, -gy*z, z], 2)   # DirectX: yeşil aşağı
yaz = lambda ad, a: cv2.imwrite(O+'/'+ad+'.png', a[:, :, ::-1])
yaz('T_IS_Pano', A); yaz('T_IS_Pano_I', L); yaz('T_IS_Pano_M', cv2.resize(MT, (2048, 2048), interpolation=cv2.INTER_AREA)); yaz('T_IS_Pano_N', cv2.resize(((NR*.5+.5)*255).astype(np.uint8), (2048, 2048), interpolation=cv2.INTER_AREA))
json.dump(AD, open(O+'/pano.json', 'w'), indent=0); print(len(AD), 'hucre')
