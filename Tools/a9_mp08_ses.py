"""MOTOR POOL 08'in sesleri. Motor: tek krank düzlemli sıralı altı (ateşleme 1-5-3-6-2-4, iki devirde altı eşit vuruş), tek egzoz; her ateşleme ayrı olaydır (a9_v8_ses.py ile aynı yöntem, engine-sim egzoz tepkisi, MIT).
Mekanik sesler: darbe kayıtları (Kenney, CC0; Kayit_CC0/KAYNAK.md) ile çınlayan sac/yay kipleri. Gerçek bir aracın kaydı değildir.   python3 Tools/a9_mp08_ses.py"""
import os,sys,numpy as np,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
H=os.path.dirname(os.path.abspath(__file__))+'/../Kaynak_Varliklar/';SR=48000;O=H+'Florida/Kamyonet/ses/'
src=open(os.path.dirname(os.path.abspath(__file__))+'/a9_v8_ses.py',encoding='utf-8').read();sys.argv=['x',O]
exec(src[:src.index('SEV=(')].replace("BANK=(0,1,1,0,1,0,0,1);BOY=(.0021,.0034)","BANK=(0,1,0,1,0,1);BOY=(.0026,.0029)").replace('dev/60./Fs/2);S=','dev/60./Fs/2);S=').replace('ph[0]*8','ph[0]*6').replace('ph[-1]*8','ph[-1]*6').replace('k/8.','k/6.').replace('k%8','k%6').replace('.10,8);t=','.10,6);t=').replace("os.path.dirname(os.path.abspath(__file__))+'/../Kaynak_Varliklar/08_Ses/'","H+'08_Ses/'"),globals())
r=np.random.default_rng(1966);OUT=O;K0=H+'Kayit_CC0/'
def yz(n,x,tepe=.8): x=np.asarray(x,float);x=x/(np.abs(x).max()+1e-9)*tepe;k=min(len(x)//4,300);x[-k:]*=np.linspace(1,0,k);wavfile.write(O+'SW_MP_%s.wav'%n,SR,np.int16(x*32767));print(n,round(len(x)/SR,2))
for i,(rp,y,db) in enumerate(((580,.30,-19),(1200,.62,-17.5),(2100,.75,-16.5),(3300,.85,-16))):
    n=int(round(36*2*60./rp*SR));dl=1+.008*(1.5-i*.4)*np.sin(2*np.pi*np.arange(n)/n*3+.7)+.005*np.sin(2*np.pi*np.arange(n)/n*7)*(i==0);dl/=dl.mean();S,_=dal(rp*dl,n,y);x=karistir(S,rp*dl,y,n);x/=x.std();wavfile.write(O+'SW_MP_Motor_%d.wav'%i,SR,np.int16(np.clip(np.tanh(x*10**(db/20)),-1,1)*32767));print('motor',i,round(n/SR,2))
n=int(2.3*SR);t=np.arange(n)/SR;dev=np.where(t<1.0,175+34*np.sin(2*np.pi*175/60*3*t),0);u=np.clip(t-1.0,0,None);dev=np.where(t>=1.0,580+650*np.minimum(u/.25,1)*np.exp(-np.clip(u-.25,0,None)/.42)-(400*np.exp(-u/.10)),dev);S,ph=dal(dev,n,.55);x=karistir(S,dev,.45,n);x/=x[int(1.3*SR):].std();x[:SR]*=.10
ms=np.cumsum(dev/60./SR);krk=(np.sign(np.sin(2*np.pi*ms*58))*.35+np.sin(2*np.pi*ms*116)*.45+.5*np.sin(2*np.pi*ms*9))*(1-.38*np.cos(2*np.pi*ms*3));krk=suz(krk,130,3600,1)+suz(r.standard_normal(n),300,3000,1)*.12;x+=krk*np.where(t<1.02,1,np.exp(-(t-1.02)/.05))*.95;k=int(.6*SR);x[-k:]*=np.cos(np.linspace(0,np.pi/2,k));yz('Mars',x,.55)
n=int(1.9*SR);t=np.arange(n)/SR;dev=np.maximum(580*(1-t/1.1),12);S,_=dal(dev,n,.12);x=karistir(S,dev,.1,n);x/=x[:int(.3*SR)].std();x*=np.clip(1.15-t/1.1,0,1)**.7;x+=np.exp(-((t-1.05)/.035)**2)*np.sin(2*np.pi*42*t)*1.4;yz('Dur',x,.5)
n=int(1.2*SR);t=np.arange(n)/SR;dev=np.maximum(520*(1-t/.55),10);S,_=dal(dev,n,.6);x=karistir(S,dev,.6,n);x/=x[:int(.2*SR)].std();x*=np.clip(1.2-t/.55,0,1);x+=np.exp(-((t-.5)/.05)**2)*np.sin(2*np.pi*27*t)*2.6+np.exp(-((t-.72)/.05)**2)*np.sin(2*np.pi*21*t)*1.3;yz('Bogul',x,.75)
def oku(f):
    q=subprocess.run(['ffmpeg','-v','error','-i',K0+f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout;x=np.frombuffer(q,np.float32).astype(float);return x/(np.abs(x).max()+1e-9)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,min(b,23000)],'band',fs=SR,output='sos'),x)
def lp_(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def kip(L,fs_,ta,g=None,vur=.0004):      # çınlayan sac/yay
    t=np.arange(int(L*SR))/SR;x=np.zeros(len(t))
    for i,f in enumerate(fs_): x+=np.sin(2*np.pi*f*t+r.uniform(0,6))*np.exp(-t/(ta/(1+i*.25)))*(g[i] if g else 1/(1+i*.6))
    return x*(1-np.exp(-t/vur))
def kat_(L,*P):
    x=np.zeros(int(L*SR))
    for t0,g,y in P: i=int(t0*SR);y=y[:len(x)-i];x[i:i+len(y)]+=g*y
    return x
def oda(x,L=.10,g=.22): h=r.standard_normal(int(L*SR))*np.exp(-np.arange(int(L*SR))/(SR*L*.22));h/=np.sqrt((h**2).sum());return np.r_[x,np.zeros(int(.12*SR))]+g*fftconvolve(np.r_[x,np.zeros(int(.12*SR))],lp_(h,3500))[:len(x)+int(.12*SR)]
def mentese(L,g=1.):      # menteşe ve yay: 2-7 kHz'lik kuru sürtünme ile tek ince ötüş. Alçak vuruşlu gıcırtı insan gırtlağı gibi duyuluyordu (sahip, 28 Aralık 02:15): 40-300 Hz'de tekrar YOKTUR.
    n=int(L*SR);t=np.arange(n)/SR;e=np.sin(np.pi*np.clip(t/L,0,1))**.7*np.interp(t,np.linspace(0,L,9),r.uniform(.45,1,9));z=bp(r.standard_normal(n),2000,7200);z/=z.std()
    f=np.interp(t,[0,L*.45,L],[3500,4050,3650])+np.interp(t,np.linspace(0,L,7),r.normal(0,45,7));o=np.sin(2*np.pi*np.cumsum(f)/SR)*np.interp(t,[0,L*.25,L*.5,L*.7,L],[0,.0,1.,.25,0])
    return g*(z*.075+o*.085)*e
# Her elle tutulan ses üç ayrı çekim gibi üretilir (sahibin ses dersi, 28 Aralık 02:30: en az 3 çeşit): başka darbe kaydı, başka çınlama. Çarpmalarda dört katman: baş (mandal), gövde (sac), alt (45 Hz), kuyruk (oda).
_yz=yz;_kip=kip
def alt(L_=.30,f0=58,f1=40,g=1.): t=np.arange(int(L_*SR))/SR;return g*np.sin(2*np.pi*np.cumsum(np.interp(t,[0,L_],[f0,f1]))/SR)*np.exp(-t/.075)*(1-np.exp(-t/.004))
for CE in range(3):
    r=np.random.default_rng(1966+77*CE);PE=(1.,.965,1.04)[CE];DE=lambda n:n[:-1]+str((int(n[-1])+CE)%5)
    kip=lambda L_,fs_,ta,g=None,vur=.0004:_kip(L_,[f*PE for f in fs_],ta*(1.,1.12,.9)[CE],g,vur)
    yz=lambda n,x,tepe=.8:_yz(n+('' if CE==0 else '_%d'%(CE+1)),x,min(tepe,.84))
    A=lambda n:oku('impactMetal_%s.ogg'%DE(n));W=lambda n:oku('impactWood_%s.ogg'%DE(n))
    sac=lambda L=.5,s=1.:kip(L,[86*s,143*s,211*s,318*s,467*s,702*s],.085)
    yz('KapiAc',oda(kat_(.75,(0,.55,A('light_002')[:9000]),(.03,.5,kip(.12,[1850,2730,4100],.018)),(.09,.8,lp_(A('medium_001'),2600)),(.10,.14,sac(.18,1.9)),(.14,1.,mentese(.42,.7)))),.7)
    yz('KapiKapa',oda(kat_(.9,(.002,.75,alt()),(0,1.,lp_(W('heavy_001'),900)),(.004,1.15,sac(.55,.86)),(.012,.55,lp_(A('heavy_002'),2300)),(.045,.45,A('light_004')[:7000]),(.06,.25,kip(.2,[980,1610,2540],.03)))),.95)
    yz('KaputAc',oda(kat_(1.3,(0,.6,A('medium_002')[:9000]),(.05,.5,kip(.14,[610,1450,3300],.022)),(.16,1.,mentese(.85,.8)),(.62,.35,kip(.12,[900,1900,4100],.018)),(1.1,.3,A('light_001')[:7000]))),.65)
    yz('KaputKapa',oda(kat_(1.1,(.002,.9,alt(.4,50,34)),(0,1.,sac(.8,.62)),(.0,.8,lp_(W('heavy_003'),700)),(.02,.6,lp_(A('heavy_001'),1900)),(.07,.35,A('medium_004')[:8000]))),.95)
    z=kat_(.8,*[(.02+.045*k+r.uniform(0,.02),r.uniform(.3,1),kip(.12,[2100*q,3350*q,5200*q],.02)) for k,q in enumerate(r.uniform(.85,1.2,12))]);yz('Zincir',oda(z),.5)
    yz('KapakVur',oda(kat_(1.0,(.002,.8,alt(.35,54,38)),(0,.8,sac(.5,.74)),(.0,.7,lp_(W('heavy_002'),800)),(.015,.6,A('heavy_003')),(.09,.4,z[:20000]),(.13,.4,lp_(A('heavy_000'),1500)))),.95)
    yz('Dugme',oda(kat_(.22,(0,.8,kip(.05,[1450,2900,4700],.006)),(.028,1.,kip(.06,[900,2100,3900],.008)),(.03,.3,W('light_000')[:3000]))),.5)
    yz('Tik',oda(kat_(.14,(0,1.,kip(.05,[2200,3700,6100],.005)),(.012,.5,kip(.05,[1300,2600],.007)))),.45)
    yz('Sinyal',oda(kat_(.12,(0,1.,kip(.05,[1700,3100,5200],.004)),(0,.6,kip(.06,[420],.009)))),.4)
    yz('Vites',oda(kat_(.45,(0,.35,W('light_002')[:5000]),(.05,1.,lp_(A('medium_001'),1900)),(.055,.8,kip(.2,[165,290,520],.035)),(.12,.4,lp_(A('light_001'),2600)))),.75)
    n=int(.55*SR);t=np.arange(n)/SR;p=np.zeros(n);f=np.interp(t,[0,.55],[210,120]);i=np.nonzero(np.diff(np.floor(np.cumsum(f)/SR))>0)[0];p[i]=r.uniform(.5,1,len(i));yz('Catirti',oda(sum(fftconvolve(p,kip(.04,[q],.007))[:n]*g for q,g in((520,1),(1240,.8),(2600,.5)))*np.sin(np.pi*t/.55)**.4),.8)
    q=[(.035*k,.6+.4*r.random(),kip(.05,[1500*w,2700*w,4300*w],.006)) for k,w in enumerate(r.uniform(.95,1.05,7))];yz('ElFrenCek',oda(kat_(.5,*q,(.27,.8,lp_(A('light_002'),2500)))),.6);yz('ElFrenBirak',oda(kat_(.4,(0,.8,kip(.06,[1700,3000],.007)),(.06,1.,lp_(A('medium_002'),2200)),(.065,.7,kip(.15,[210,380],.03)))),.65)
    yz('TorpidoAc',oda(kat_(.5,(0,.8,kip(.05,[1600,3100],.006)),(.05,1.,mentese(.22,.6)),(.27,.9,sac(.25,2.1)))),.55);yz('TorpidoKapa',oda(kat_(.45,(0,1.,sac(.3,1.9)),(.01,.5,A('light_004')[:5000]),(.03,.5,kip(.05,[1900,3300],.006)))),.65)
    yz('Gicir',oda(kat_(.42,(0,.5,kip(.05,[1700,3200],.006)),(.02,1.,mentese(.3,.8)),(.30,.6,kip(.04,[1500,3600],.005)))),.35)
    n=int(.55*SR);t=np.arange(n)/SR;z=bp(r.standard_normal(n),500,3800)*np.sin(np.pi*t/.55)**.6*(.7+.3*np.sin(2*np.pi*23*t));yz('Silecek',oda(kat_(.65,(0,.35,z),(0,.8,lp_(W('light_000'),900)),(.02,.25,lp_(bp(r.standard_normal(n),90,260),400)))),.5)
    z=kat_(.8,*[(.03+.05*k+r.uniform(0,.03),r.uniform(.2,.6),kip(.12,[f*1.9,f*4.3],.022)) for k,f in enumerate(r.uniform(180,420,8))]);n=len(z);yz('Koltuk',oda(z+.8*lp_(bp(r.standard_normal(n),120,900),700)*np.exp(-np.arange(n)/SR/.16)),.5)
yz,kip=_yz,_kip
n=int(1.0*SR);t=np.arange(n)/SR;z=0
for f,g in((349.2,1.),(440.,.95)):      # iki tonlu elektrikli korna: fa ve la
    a=np.sin(2*np.pi*f*t+.25*np.sin(2*np.pi*f*t));z=z+g*np.tanh(2.6*a+.6*np.sin(4*np.pi*f*t))
z=bp(z,240,5200,1)*(1-np.exp(-t/.012))*np.where(t<.55,1,np.exp(-(t-.55)/.028));yz('Korna',oda(z,.25,.3),.85)
# dönen sesler: Fourier'de süzülür, uç uca eklenir
def dongu(L,f): n=int(L*SR);X=np.fft.rfft(r.standard_normal(n));q=np.fft.rfftfreq(n,1/SR);x=np.fft.irfft(X*f(np.maximum(q,1.)),n);return x/x.std()
def dz(n,x,g): wavfile.write(O+'SW_MP_%s.wav'%n,SR,np.int16(np.clip(np.tanh(x*g)*.88,-1,1)*32767));print(n,round(len(x)/SR,2))
L=6.;t=np.arange(int(L*SR))/SR;x=dongu(L,lambda q:1/(1+(q/170)**2)**.7*(q/(q+45))+.35*np.exp(-((q-620)/240)**2));x*=1+.12*np.sin(2*np.pi*t*3/L*2)+.08*np.sin(2*np.pi*t*11/L);dz('Yol',x,.16)
x=dongu(L,lambda q:(q/(q+160))/(1+(q/900)**2)**.8);x*=1+.22*np.sin(2*np.pi*t*2/L)+.14*np.sin(2*np.pi*t*5/L+1.);dz('Ruzgar',x,.13)
L=4.;t=np.arange(int(L*SR))/SR;f=lambda h:np.round(h*L)/L;x=sum(g*np.sin(2*np.pi*f(h)*t+p+.35*np.sin(2*np.pi*f(30)*t)) for h,g,p in((510,1.,0),(1020,.55,1.),(1530,.30,2.),(765,.35,.5)))+.35*dongu(L,lambda q:np.exp(-((q-1000)/500)**2));dz('Disli',x,.16)
L=1.6;n=int(L*SR);p=np.zeros(n);[p.__setitem__(int(n*(k+.5)/44+r.uniform(-90,90))%n,r.uniform(.4,1)) for k in range(44)];h=np.zeros(n);q=kip(.05,[760,1350,2480],.007);h[:len(q)]=q;x=np.fft.irfft(np.fft.rfft(p)*np.fft.rfft(h),n);x=x/x.std()+.35*dongu(L,lambda q:np.exp(-((q-420)/260)**2));dz('CamKolu',x,.17)
