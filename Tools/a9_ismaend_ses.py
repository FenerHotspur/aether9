"""İsmænd'in çanı: kendi melodimiz, mekanik müzik kutusu, tavandaki huni hoparlörden. -> SW_DV_Korna_4.wav.  python3 Tools/a9_ismaend_ses.py"""
import numpy as np,os
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
SR=48000;r=np.random.default_rng(64);T=9.2;n=int(T*SR);o=np.zeros(n);b=.235
N=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11);f=lambda s:523.25*2**((N[s[0]]+12*int(s[1:] or 0))/12)
M=[('E',1),('G',1),('C1',1),('A',1),('G',2),('D',1),('E',1),('G',1),('E',1),('D',2),('C',1),('D',1),('E',1),('A',1),('G',1),('B',1),('C1',2),('D1',1),('B',1),('G',1),('A',1),('B',1),('G',1),('C1',4)];t0=.05
for i,(s,d) in enumerate(M):
    t0_=t0+r.normal(0,.007);k=int(t0_*SR);u=np.arange(int(1.6*SR))/SR;w=f(s)*(1+r.normal(0,.0012));y=sum(a*np.sin(2*np.pi*w*m*u)*np.exp(-u/q) for m,a,q in((1,1.,.55),(2.756,.42,.22),(5.404,.20,.09),(8.93,.10,.04)))+.25*r.standard_normal(len(u))*np.exp(-u/.0025);y*=.85+.3*r.random();e=min(n,k+len(y));o[k:e]+=y[:e-k]
    if i%2==0: w/=2;y=.55*sum(a*np.sin(2*np.pi*w*m*u)*np.exp(-u/q) for m,a,q in((1,1.,.6),(2.756,.3,.2)));o[k:e]+=y[:e-k]
    t0+=d*b
o*=1+.035*np.sin(2*np.pi*5.1*np.arange(n)/SR);o=sosfilt(butter(2,[420,4600],'band',fs=SR,output='sos'),o);o=np.tanh(o/np.abs(o).max()*2.2);g=np.arange(n)/SR;o*=np.clip((T-g)/.8,0,1);o+=.004*sosfilt(butter(2,[300,3000],'band',fs=SR,output='sos'),r.standard_normal(n));o*=10**(-20/20)/o.std();wavfile.write(os.path.dirname(os.path.abspath(__file__))+'/../Kaynak_Varliklar/08_Ses/Expedition/SW_DV_Korna_4.wav',SR,np.int16(np.clip(o,-1,1)*32767))
