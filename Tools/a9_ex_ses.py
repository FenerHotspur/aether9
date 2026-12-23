# Sefer sesleri (tamamı sentez, kayıt yok).  python3 Tools/a9_ex_ses.py Kaynak_Varliklar/08_Ses/Expedition
import sys, os, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
O = sys.argv[1]; os.makedirs(O, exist_ok=True); SR = 48000; r = np.random.default_rng(1969)
def f_(x, tip, w, n=2): return sosfilt(butter(n, w, tip, fs=SR, output='sos'), x)
def yaz(ad, x, tepe): x = x/np.abs(x).max()*10**(tepe/20); wavfile.write(f'{O}/{ad}.wav', SR, (x*32767).astype(np.int16)); print(ad, round(len(x)/SR, 2), 'sn rms %.1f dB' % (20*np.log10(np.sqrt((x*x).mean()))))
def z(s): return np.arange(int(s*SR))/SR
def dongu(x, k): w = np.linspace(0, 1, k); y = x[k:].copy(); y[-k:] = y[-k:]*np.sqrt(1-w) + x[:k]*np.sqrt(w); return y
def citirti(n, hiz):   # büyük motorların çatlaması: asimetrik basınç sıçramaları
    d = np.zeros(n); i = r.integers(0, n, int(n/SR*hiz)); d[i] = r.pareto(2.2, len(i)) + .2; k = np.exp(-np.arange(900)/130.)*np.r_[np.ones(60), -.35*np.ones(840)]; return np.convolve(d, k)[:n]
t = z(14); n = r.standard_normal(len(t)); g = 1 + .22*f_(r.standard_normal(len(t)), 'low', 3)*12
x = 1.5*f_(n, 'band', [22, 90])*3 + .9*f_(n, 'band', [90, 420]) + .28*f_(n, 'band', [420, 2600]) + .30*f_(citirti(len(t), 210), 'high', 60)
yaz('SW_EX_Roket', dongu(np.tanh(x*g*.55), 3*SR), -1.5)                                   # dışarıdan
yaz('SW_EX_RoketKabin', dongu(np.tanh((2.2*f_(n, 'band', [18, 70])*3 + .5*f_(n, 'band', [70, 190]) + .08*f_(n, 'band', [600, 1500]))*g*.5), 3*SR), -2.5)   # kabinde
t = z(5.5); n = r.standard_normal(len(t)); e = np.minimum(t/1.6, 1)**2.2*np.exp(-np.maximum(t-2.4, 0)/1.6); yaz('SW_EX_Atesleme', np.tanh((f_(n, 'band', [25, 160])*3 + .5*f_(n, 'band', [160, 1800]) + .5*f_(citirti(len(t), 160), 'high', 70))*e*1.3), -1.)
t = z(2.6); yaz('SW_EX_Kademe', np.sin(2*np.pi*(46*t + 30*(1-np.exp(-t*14))/14))*np.exp(-t/.42) + .7*f_(r.standard_normal(len(t)), 'band', [80, 900])*np.exp(-t/.09) + .25*sum(np.sin(2*np.pi*q*t+q)*np.exp(-t/.55) for q in (137, 211, 344, 517)), -1.5)
t = z(2.2); x = np.zeros_like(t)
for k, a in ((0, 1.), (.16, .6), (.27, .8), (.62, .45), (.70, .5)):
    s = np.maximum(t-k, 0); x += (t >= k)*a*(np.sin(2*np.pi*71*s)*np.exp(-s/.10) + .5*sum(np.sin(2*np.pi*q*s+q)*np.exp(-s/.16) for q in (263, 418, 702, 1130))/2)
yaz('SW_EX_Kenetlenme', x, -2.)
for i in range(4):   # ay adımı: giysiden iletilen, boğuk
    t = z(.5); yaz(f'SW_EX_Adim_{i+1}', f_(r.standard_normal(len(t)), 'band', [70, 330 + 40*i])*np.exp(-t/.06)*np.minimum(t/.01, 1) + .5*np.sin(2*np.pi*(58+4*i)*t)*np.exp(-t/.05) + .10*f_(r.standard_normal(len(t)), 'band', [800, 2600])*np.exp(-t/.05), -9)
t = z(.9); yaz('SW_EX_Ornek', f_(r.standard_normal(len(t)), 'band', [300, 1900])*np.exp(-t/.12) + .5*np.sin(2*np.pi*190*t)*np.exp(-t/.05), -9)
t = z(12); n = r.standard_normal(len(t)); yaz('SW_EX_Kiyi', dongu(f_(n, 'band', [120, 900])*(1 + .6*np.sin(2*np.pi*t/6)) + .25*f_(n, 'band', [1500, 5000])*(1+.8*np.sin(2*np.pi*t/4+1)), 3*SR), -14)

# ---- Yaşayan Ay: araç motoru (gövdeden iletilen elektrik motoru uğultusu, dikişsiz), alıcı bipi, kayıt okuma
t = z(6); m = np.zeros_like(t)
for h, a in ((1, 1.), (2, .55), (3, .30), (5, .18), (8, .10)): m += a*np.sin(2*np.pi*62*h*t + h)*(1 + .06*np.sin(2*np.pi*(h % 3 + 1)*t))
m += .35*np.sin(2*np.pi*744*t)*(.5 + .5*np.sin(2*np.pi*8*t)) + 1.1*f_(r.standard_normal(len(t)), 'band', [60, 260]); yaz('SW_EX_AracMotor', dongu(m, SR), -9)
t = z(.22); yaz('SW_EX_Bip', np.sin(2*np.pi*1180*t)*np.minimum(t/.006, 1)*np.exp(-np.maximum(t-.09, 0)/.018), -8)
t = z(3.2); x = np.zeros_like(t)
for i in range(46): s_ = .12 + i*.062; f0 = r.choice([1200, 1600, 2000, 2400]); g = (t >= s_)*(t < s_+.045); x += g*np.sin(2*np.pi*f0*t)
yaz('SW_EX_Kayit', f_(x, 'band', [700, 3000]) + .10*f_(r.standard_normal(len(t)), 'band', [400, 3000]), -12)

# ---- Meridian istasyonu: havalandırma uğultusu (dikişsiz) ve yakıt pompası -> Kaynak_Varliklar/Station/Ses
O = os.path.join(O, '..', '..', 'Station', 'Ses'); os.makedirs(O, exist_ok=True)
t = z(12); n = r.standard_normal(len(t)); x = .9*f_(n, 'band', [90, 420]) + .30*f_(n, 'band', [420, 1800]) + sum(a*np.sin(2*np.pi*q*t+q) for q, a in ((98, .05), (147, .035), (294, .02), (392, .012)))
for s_ in (2.1, 5.6, 8.3): k = np.maximum(t-s_, 0); x += (t >= s_)*.10*np.sin(2*np.pi*640*k)*np.exp(-k/.02)   # röle
yaz('SW_IS_Hava', dongu(x, 2*SR), -14)
t = z(8); n = r.standard_normal(len(t)); x = sum(a*np.sin(2*np.pi*q*t+q)*(1+.10*np.sin(2*np.pi*3*t)) for q, a in ((73, .8), (146, .5), (219, .25), (438, .10))) + .8*f_(n, 'band', [200, 900])*(1+.4*np.sin(2*np.pi*6*t)) + .25*f_(n, 'band', [1500, 4200])
yaz('SW_IS_Pompa', dongu(x, 1*SR), -9)
