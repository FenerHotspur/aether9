# Kokpit makinelerinin sesleri: her sistemin kendi sesi, tek kanal, dikişsiz döngü. Tamamı bu projede sentezlendi (telif: Aether9).
import numpy as np, wave, os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/08_Ses/Makine/';os.makedirs(P,exist_ok=True);SR=32000;r=np.random.default_rng(1969)
def yaz(ad,x,tepe=.6,dongu=True):
    x=x-x.mean();x=x/np.abs(x).max()*tepe
    if not dongu: n=int(.006*SR);x[-n:]*=np.linspace(1,0,n)
    w=wave.open(P+ad+'.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
    if dongu: d=abs(x[0]-x[-1])/(np.abs(np.diff(x)).max()+1e-9);print(ad,'%.1f sn'%(len(x)/SR),'ek yeri/en büyük adım %.2f'%d,'rms %.3f'%np.sqrt((x**2).mean()))
def zar(S,egri):          # verilen tayfta sürekli gürültü; FFT ile kurulduğu için döngü dikişsizdir
    n=int(S*SR);f=np.fft.rfftfreq(n,1/SR);return np.fft.irfft(egri(f)*np.exp(2j*np.pi*r.random(len(f)))*np.sqrt(n),n)
def ton(S,f,faz=None): k=round(f*S)/S;t=np.arange(int(S*SR))/SR;return np.sin(2*np.pi*k*t+(r.uniform(0,6.28) if faz is None else faz))
def ag(S,f,d): return 1+d*ton(S,f)    # döngüye tam sığan yavaş dalgalanma
B=lambda f,m,g:np.exp(-((f-m)/g)**2)
S=8.
# 1 kabin vantilatörü: hava akışı ve sekiz kanat (3 400 devir/dk: 453 Hz), gövde titreşimi 57 Hz
x=zar(S,lambda f:B(f,380,330)*1.+B(f,1500,900)*.28+B(f,4200,2200)*.05);x/=x.std();yaz('SW_SS_Vantilator',x*ag(S,.375,.05)+.20*ton(S,453)*ag(S,.5,.25)+.07*ton(S,906)+.30*ton(S,57),.5)
# 2 oksijen pompası: diyafram, dakikada 75 vuruş; her vuruşta emiş, itiş ve iki sübap tıkı
n=int(S*SR);x=np.zeros(n);t=np.arange(n)/SR;per=.8;g=zar(S,lambda f:B(f,700,420)+B(f,2400,1100)*.35);g/=g.std();faz=(t%per)/per
x+=g*(np.exp(-((faz-.22)/.10)**2)*.55+np.exp(-((faz-.66)/.12)**2)*.85);x+=.55*np.sin(2*np.pi*46*t)*np.exp(-((faz-.62)/.16)**2)
def tik(at,f,k,d):
    i=int(at*SR);m=int(.05*SR);tt=np.arange(m)/SR;v=k*np.exp(-tt/d)*np.sin(2*np.pi*f*tt)*np.minimum(1,tt/.0006);idx=(i+np.arange(m))%n;x[idx]+=v
for k in range(int(S/per)): tik(k*per+.02+r.normal(0,.002),920,1.1,.007);tik(k*per+.40+r.normal(0,.002),640,1.3,.010)
yaz('SW_SS_O2Pompa',x,.6)
# 3 soğutma pompası (glikol): santrifüj, 198 Hz ve kanat 1 188 Hz; boruda ince akış
x=zar(S,lambda f:B(f,900,500)*.5+B(f,2600,1200)*.22);x/=x.std();a=zar(S,lambda f:B(f,3,2.5)*(f>0));a/=np.abs(a).max();yaz('SW_SS_Sogutma',x*(.30+.18*a)+.50*ton(S,198)*ag(S,.25,.10)+.26*ton(S,396)+.20*ton(S,1188)*ag(S,.625,.3)+.05*ton(S,2376),.5)
# 4 evirici: 400 Hz uçak akımı ve katları; çekirdek vızıltısı
x=sum(k*ton(S,400*m) for m,k in((1,1.),(2,.42),(3,.30),(4,.09),(6,.10),(9,.03)));yaz('SW_SS_Evirici',x*ag(S,.125,.04)+.05*zar(S,lambda f:B(f,2400,1500))/.7*.1,.4)
# 5 jiroskoplar: üç çark, 24 000 devir/dk; birbirine çok yakın üç frekans yavaşça vurur
x=ton(S,798)+.9*ton(S,800.5)+.8*ton(S,803)+.16*ton(S,1601)+.10*ton(S,2403);h=zar(S,lambda f:B(f,5200,1500));yaz('SW_SS_Jiro',x+.35*h/h.std(),.4)
# 6 bilgisayar: çekirdek belleğin düzensiz cızırtısı ve göstergelerin 800 Hz beslemesi
n=int(S*SR);x=np.zeros(n);i=0
while i<n-600:
    L=int(r.uniform(.03,.16)*SR);f=r.choice([1240,1660,2100,2480]);m=min(L,n-600-i);tt=np.arange(m)/SR;e=np.minimum(1,np.minimum(tt,m/SR-tt)/.004);x[i:i+m]+=np.sign(np.sin(2*np.pi*f*tt))*e*r.uniform(.05,.35);i+=L+int(r.exponential(.10)*SR)
F=np.fft.rfft(x);f=np.fft.rfftfreq(n,1/SR);F*=1/(1+(f/3200)**4)/(1+(500/np.maximum(f,1))**2);x=np.fft.irfft(F,n);yaz('SW_SS_Bilgisayar',x+.05*ton(S,800),.4)
# 7 yakıt beslemesi: basınç düzenleyici tıslaması ve borudaki akış
a=zar(S,lambda f:B(f,5,4)*(f>0));a/=np.abs(a).max();x=zar(S,lambda f:B(f,3100,1700)+B(f,420,260)*.8);yaz('SW_SS_Besleme',x/x.std()*(1+.18*a)+.35*ton(S,88),.5)
# tek vuruşlar
def vur(s,kip,g,gk,a=300,b=8000):
    n=int(s*SR);t=np.arange(n)/SR;q=np.fft.rfft(r.normal(0,1,n));f=np.fft.rfftfreq(n,1/SR);q*=1/(1+(a/np.maximum(f,1))**4)/(1+(f/b)**4);x=np.fft.irfft(q,n);x=x/x.std()*np.exp(-t/gk)*g
    for f0,k,d in kip: x=x+k*np.exp(-t/d)*np.sin(2*np.pi*f0*t+r.uniform(0,1))
    return x*np.minimum(1,t/.0004)
def ek(x,y,at): i=int(at*SR);m=min(len(y),len(x)-i);x[i:i+m]+=y[:m]
for i in range(3):
    c=1+.07*(i-1);x=np.zeros(int(.22*SR));ek(x,vur(.12,[(1900*c,.6,.009),(3700*c,.4,.006),(560*c,.6,.018)],.9,.003),.002);ek(x,vur(.10,[(2250*c,.35,.008)],.5,.003),.030+.006*i);yaz('SW_SS_Role_%d'%(i+1),x,.7,False)
x=np.zeros(int(.9*SR));ek(x,vur(.35,[(168,1.4,.050),(410,.8,.030),(1300,.5,.012)],1.3,.010,120,6000),.003);ek(x,vur(.20,[(2300,.3,.010)],.4,.004),.055);yaz('SW_SS_Kesici',x,.8,False)      # ana kesici
n=int(1.6*SR);t=np.arange(n)/SR;f=60+340*np.exp(-t/.40);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.55)*np.minimum(1,t/.004);x+=.3*np.sin(4*np.pi*np.cumsum(f)/SR)*np.exp(-t/.35);yaz('SW_SS_GucGitti',x,.5,False)
