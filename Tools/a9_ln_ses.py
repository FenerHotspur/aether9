# Seyir odası eşya sesleri: seramik fincan, taş satranç taşı, elin kavrayışı. Kip (modal) sentezi; tamamı bu projede üretildi.
import numpy as np, wave, os
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/08_Ses/Oda/'; os.makedirs(P, exist_ok=True); SR = 48000; r = np.random.default_rng(9)
def yaz(ad, x, tepe=.7):
    x = x/np.abs(x).max()*tepe; n = int(.004*SR); x[-n:] *= np.linspace(1, 0, n); w = wave.open(P+ad+'.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def vur(kip, sure, sert, gurultu, gk):
    t = np.arange(int(sure*SR))/SR; x = np.zeros_like(t)
    for f, a, s in kip: x += a*np.exp(-t/s)*np.sin(2*np.pi*f*(1+r.normal(0, .004))*t+r.uniform(0, .6))
    k = int(sert*SR); x[:k] *= np.sin(np.linspace(0, np.pi/2, k)); g = r.normal(0, 1, len(t))*np.exp(-t/gk); return x+gurultu*np.convolve(g, np.ones(5)/5, 'same')
for i in range(3):
    c = 1+.05*(i-1); yaz('SW_LN_Seramik_%d' % (i+1), vur([(2350*c, 1., .070), (3890*c, .7, .050), (5720*c, .45, .034), (8100*c, .25, .018), (940*c, .35, .022)], .5, .0004, .25, .0025))
    c = 1+.09*(i-1); yaz('SW_LN_Tas_%d' % (i+1), vur([(1480*c, 1., .012), (2660*c, .8, .009), (4350*c, .5, .006), (620*c, .7, .016)], .22, .0003, .5, .0018), .6)
t = np.arange(int(.16*SR))/SR; g = np.convolve(r.normal(0, 1, len(t)), np.ones(24)/24, 'same')*np.exp(-((t-.03)/.028)**2); yaz('SW_LN_Kavra', g, .25)
