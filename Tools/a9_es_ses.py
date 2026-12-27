"""ESKİ ŞEHRİN SESİ -> Florida/EskiSehir/ses/SW_ES_*.wav. Hesapla kurulmuş sesler (kayıt değildir): 60 Hz şebekenin 120 Hz uğultusu, neonun cızırtısı, pencere kliması, çatı fanı,
rüzgârda bayrak direğine vuran ip, ısınıp soğuyan sacın gıcırtısı. Çan: 08_Ses/Expedition/SW_KB_Can.wav (eski oyundan).   python3 Tools/a9_es_ses.py"""
import os,numpy as np,shutil
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
SR=48000;H=os.path.dirname(os.path.abspath(__file__))+'/../Kaynak_Varliklar/';O=H+'Florida/EskiSehir/ses/';os.makedirs(O,exist_ok=True);r=np.random.default_rng(1969)
def yz(ad,x,rms=None,tepe=.8):
    x=x-x.mean();x=x/(np.abs(x).max()+1e-9)*tepe if rms is None else np.tanh(x/x.std()*rms);wavfile.write(O+'SW_ES_%s.wav'%ad,SR,np.int16(np.clip(x,-1,1)*32767));print(ad,round(len(x)/SR,2),'sn tepe %.2f rms %.3f'%(np.abs(x).max(),x.std()))
def gur(n,a,b,us=0.):      # dikişsiz dönen süzülmüş gürültü
    f=np.fft.rfftfreq(n,1/SR);F=np.fft.rfft(r.standard_normal(n))*(1/(1+(a/np.maximum(f,1e-3))**4))*(1/(1+(f/b)**4))*np.maximum(f,20.)**us;x=np.fft.irfft(F,n);return x/x.std()
def yavas(n,k): t=np.arange(n)/n;return sum(np.sin(2*np.pi*(i+1)*t+r.uniform(0,6.3))/(i+1) for i in range(k))/1.6      # dikişsiz yavaş salınım
n=8*SR;t=np.arange(n)/SR
# trafo: sacların manyetik uzayıp kısalması, 120 Hz ve katları; yük yavaşça değişir
x=sum(g*np.sin(2*np.pi*120*k*t+p) for k,g,p in((1,1.,0.),(2,.55,1.1),(3,.32,.4),(4,.22,2.),(5,.14,.9),(6,.10,2.7),(8,.05,1.)))*(1+.10*yavas(n,4))+.10*gur(n,300,3000);yz('Trafo',x,.16)
# neon: 120 Hz'de yanıp sönen gaz, yüksek kaçak cızırtısı, arada kırpışma
k_=np.abs(np.sin(2*np.pi*60*t))**6;x=gur(n,1800,9000)*k_*.8+.55*sum(np.sin(2*np.pi*120*k*t+k)/k**.7 for k in range(1,14))*.35;kr=np.ones(n)
for a in(1.31,1.38,4.72,4.76,4.85,6.9): i=int(a*SR);kr[i:i+int(.028*SR)]=.15
yz('Neon',x*kr*(1+.06*yavas(n,5)),.10)
# pencere kliması: kompresör 58 Hz, fan kanadı, titreyen kapak, hava
x=1.*np.sin(2*np.pi*58*t)+.5*np.sin(2*np.pi*116*t+.6)+.35*np.sin(2*np.pi*174*t+2)+.25*np.sin(2*np.pi*87.5*t)*(1+.4*np.sin(2*np.pi*3.5*t))+.75*gur(n,150,2600,-.35)+.22*gur(n,1500,5200)*(np.sin(2*np.pi*58*t)>.55);yz('Klima',x*(1+.05*yavas(n,5)),.13)
# çatı fanı: büyük, yavaş kanat (4 kanat x 7 dev/s = 28 Hz) ve hava
x=.8*np.sin(2*np.pi*28*t)+.6*np.sin(2*np.pi*56*t+1)+1.0*gur(n,60,900,-.4)*(1+.18*np.sin(2*np.pi*28*t))+.15*np.sin(2*np.pi*240*t);yz('Fan',x*(1+.06*yavas(n,4)),.14)
# ip ve kanca, boş çelik direğe vurur: direğin eğilme kipleri 1 : 2,76 : 5,40 : 8,93
for j,f0 in enumerate((410.,432.,398.)):
    m=int(1.7*SR);t1=np.arange(m)/SR;x=np.zeros(m)
    for a,g in((0.,1.),(.085+.03*j,.35))if j!=2 else((0.,.7),(.13,1.)):
        i=int(a*SR);u=np.arange(m-i)/SR
        for q,h,ta in((1,.55,.55),(2.76,1.,.38),(5.40,.65,.20),(8.93,.35,.10),(13.3,.18,.05)): x[i:]+=g*h*np.sin(2*np.pi*f0*q*(1+r.uniform(-.004,.004))*u+r.uniform(0,6))*np.exp(-u/ta)*(1-np.exp(-u/.0003))
        x[i:i+400]+=g*r.standard_normal(400)*np.exp(-np.arange(400)/60.)*.5
    x[-3000:]*=np.linspace(1,0,3000);yz('Ip_%d'%(j+1),x,None,.6)
# sac: güneşte uzayan levhanın yapış-kay gıcırtısı ve tok atması
for j in range(3):
    m=int(2.2*SR);x=np.zeros(m);p=.12
    while p<1.25: i=int(p*SR);u=np.arange(min(m-i,9000))/SR;x[i:i+len(u)]+=r.uniform(.4,1.)*np.sin(np.pi*min(1,p/1.25))*sum(h*np.sin(2*np.pi*f*u+r.uniform(0,6))*np.exp(-u/ta) for f,h,ta in((176+20*j,1.,.045),(318+31*j,.7,.03),(690+44*j,.5,.018)));p+=r.uniform(.012,.034)*(1.4-.6*np.sin(np.pi*p/1.25))
    if j!=1: i=int(1.4*SR);u=np.arange(m-i)/SR;x[i:]+=2.2*sum(h*np.sin(2*np.pi*f*u)*np.exp(-u/ta) for f,h,ta in((71+9*j,1.,.16),(143+12*j,.6,.10),(265,.3,.06)))
    x[-3000:]*=np.linspace(1,0,3000);yz('Sac_%d'%(j+1),x,None,.6)
shutil.copy(H+'08_Ses/Expedition/SW_KB_Can.wav',O+'SW_ES_Can.wav');q=wavfile.read(O+'SW_ES_Can.wav');print('can',q[0],q[1].shape)
