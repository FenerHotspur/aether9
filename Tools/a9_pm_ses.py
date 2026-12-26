# Benzin pompası: motor ve akış döngüsü, galon zili, tetik.   python3 Tools/a9_pm_ses.py
import os,sys,numpy as np
from scipy.signal import butter,sosfilt
B=os.path.dirname(os.path.abspath(__file__));sys.argv=['x',os.path.join(B,'..','Kaynak_Varliklar','08_Ses','Expedition')]
exec(open(os.path.join(B,'a9_ex_ses.py'),encoding='utf-8').read().split("t = z(14)")[0]);r=np.random.default_rng(13)
L=6;t=z(L+1);n=len(t);f0=np.cumsum(np.full(n,58.)*(1+.003*np.sin(2*np.pi*.7*t)))/SR
x=sum(a*np.sin(2*np.pi*k*f0+k*k) for k,a in((1,.20),(2,.26),(3,.10),(4,.12),(6,.05),(8,.03)))                                   # elektrik motoru ve kanatlı pompa
x+=f_(r.standard_normal(n),'band',[700,5200])*.16*(1+.25*np.sin(2*np.pi*11*t))+f_(r.standard_normal(n),'band',[180,600])*.22     # hortumdaki akış
for k in range(int(L*9)): u=np.maximum(t-r.uniform(0,L+.9),0);x+=.05*(u>0)*np.sin(2*np.pi*r.uniform(420,900)*u*(1+2.2*u))*np.exp(-u/.03)   # depodaki gurultu
m=n-int(L*SR);w=np.linspace(0,1,m)**.5;y=x[:n-m].copy();y[:m]=y[:m]*w+x[n-m:]*w[::-1];yaz('SW_PM_Akis',y,-15)
t=z(1.3);n=len(t);x=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/d) for f,a,d in((2140,.8,.34),(2152,.4,.30),(5210,.35,.12),(8730,.2,.05),(3390,.2,.2)))+r.standard_normal(n)*np.exp(-t/.0012)*.5;yaz('SW_PM_Zil',x,-20)
t=z(.3);n=len(t);x=np.zeros(n)
for t0,g in((.003,.9),(.06,.5)): u=np.maximum(t-t0,0);x+=g*(t>=t0)*(np.sin(2*np.pi*1450*u)*np.exp(-u/.009)+.6*np.sin(2*np.pi*3300*u)*np.exp(-u/.004)+r.standard_normal(n)*np.exp(-u/.0018)*.8)
yaz('SW_PM_Tetik',x,-18)
