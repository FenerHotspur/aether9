"""Yaşayan göğün sesleri: jet, helikopter, uzak roket. Hepsi hesapla üretilir, dikişsiz döner. -> 08_Ses/Expedition/SW_GK_{Jet,Heli,Roket}.wav.  python3 Tools/a9_gk_ses.py
Uzaklık, gecikme, Doppler ve havanın tizleri yutması oyunda verilir (A9ExpeditionSky.cpp)."""
import numpy as np
from scipy.io import wavfile
SR=48000;r=np.random.default_rng(1969);K='/home/claude/aether9/Kaynak_Varliklar/08_Ses/Expedition/'
def gur(n,f):                                                              # dönen gürültü: tayfı çizilir, faz rastgele; dikiş yok
    w=np.fft.rfftfreq(n,1/SR);a=f(np.maximum(w,1.))*np.exp(2j*np.pi*r.random(len(w)));a[0]=0;x=np.fft.irfft(a,n);return x/x.std()
def yaz(ad,x,t=.89): x=x/np.abs(x).max()*t;wavfile.write(K+'SW_GK_%s.wav'%ad,SR,(x*32767).astype('int16'));print(ad,len(x)/SR,'sn, tepe',np.abs(x).max().round(2),'dikiş',abs(x[0]-x[-1]).round(4))
n=8*SR;t=np.arange(n)/SR;yk=lambda f0,b:(lambda f:np.exp(-(np.log(f/f0)/b)**2))
x=gur(n,lambda f:(1/(1+(f/170.)**1.1))*(f/(f+45)));h=gur(n,yk(2600,.55))*.12+gur(n,yk(900,.7))*.35;g=1+.16*gur(n,lambda f:(f<5)*1.);cat=gur(n,lambda f:(f>300)*(f<4000)*1.)*np.clip(gur(n,lambda f:(f<60)*1.)-1.6,0,3)*.35;v=.05*np.sin(2*np.pi*3125*t+1.5*np.sin(2*np.pi*.5*t));yaz('Jet',(x+h+v)*g+cat)
n=int(SR*60/203*5*4*1.0)//1;n=round(SR*60/203*20);t=np.arange(n)/SR;fb=100*SR/n      # 20 tur, 100 kanat geçişi
f_=(t*fb)%1;dar=np.exp(-((f_-.30)/.075)**2)-.72*np.exp(-((f_-.45)/.10)**2)+.30*np.exp(-((f_-.60)/.05)**2);tur=np.repeat(1+.10*r.normal(0,1,5),1)[(np.floor(t*fb).astype(int))%5];x=dar*tur*1.6
x+=gur(n,yk(420,.8))*(.20+.35*np.exp(-((f_-.38)/.16)**2));kt=round(5*1243/203*20/5)*5;x+=.16*np.sin(2*np.pi*kt/(n/SR)*t)+.09*np.sin(4*np.pi*kt/(n/SR)*t);x+=.05*gur(n,yk(4100,.10))+.18*gur(n,yk(130,.5));yaz('Heli',np.tanh(x*.7))
n=16*SR;x=gur(n,lambda f:(f/(f+9))**2/(1+(f/38.)**1.45));k=np.clip(gur(n,lambda f:(f<900)*(f>20)*1.)-2.0,0,4)**1.2;c=gur(n,lambda f:(f>60)*(f<1400)/(f**.5))*k*.9;g=1+.22*gur(n,lambda f:(f<1.2)*1.)+.12*gur(n,lambda f:(f<9)*1.);yaz('Roket',np.tanh((x*g+c)*.55))
