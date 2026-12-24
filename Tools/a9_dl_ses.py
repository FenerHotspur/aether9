# Metalden dinleme sesleri: kaska duvardan geçen titreşim (tamamı sentez, 2,6 kHz üstü yok: yumuşak contalı temas tizleri yutar). python3 Tools/a9_dl_ses.py
import os,numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
O='Kaynak_Varliklar/08_Ses/Dinleme';os.makedirs(O,exist_ok=True);SR=48000;r=np.random.default_rng(31)
bp=lambda x,a,b,n=2:sosfilt(butter(n,[a,b],'band',fs=SR,output='sos'),x)
lp=lambda x,a,n=4:sosfilt(butter(n,a,'low',fs=SR,output='sos'),x)
z=lambda s:np.arange(int(s*SR))/SR
def dongu(x,s): k=int(s*SR);a=np.linspace(0,1,k);y=x[:-k].copy();y[:k]=y[:k]*np.sqrt(a)+x[-k:]*np.sqrt(1-a);return y
def yaz(ad,x,rms,uc=False):
    x=lp(x,2600);x=x-x.mean();x*=10**(rms/20)/np.sqrt((x**2).mean());p=np.abs(x).max();x=x*min(1,.89/p)
    if uc: k=96;x[:k]*=np.linspace(0,1,k);x[-k*8:]*=np.linspace(1,0,k*8)
    wavfile.write(f'{O}/{ad}.wav',SR,(x*32767).astype(np.int16));print(ad,round(len(x)/SR,2),'tepe %.2f'%np.abs(x).max())
# pompa ve hava dolaşımı: 24 devir/sn çark, 5 kanat, akan su
t=z(6.6);f=24.5*(1+.004*np.sin(2*np.pi*.31*t));F=2*np.pi*np.cumsum(f)/SR
x=.8*np.sin(F)+.5*np.sin(2*F+.6)+.65*np.sin(5*F+1)+.28*np.sin(10*F+.2)+.10*np.sin(15*F)
n=r.standard_normal(len(t));x+=.9*bp(n,120,420)*(1+.25*np.sin(F))+.35*bp(r.standard_normal(len(t)),500,1400)*(1+.4*np.sin(2*np.pi*.7*t))
yaz('SW_DL_Pompa',dongu(x,.6),-24)
# conta sızıntısı: dar aralıkta akış, dudak ara ara titrer
t=z(5.6);n=r.standard_normal(len(t));g=np.clip(lp(r.standard_normal(len(t)),2.2,2)*90,-1,1);x=bp(n,700,2500)*(1+.35*g)+.5*bp(r.standard_normal(len(t)),1500,1900,1)*np.clip(g,0,1)*(1+np.sin(2*np.pi*62*t))
yaz('SW_DL_Sizinti',dongu(x,.6),-25)
# aşınan yatak: her turda bir vuruş, bilyenin hafif farklı ikinci vuruşu, halka çınlaması
S=6.;t=z(S);x=np.zeros(len(t));h=z(.5);mod=lambda c:sum(a*np.sin(2*np.pi*q*c*h)*np.exp(-h/d) for q,a,d in((188,1.,.09),(437,.7,.05),(905,.45,.03),(1720,.25,.015)))
T=S/16
for i in range(16):
    for d,g in((0,1.),(.118,.38)):
        k=int((i*T+d+r.normal(0,.004)*(i>0))*SR);y=mod(1+r.normal(0,.01))*g*(1+r.normal(0,.14));j=(k+np.arange(len(y)))%len(x);x[j]+=y
x+=.10*bp(r.standard_normal(len(t)+0),300,1500)*(1+np.sin(2*np.pi*t/T))/2
yaz('SW_DL_Vurus',x,-23)
# kaskın duvara değmesi
t=z(.45);x=sum(a*np.sin(2*np.pi*q*t)*np.exp(-t/d) for q,a,d in((96,1.,.07),(231,.6,.04),(610,.25,.02)))+.4*bp(r.standard_normal(len(t)),200,1800)*np.exp(-t/.012)
yaz('SW_DL_Temas',x,-20,True)
