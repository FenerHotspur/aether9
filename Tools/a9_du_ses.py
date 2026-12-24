# Düşme sesleri (tamamı sentez): kask içinden duyulan. Vakumda ses yoktur; duyulan, elbisenin ve bedenin kendi iletimidir.
# python3 Tools/a9_du_ses.py Kaynak_Varliklar/08_Ses/Immersion
import sys,os,numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
O=sys.argv[1];os.makedirs(O,exist_ok=True);SR=48000;r=np.random.default_rng(1971)
def bp(x,a,b,n=2): return sosfilt(butter(n,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,f,n=2): return sosfilt(butter(n,f,'low',fs=SR,output='sos'),x)
def yaz(ad,x,tepe): x=x-x.mean();x=x/np.abs(x).max()*10**(tepe/20);k=int(.006*SR);x[:k]*=np.linspace(0,1,k);x[-k*4:]*=np.linspace(1,0,k*4);wavfile.write(f'{O}/{ad}.wav',SR,(x*32767).astype(np.int16));print(ad,round(len(x)/SR,2),'sn')
def z(s): return np.arange(int(s*SR))/SR
def n(t): return r.standard_normal(len(t))
def kay(x,s): k=int(s*SR);y=np.zeros_like(x);y[k:]=x[:len(x)-k];return y
# tökezleme: botun takılması, kumaşın gerilmesi, kısa soluk
t=z(.9);x=np.sin(2*np.pi*(96*t+10*(1-np.exp(-t*24))/24))*np.exp(-t/.07)+.5*lp(n(t),700)*np.exp(-t/.05);k=bp(n(t),350,1500)*np.exp(-((t-.30)/.13)**2)*.35;s=bp(n(t),500,2400)*np.exp(-((t-.55)/.10)**2)*.30
yaz('SW_DU_Tokez',x+k+s,-7)
# darbe: iki vuruş (kalça, kask), sırt çantasının tıngırtısı, boğuk uğultu; soluk kesilir
t=z(2.2);v=lambda f,d:np.sin(2*np.pi*(f*t+22*(1-np.exp(-t*20))/20))*np.exp(-t/d)
a=v(44,.20)+.6*lp(n(t),320)*np.exp(-t/.09);b=.8*kay(v(71,.12)+.5*lp(n(t),900)*np.exp(-t/.04),.19);m=kay(sum(np.sin(2*np.pi*f*t+f)*np.exp(-t/q)*g for f,q,g in((311,.16,.10),(507,.11,.07),(823,.07,.05))),.20);u=.10*lp(n(t),180)*np.exp(-t/.7);s=bp(n(t),420,1900)*np.exp(-((t-1.35)/.22)**2)*.16
yaz('SW_DU_Darbe',a+b+m+u+s,-2.5)
# cam: üç kısa çıtırtı, tiz ve kuru; kabuğun kendi sesi
t=z(.8);x=0
for d,f,g in((0,2300,1.),(.045,3100,.6),(.12,1900,.8),(.31,2700,.35)): x=x+kay((sum(np.sin(2*np.pi*f*q*t+q)*np.exp(-t/(.016/q)) for q in(1,1.47,2.09))+.8*bp(n(t),1800,7000)*np.exp(-t/.006))*g,d)
yaz('SW_DU_Cam',x+.35*np.sin(2*np.pi*210*t)*np.exp(-t/.05),-6)
# tıslama: 3 sn, uçları yumuşak; üst üste binince kesiksiz duyulur
t=z(3.3);e=np.minimum(np.minimum(t/.35,1),np.maximum((3.3-t)/.40,0));x=(bp(n(t),2600,7200)+.35*bp(n(t),900,2200))*(1+.10*np.sin(2*np.pi*5.3*t)+.06*np.sin(2*np.pi*11.7*t))*e
yaz('SW_DU_Tislama',x,-9)
# yama: bandın soyulması, bastırılması, tıslamanın boğulması
t=z(4.1);p=bp(n(t),700,4200)*(np.sin(2*np.pi*38*t)>.2)*np.exp(-((t-.45)/.28)**2);b=lp(n(t),500)*(np.exp(-((t-1.35)/.16)**2)+.7*np.exp(-((t-2.1)/.16)**2)+.6*np.exp(-((t-2.9)/.2)**2));h=bp(n(t),2600,6500)*np.clip(1-(t-1.2)/2.4,0,1)*.22
yaz('SW_DU_Yama',p*.7+b*1.6+h,-8)
# kalkış: kumaş, eklem halkaları, efor soluğu
t=z(2.6);k=bp(n(t),260,1300)*(np.exp(-((t-.4)/.3)**2)+.8*np.exp(-((t-1.5)/.35)**2))*.8;g=sum(np.sin(2*np.pi*f*t*(1+.03*np.sin(2*np.pi*1.1*t)))*np.exp(-((t-c)/.14)**2)*.05 for f,c in((410,.5),(530,1.45),(370,1.9)));s=bp(n(t),450,2100)*(np.exp(-((t-.9)/.2)**2)+np.exp(-((t-2.0)/.28)**2))*.55
yaz('SW_DU_Kalk',k+g+s,-9)
# parazit: iletişim kesilirken; dört saniye
t=z(4.2);e=np.minimum(np.minimum(t/.05,1),np.maximum((4.2-t)/1.2,0));x=bp(n(t),500,2800)*(.35+.65*(lp(n(t),7)*60>-.1))*e+.10*np.sin(2*np.pi*1180*t)*e*(np.sin(2*np.pi*3.1*t)>.6)
yaz('SW_DU_Parazit',x,-10)
