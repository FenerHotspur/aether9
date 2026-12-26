# Ateşleme odasının sesleri: dokuz istasyonun yoklaması (iç devre hoparlöründen), odanın kendi sesi.   python3 Tools/a9_ao_ses.py [oda]
# Konuşma Kokoro (Apache-2.0) ile internetsiz üretilir; sesler karıştırılmış yapay seslerdir, hiçbir gerçek insanın sesi değildir. Satırlar A9ExpeditionFiring.cpp Calls ile aynıdır.
import os,sys,numpy as np
from scipy.signal import butter,sosfilt,resample_poly
B=os.path.dirname(os.path.abspath(__file__));a0=sys.argv[1:];sys.argv=['x',os.path.join(B,'..','Kaynak_Varliklar','08_Ses','Expedition')]
exec(open(os.path.join(B,'a9_ex_ses.py'),encoding='utf-8').read().split("t = z(14)")[0]);r=np.random.default_rng(1969)
# oda: havalandırma, floresan 120 Hz, uzak röleler, teleks; 24 sn döngü (baş ile son çapraz karışır)
L=24;t=z(L+2);n=len(t);x=f_(r.standard_normal(n),'band',[50,380])*.42+f_(r.standard_normal(n),'band',[600,3200])*.035+.020*np.sin(2*np.pi*120*t)+.012*np.sin(2*np.pi*240*t+1)+.006*np.sin(2*np.pi*360*t)
def tik(t0,f,d,g): u=np.maximum(t-t0,0);return g*(t>=t0)*(np.sin(2*np.pi*f*u)*np.exp(-u/d)+r.standard_normal(n)*np.exp(-u/.0015)*.6)
for k in sorted(r.uniform(.3,L-.5,26)): x+=tik(k,r.uniform(900,2300),r.uniform(.004,.012),r.uniform(.02,.055))
for b in(6.2,15.7):                                                        # teleks: saniyede on vuruş, bir satır ve zil
    for i in range(int(r.integers(22,34))): x+=tik(b+i*.1+r.normal(0,.004),r.uniform(420,560),.012,.045)
m=int(2*SR);w=np.linspace(0,1,m)**.5;y=x[:n-m].copy();y[:m]=y[:m]*w+x[n-m:]*w[::-1];yaz('SW_AO_Oda',y,-14)
# yemekhane: soğutucu, ızgara cızırtısı, uzak tabak ve çatal; 24 sn döngü
x=f_(r.standard_normal(n),'band',[50,240])*.30+.035*np.sin(2*np.pi*60*t)+.02*np.sin(2*np.pi*120*t+.6);ciz_=f_(r.standard_normal(n),'band',[2200,9000])*np.clip(f_(r.standard_normal(n),'low',2.)*60+.5,0,1.6)*.05;x+=ciz_
def tabak(t0,g): u=np.maximum(t-t0,0);k=r.uniform(.85,1.2);return g*(t>=t0)*sum(a*np.sin(2*np.pi*f*k*u+f)*np.exp(-u/d) for f,d,a in((2650,.09,1.),(4120,.06,.7),(6230,.035,.5),(1480,.05,.4)))
for k in sorted(r.uniform(.3,L-.6,17)): x+=tabak(k,r.uniform(.02,.10));x+=tabak(k+r.uniform(.05,.12),r.uniform(.01,.05))
y=x[:n-m].copy();y[:m]=y[:m]*w+x[n-m:]*w[::-1];yaz('SW_YM_Oda',y,-16)
t=z(1.6);n=len(t);x=sum(tabak(k,g) for k,g in((.10,.5),(.42,.8),(.47,.4),(.95,.55)))+f_(r.standard_normal(n),'band',[200,1800])*np.exp(-((t-.75)/.12)**2)*.25;yaz('SW_YM_Tepsi',x,-6)
if a0==['oda']: sys.exit()
from kokoro_onnx import Kokoro
K=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');g=K.get_voice_style;mix=lambda *a:sum(g(v)*w for v,w in a)
YON=(mix(('am_onyx',.55),('bm_lewis',.45)),.90,'en-us')
SES=[YON,(mix(('am_michael',.7),('am_eric',.3)),1.02,'en-us'),(mix(('bm_george',.8),('bm_daniel',.2)),.98,'en-gb'),(mix(('am_liam',.5),('am_onyx',.5)),1.0,'en-us'),(mix(('af_kore',.6),('af_sarah',.4)),1.0,'en-us'),(mix(('am_echo',.6),('am_puck',.4)),1.03,'en-us'),(mix(('bf_emma',.7),('bf_isabella',.3)),1.0,'en-gb'),(mix(('bm_fable',.6),('bm_lewis',.4)),.93,'en-gb'),(mix(('am_adam',.5),('am_puck',.5)),.98,'en-us'),YON,YON]
S=["All stations on the loop.|Go, or no go, for crew access.","Propellant, go.|The tanks are full, and very cold.","Guidance, go.|It knows where it is.|It is quite proud of that.","Pad systems, go.|The arm is out and the light is on.","Life support, go.","Tracking, go.|All the way around.","Test conductor, go.|No open items.","Surgeon, go.|If he ate his breakfast.","Weather, go.|Look out of the window.","Thank you.|Crew?","Crew is standing in my firing room.|Will somebody please give that man a ride to the pad."]
def hop(x):                                                                # iç devre: 280-3300 Hz, hafif doyma, küçük hoparlör tınlaması, basma ve bırakma tıkırtısı
    x=x/np.abs(x).max();h=lambda s,o,f:sosfilt(butter(4,f,o,fs=SR,output='sos'),s);x=h(x,'bandpass',[280,3300]);x=np.tanh(x*2.6/np.abs(x).max());x=x+.35*h(x,'bandpass',[900,1300]);b=int(.09*SR);s=int(.12*SR);y=np.concatenate([np.zeros(b),x,np.zeros(s)]);y=y/np.abs(y).max();u=np.arange(len(y))/SR
    y+=h(r.standard_normal(len(y)),'bandpass',[400,3200])*.012;return y+(np.exp(-np.maximum(u-.02,0)/.004)*(u>=.02)*r.standard_normal(len(y))+np.exp(-np.maximum(u-u[-1]+.06,0)/.005)*(u>=u[-1]-.06)*r.standard_normal(len(y)))*.10
def soyle(txt,st,sp,l):
    o=[]
    for i,p in enumerate(txt.split('|')):
        s,q=K.create(p,voice=st,speed=sp*(.95 if len(p.split())<=3 else 1.),lang=l);a=np.where(np.abs(s)>.008)[0];s=s[max(a[0]-200,0):a[-1]+900]
        if i: o.append(np.zeros(int(q*(.34 if 'Crew?' not in p else .8))))
        o.append(s)
    s=np.concatenate(o);from math import gcd;d=gcd(SR,q);return resample_poly(s,SR//d,q//d)
for i,(tx,(st,sp,l)) in enumerate(zip(S,SES)): x=hop(soyle(tx,st,sp,l));yaz('SW_AO_Go_%d'%i,x,-4);print(i,round(len(x)/SR,2),'sn')
st,sp,l=SES[8];yaz('SW_AO_Go_Yagmur',hop(soyle('Weather.|It is wet, and it is inside the limits.|Go.',st,sp,l)),-4)
st,sp,l=SES[7];yaz('SW_AO_Go_Yedi',hop(soyle('Surgeon, go.|He ate his breakfast.|I checked.',st,sp,l)),-4)
x=soyle("Eggs, toast, and coffee.|Sit anywhere, Commander.",mix(('af_bella',.4),('bf_emma',.35),('af_nicole',.25)),.97,'en-us');yaz('SW_YM_Asci',np.concatenate([np.zeros(int(.05*SR)),x/np.abs(x).max(),np.zeros(int(.2*SR))]),-5)
