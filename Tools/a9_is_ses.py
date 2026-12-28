# İsmænd'in el sesleri: külahı ısırmak (kıtır), dondurmayı ısırmak (yumuşak), tezgâha bırakılan bozuk para. Gerçek kayıtlardan (Kenney, CC0: KAYNAK.md) -> Florida/Ismaend/ses/SW_IS_{Kitir,Isir,Para}_<1-3>.wav   python3 Tools/a9_is_ses.py
import numpy as np,soundfile as sf,os
from math import gcd
from scipy.signal import resample_poly,butter,sosfilt
R='/home/claude/aether9/Kaynak_Varliklar/';K=R+'08_Ses/Kayit_CC0/';D=R+'Florida/Ismaend/ses/';os.makedirs(D,exist_ok=True);SR=48000
def oku(f,p=1.): a,s=sf.read(K+f);a=a.mean(1) if a.ndim>1 else a;n=int(SR/p);q=gcd(n,s);a=resample_poly(a,n//q,s//q);a=a/np.abs(a).max();b=np.argmax(np.abs(a)>.02);return a[max(0,b-20):]
sz=lambda a,t,f:sosfilt(butter(2,f,t,fs=SR,output='sos'),a)
def yaz(ad,boy,L):
    o=np.zeros(int(SR*boy))
    for a,t,v in L: i=int(t*SR);n=min(len(a),len(o)-i);o[i:i+n]+=a[:n]*v
    n=len(o);o*=np.minimum(1,np.arange(n)/40.)*np.clip((n-np.arange(n))/(.12*SR),0,1);sf.write(D+ad+'.wav',(o/np.abs(o).max()*.8).astype('f'),SR,subtype='PCM_16')
rg=np.random.default_rng(5)
for k in range(3):
    c=[oku('cardShove%d.wav'%(k%2+1),1.5+.2*k),oku('impactWood_light_00%d.ogg'%(k+1 if k<2 else 4),2.4),oku('cardSlide%d.wav'%(1,4,6)[k],1.7)];kr=lambda a,u:a[:int(u*SR)]*np.exp(-np.arange(min(len(a),int(u*SR)))/(.35*u*SR))
    yaz('SW_IS_Kitir_%d'%(k+1),.55,[(kr(sz(c[1],'high',900),.05),t+rg.uniform(0,.012),v) for t,v in((0.,.9),(.035,.6),(.075,.8),(.13,.4),(.21,.25))]+[(kr(sz(c[0],'high',1200),.12),.0,.5),(kr(sz(c[2],'high',1500),.16),.10,.25)])
    yaz('SW_IS_Isir_%d'%(k+1),.42,[(kr(sz(oku('cardShove%d.wav'%(k%2+1),.6),'low',900),.18),0.,.9),(kr(sz(c[2],'band',(500,2600)),.16),.05,.35)])
    m=oku('impactMetal_light_00%d.ogg'%k,2.6);yaz('SW_IS_Para_%d'%(k+1),.7,[(kr(sz(m,'high',1500),.22),0.,.9),(kr(sz(m,'high',1800),.14),.11,.5),(kr(sz(m,'high',2000),.10),.19,.32),(kr(sz(m,'high',2200),.07),.245,.2),(kr(sz(oku('impactWood_light_000.ogg',1.2),'low',2500),.06),0.,.35)])
