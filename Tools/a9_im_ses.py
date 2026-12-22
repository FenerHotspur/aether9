# Immersion sesleri (tamami sentez, kayit yok): RCS vurusu, giysi havalandirmasi, govde citirtisi.  python3 Tools/a9_im_ses.py Kaynak_Varliklar/08_Ses/Immersion
import sys, os, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
O = sys.argv[1]; os.makedirs(O, exist_ok=True); SR = 48000; r = np.random.default_rng(1969)
def bp(x, a, b, n=2): return sosfilt(butter(n, [a, b], 'band', fs=SR, output='sos'), x)
def yaz(ad, x, tepe): x = x/np.abs(x).max()*10**(tepe/20); wavfile.write(f'{O}/{ad}.wav', SR, (x*32767).astype(np.int16)); print(ad, len(x)/SR, 'sn', 'rms %.1f dB' % (20*np.log10(np.sqrt((x*x).mean()))))
def z(s): return np.arange(int(s*SR))/SR
# RCS: vana tiki + gövdeden iletilen kisa gumburtu. Vakumda egzoz sesi yok; duyulan sey metalin kendisidir.
for i, (f, d) in enumerate(((62, .13), (54, .16), (71, .11))):
    t = z(.55); x = np.sin(2*np.pi*(f*t + 18*(1-np.exp(-t*30))/30))*np.exp(-t/d)*np.minimum(t/.004, 1)
    x += .22*bp(r.standard_normal(len(t)), 90, 420)*np.exp(-t/.07); tik = bp(r.standard_normal(len(t)), 900, 2600)*np.exp(-t/.006)*.16
    k = int((.05+.01*i)*SR); tik2 = np.zeros_like(t); tik2[k:] = tik[:-k]*.6; h = sum(np.sin(2*np.pi*q*t+q)*np.exp(-t/.09)*.03 for q in (187, 263, 391)); yaz(f'SW_IM_RCS_{i+1}', x + tik + tik2 + h, -5)
# Giysi hava akisi: kask icinde surekli, cok hafif; dikissiz dongu (4 sn capraz gecis)
t = z(14); n = r.standard_normal(len(t)); x = bp(n, 260, 1500)*(1+.10*np.sin(2*np.pi*t/7)) + .5*bp(n, 90, 240) + .10*np.sin(2*np.pi*118*t) + .05*np.sin(2*np.pi*236*t); k = 4*SR; w = np.linspace(0, 1, k); y = x[:-k].copy(); y[:k] = x[:k]*np.sqrt(w) + x[-k:]*np.sqrt(1-w); yaz('SW_IM_GiysiHava', y, -14)
# Isil gerilme citirtilari
for i, q in enumerate(((820, 1310, 2140), (610, 1120, 1740), (980, 1620, 2600))):
    t = z(.5); yaz(f'SW_IM_Citirti_{i+1}', sum(np.sin(2*np.pi*f*t)*np.exp(-t/(.018+.010*j)) for j, f in enumerate(q)) + .4*np.sin(2*np.pi*140*t)*np.exp(-t/.05) + .3*bp(r.standard_normal(len(t)), 500, 3000)*np.exp(-t/.004), -12)
