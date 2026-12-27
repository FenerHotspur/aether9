"""Ağır çekicinin sesleri (SW_CK_*). Sıralı altı dizel: ateşleme olayları kamyonetin yöntemiyle (a9_v8_ses.py, engine-sim, MIT), uzun ve kalın egzoz borusu; her ateşlemeye dizel vuruntusu eklenir.
Hava, zil ve korna süzülmüş gürültü ile kiplerden üretilir. Gerçek bir aracın kaydı değildir.   python3 Tools/a9_ck_ses.py"""
import os
_y=os.path.dirname(os.path.abspath(__file__))+'/a9_mp08_ses.py';_k=open(_y,encoding='utf-8').read().replace('SW_MP_','SW_CK_').replace('Florida/Kamyonet/ses/','Florida/AgirKurtarma/ses/').replace('BOY=(.0026,.0029)','BOY=(.0088,.0094)');_s=_k.split('\n')
os.makedirs(os.path.dirname(_y)+'/../Kaynak_Varliklar/Florida/AgirKurtarma/ses',exist_ok=True);__file__=_y
exec('\n'.join(_s[:next(i for i,q in enumerate(_s) if q.startswith('for i,(rp'))]));exec('\n'.join(_s[next(i for i,q in enumerate(_s) if q.startswith('def oku')):next(i for i,q in enumerate(_s) if q.startswith('# Her elle'))]));exec(next(q for q in _s if q.startswith('def dongu')));exec(next(q for q in _s if q.startswith('def dz')))
A=lambda n:oku('impactMetal_%s.ogg'%n);W=lambda n:oku('impactWood_%s.ogg'%n)
def vuruntu(dev,yuk,halka=True):      # her ateşlemede 1-4 kHz'lik kısa blok çınlaması
    n=len(dev);f=np.cumsum(dev/60./SR*3)+.5;i=np.nonzero(np.diff(np.floor(f))>0)[0];p=np.zeros(n);p[i]=r.uniform(.75,1.15,len(i))*np.array([1.,.86,1.07,.93,1.1,.9])[np.arange(len(i))%6]
    h=sum(g*np.sin(2*np.pi*q*np.arange(1900)/SR+a)*np.exp(-np.arange(1900)/SR/t_) for q,g,a,t_ in((940,.8,0,.0045),(1720,1.,1.,.0032),(2650,.6,2.,.0022),(3900,.25,.4,.0014)));H_=np.zeros(n);H_[:1900]=h
    x=np.fft.irfft(np.fft.rfft(p)*np.fft.rfft(H_),n) if halka else fftconvolve(p,h)[:n]
    return x/(x.std()+1e-9)
for i,(rp,y,db,v) in enumerate(((560,.32,-18.5,.42),(1000,.60,-17,.34),(1500,.78,-16.5,.28),(2050,.88,-16,.24))):
    n=int(round(24*2*60./rp*SR));q=np.arange(n)/n;dl=1+.010*(1.5-i*.4)*np.sin(2*np.pi*q*3+.7)+.006*np.sin(2*np.pi*q*7)*(i==0);dl/=dl.mean();S,_=dal(rp*dl,n,y);x=karistir(S,rp*dl,y,n);x/=x.std();x=x+v*vuruntu(rp*dl,y);x/=x.std();wavfile.write(O+'SW_CK_Motor_%d.wav'%i,SR,np.int16(np.clip(np.tanh(x*10**(db/20)),-1,1)*32767));print('motor',i,round(n/SR,2))
n=int(3.1*SR);t=np.arange(n)/SR;u=np.clip(t-1.7,0,None);dev=np.where(t<1.7,125+22*np.sin(2*np.pi*125/60*3*t),560+380*np.minimum(u/.35,1)*np.exp(-np.clip(u-.35,0,None)/.5)-400*np.exp(-u/.16));S,_=dal(dev,n,.55);x=karistir(S,dev,.5,n);x/=x[int(2.1*SR):].std();x+=.42*vuruntu(dev,.5,False)*(t>1.62);x[:int(1.7*SR)]*=.16
ms=np.cumsum(dev/60./SR);k_=(np.sign(np.sin(2*np.pi*ms*92))*.3+np.sin(2*np.pi*ms*184)*.4+.7*np.sin(2*np.pi*ms*11))*(1-.42*np.cos(2*np.pi*ms*3));k_=bp(k_,90,3000,1)+bp(r.standard_normal(n),250,2600,1)*.10;x+=k_*np.where(t<1.72,1,np.exp(-(t-1.72)/.06))*.95;k=int(.6*SR);x[-k:]*=np.cos(np.linspace(0,np.pi/2,k));yz('Mars',x,.8)
n=int(2.5*SR);t=np.arange(n)/SR;dev=np.maximum(560*(1-t/1.6),12);S,_=dal(dev,n,.12);x=karistir(S,dev,.1,n);x/=x[:int(.3*SR)].std();x+=.4*vuruntu(dev,.1,False);x*=np.clip(1.15-t/1.6,0,1)**.7;x+=np.exp(-((t-1.55)/.05)**2)*np.sin(2*np.pi*31*t)*2.2;yz('Dur',x,.6)
n=int(1.5*SR);t=np.arange(n)/SR;dev=np.maximum(480*(1-t/.7),10);S,_=dal(dev,n,.7);x=karistir(S,dev,.7,n);x/=x[:int(.2*SR)].std();x*=np.clip(1.2-t/.7,0,1);x+=np.exp(-((t-.62)/.07)**2)*np.sin(2*np.pi*19*t)*3+np.exp(-((t-.95)/.07)**2)*np.sin(2*np.pi*15*t)*1.6;yz('Bogul',x,.8)
def hava(L,ta,a,b,vur=.004,tik=0.):
    n=int(L*SR);t=np.arange(n)/SR;z=r.standard_normal(n);x=bp(z,a,b,2)+.5*bp(z,b*.6,min(b*1.8,20000),1);x=x/x.std()*(1-np.exp(-t/vur))*np.exp(-t/ta)
    if tik: q=lp_(A('light_002')[:8000],3200);x[:len(q)]+=q*tik*3
    return x
yz('HavaFren',oda(hava(.75,.13,1400,6500,tik=.5),.12,.25),.7);yz('HavaKes',oda(hava(.55,.055,1900,9000,.001),.10,.2),.7);yz('HavaPark',oda(hava(1.7,.42,900,5200,.006,.9),.14,.28),.85)
yz('Yardimci',oda(kat_(.4,(0,.7,lp_(A('light_001'),2600)),(.02,.8,hava(.2,.05,1500,6000)*.25),(.10,1.,lp_(A('medium_002'),1500)))),.65)
yz('TelsizAc',oda(kat_(.5,(0,.7,lp_(W('light_000')[:6000],2600)),(.10,.45,hava(.3,.10,500,2700)*.4),(.09,.6,kip(.04,[1500,2600],.005)))),.5);yz('TelsizKapa',oda(kat_(.35,(0,.6,kip(.04,[1300,2300],.005)),(.02,.4,hava(.12,.03,500,2700)*.4),(.14,.9,lp_(W('light_002')[:6000],1800)))),.55)
n=int(1.5*SR);t=np.arange(n)/SR;ac=np.where(t<.95,1-np.exp(-t/.05),np.exp(-(t-.95)/.05));x=0      # iki boru: hava dolarken perde hafif çıkar
for f,g in((233.1,1.),(311.1,.9)): ph=2*np.pi*np.cumsum(f*(1-.035*np.exp(-t/.07)-.02*(1-ac)))/SR;x=x+g*sum(np.sin(h*ph+.6*h)/h**.72*np.exp(-((h*f-1500)/2600)**2) for h in range(1,18))
x=bp(x/x.std(),190,6000,1)*ac+.10*bp(r.standard_normal(n),1200,7000,1)*ac;yz("HavaliKorna",oda(x,.4,.35),.84)
L=1.;t=np.arange(SR)/SR;x=np.sign(np.sin(2*np.pi*410*t))*.5+np.sin(2*np.pi*820*t+.4)+.6*np.sin(2*np.pi*2050*t);x=bp(np.tile(x,3),350,5200,1)[SR:2*SR]*(1+.25*np.sin(2*np.pi*41*t));dz('Zil',x/x.std(),.16)
L=3.;t=np.arange(int(L*SR))/SR;x=dongu(L,lambda q:(q/(q+110))/(1+(q/950)**2)**.7+.5*np.exp(-((q-240)/12)**2));dz('Isitici',x*(1+.05*np.sin(2*np.pi*4*t)),.14)
x=dongu(L,lambda q:(q/(q+90))/(1+(q/600)**2)**.7+1.6*np.exp(-((q-150)/5)**2)+.8*np.exp(-((q-300)/8)**2));dz('FanHava',x*(1+.18*np.sin(2*np.pi*25*t)),.15)
for CE in range(3):      # kabin tıkırtısı: gevşek vida, cam, kapı dili; tek sarsıntıya tek kısa öbek
    r=np.random.default_rng(41+CE);n_=int(r.integers(4,8));z=kat_(.42,*[(max(0.,r.normal(.03+.035*k,.012)),r.uniform(.25,1.)*.8**k,kip(.05,[f,f*2.37,f*3.9],.0045)) for k,f in enumerate(r.uniform(1100,2600,n_))],(.0,.35,lp_(W('light_00%d'%(CE+1))[:7000],1500)));yz('Zangir'+('' if CE==0 else '_%d'%(CE+1)),oda(z,.06,.15),.7)
