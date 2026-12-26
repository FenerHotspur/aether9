# Arşiv ofisi ve makaralı teyp: odanın sesi, sararken motor, tuş sesi.   python3 Tools/a9_of_ses.py   (bantların kendisi: a9_md_bant.py)
import os,sys,numpy as np
from scipy.signal import butter,sosfilt
B=os.path.dirname(os.path.abspath(__file__));sys.argv=['x',os.path.join(B,'..','Kaynak_Varliklar','08_Ses','Expedition')]
exec(open(os.path.join(B,'a9_ex_ses.py'),encoding='utf-8').read().split("t = z(14)")[0]);r=np.random.default_rng(9)
def dongu(ad,x,L,g): n=len(x);m=n-int(L*SR);w=np.linspace(0,1,m)**.5;y=x[:n-m].copy();y[:m]=y[:m]*w+x[n-m:]*w[::-1];yaz(ad,y,g)
# oda: floresan vızıltısı baskın, menfez uzak, ahşap saat iki saniyede bir çift vurur; camdan sokağın boğuk uğultusu
L=26;t=z(L+2);n=len(t);x=f_(r.standard_normal(n),'band',[50,260])*.30+f_(r.standard_normal(n),'band',[1200,3200])*.008+.016*np.sin(2*np.pi*120*t)+.010*np.sin(2*np.pi*240*t+1)+.004*np.sin(2*np.pi*360*t)
for k in range(L+2):
    u=np.maximum(t-k-.3,0);x+=.050*(t>=k+.3)*(np.sin(2*np.pi*(1150 if k%2 else 980)*u)*np.exp(-u/.011)+r.standard_normal(n)*np.exp(-u/.0016)*.6)
dongu('SW_OF_Oda',x,L,-18)
# sarma: motorun tonu, bandın makaraya vuruşu, makaranın hafif yalpası
L=6;t=z(L+1);n=len(t);y=1+.012*np.sin(2*np.pi*4*t);f0=np.cumsum(118*y)/SR
x=sum(a*np.sin(2*np.pi*k*f0+k) for k,a in((1,.22),(2,.16),(3,.07),(6,.05),(9,.025)))+f_(r.standard_normal(n),'band',[1500,7000])*.10*(1+.35*np.sin(2*np.pi*8*t))+f_(r.standard_normal(n),'band',[200,900])*.12
dongu('SW_BT_Sar',x,L,-16)
# piyano tuşu ve arkasından röle: makine susar ya da başlar
t=z(.45);n=len(t);x=np.zeros(n)
for t0,g,fs_ in((.004,.9,(210,640,1730)),(.052,.45,(330,1150,2600)),(.115,.25,(1900,3300,4700))):
    u=np.maximum(t-t0,0);x+=g*(t>=t0)*(sum(np.sin(2*np.pi*f*u+i)*np.exp(-u/(.016-.004*i)) for i,f in enumerate(fs_))*.4+r.standard_normal(n)*np.exp(-u/.0022)*.8)
yaz('SW_BT_Tus',x,-15)
