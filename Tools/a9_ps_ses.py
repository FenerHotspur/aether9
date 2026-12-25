# Hava patlamasının sesi: N dalgası (iki sert vuruş), uzaktan gelen art patlamalar, çelik rampanın titremesi ve uğultunun sönmesi. Tümü hesapla üretilir.
import numpy as np, wave, os
SR=44100;N=int(SR*14);t=np.arange(N)/SR;rng=np.random.default_rng(442)
def alcak(x,f):
    X=np.fft.rfft(x);h=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X/np.sqrt(1+(h/f)**6),len(x))
def yuksek(x,f):
    X=np.fft.rfft(x);h=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X*(h/f)**2/np.sqrt(1+(h/f)**4),len(x))
y=np.zeros(N)
def vur(at,guc,sure,kes):
    i=int(at*SR);n=int(sure*SR);w=np.linspace(1,-1,n);x=np.zeros(N);x[i:i+n]=w;y[:]+=guc*alcak(x,kes)
vur(.02,1.0,.11,2600);vur(.30,.72,.10,1500)
for a,g in((1.15,.30),(1.62,.22),(2.35,.26),(3.5,.13),(4.6,.10),(6.1,.06)): vur(a+rng.uniform(-.05,.05),g,.09,420)
g=alcak(rng.standard_normal(N),70);g/=np.abs(g).max();y+=g*.55*np.clip(t/.05,0,1)*np.exp(-t/3.2)
# gevşek korkuluk ve ızgara: ayrı ayrı tıkırtılar, sıklığı söner
for f in(312,508,777,1190,1730,2410):
    for a in np.cumsum(rng.exponential(.055,60)):
        if a>3.4: break
        i=int((.05+a)*SR);n=int(.12*SR);k=np.arange(n)/SR;y[i:i+n]+=.05*np.exp(-a/1.1)*np.exp(-k*42)*np.sin(2*np.pi*f*rng.uniform(.98,1.02)*k)
y=yuksek(y,18);y=np.tanh(y*1.25);y*=np.clip((14-t)/3,0,1);y*=.93/np.abs(y).max()
o=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../Kaynak_Varliklar/08_Ses/Savunma/SW_PS_Sok.wav')
w=wave.open(o,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype('<i2').tobytes());w.close();print(len(y)/SR,np.abs(y).max())
