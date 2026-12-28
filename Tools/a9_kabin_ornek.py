"""Kabin radyosunun sesli örneği: oyunun kendi kamyonet sesleri + oyundaki hoparlör kodu (Tools/a9_kabin_radyo.cpp). Oyundan kayıt DEĞİLDİR.   python3 Tools/a9_kabin_ornek.py cikti.wav"""
import sys,subprocess,numpy as np,soundfile as sf
from scipy.signal import resample_poly,butter,sosfilt
from math import gcd
SR=48000;T=66;N=SR*T;M='Kaynak_Varliklar/Florida/Kamyonet/ses/SW_MP_';t=np.arange(N)/SR;r=np.random.default_rng(8)
def oku(f):
    x,s=sf.read(f,always_2d=True);x=x.mean(1);g=gcd(SR,s);return resample_poly(x,SR//g,s//g) if s!=SR else x
E=lambda *p:np.interp(t,[a for a,_ in p],[b for _,b in p])
rpm=E((0,0),(3.0,0),(3.9,900),(5,560),(17,560),(20,1900),(20.5,1300),(24,2500),(24.6,1700),(30,2100),(44,2000),(47,700),(49,560),(66,560))
hiz=E((0,0),(17,0),(30,1),(44,1),(48,0),(66,0));yuk=E((0,.1),(17,.1),(17.5,.9),(24,.9),(30,.45),(44,.4),(45,0),(66,.05))
sag=E((0,0),(2.98,0),(3.02,1),(3.75,1),(3.95,0),(66,0))
kapi=E((0,0),(51.2,0),(51.6,1),(53.6,1),(53.8,0),(66,0))      # sürücü iner; 53.8 kapı kapanır
disarida=E((0,0),(52.4,0),(53.2,1),(66,1))
cut=np.where(disarida<.5,20000,np.interp(kapi,[0,1],[620,5200]));vol=E((0,.3),(.95,.3),(6.5,.3),(6.6,.6),(66,.6))
isaret=E((0,1),(33,1),(38,.38),(42,.5),(45,1),(66,1));cizgi=1060.;yer=E((0,880),(9,880),(10.4,1060),(66,1060));yakin=np.exp(-((yer-1060)/11)**2);yakin2=np.exp(-((yer-880)/11)**2)
acik=E((0,0),(1.6,0),(2.6,1),(66,1))
s1=oku('Kaynak_Varliklar/Florida/Radyo/SW_FR_Duvar.wav');s0=oku('Kaynak_Varliklar/Florida/Radyo/SW_FR_Calvin_2.wav');bas=int(10.0*SR)
yay=np.zeros(N);yay[bas:bas+len(s0)]+=s0[:N-bas];b2=bas+len(s0)+int(.7*SR);k=s1[int(1.0*SR):];yay[b2:]=k[:N-b2]
es=oku('Kaynak_Varliklar/08_Ses/Expedition/SW_MD_NewYork_2.wav');y2=np.resize(es,N)
S=isaret*yakin;yayin=(yay*S**1.4*.9+y2*yakin2**1.4*.8)*acik;w=np.maximum(yakin,yakin2)*isaret
h=np.resize(oku('Kaynak_Varliklar/08_Ses/Expedition/SW_MD_Parazit.wav'),N);his=h/h.std()*.10*((1-np.minimum(w,1))**1.6*.46+.012)*acik*1.6
off=np.minimum(abs(yer-1060),abs(yer-880))/11;isl=np.where((off>.22)&(off<2.6),np.sin(np.pi*np.clip((off-.22)/2.38,0,1)),0)*.02;yayin+=isl*np.sin(2*np.pi*np.cumsum(np.clip(.25+off*1.1,.25,3.6)*600)/SR)*acik
f=lambda n,x:np.asarray(x,'<f4').tofile('/tmp/kr_'+n)
f('y',yayin);f('h',his);i=np.arange(0,N,480);f('k',np.stack([vol[i],rpm[i],sag[i],cut[i],1-np.minimum(w[i],1)],1));subprocess.run(['/tmp/kabin','/tmp/kr_y','/tmp/kr_h','/tmp/kr_k','/tmp/kr_c'],check=True)
rad=np.fromfile('/tmp/kr_c','<f4');rad=np.r_[rad,np.zeros(N-len(rad))]*np.where(disarida<.5,1,np.interp(kapi,[0,1],[.42,.8]))*(.35+1.1*vol)
# motor: oyundaki karışım
L=[580,1200,2100,3300];mot=np.zeros(N)
for j,l in enumerate(L):
    x=oku(M+'Motor_%d.wav'%j);ph=np.cumsum(np.clip(rpm/l,.2,3))%(len(x)-1);a=ph.astype(int);y=x[a]*(1-(ph-a))+x[a+1]*(ph-a)
    g=np.interp(rpm,L,np.eye(4)[j]);mot+=y*np.sqrt(np.clip(g,0,1))
mot*=np.clip((rpm-180)/300,0,1)*(.40+.45*yuk);ic=sosfilt(butter(2,1500,'low',fs=SR,output='sos'),mot);dis=sosfilt(butter(1,7000,'low',fs=SR,output='sos'),mot);mot=ic*(1-disarida)+dis*disarida*1.1
def dongu(ad): return np.resize(oku(M+ad+'.wav'),N)
rad*=.42;mot*=1.7;o=rad+mot+dongu("Ruzgar")*hiz**2*.22
try: o+=dongu('Yol')*hiz**1.2*.55
except Exception: pass
def vur(ad,a,g=1.):
    x=oku(M+ad+'.wav');i=int(a*SR);n=min(len(x),N-i);o[i:i+n]+=x[:n]*g
vur('Tik',1.0,.8);vur('Mars',3.0,.8);vur('Tik_2',6.5,.8);vur('Tik_3',9.0,.8);vur('KapiAc',51.2,.7);vur('Koltuk',52.2,.5);vur('KapiKapa',53.65,.9)
# iki kulak: gösterge önde ortada, motor önde, rüzgâr camda
R=np.roll(o,int(.00012*SR));y=np.stack([o,R*.96],1);y*=.89/np.abs(y).max();y[-SR*2:]*=np.linspace(1,0,SR*2)[:,None];sf.write(sys.argv[1],y,SR)
q=lambda a,b,x:round(20*np.log10(x[int(a*SR):int(b*SR)].std()+1e-9),1)
for ad,a,b in(('rolanti',12,16.5),('yol',30,33),('zayif',38,41),('disarida kapali',56,62)): print(ad,'radyo',q(a,b,rad),'motor',q(a,b,mot),'toplam',q(a,b,o))
