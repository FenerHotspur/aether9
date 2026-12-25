# Motorlu siren: iki delikli çark (oran 5:6), dört saniyede hızlanır, sekiz saniye döner, kol bırakılınca on iki saniyede yavaşlar. Tümü hesapla.
import numpy as np,wave,os
SR=44100;T=26.;t=np.arange(int(SR*T))/SR;rng=np.random.default_rng(9)
hiz=np.where(t<14,1-np.exp(-t/1.5),(1-np.exp(-14/1.5))*np.exp(-(t-14)/5.));hiz*=1+.004*np.sin(2*np.pi*.7*t)
def ton(f0):
    ph=2*np.pi*np.cumsum(f0*hiz)/SR;return sum(np.sin(k*ph+k*.4)*a for k,a in((1,1.),(2,.55),(3,.42),(4,.20),(5,.16),(7,.08),(9,.05)))
y=ton(415.)+.9*ton(498.);y*=hiz**2.2*(1+.05*np.sin(2*np.pi*28*np.cumsum(hiz)/SR))
g=rng.standard_normal(len(t));G=np.fft.rfft(g);h=np.fft.rfftfreq(len(t),1/SR);g=np.fft.irfft(G*np.exp(-((h-900)/700)**2),len(t));y+=g/np.abs(g).max()*.35*hiz**2
# yer ve çelik kuleden iki geç yankı, uzakta tizler azalır
Y=np.fft.rfft(y);y=np.fft.irfft(Y/np.sqrt(1+(h/2600)**4),len(t))
for d,a in((.31,.28),(.77,.16),(1.43,.08)): k=int(d*SR);y[k:]+=a*y[:-k]
y=np.tanh(y/np.abs(y).max()*1.6);y*=np.clip((T-t)/2,0,1);y*=.9/np.abs(y).max()
o=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../Kaynak_Varliklar/08_Ses/Savunma/SW_PS_Siren.wav')
w=wave.open(o,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype('<i2').tobytes());w.close();print(T,np.abs(y).max(),'orta kısım rms %.2f'%np.sqrt((y[SR*6:SR*12]**2).mean()))
