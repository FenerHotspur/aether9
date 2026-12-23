# Meridian Istasyonu pano dokusu: T_IS_Pano (renk) ve T_IS_Pano_I (ışık maskesi), 4096x4096, 8x8 hücre. Tamamı bu projede çizildi.
#   python3 Tools/a9_is_doku.py Kaynak_Varliklar/Station
import sys, os, math, random
import cairocffi as cairo
O = sys.argv[1] + '/Dokular'; os.makedirs(O, exist_ok=True); N = 4096; H = N//8; random.seed(68)
def yuzey(renk):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, N, N); c = cairo.Context(s); c.set_source_rgb(*renk); c.paint(); return s, c
SR, R = yuzey((.42, .43, .40)); SI, I = yuzey((0, 0, 0))
KREM, SIYAH, BEYAZ, ZEYTIN, KEHRIBAR, YESIL, KIRMIZI = (.80, .77, .68), (.045, .045, .05), (.86, .84, .78), (.27, .30, .22), (1., .62, .16), (.42, 1., .55), (.85, .10, .06)
def ikisi(f, isik=None):
    f(R)
    if isik is not None: f(I, isik)
def dik(c, x, y, w, h, renk, r=0, cizgi=0):
    c.new_path()
    if r: c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.arc(x+w-r, y+r, r, 1.5*math.pi, 0); c.arc(x+w-r, y+h-r, r, 0, .5*math.pi); c.arc(x+r, y+h-r, r, .5*math.pi, math.pi); c.close_path()
    else: c.rectangle(x, y, w, h)
    c.set_source_rgb(*renk)
    if cizgi: c.set_line_width(cizgi); c.stroke()
    else: c.fill()
def yazi(c, t, x, y, b, renk, orta=True, kalin=True):
    c.select_font_face('Jost', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if kalin else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(b); e = c.text_extents(t)
    c.set_source_rgb(*renk); c.move_to(x-(e[2]/2+e[0] if orta else 0), y); c.show_text(t)
def vida(x, y):
    R.new_path(); R.arc(x, y, 7, 0, 7); R.set_source_rgb(.62, .62, .60); R.fill(); R.set_source_rgb(.2, .2, .2); R.set_line_width(2); a = random.random()*3; R.move_to(x-5*math.cos(a), y-5*math.sin(a)); R.line_to(x+5*math.cos(a), y+5*math.sin(a)); R.stroke()
def levha(x, y, w=H, h=H, renk=(.40, .42, .38)):
    dik(R, x, y, w, h, renk); dik(R, x+6, y+6, w-12, h-12, tuple(v*1.12 for v in renk), 10); dik(R, x+9, y+9, w-18, h-18, renk, 9)
    for a in (x+20, x+w-20):
        for b in (y+20, y+h-20): vida(a, b)
def ibre(x, y, r, ad, v, lo='0', hi='100', kir=True):
    R.new_path(); R.arc(x, y, r+7, 0, 7); R.set_source_rgb(.16, .16, .16); R.fill(); R.arc(x, y, r, 0, 7); R.set_source_rgb(*SIYAH); R.fill(); I.new_path(); I.arc(x, y, r, 0, 7); I.set_source_rgb(.10, .09, .07); I.fill()
    for i in range(21):
        a = math.radians(135+270*i/20); k = .80 if i % 5 else .68
        for c, q in ((R, BEYAZ), (I, (.55, .50, .40))):
            c.set_source_rgb(*(q if not (kir and i > 17) else (KIRMIZI if c is R else (.5, .1, .05)))); c.set_line_width(2.5 if i % 5 else 4.5); c.move_to(x+r*k*math.cos(a), y+r*k*math.sin(a)); c.line_to(x+r*.92*math.cos(a), y+r*.92*math.sin(a)); c.stroke()
    a = math.radians(135+270*v)
    for c, q in ((R, (.95, .93, .85)), (I, (.8, .74, .6))): c.set_source_rgb(*q); c.set_line_width(5); c.move_to(x-r*.18*math.cos(a), y-r*.18*math.sin(a)); c.line_to(x+r*.78*math.cos(a), y+r*.78*math.sin(a)); c.stroke()
    R.arc(x, y, r*.10, 0, 7); R.set_source_rgb(.3, .3, .3); R.fill(); yazi(R, ad, x, y+r*.55, r*.20, BEYAZ); yazi(R, lo, x-r*.50, y+r*.80, r*.15, BEYAZ); yazi(R, hi, x+r*.50, y+r*.80, r*.15, BEYAZ)
def salter(x, y, ad, on=True, b=1.):
    R.new_path(); R.arc(x, y, 15*b, 0, 7); R.set_source_rgb(.55, .55, .53); R.fill(); R.arc(x, y, 9*b, 0, 7); R.set_source_rgb(.12, .12, .12); R.fill()
    d = -1 if on else 1; R.set_source_rgb(.86, .86, .84); R.set_line_width(10*b); R.set_line_cap(1); R.move_to(x, y); R.line_to(x, y+d*22*b); R.stroke(); R.set_line_cap(0); yazi(R, ad, x, y-34*b, 13*b, BEYAZ); yazi(R, 'OFF', x, y+42*b, 10*b, (.7, .7, .66), kalin=False)
def lamba(x, y, w, h, ad, renk, yan=True):
    dik(R, x-3, y-3, w+6, h+6, SIYAH, 4); q = tuple(v*(.8 if yan else .22) for v in renk); dik(R, x, y, w, h, q, 3); yazi(R, ad, x+w/2, y+h*.66, h*.42, SIYAH if yan else (.55, .52, .45))
    if yan: dik(I, x, y, w, h, tuple(v*.75 for v in renk), 3); yazi(I, ad, x+w/2, y+h*.66, h*.42, (0, 0, 0))
def crt(x, y, w, h, satir, renk=YESIL):
    dik(R, x-14, y-14, w+28, h+28, (.13, .13, .13), 22); dik(R, x, y, w, h, (.02, .045, .03), 16); dik(I, x, y, w, h, (.010, .035, .018), 16)
    for i, t in enumerate(satir):
        for c in (R, I): c.select_font_face('DejaVu Sans Mono'); c.set_font_size(h/ (len(satir)+1.2)*.72); c.set_source_rgb(*[v*.85 for v in renk]); c.move_to(x+w*.05, y+h*(i+1.15)/(len(satir)+.8)); c.show_text(t)
def kon(i): return (i % 8)*H, (i//8)*H
AD = {}
def hucre(i, ad, gen=1): AD[ad] = (i, gen); return kon(i)
# 0-1 komuta: yörünge
x, y = hucre(0, 'komuta', 2); levha(x, y, 2*H); yazi(R, 'STATION ATTITUDE AND ORBIT', x+H, y+44, 24, BEYAZ); ibre(x+130, y+165, 88, 'ALTITUDE KM', .46, '200', '600', False); ibre(x+330, y+165, 88, 'RATE DEG/S', .5, '-1', '+1'); crt(x+470, y+84, 320, 190, ['ORBIT  400 X 400', 'PERIOD  92.4 MIN', 'INCL  28.5', 'PORT 1  READY']); ibre(x+905, y+165, 72, 'BUS VOLTS', .7, '20', '32')
for k_, t in enumerate(('GYRO 1', 'GYRO 2', 'GYRO 3', 'STAR', 'SUN', 'HEAT', 'RADIO', 'PORT 1', 'PORT 2', 'LIGHTS')): salter(x+70+k_*98, y+400, t, k_ != 8)
for k_, (t, q) in enumerate((('ATTITUDE HOLD', YESIL), ('MAIN BUS', YESIL), ('PORT 2 CLOSED', KEHRIBAR), ('CO2', YESIL), ('LEAK', KIRMIZI))): lamba(x+52+k_*190, y+302, 170, 34, t, q, k_ != 4)
# 2-3 haberleşme
x, y = hucre(2, 'telsiz', 2); levha(x, y, 2*H, renk=(.30, .33, .26)); yazi(R, 'COMMUNICATIONS', x+H, y+44, 24, BEYAZ); [ibre(x+110+k_*165, y+150, 64, t, v) for k_, (t, v) in enumerate((('EARTH', .72), ('MOON', .41), ('SHIP', .60)))]
dik(R, x+560, y+80, 410, 130, SIYAH, 8); [(c.set_source_rgb(*q), c.set_line_width(3), [(c.move_to(x+575+k_*19, y+200), c.line_to(x+575+k_*19, y+(150 if k_ % 5 else 120)), c.stroke()) for k_ in range(21)]) for c, q in ((R, BEYAZ), (I, (.4, .34, .22)))]; [dik(c, x+735, y+92, 5, 110, KEHRIBAR if c is R else (.8, .45, .1)) for c in (R, I)]
for k_ in range(24): R.new_path(); R.arc(x+70+(k_ % 12)*42, y+290+(k_//12)*48, 13, 0, 7); R.set_source_rgb(.60, .60, .58); R.fill(); R.arc(x+70+(k_ % 12)*42, y+290+(k_//12)*48, 7, 0, 7); R.set_source_rgb(.02, .02, .02); R.fill()
[salter(x+620+k_*85, y+330, t) for k_, t in enumerate(('XMIT', 'RECV', 'TONE', 'TAPE'))]; [lamba(x+585+k_*130, y+412, 116, 32, t, q, k_ < 2) for k_, (t, q) in enumerate((('CARRIER', YESIL), ('EARTH LOCK', YESIL), ('CALL', KEHRIBAR)))]
# 4-5 yakıt
x, y = hucre(4, 'yakit', 2); levha(x, y, 2*H, renk=(.36, .33, .25)); yazi(R, 'PROPELLANT TRANSFER', x+H, y+44, 24, BEYAZ); [ibre(x+125+k_*200, y+165, 84, t, v, '0', '100', False) for k_, (t, v) in enumerate((('FUEL A', .66), ('OXIDIZER A', .64), ('FUEL B', .31), ('OXIDIZER B', .30)))]; ibre(x+915, y+165, 78, 'LINE BAR', .55, '0', '20')
for q0 in range(4): R.set_source_rgb(*((.75, .14, .06) if q0 % 2 == 0 else (.10, .28, .50))); R.set_line_width(12); R.move_to(x+80+q0*200, y+345); R.line_to(x+215+q0*200, y+345); R.stroke()
[salter(x+75+k_*110, y+425, t, k_ in (0, 2)) for k_, t in enumerate(('VALVE A', 'VALVE B', 'PUMP A', 'PUMP B', 'PURGE', 'VENT', 'SHIP LINE'))]; [lamba(x+850, y+290+k_*50, 140, 36, t, q, k_ == 0) for k_, (t, q) in enumerate((('LINE SEALED', YESIL), ('TRANSFER', KEHRIBAR), ('OVERPRESSURE', KIRMIZI)))]
# 6-7 yaşam
x, y = hucre(6, 'yasam', 2); levha(x, y, 2*H, renk=(.36, .38, .37)); yazi(R, 'AIR AND WATER', x+H, y+44, 24, BEYAZ); [ibre(x+120+k_*195, y+165, 80, t, v) for k_, (t, v) in enumerate((('CABIN KPA', .60), ('OXYGEN KPA', .52), ('CO2', .18), ('WATER', .74), ('CABIN C', .48)))]
[salter(x+75+k_*98, y+400, t) for k_, t in enumerate(('FAN 1', 'FAN 2', 'FAN 3', 'CO2 BED A', 'CO2 BED B', 'O2 FEED', 'WATER', 'HEAT 1', 'HEAT 2', 'DUMP'))]; [lamba(x+60+k_*235, y+300, 200, 32, t, YESIL) for k_, t in enumerate(('AIR GOOD', 'FANS ON', 'WATER GOOD', 'HEAT GOOD'))]
# 8-15: ince panolar
def kucuk(i, ad, baslik, renk, f): x, y = hucre(i, ad); levha(x, y, renk=renk); yazi(R, baslik, x+H/2, y+44, 22, BEYAZ); f(x, y)
kucuk(8, 'crt1', 'RADAR', (.33, .35, .30), lambda x, y: (crt(x+66, y+78, 380, 290, ['RANGE     0.0 M', 'CLOSING   0.00', 'OFFSET    0.00', '', 'PORT 1  LATCHED']), [salter(x+100+k_*104, y+440, t, b=.9) for k_, t in enumerate(('POWER', 'GAIN', 'RANGE', 'TILT'))]))
kucuk(9, 'crt2', 'TRACKING', (.33, .35, .30), lambda x, y: (crt(x+66, y+78, 380, 290, ['EARTH STN 4  OK', 'EARTH STN 7  OK', 'MOON  BASE   OK', 'CARGO 2  T-41 H', 'NEXT PASS 0:18'], KEHRIBAR), [salter(x+100+k_*104, y+440, t, b=.9) for k_, t in enumerate(('POWER', 'STN', 'MAP', 'PRINT'))]))
kucuk(10, 'sigorta', 'BREAKERS', (.28, .30, .25), lambda x, y: [(dik(R, x+52+(k_ % 7)*60, y+82+(k_//7)*78, 34, 46, SIYAH, 5), dik(R, x+61+(k_ % 7)*60, y+(88 if k_ % 9 else 106)+(k_//7)*78, 16, 18, (.85, .83, .76), 3), yazi(R, str(k_+1), x+69+(k_ % 7)*60, y+144+(k_//7)*78, 12, BEYAZ)) for k_ in range(35)])
kucuk(11, 'vana', 'MANIFOLD', (.36, .33, .25), lambda x, y: ([ibre(x+130+(k_ % 2)*250, y+150+(k_//2)*190, 72, t, .3+.13*k_, '0', '20') for k_, t in enumerate(('BAR 1', 'BAR 2', 'BAR 3', 'BAR 4'))], lamba(x+96, y+440, 320, 34, 'DO NOT OPEN UNDER PRESSURE', KEHRIBAR, False)))
kucuk(12, 'saat', 'STATION TIME', (.33, .35, .30), lambda x, y: (dik(R, x+70, y+90, 372, 120, SIYAH, 8), [yazi(c, '14:32:08', x+256, y+178, 78, KEHRIBAR if c is R else (.9, .5, .12)) for c in (R, I)], ibre(x+150, y+345, 88, 'HOURS', .4, '0', '24', False), ibre(x+360, y+345, 88, 'ORBITS', .8, '0', '16', False)))
kucuk(13, 'mutfak', 'GALLEY', (.62, .60, .54), lambda x, y: ([dik(R, x+50+(k_ % 3)*142, y+80+(k_//3)*130, 128, 116, (.50, .49, .44), 8) or yazi(R, t, x+114+(k_ % 3)*142, y+145+(k_//3)*130, 17, SIYAH) for k_, t in enumerate(('BREAKFAST', 'LUNCH', 'DINNER', 'DRINKS', 'FRUIT', 'BREAD', 'TRAYS', 'TOWELS', 'WASTE'))],))
kucuk(14, 'alarm', 'WARNING', (.20, .20, .20), lambda x, y: [lamba(x+44+(k_ % 2)*218, y+76+(k_//2)*66, 204, 50, t, q, k_ == 1) for k_, (t, q) in enumerate((('PRESSURE', KIRMIZI), ('POWER GOOD', YESIL), ('FIRE', KIRMIZI), ('GYRO', KEHRIBAR), ('CO2 HIGH', KIRMIZI), ('PORT OPEN', KEHRIBAR), ('FUEL LEAK', KIRMIZI), ('RADIO', KEHRIBAR), ('HEAT', KEHRIBAR), ('SUN STORM', KIRMIZI), ('CREW CALL', KEHRIBAR), ('TEST', KEHRIBAR)))])
kucuk(15, 'kilit', 'AIRLOCK', (.33, .35, .30), lambda x, y: (ibre(x+256, y+190, 112, 'KPA', .62, '0', '60', False), salter(x+130, y+400, 'INNER HATCH', b=1.2), salter(x+256, y+400, 'VALVE', False, 1.2), salter(x+382, y+400, 'OUTER HATCH', b=1.2)))
# 16-31: tabelalar (tam hücre genişliği, yarım yükseklik)
def tabela(i, ad, buyuk, alt, zemin, yz=BEYAZ): x, y = hucre(i, ad); dik(R, x, y, H, H, zemin); dik(R, x+14, y+14, H-28, H-28, yz, 12, 5); yazi(R, buyuk, x+H/2, y+H/2+(8 if alt else 26), 62 if len(buyuk) < 9 else (46 if len(buyuk) < 13 else 36), yz); alt and yazi(R, alt, x+H/2, y+H/2+66, 26, yz)
for i, a in enumerate((('t_port', 'PORT 1', 'SHIP THIS WAY', (.27, .30, .22)), ('t_komuta', 'COMMAND', 'RADIO AND ORBIT', (.27, .30, .22)), ('t_yasam', 'QUARTERS', 'SLEEP AND FOOD', (.27, .30, .22)), ('t_yakit', 'PROPELLANT', 'NO OPEN FLAME', (.62, .30, .05)), ('t_kargo', 'CARGO', 'KEEP PATH CLEAR', (.27, .30, .22)), ('t_atolye', 'WORKSHOP', 'TIE DOWN TOOLS', (.27, .30, .22)), ('t_kupola', 'EARTH VIEW', '', (.10, .20, .32)), ('t_acil', 'EMERGENCY', 'OXYGEN  60 MIN', (.55, .06, .04)))): tabela(16+i, *a)
for i, (ad, t, a, z, w) in enumerate((('e_yuk1', 'A-14', 'FILTERS', KREM, SIYAH), ('e_yuk2', 'B-07', 'SPARE PUMPS', KREM, SIYAH), ('e_yuk3', 'C-22', 'FOOD  30 DAYS', KREM, SIYAH), ('e_yuk4', 'M-03', 'FOR THE MOON BASE', (.62, .30, .05), BEYAZ), ('e_yuk5', 'M-08', 'DRILL PARTS', (.62, .30, .05), BEYAZ), ('e_oksijen', 'O2', '250 BAR', (.10, .28, .20), BEYAZ), ('e_dikkat', 'CAUTION', 'HOT PIPE', (.80, .55, .05), SIYAH), ('e_meridian', 'MERIDIAN', 'ORBITAL STATION', (.78, .76, .70), SIYAH))): tabela(24+i, ad, t, a, z, w)
# 32: güneş paneli, 33: havalandırma, 34: tehlike şeridi, 35: raf kapağı, 36: uyku tulumu etiketi, 37: harita
x, y = hucre(32, 'gunes'); dik(R, x, y, H, H, (.55, .52, .44)); [dik(R, x+4+a*64, y+4+b*64, 56, 56, (.030+.012*random.random(), .045, .13+.03*random.random()), 6) for a in range(8) for b in range(8)]; [dik(R, x+4+a*64+g, y+4+b*64, 2, 56, (.45, .45, .42)) for a in range(8) for b in range(8) for g in (18, 37)]
x, y = hucre(33, 'izgara'); levha(x, y, renk=(.55, .54, .49)); [dik(R, x+50, y+56+k_*27, H-100, 13, (.06, .06, .06), 6) for k_ in range(15)]
x, y = hucre(34, 'serit'); dik(R, x, y, H, H, (.72, .50, .06)); R.save(); R.rectangle(x, y, H, H); R.clip(); [(R.set_source_rgb(.04, .04, .04), R.move_to(x+k_*128, y), R.line_to(x+k_*128+64, y), R.line_to(x+k_*128+64-H, y+H), R.line_to(x+k_*128-H, y+H), R.close_path(), R.fill()) for k_ in range(9)]; R.restore()
x, y = hucre(35, 'kapak'); levha(x, y, renk=(.66, .64, .57)); dik(R, x+196, y+226, 120, 60, (.30, .30, .28), 10); dik(R, x+206, y+240, 100, 22, (.75, .75, .72), 8)
x, y = hucre(36, 'kapak2'); levha(x, y, renk=(.33, .36, .27)); dik(R, x+196, y+226, 120, 60, (.16, .16, .15), 10); dik(R, x+206, y+240, 100, 22, (.75, .75, .72), 8)
# 40-41: canlı yakıt panosu. İbre, kol ve yanan lamba boyanmaz; oyun gerçek parçaları üstüne koyar (A9OrbitalStation::FuelPanel). 42: yanan lamba yüzleri.
def kadran(x, y, r, ad, lo, hi, kir=False):
    global yazi
    R.save(); ibre(x, y, r, '', 0, lo, hi, kir)
    for c, q in ((R, SIYAH), (I, (.10, .09, .07))): c.new_path(); c.arc(x, y, r*.665, math.radians(110), math.radians(430)); c.close_path(); c.set_source_rgb(*q); c.fill()
    R.restore(); a = math.radians(135)
    for c, q in ((R, SIYAH), (I, (.10, .09, .07))): c.set_source_rgb(*q); c.set_line_width(9); c.move_to(x, y); c.line_to(x+r*.665*math.cos(a), y+r*.665*math.sin(a)); c.stroke()
    for c, q in ((R, BEYAZ), (I, (.55, .50, .40))): c.set_source_rgb(*q); c.set_line_width(4.5); c.move_to(x+r*.68*math.cos(a), y+r*.68*math.sin(a)); c.line_to(x+r*.92*math.cos(a), y+r*.92*math.sin(a)); c.stroke()
    yazi(R, ad, x, y+r*.38, r*.17, BEYAZ)
def yuva(x, y, ad): R.new_path(); R.arc(x, y, 17, 0, 7); R.set_source_rgb(.55, .55, .53); R.fill(); R.arc(x, y, 10, 0, 7); R.set_source_rgb(.06, .06, .06); R.fill(); yazi(R, 'ON', x, y-30, 11, (.7, .7, .66), kalin=False); yazi(R, 'OFF', x, y+40, 11, (.7, .7, .66), kalin=False); yazi(R, ad, x, y-50, 15, BEYAZ)
x, y = hucre(40, 'yakit2', 2); levha(x, y, 2*H, renk=(.36, .33, .25)); yazi(R, 'PROPELLANT TRANSFER', x+H, y+44, 24, BEYAZ)
[kadran(x+125+k_*200, y+165, 84, t, '0', '100') for k_, t in enumerate(('DEPOT FUEL', 'DEPOT OXID', 'SHIP FUEL', 'SHIP OXID'))]; kadran(x+915, y+165, 78, 'LINE BAR', '0', '20')
for q0 in range(4): R.set_source_rgb(*((.75, .14, .06) if q0 % 2 == 0 else (.10, .28, .50))); R.set_line_width(12); R.move_to(x+80+q0*200, y+318); R.line_to(x+215+q0*200, y+318); R.stroke()
[yuva(x+90+k_*130, y+430, t) for k_, t in enumerate(('VALVE A', 'VALVE B', 'PUMP A', 'PUMP B', 'PURGE', 'SHIP LINE'))]
LMB = (('LINE SEALED', YESIL), ('TRANSFER', KEHRIBAR), ('SHIP FULL', YESIL)); [lamba(x+850, y+290+k_*50, 140, 36, t, q, False) for k_, (t, q) in enumerate(LMB)]
x, y = hucre(42, 'yanik'); [lamba(x+20, y+20+k_*50, 140, 36, t, q, True) for k_, (t, q) in enumerate(LMB)]
SR.write_to_png(O+'/T_IS_Pano.png'); SI.write_to_png(O+'/T_IS_Pano_I.png')
import json; json.dump(AD, open(O+'/pano.json', 'w'), indent=0); print(len(AD), 'hucre')
