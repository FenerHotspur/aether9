# Oyuncunun evinin ve açık havanın sesleri. Vuruşlar gerçek kayıttan (Kayit_CC0, Kenney, CC0), su kabarcık modelinden (Minnaert), makineler devirlerinden kurulur.
#   python3 Tools/a9_ye_ses.py  ->  Kaynak_Varliklar/08_Ses/Ev/SW_YE_*.wav (48 kHz, tek kanal; döngülerin ucu kapalıdır)
import numpy as np,soundfile as sf,scipy.signal as ss,os
SR=48000;R='/home/claude/aether9/Kaynak_Varliklar/08_Ses/';O=R+'Ev/';r=np.random.default_rng(1969)
def kay(ad,hiz=1.):
    x,fs=sf.read(R+'Kayit_CC0/'+ad);x=x.mean(1) if x.ndim>1 else x;n=int(len(x)*SR/fs/hiz);return ss.resample(x,n)
def bp(x,a,b,o=2): return ss.sosfilt(ss.butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a,o=2): return ss.sosfilt(ss.butter(o,a,'low',fs=SR,output='sos'),x)
def hp(x,a,o=2): return ss.sosfilt(ss.butter(o,a,'high',fs=SR,output='sos'),x)
g=lambda s:r.standard_normal(int(s*SR));T=lambda s:np.arange(int(s*SR))/SR
def koy(*P):      # (an, ses, düzey)
    n=max(int(a*SR)+len(x) for a,x,_ in P);y=np.zeros(n)
    for a,x,k in P: i=int(a*SR);y[i:i+len(x)]+=x*k
    return y
def yaz(ad,x,tepe=.8,dongu=False):
    x=np.asarray(x,float)
    if dongu: n=int(.6*SR);w=np.sqrt(np.linspace(0,1,n));b=x[:n]*w+x[-n:]*w[::-1];x=np.concatenate([b,x[n:-n]])
    else: n=int(.02*SR);x[-n:]*=np.linspace(1,0,n);x=x*np.minimum(1,np.arange(len(x))/48.)
    x=x-x.mean() if dongu else x;x=x/np.abs(x).max()*tepe;sf.write(O+'SW_YE_%s.wav'%ad,x.astype('f4'),SR,subtype='PCM_16');print('%-16s %.2f sn  rms %.3f'%(ad,len(x)/SR,np.sqrt((x**2).mean())))
def surt(s,a,b,f=14,zar=None):      # sürtünme: tutunup bırakan küçük darbeler
    t=T(s);z=np.sin(np.pi*t/s)**.6 if zar is None else zar(t/s);d=(r.random(len(t))<(f*60*z/SR)).astype(float)*r.uniform(.3,1,len(t));return bp(np.convolve(d,np.exp(-np.arange(240)/40.),'same')*1.+.10*g(s)[:len(t)]*z,a,b)
def gicir(s,f0,f1,n=60):            # menteşe gıcırtısı
    t=T(s);f=np.interp(t,[0,s*.4,s],[f0,f1,f0*.9])+14*lp(g(s),6)[:len(t)]*40;ph=2*np.pi*np.cumsum(f)/SR;x=sum(np.sin(k*ph)/k**1.3 for k in(1,2,3,4,5));return bp(x*(np.sin(np.pi*t/s)**2)*(.6+.4*np.sin(2*np.pi*n*t)),300,5200)
def su(s,n,f0,f1,sure=.012,taban=.05,a=400,b=7000):      # kabarcıklar
    y=np.zeros(int((s+.2)*SR))
    for i in range(int(n*s)):
        f=np.exp(r.uniform(np.log(f0),np.log(f1)));d=sure*(1500/f)**.5;t=T(min(.12,d*7));k=int(r.random()*s*SR);y[k:k+len(t)]+=np.sin(2*np.pi*f*t*(1+t*r.uniform(0,3)))*np.exp(-t/d)*r.uniform(.15,1)**2*(f0/f)**.35
    y=y[:int(s*SR)];return y/np.abs(y).max()+taban*bp(g(s),a,b)
tahta=[kay('impactWood_light_000.ogg'),kay('impactWood_light_002.ogg')];agir=[kay('impactWood_heavy_00%d.ogg'%i) for i in range(5)];metal=[kay('impactMetal_light_00%d.ogg'%i) for i in(1,2,4)];orta=[kay('impactMetal_medium_00%d.ogg'%i) for i in(1,2,4)];genel=[kay('impactGeneric_light_00%d.ogg'%i) for i in range(5)]
# kapılar, dolaplar, çekmeceler
yaz('Kapi_Ac',koy((0,metal[0],.35),(.05,metal[1],.25),(.10,surt(.75,200,2600),.5),(.14,gicir(.55,420,610),.10)));yaz('Kapi_Kapa',koy((0,surt(.18,200,2000),.25),(.12,lp(agir[1],1800),1.),(.135,metal[2],.30)))
yaz('Dolap_Ac',koy((0,tahta[0],.5),(.01,surt(.30,500,4200),.25),(.03,gicir(.22,880,1100),.05)),.55);yaz('Dolap_Kapa',koy((0,tahta[1],.9),(.012,genel[1],.35)),.65)
yaz('Cekmece_Ac',koy((0,tahta[0],.3),(0,surt(.55,160,3000,30),.8),(.50,tahta[1],.45),(.51,lp(metal[0],5000),.10)),.65);yaz('Cekmece_Kapa',koy((0,surt(.40,160,3000,30),.7),(.36,agir[3],.7),(.37,lp(metal[2],5000),.12)),.7)
t=T(.35);yaz('Buz_Ac',koy((0,bp(g(.10),300,2600)*np.exp(-T(.10)/.02),.7),(.02,lp(agir[4],700),.8),(.06,surt(.30,400,3500),.12),(.12,ss.resample(kay('impactGeneric_light_003.ogg'),6000),.10)),.7);yaz('Buz_Kapa',koy((0,lp(agir[2],520),1.),(.012,bp(g(.12),200,1800)*np.exp(-T(.12)/.025),.35),(.06,metal[1],.05)),.75)
yaz('Firin_Ac',koy((0,orta[0],.35),(.02,gicir(.5,260,330),.16),(.45,lp(orta[1],2600),.8)),.75);yaz('Firin_Kapa',koy((0,gicir(.3,300,260),.12),(.26,orta[2],.7),(.27,lp(agir[0],900),.6)),.8)
yaz('Cam_Ac',koy((0,metal[1],.4),(.02,lp(surt(1.15,80,2400,60),1700),.9),(1.10,lp(orta[0],2400),.5)),.7);yaz('Cam_Kapa',koy((0,lp(surt(1.10,80,2400,60),1700),.8),(1.05,orta[1],.6),(1.12,metal[0],.4)),.75)
yaz('Kapak',koy((0,bp(genel[2],300,5000),.8),(.07,bp(genel[4],300,5000),.35)),.7);yaz('Ecza_Ac',koy((0,metal[1],.4),(.01,surt(.2,1200,6000),.12)),.5);yaz('Ecza_Kapa',koy((0,metal[2],.7),(.02,bp(genel[0],1500,9000),.3)),.55)
# düğmeler: eski evin sert tıklayan lamba düğmesi, ipli lamba, ocak düğmesi
tik=lambda f,d:np.sin(2*np.pi*f*T(.03))*np.exp(-T(.03)/d)
yaz('Lamba',koy((0,tik(2100,.004)+.5*tik(980,.008),.8),(0,bp(g(.012),1500,9000)*np.exp(-T(.012)/.002),.7),(.018,tahta[0][:3000]*np.linspace(1,0,3000),.35)),.7);yaz('Ip',koy((0,surt(.12,1800,7000),.3),(.11,tik(2600,.004),.8),(.115,bp(g(.01),2000,9000),.3),(.24,surt(.10,1800,7000),.15)),.55)
yaz('Dugme',koy((0,tik(1500,.006),.6),(.03,surt(.16,600,4000),.3),(.18,tik(1700,.005),.7)),.55)
# su
yaz('Musluk',su(6.,260,700,5200,.006,.10,900,9000)*.8+.5*lp(su(6.,30,240,700,.02,0),1400),.55,True);yaz('Dus',.55*bp(g(7.),1100,9500)*(1+.10*lp(g(7.),3)*30)+.5*su(7.,900,900,6000,.004,.0),.5,True)
t=T(6.5);z=np.interp(t,[0,.05,.5,2.4,3.4,6.0,6.5],[0,.9,1.,.8,.25,.10,0]);x=bp(g(6.5),180,3600)*z*.8+su(6.5,150,160,900,.03,0)*np.interp(t,[0,.3,2.6,3.4,6.5],[0,1,1,.25,0]);x[:len(metal[0])]+=metal[0]*.6;dol=su(6.5,220,900,4200,.005,.12,1200,7000)*np.interp(t,[0,1.6,2.6,5.6,6.5],[0,0,.45,.35,0]);yaz('Sifon',x+dol,.8)
# makineler: buzdolabı, pencere kliması, televizyonun açılışı
t=T(8.);n_=g(8.);yaz('BuzUgultu',sum(a*np.sin(2*np.pi*f*t+p) for f,a,p in((60,.5,0),(120,1.,.4),(180,.28,1.),(240,.35,2.),(360,.14,.3),(480,.06,1.2)))*(1+.04*np.sin(2*np.pi*.5*t))*.6+.5*lp(n_,340)+.05*bp(n_,900,2600),.34,True)
yaz('Klima',.9*lp(n_,900)*1.4+.35*bp(n_,900,4200)+sum(a*np.sin(2*np.pi*f*t+p) for f,a,p in((59.2,.35,0),(118.4,.55,.4),(177.6,.2,1.),(296,.12,2.)))+.10*np.sin(2*np.pi*29.*t),.5,True)
yaz('Klima_Ac',koy((0,tik(1200,.008),.9),(.02,agir[2],.5),(.06,np.sin(2*np.pi*np.cumsum(np.interp(T(1.2),[0,1.2],[8,59]))/SR)*np.interp(T(1.2),[0,.1,1.,1.2],[0,1,.7,0]),.5)),.7)
t=T(1.6);yaz('TV_Ac',koy((0,tik(1400,.007),.9),(0,tahta[1],.4),(.03,bp(g(.5),200,7000)*np.exp(-T(.5)/.12),.20),(.05,np.sin(2*np.pi*120*t)*np.interp(t,[0,.3,1.6],[0,1,0]),.16)),.6)
t=T(6.);yaz('TV_Yayin',.55*bp(g(6.),300,7800)+.08*np.sin(2*np.pi*120*t),.22,True)
# telefon: ahize, çevir sesi (350 + 440 Hz)
yaz('Tel_Kaldir',koy((0,bp(genel[0],500,6000),.6),(.05,bp(genel[3],700,6000),.4)),.6);yaz('Tel_Koy',koy((0,bp(genel[2],300,5000),.9),(.05,bp(genel[1],500,6000),.5),(.06,np.sin(2*np.pi*1450*T(.5))*np.exp(-T(.5)/.09),.06)),.7)
t=T(4.);x=np.sin(2*np.pi*350*t)+np.sin(2*np.pi*440*t);yaz('Tel_Ses',bp(x+.05*g(4.),300,3300),.30,True)
# ocak telinin ısınması, evin iç havası, perde
y=np.zeros(8*SR)
for i in range(26): k=int(r.random()*7.6*SR);c=tik(r.uniform(2400,5200),.0018);y[k:k+len(c)]+=c*r.uniform(.05,.5)
yaz('Goz_Isin',y+.012*np.sin(2*np.pi*120*T(8.)),.25,True)
yaz('Oda',lp(g(12.),260)*1.+.12*bp(g(12.),260,1400)*(1+.3*np.sin(2*np.pi*T(12.)/12)),.16,True)
# açık hava: ağustos böceği gündüz, çekirge gece, ot rüzgârı, dalga
t=T(12.);y=np.zeros(len(t))
for i in range(7): f=r.uniform(4700,6900);m=r.uniform(90,170);z=np.clip(np.sin(2*np.pi*(t/12*r.integers(1,4)+r.random())),0,1)**1.5;y+=np.sin(2*np.pi*f*t+3*np.sin(2*np.pi*m*t))*(.5+.5*np.sin(2*np.pi*m*t))*z*r.uniform(.3,1)
yaz('Bocek_Gun',bp(y,3500,11000),.35,True);y=np.zeros(len(t))
for i in range(9):
    f=r.uniform(3900,4900);p=r.uniform(.34,.62);u=((t+r.random())%p)/p;q=(u<.42)*(np.sin(2*np.pi*u/.42*3)**2);y+=np.sin(2*np.pi*f*t)*q*r.uniform(.15,1)
yaz('Bocek_Gece',y,.35,True)
u=lp(g(14.),.35)*1.;u=np.clip(.55+u/np.abs(u).max()*.55,.1,1.2);yaz('Ruzgar',lp(g(14.),420)*u*1.2+.30*bp(g(14.),1400,6500)*u**2.2,.45,True)
t=T(18.);z=np.zeros(len(t))
for a_ in(0.,6.2,11.9): q=(t-a_)%18.;z+=np.interp(q,[0,1.6,2.5,4.8,7.5,18],[0,.35,1.,.42,.05,0])
yaz('Dalga',lp(g(18.),700)*(.25+z)*.9+bp(g(18.),700,6000)*(.05+z**1.6)*.55,.6,True)
