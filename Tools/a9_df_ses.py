"""Cep defterlerinin sesleri: gerçek kayıtlardan (Kenney RPG Audio, CC0; KAYNAK.md). Her olay ayrı ses, her sesin üç çekimi: çekimler başka kayıtlardan karılır, yalnız perdesi değiştirilmez.
python3 Tools/a9_df_ses.py -> Kaynak_Varliklar/Florida/Defter/ses/SW_DF_*.wav     Sınav: python3 Tools/a9_ses_olc.py Kaynak_Varliklar/Florida/Defter/ses"""
import subprocess, os, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
R = '/home/claude/aether9/Kaynak_Varliklar/'; G = R+'08_Ses/Kayit_CC0/Kenney/Kitap/'; C = R+'Florida/Defter/ses/'; os.makedirs(C, exist_ok=True); SR = 48000
def al(n):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', G+n+'.ogg', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, 'f4').astype(float); b = np.nonzero(np.abs(x) > .012*np.abs(x).max())[0]; x = x[max(0, b[0]-60):]; return x/np.sqrt((x**2).mean()+1e-12)*.1
def hiz(x, k): n = int(1000*k); return resample_poly(x, 1000, n)
def suz(x, a=None, b=None): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos') if a and b else butter(2, a or b, 'high' if a else 'low', fs=SR, output='sos'), x)
def kat(*p):      # (ses, başlangıç sn, güç)
    n = max(int(t*SR)+len(x) for x, t, g in p); o = np.zeros(n+int(.10*SR))
    for x, t, g in p: i = int(t*SR); o[i:i+len(x)] += x*g
    return o
r0 = np.random.default_rng(4); YANKI = r0.normal(0, 1, int(.09*SR))*np.exp(-np.arange(int(.09*SR))/SR/.018); YANKI = suz(YANKI, 300, 5000); YANKI /= np.sqrt((YANKI**2).sum())
def yaz(ad, x, tepe=-3.):
    x = x+fftconvolve(x, YANKI)[:len(x)]*.07; f = int(.03*SR); x[-f:] *= np.linspace(1, 0, f)**2; x *= 10**(tepe/20)/np.abs(resample_poly(x, 4, 1)).max(); b = np.nonzero(np.abs(x) > .01*np.abs(x).max())[0]; x = x[max(0, b[0]-90):]; wavfile.write(C+'SW_DF_%s.wav' % ad, SR, (x*32767).astype('i2'))
ac, ka = al('bookOpen'), al('bookClose'); fl = [al('bookFlip%d' % i) for i in (1, 2, 3)]; ko = [al('bookPlace%d' % i) for i in (1, 2, 3)]; ku = [al('cloth%d' % i) for i in (1, 2, 3, 4)]; ke = [al('clothBelt'), al('clothBelt2')]; de = [al('handleSmallLeather'), al('handleSmallLeather2'), al('dropLeather')]; to = [al('beltHandle1'), al('beltHandle2')]
def al2(f): x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', R+'08_Ses/Kayit_CC0/'+f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, 'f4').astype(float); b = np.nonzero(np.abs(x) > .012*np.abs(x).max())[0]; x = x[max(0, b[0]-60):]; return x/np.sqrt((x**2).mean()+1e-12)*.1
me = [al2('impactMetal_light_00%d.ogg' % i) for i in range(5)]
for i in range(3):
    yaz('Ac_Metal_%d' % (i+1), kat((hiz(to[i % 2], 1.25), 0, 1.), (suz(hiz(me[i], 1.5), 900), .05, .30), (suz(hiz(ke[i % 2], 1.1), 700), .10, .30)), -8)
    yaz('Kapa_Metal_%d' % (i+1), kat((suz(hiz(me[i+1], .92), 250, 6500)[:int(.22*SR)], 0, 1.), (hiz(ko[i], 1.25), .003, .55), (suz(hiz(to[(i+1) % 2], 1.5), 900), .055, .30)), -6)
for i in range(3):
    j, k = (i+1) % 3, (i+2) % 3; p = (.94, 1., 1.07)[i]
    yaz('Cep_%d' % (i+1), kat((suz(ku[i], None, 5200), 0, 1.), (suz(ku[(i+2) % 4], 400, 4000), .12, .45)), -7)
    yaz('Ac_Bez_%d' % (i+1), kat((hiz(ac, p), 0, 1.), (suz(ku[j], 500, 7000), .02, .40), (hiz(fl[k], .9*p), .11, .30)), -6)
    yaz('Ac_Deri_%d' % (i+1), kat((hiz(de[i % 2], p*.96), 0, 1.1), (hiz(ac, .86*p), .07, .8), (hiz(de[(i+1) % 2], p*1.05), .22, .55), (fl[j], .20, .22)), -6)
    yaz('Ac_Karton_%d' % (i+1), kat((suz(hiz(fl[i], 1.12*p), 700), 0, 1.), (suz(hiz(ac, 1.35*p), 500), .03, .5)), -8)
    yaz('Yaprak_%d' % (i+1), kat((hiz(fl[i], p), 0, 1.), (suz(hiz(fl[j], 1.08), 900), .13+.02*i, .55)), -7)
    yaz('Otur_%d' % (i+1), kat((suz(hiz(ko[i], 1.1*p), None, 2600), 0, 1.), (suz(fl[k], 1200), .02, .18)), -11)
    yaz('Kapa_Bez_%d' % (i+1), kat((hiz(ka, p), 0, 1.), (suz(hiz(ko[i], .92), None, 1800), .006, .75), (suz(ku[i], 500, 6000), .05, .25)), -5)
    yaz('Kapa_Deri_%d' % (i+1), kat((suz(hiz(de[2], .95*p), None, 4200), 0, 1.), (hiz(ka, .84*p), .004, .7), (hiz(de[j % 2], p), .10, .40)), -5)
    yaz('Kapa_Karton_%d' % (i+1), kat((suz(hiz(ka, 1.3*p), 350), 0, 1.), (suz(hiz(fl[j], 1.2), 900), .02, .4)), -8)
    yaz('Lastik_%d' % (i+1), kat((suz(hiz(to[i % 2], 1.5*p), 300, 5200), 0, 1.), (suz(ke[i % 2][:int(.25*SR)], 600), .03, .35)), -8)
    yaz('Bag_%d' % (i+1), kat((hiz(ke[i % 2], .93*p), 0, 1.), (hiz(de[i % 2], p), .28, .7)), -8)
print(len(os.listdir(C)), 'ses')
