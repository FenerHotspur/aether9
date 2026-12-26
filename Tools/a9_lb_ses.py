# Giriş holü: odanın sesi (havalandırma, floresan, uzak ayak ve telefon) ve su sebili.   python3 Tools/a9_lb_ses.py
import os,sys,numpy as np
from scipy.signal import butter,sosfilt
B=os.path.dirname(os.path.abspath(__file__));sys.argv=['x',os.path.join(B,'..','Kaynak_Varliklar','08_Ses','Expedition')]
exec(open(os.path.join(B,'a9_ex_ses.py'),encoding='utf-8').read().split("t = z(14)")[0]);r=np.random.default_rng(37)
def dongu(ad,x,L,g): n=len(x);m=n-int(L*SR);w=np.linspace(0,1,m)**.5;y=x[:n-m].copy();y[:m]=y[:m]*w+x[n-m:]*w[::-1];yaz(ad,y,g)
def yanki(x,s,g): n=int(s*SR);h=r.standard_normal(n)*np.exp(-np.arange(n)/SR*6.9/s);h=sosfilt(butter(2,[180,2600],'bandpass',fs=SR,output='sos'),h);h/=np.sqrt((h**2).sum());X=np.fft.rfft(x,len(x)+n);return np.fft.irfft(X*np.fft.rfft(h,len(x)+n))[:len(x)]*g
L=32;t=z(L+2);n=len(t);x=f_(r.standard_normal(n),'band',[45,240])*.34+f_(r.standard_normal(n),'band',[600,1500])*.010+.006*np.sin(2*np.pi*120*t);k=np.zeros(n)
for t0,g in[(4.+.56*i,.5*(1-abs(i-6)/8)) for i in range(13)]+[(21.+.50*i,.34*(1-i/12)) for i in range(11)]:                 # holün öbür ucunda yürüyen biri
    u=np.maximum(t-t0,0);k+=g*(t>=t0)*(np.sin(2*np.pi*170*u)*np.exp(-u/.018)+r.standard_normal(n)*np.exp(-u/.004)*.5)
for t0 in(14.,16.2): u=np.maximum(t-t0,0);k+=.16*((t>=t0)&(t<t0+1.1))*(np.sin(2*np.pi*1180*t)+np.sin(2*np.pi*1420*t))*(.5+.5*np.sign(np.sin(2*np.pi*22*t)))      # uzak telefon
dongu('SW_LB_Oda',x+k*.10+yanki(k,1.9,.55),L,-18)
L=4;t=z(L+1);n=len(t);x=f_(r.standard_normal(n),'band',[900,6500])*.20*(1+.2*np.sin(2*np.pi*9*t))+f_(r.standard_normal(n),'band',[240,700])*.10
for _ in range(90): u=np.maximum(t-r.uniform(0,L+.9),0);x+=.07*(u>0)*np.sin(2*np.pi*r.uniform(700,1900)*u*(1+3*u))*np.exp(-u/.016)
dongu('SW_LB_Su',x,L,-22)
