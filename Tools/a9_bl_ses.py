"""Balık tutmanın sesleri; hepsi hesapla üretilir. -> 08_Ses/Expedition/SW_BL_{Makara,Fren,Savur,Plop,Kopma,Tik}.wav.  python3 Tools/a9_bl_ses.py"""
import numpy as np
from scipy.io import wavfile
from scipy.signal import lfilter
SR=48000;r=np.random.default_rng(1964);K='/home/claude/aether9/Kaynak_Varliklar/08_Ses/Expedition/'
def yaz(ad,x,t=.85): x=np.asarray(x,float);x=x/np.abs(x).max()*t;wavfile.write(K+'SW_BL_%s.wav'%ad,SR,(x*32767).astype('int16'));print(ad,round(len(x)/SR,2),'sn')
def bant(x,f0,f1): X=np.fft.rfft(x);w=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X*np.exp(-(np.log(np.maximum(w,1)/np.sqrt(f0*f1))/np.log(f1/f0)*1.6)**2),len(x))
def tik(n,F,D,A): t=np.arange(n)/SR;return sum(a*np.exp(-t/d)*np.sin(2*np.pi*f*t+r.random()*6) for f,d,a in zip(F,D,A))
def dizi(sure,adet,F,D,A,oyna):                                              # dönen dizi: vuruşlar uçta başa sarar, dikiş yok
    n=int(SR*sure);x=np.zeros(n)
    for i in range(adet):
        s=int((i+r.uniform(-oyna,oyna))*n/adet)%n;b=tik(int(SR*.03),[f*r.uniform(.985,1.015) for f in F],D,A)*r.uniform(.75,1.);k=(s+np.arange(len(b)))%n;x[k]+=b
    return x
x=dizi(2.,44,(3150,5300,1450),(.0035,.002,.006),(1,.6,.5),.06);yaz('Makara',x+.02*bant(r.normal(0,1,len(x)),900,2600))      # pirinç mandal
x=dizi(1.5,165,(2300,3900,6100),(.0028,.002,.0015),(1,.8,.4),.10);yaz('Fren',x+.05*bant(r.normal(0,1,len(x)),1500,4200))     # kayan fren: aynı mandal, hızlı
n=int(SR*.55);t=np.arange(n)/SR;z=np.exp(-((t-.20)/.085)**2);yaz('Savur',bant(r.normal(0,1,n),260,900)*z+.5*bant(r.normal(0,1,n),900,2600)*np.exp(-((t-.23)/.05)**2),.7)
n=int(SR*.45);t=np.arange(n)/SR;f=520+900*np.exp(-((t-.055)/.03)**2)+500*np.clip(t-.04,0,.1)*8;kb=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-np.clip(t-.03,0,9)/.035)*(t>.03);yaz('Plop',kb+.35*bant(r.normal(0,1,n),900,3800)*np.exp(-t/.018)+.12*bant(r.normal(0,1,n),2000,6000)*np.exp(-np.clip(t-.09,0,9)/.07)*(t>.09),.8)
n=int(SR*.35);t=np.arange(n)/SR;yaz('Kopma',bant(r.normal(0,1,n),1500,7000)*np.exp(-t/.004)*3+np.sin(2*np.pi*np.cumsum(190+260*np.exp(-t/.02))/SR)*np.exp(-t/.06)*.5+.25*bant(r.normal(0,1,n),500,1800)*np.exp(-((t-.10)/.04)**2),.9)
n=int(SR*.16);yaz('Tik',tik(n,(1250,2850,4700),(.010,.006,.003),(1,.7,.5))+np.roll(tik(n,(980,2100),(.012,.006),(.7,.5)),int(.055*SR))*(np.arange(n)>int(.055*SR)),.8)
