# Sundurmaya düşen katlı gazete: kâğıdın sürtünüşü, tahtaya tok vuruş, bir küçük sekme, sayfaların yerleşmesi. Gerçek kayıtlardan (Kenney, CC0: KAYNAK.md) -> Florida/Gazete/ses/SW_GZ_Dus_<1-3>.wav.   python3 Tools/a9_gz_ses.py
import numpy as np,soundfile as sf,os
from scipy.signal import resample_poly,butter,sosfilt
R='/home/claude/aether9/Kaynak_Varliklar/';K=R+'08_Ses/Kayit_CC0/';D=R+'Florida/Gazete/ses/';os.makedirs(D,exist_ok=True);SR=48000
def oku(f,p=1.):
    a,s=sf.read(K+f);a=a.mean(1) if a.ndim>1 else a;n=int(SR/p);from math import gcd as g;q=g(n,s);a=resample_poly(a,n//q,s//q);a=a/np.abs(a).max();b=np.argmax(np.abs(a)>.02);return a[max(0,b-20):]
sz=lambda a,t,f:sosfilt(butter(2,f,t,fs=SR,output='sos'),a)
for k,(k1,w1,k2) in enumerate((('cardShove1.wav','impactWood_light_000.ogg','cardSlide4.wav'),('cardSlide1.wav','impactWood_light_004.ogg','cardSlide6.wav'),('cardFan1.wav','impactWood_light_003.ogg','cardSlide7.wav'))):
    o=np.zeros(int(SR*1.15))
    def koy(a,t,v): i=int(t*SR);n=min(len(a),len(o)-i);o[i:i+n]+=a[:n]*v
    koy(sz(oku(k1,.86),'high',300),0.,.30);koy(sz(oku(w1,.62),'low',1500),.055,.95);koy(sz(oku(k1,.70),'low',2600),.058,.55);koy(sz(oku(w1,.74),'low',1200),.055+.150+.02*k,.26);koy(sz(oku(k2,.92),'high',400),.25+.03*k,.22)
    n=len(o);o*=np.minimum(1,np.arange(n)/60.)*np.clip((n-np.arange(n))/(.25*SR),0,1);sf.write(D+'SW_GZ_Dus_%d.wav'%(k+1),(o/np.abs(o).max()*.80).astype('f'),SR,subtype='PCM_16')
