# Daktilonun sesi, GERÇEK KAYITLARDAN (sahibin isteği, 26 Aralık 22:15: "mekanik ses, gerçek gibi"). Kaynaklar: Kaynak_Varliklar/08_Ses/Kayit_CC0/KAYNAK.md   python3 Tools/a9_te_ses2.py
import os,numpy as np,soundfile as sf
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
B=os.path.dirname(os.path.abspath(__file__));C=B+'/../Kaynak_Varliklar/08_Ses/Kayit_CC0/';O=B+'/../Kaynak_Varliklar/08_Ses/Expedition/';SR=48000;r=np.random.default_rng(1969)
def al(f,a=0,b=None,hiz=1.):
    x,s=sf.read(C+f);x=x.mean(1) if x.ndim>1 else x;x=x[int(a*s):int(b*s) if b else None];n=int(len(x)*SR/s/hiz);return np.interp(np.linspace(0,len(x)-1,n),np.arange(len(x)),x)
def zar(x,a=.0006,k=.004): n=len(x);t=np.arange(n)/SR;return x*np.clip(t/a,0,1)*np.clip((n/SR-t)/k,0,1)
def suz(x,lo=None,hi=None): return sosfilt(butter(2,[lo,hi] if lo and hi else (lo or hi),'band' if lo and hi else 'high' if lo else 'low',fs=SR,output='sos'),x)
def ekle(y,x,t,g): i=int(t*SR);m=min(len(x),len(y)-i);y[i:i+m]+=g*x[:m]
def norm(x): return x/np.abs(x).max()
# sac gövdenin ve küçük odanın kısa yankısı: bütün parçalar aynı yerde çalsın
n=int(.16*SR);t=np.arange(n)/SR;ir=r.standard_normal(n)*np.exp(-t/.022)*.045;ir=suz(ir,220,5200);ir[0]=1.
for d,g in((.0031,.22),(.0054,-.16),(.0089,.12),(.0127,.09)): ir[int(d*SR)]+=g
def yaz(ad,x,db): x=fftconvolve(x,ir)[:len(x)];x=np.tanh(norm(x)*1.35);x=zar(norm(x)*10**(db/20),.0003,.02);sf.write(O+ad+'.wav',x.astype('f'),SR,subtype='PCM_16');print(ad,round(len(x)/SR,2),'sn')
TIK=[(.925,.975),(1.022,1.050),(.105,.150),(.045,.075),(1.058,1.100)]                          # şaryo kaydının başında ve sonunda tek tek duyulan mandal ve kol tıkları
def tik(i,h=1.): a,b=TIK[i%5];return norm(zar(al('carriage1.wav',a,b,h),.0004,.012))
for i in range(5):                                                                            # tuş dibe (0) -> harf kolu merdaneye (33 ms) -> kol yatağına, mandal bir diş atar (66-82 ms)
    k=1+r.uniform(-.05,.05);y=np.zeros(int(.30*SR));ekle(y,tik(i+1,1.12*k),.002,.26);ekle(y,suz(norm(al('impactWood_light_00%d.ogg'%(0 if i%2 else 2),hiz=1.35*k)),90,1400),.003,.22)
    v=.033+r.uniform(-.002,.002);ekle(y,tik(i,.94*k),v,.95);ekle(y,norm(al('impactGeneric_light_00%d.ogg'%i,hiz=.92*k)),v,.80);ekle(y,suz(norm(al('impactMetal_light_00%d.ogg'%(1,2,4,1,2)[i],hiz=.86*k)),900,7500)*np.exp(-np.arange(len(al('impactMetal_light_00%d.ogg'%(1,2,4,1,2)[i],hiz=.86*k)))/SR/.012),v+.0006,.42)
    ekle(y,tik(i+2,1.25*k),v+.034,.34);ekle(y,tik(i+3,1.5*k),v+.049,.22);yaz('SW_TE_Vur_%d'%i,y,-4)
y=np.zeros(int(.26*SR));ekle(y,norm(al('impactWood_light_000.ogg',hiz=1.1)),.002,.75);ekle(y,tik(1,.9),.004,.45);ekle(y,tik(3,1.2),.041,.5);ekle(y,norm(al('impactGeneric_light_003.ogg',hiz=1.15)),.042,.25);yaz('SW_TE_Bosluk',y,-9)
x=al('carriage1.wav');yaz('SW_TE_Satir',np.concatenate([x,np.zeros(int(.05*SR))]),-5);yaz('SW_TE_Zil',np.concatenate([al('ding1.wav'),np.zeros(int(.05*SR))]),-8)
y=np.zeros(int(.75*SR))                                                                       # kâğıt koparma: karton sürtünme kayıtları üst üste, giderek hızlanan
for j,(f,h,t0,g) in enumerate((('cardSlide1',.8,.0,.5),('cardSlide4',.9,.10,.7),('cardFan1',1.5,.16,.8),('cardSlide6',1.1,.24,.9),('cardShove1',1.3,.33,1.),('cardSlide7',1.5,.40,.8))): ekle(y,suz(norm(al(f+'.wav',hiz=h)),700,None),t0,g)
yaz('SW_TE_Yirt',y,-7)
# dinleme örneği: bir satır yazı, zil, şaryo
y=np.zeros(int(7.2*SR));t=.2;K=[sf.read(O+'SW_TE_Vur_%d.wav'%i)[0] for i in range(5)]+[sf.read(O+'SW_TE_Bosluk.wav')[0]];s_=0
for c in 'dear nora the nights are warm here':
    i=5 if c==' ' else (s_+r.integers(1,5))%5;s_=i if i<5 else s_;ekle(y,K[i],t,r.uniform(.75,1.));t+=r.uniform(.095,.20)+(.07 if c==' ' else 0)
ekle(y,sf.read(O+'SW_TE_Zil.wav')[0],t-.12,.9);ekle(y,sf.read(O+'SW_TE_Satir.wav')[0],t+.45,1.);sf.write('/mnt/user-data/outputs/daktilo_yeni_ses.wav',(y[:int((t+1.9)*SR)]*.8).astype('f'),SR,subtype='PCM_16')
