# Sigorta sesleri (tamamı sentez). python3 Tools/a9_sg_ses.py
import os,numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
O='Kaynak_Varliklar/08_Ses/Sigorta';os.makedirs(O,exist_ok=True);SR=48000;r=np.random.default_rng(16)
bp=lambda x,a,b,n=2:sosfilt(butter(n,[a,b],'band',fs=SR,output='sos'),x)
lp_=lambda x:sosfilt(butter(2,700,'low',fs=SR,output='sos'),x)
z=lambda s:np.arange(int(s*SR))/SR
n=lambda t:r.standard_normal(len(t))
def kay(x,s): k=int(s*SR);y=np.zeros_like(x);y[k:]=x[:len(x)-k];return y
def yaz(ad,x,tepe,uc=1): x=x-x.mean();x=x/np.abs(x).max()*10**(tepe/20);k=int(.002*SR);\
    (x.__setitem__(slice(0,k),x[:k]*np.linspace(0,1,k)),x.__setitem__(slice(-k*6,None),x[-k*6:]*np.linspace(1,0,k*6))) if uc else None;wavfile.write(f'{O}/{ad}.wav',SR,(x*32767).astype(np.int16));print(ad,round(len(x)/SR,2))
mod=lambda t,F:sum(g*np.sin(2*np.pi*f*t+f)*np.exp(-t/d) for f,d,g in F)
# takma: yaylı pirinç yuva iki kez kapanır, seramik gövde tok bir tık verir
for i in range(3):
    t=z(.42);c=1+.05*(i-1);k=lambda g:(mod(t,((2350*c,.012,.8),(3870*c,.007,.5),(980*c,.022,.7),(410*c,.03,.6)))+.6*bp(n(t),1200,6000)*np.exp(-t/.004))*g
    yaz('SW_DK_Sigorta_%d'%(i+1),k(.65)+kay(k(1.),.045+.008*i)+.12*bp(n(t),500,2500)*np.exp(-((t-.02)/.02)**2),-6)
# yanma: uğultu tizleşir, tel patlar, gösterge pimi fırlar, kum sızlar
t=z(1.3);b=np.minimum(t/.32,1)*(t<.34);u=sum(np.sin(2*np.pi*100*k*t+30*k*np.clip(t,0,.34)**2)/k for k in(1,2,3,4,6,8))*b*.35;p=(mod(t,((1500,.02,1.),(640,.05,.9),(170,.07,1.)))+1.2*bp(n(t),800,9000)*np.exp(-t/.012))
yaz('SW_SG_Yan',u+kay(p*1.6,.34)+kay(mod(t,((3100,.02,.6),(4700,.01,.4))),.41)+.10*bp(n(t),2500,8000)*np.exp(-np.maximum(t-.36,0)/.18)*(t>.36),-3)
# ark: yük altında çekilen sigorta
t=z(.5);g=(r.random(len(t))>.9985).astype(float);g=np.convolve(g,np.exp(-np.arange(900)/140),'same');yaz('SW_SG_Ark',bp(n(t),1500,11000)*np.minimum(g,1.5)*np.exp(-t/.09)+.5*np.sin(2*np.pi*100*t)*np.exp(-t/.05)+.5*bp(n(t),3000,9000)*np.exp(-t/.02),-4)
# uğultu: 50 Hz şebekenin 100 Hz manyetik sesi; 2 sn, kesintisiz döner
t=z(2.);x=sum(a*np.sin(2*np.pi*f*t+p) for f,a,p in((100,1,0),(200,.55,1),(300,.40,2),(400,.18,.4),(600,.14,1.7),(900,.07,.2),(1300,.03,2.2)))*(1+.10*np.sin(2*np.pi*.5*t)+.05*np.sin(2*np.pi*3*t));yaz('SW_SG_Ugultu',x,-10,0)
# kaçak: boğulmuş akışın geniş bantlı tıslaması; 3 sn, uçları kaynaştırılmış döngü
t=z(3.4);x=bp(n(t),1800,8500)+.5*bp(n(t),5200,6400)*(1+.3*np.sin(2*np.pi*7*t))+.25*bp(n(t),300,1200);k=int(.4*SR);a=np.linspace(0,1,k);y=x[:-k].copy();y[:k]=y[:k]*np.sqrt(a)+x[-k:]*np.sqrt(1-a);yaz('SW_SG_Kacak',y,-9,0)
# emme: eşya deliğe yapışır
t=z(.6);yaz('SW_SG_Emme',bp(n(t),900,6000)*np.exp(-((t-.05)/.05)**2)+kay(1.6*mod(t,((150,.05,1.),(290,.03,.6)))+.5*lp_(n(t))*np.exp(-t/.03),.10)+.25*kay(bp(n(t),3000,8000)*np.exp(-t/.2),.12),-5)
