# Görev merkezi sesleri: tuş, röle, ret, yazıcı, koltuk, adım, oda uğultusu. Tamamı bu projede sentezlendi.
import numpy as np, wave, os
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/08_Ses/Operasyon/'; os.makedirs(P, exist_ok=True); SR = 48000; r = np.random.default_rng(69)
def yaz(ad, x, tepe=.7, dongu=False):
    x = x/np.abs(x).max()*tepe
    if not dongu: n = int(.006*SR); x[-n:] *= np.linspace(1, 0, n)
    w = wave.open(P+ad+'.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close(); print(ad, round(len(x)/SR, 2), 'sn')
T = lambda s: np.arange(int(s*SR))/SR
def suz(x, a, b):   # bant geçiren (FFT)
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); F *= 1/(1+(a/np.maximum(f, 1))**4)/(1+(f/b)**4); return np.fft.irfft(F, len(x))
def vur(s, kip, g, gk, a=200, b=7000):
    t = T(s); x = suz(r.normal(0, 1, len(t)), a, b)*np.exp(-t/gk)*g
    for f, k, d in kip: x += k*np.exp(-t/d)*np.sin(2*np.pi*f*t+r.uniform(0, 1))
    return x
def ekle(x, y, at): i = int(at*SR); n = min(len(y), len(x)-i); x[i:i+n] += y[:n]
for i in range(3):   # ağır mekanik tuş: iniş, dip, dönüş yayı
    c = 1+.06*(i-1); x = np.zeros(int(.20*SR)); ekle(x, vur(.05, [(2900*c, .25, .003), (1350*c, .35, .006)], .6, .0022), .002); ekle(x, vur(.10, [(410*c, .8, .012), (1720*c, .5, .008), (3300*c, .3, .004)], 1.4, .005), .021); ekle(x, vur(.07, [(2300*c, .25, .006), (5200*c, .12, .003)], .45, .003), .092+.01*i); yaz('SW_OC_Tus_%d' % (i+1), x, .6)
x = np.zeros(int(.30*SR)); ekle(x, vur(.12, [(1850, .6, .010), (3650, .5, .007), (620, .7, .018)], 1.2, .003), .003); ekle(x, vur(.10, [(2150, .4, .009), (4200, .3, .005)], .7, .003), .034); ekle(x, vur(.12, [(1500, .35, .010), (520, .4, .015)], .5, .003), .150); yaz('SW_OC_Role', x, .65)
t = T(.34); z = np.sign(np.sin(2*np.pi*118*t))*.5+np.sin(2*np.pi*236*t)*.3; x = suz(z, 80, 1500)*np.minimum(1, t/.006)*np.minimum(1, (.30-t).clip(0)/.03); x += np.pad(vur(.08, [(700, .4, .012)], .5, .004), (0, len(t)-int(.08*SR))); yaz('SW_OC_Ret', x, .4)
# yazıcı: 11 satır; satırda iğne vuruşları, sonra satır başı ve kâğıt ilerletme
x = np.zeros(int(2.75*SR)); at = .05
for s in range(11):
    n = int(r.integers(14, 26))
    for k in range(n): ekle(x, vur(.018, [(2600+r.normal(0, 160), .5, .003), (980, .4, .004)], 1., .0016, 500, 9000)*r.uniform(.6, 1), at+k*.0068)
    at += n*.0068+.012; ekle(x, vur(.05, [(340, .8, .012), (1250, .4, .007)], .7, .006), at); at += .052
y = suz(r.normal(0, 1, len(x)), 300, 2600)*.035; x += y*(np.arange(len(x)) < at*SR); yaz('SW_OC_Yazici', x[:int((at+.12)*SR)], .55)
t = T(.55); x = suz(r.normal(0, 1, len(t)), 120, 900)*np.exp(-((t-.16)/.10)**2)*.7; f = 330+90*np.sin(2*np.pi*2.1*t); x += np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-((t-.26)/.05)**2)*.10*(1+np.sin(2*np.pi*61*t)); yaz('SW_OC_Koltuk', x, .35)
x = vur(.20, [(112, 1., .030), (238, .5, .018), (760, .14, .010)], .8, .012, 60, 1500); yaz('SW_OC_Adim', x, .5)
# uğultu: 10 sn dikişsiz döngü; trafo 50 Hz katları, fan bandı, floresan 100 Hz
S = 10.; t = T(S); f = np.fft.rfftfreq(len(t), 1/SR); A = np.zeros(len(f)); A += np.exp(-((f-190)/110)**2)*1.+np.exp(-((f-640)/260)**2)*.20+(f > 40)*(f < 5000)*.018; F = A*np.exp(2j*np.pi*r.random(len(f))); x = np.fft.irfft(F, len(t)); x /= x.std()
for h, a in ((50, .55), (100, .9), (150, .22), (200, .30), (300, .12), (400, .08), (600, .04)): x += a*np.sin(2*np.pi*h*t+r.uniform(0, 6))
x *= 1+.06*np.sin(2*np.pi*.3*t); yaz('SW_OC_Ugultu', x, .16, True)
