"""Ağır çekicinin mekanik sesleri (sahip, 28 Aralık 2026 16:10: "her mekanik sesi duymak istiyorum"). Kural: Documentation/SES_DERSI.md.
Vurmalı sesler GERÇEK KAYITTAN (OGA ve Kenney, CC0; Kayit_CC0/KAYNAK.md), her biri üç çekim: baş, gövde, alt, kuyruk. Dönen ve akan sesler (dişli, pompa, hava, emiş, balata) fiziğinden kurulur.
a9_ck_ses.py ve a9_kamyon_kayit.py'den SONRA çalışır.   python3 Tools/a9_ck_mekanik_ses.py"""
import os,subprocess,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
H=os.path.dirname(os.path.abspath(__file__))+'/../Kaynak_Varliklar/';SR=48000;O=H+'Florida/AgirKurtarma/ses/SW_CK_';KK=H+'08_Ses/Kayit_CC0/'
r=np.random.default_rng(1610)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,min(b,23000)],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def oku(f,hiz=1.,bas=0.,boy=None):      # kayıt; hiz<1: ağır parça (yavaş ve kalın)
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',KK+f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
    i=np.nonzero(np.abs(x)>.03*np.abs(x).max())[0][0];x=x[max(i-60,0)+int(bas*SR):];x=np.interp(np.arange(0,len(x)-1,hiz),np.arange(len(x)),x)
    if boy: x=x[:int(boy*SR)];k=min(len(x)//3,2400);x=x.copy();x[-k:]*=np.linspace(1,0,k)
    return x/(np.abs(x).max()+1e-9)
def kat(L,*P):
    x=np.zeros(int(L*SR))
    for t0,g,y in P: i=int(t0*SR);y=y[:len(x)-i];x[i:i+len(y)]+=g*y
    return x
def alt(L=.28,f0=62,f1=42): t=np.arange(int(L*SR))/SR;return np.sin(2*np.pi*np.cumsum(np.interp(t,[0,L],[f0,f1]))/SR)*np.exp(-t/.07)*(1-np.exp(-t/.004))
def oda(x,L=.12,g=.2): h=r.standard_normal(int(L*SR))*np.exp(-np.arange(int(L*SR))/(SR*L*.22));h/=np.sqrt((h**2).sum());x=np.r_[x,np.zeros(int(.1*SR))];return x+g*fftconvolve(x,lp(h,3200))[:len(x)]
def yaz(n,x,tepe=.7):
    x=np.asarray(x,float);x=x-x.mean();x=x/np.abs(x).max()*tepe;k=min(len(x)//4,400);x[-k:]*=np.linspace(1,0,k);wavfile.write(O+n+'.wav',SR,np.int16(x*32767))
def hava(L,ta,a,b,vur=.004): n=int(L*SR);t=np.arange(n)/SR;x=bp(r.standard_normal(n),a,b)+.4*bp(r.standard_normal(n),b*.6,min(b*1.8,20000),1);return x/x.std()*.25*(1-np.exp(-t/vur))*np.exp(-t/ta)
ME=lambda t,i:'impactMetal_%s_00%d.ogg'%(t,i%5);WO=lambda t,i:'impactWood_%s_00%d.ogg'%(t,i%5);OG=lambda n:'OGA/'+n
# --- vurmalılar: üç çekim
for c in range(3):
    n=lambda ad:ad+('' if c==0 else '_%d'%(c+1));p=(1.,.94,1.06)[c]
    yaz(n('Bosluk'),oda(kat(.55,(0,.55,lp(oku(ME('medium',c+1),.62*p),1500)),(.004,.9,alt(.22,70,48)),(.016,.5,lp(oku(OG('gear%02d.flac'%(7,10,6)[c]),.8*p,0,.4),900)),(.034,.18,lp(oku(ME('light',c),.7*p),2600)))),.72)      # aktarma organlarının boşluğu
    yaz(n('Boyun'),oda(kat(.8,(0,.9,lp(oku(OG('metal_slam_01.ogg'),.60*p),1300)),(.003,1.,alt(.34,54,36)),(.055,.4,lp(oku(ME('heavy',c),.7*p),1700)),(.12,.14,lp(oku(ME('light',c+2),.6*p),2200)))),.8)      # beşinci tekerin çenesi pime dayanır
    yaz(n('Debriyaj'),oda(kat(.42,(0,.5,lp(oku(WO('medium',c),.8*p),1100)),(.010,.45,lp(oku(OG('gear%02d.flac'%(9,11,5)[c]),1.05*p,0,.22),1600)),(.05,.18,lp(oku(OG('metal_spring_0%d.ogg'%(1+c%2)),.42*p,0,.2),3000)))),.5)      # pedal, çatal, yay
    yaz(n('Yay'),oda(kat(.95,(0,.5,bp(oku(OG('metal_open_01.ogg'),(.62,.58,.66)[c],(.10,.14,.22)[c],.55),1100,5200)),(.02,.35,lp(oku(OG('wood_misc_0%d.ogg'%(3,4,6)[c]),.55*p),1400)),(.0,.35,alt(.3,48,38)))),.5)      # makas yaprakları birbirine sürter
    yaz(n('Tabla'),oda(kat(.95,(0,.8,lp(oku(OG('wood_slam_0%d.ogg'%(4,3,1)[c]),.52*p),1300)),(.004,1.,alt(.36,58,37)),(.012,.5,lp(oku(OG('metal_sheet_0%d.ogg'%(6,3,5)[c]),.45*p),1500)),(.09,.16,lp(oku(ME('medium',c+3),.5*p),1800)))),.8)      # dorsenin döşemesi
    yaz(n('ZincirTik'),oda(kat(.62,(0,.55,oku(OG('keys_0%d.ogg'%(c+1)),.42*p)),(.03,.5,lp(oku(ME('light',c),.75*p),4200)),(.075,.4,lp(oku(ME('light',c+2),.66*p),3600)),(.135,.25,lp(oku(ME('light',c+3),.8*p),3800)),(.0,.18,alt(.15,85,60)))),.62)
    yaz(n('Sogu'),kat(.16,(0,.8,bp(oku(ME('light',c+1),1.5*p,0,.09),1500,7500)),(.002,.25,bp(oku(OG('metal_hit_01.ogg'),1.3*p,0,.05),2500,9000))),.32)      # soğuyan egzoz
    yaz(n('HavaBas'),oda(kat(.40,(0,.45,lp(oku(WO('light',c),.8*p,0,.10),1500)),(.008,1.,hava(.32,.075,1100,5200)*p)),.08,.15),.42)      # frene hava dolar
    yaz(n('FrenCiyak'),(lambda t:(np.sin(2*np.pi*np.cumsum(np.interp(t,[0,.25,.6],[2380*p,2230*p,2050*p])+r.normal(0,30,len(t)))/SR)*.22+.10*bp(r.standard_normal(len(t)),1600,6000))*np.sin(np.pi*np.clip(t/.6,0,1))**1.3)(np.arange(int(.6*SR))/SR),.22)
    if c:      # eskiden tek çekim olan havalar
        yaz(n('HavaFren'),oda(kat(.95,(0,.35,lp(oku(ME('light',c+1),.8,0,.12),3000)),(.004,1.,hava(.75,.13*p,1400*p,6500*p))),.12,.25),.7);yaz(n('HavaKes'),oda(kat(.6,(0,1.,hava(.55,.055*p,1900*p,9000,.001)),(.0,.25,lp(oku(ME('light',c),1.,0,.1),3400))),.10,.2),.7);yaz(n('HavaPark'),oda(kat(1.8,(0,.3,lp(oku(ME('medium',c),.8,0,.2),1800)),(.004,1.,hava(1.7,.42*p,900*p,5200*p,.006))),.14,.28),.8)
# --- dönenler: frekansta ya da tam sayıda vuruşla kurulur, dikişsizdir
def gur(L,sekil,s=0): N=int(L*SR);q=np.fft.rfftfreq(N,1/SR);x=np.fft.irfft(np.fft.rfft(np.random.default_rng(70+s).standard_normal(N))*sekil(np.maximum(q,1)),N);return x/x.std()
tepe=lambda q,c,w:np.exp(-(np.log(q/c)/w)**2)
def dz(n,x,rms): wavfile.write(O+n+'.wav',SR,np.int16(np.clip(x/x.std()*rms,-.88,.88)*32767));print(n,round(len(x)/SR,2))
def ton(L,F,G,sap=()):      # saf dişli tonu: yan bantlar milin devri (tam sayı döngü)
    N=int(L*SR);t=np.arange(N)/SR;x=np.zeros(N)
    for f,g in zip(F,G):
        f=round(f*L)/L;x+=g*np.sin(2*np.pi*f*t+r.uniform(0,6))
        for d,a in sap: d=round(d*L)/L;x+=g*a*(np.sin(2*np.pi*(f+d)*t+r.uniform(0,6))+np.sin(2*np.pi*(f-d)*t+r.uniform(0,6)))
    return x
L=4.;N=int(L*SR);t=np.arange(N)/SR;yv=lambda a,s=0:1+a*gur(L,lambda q:(q<3)*1.,40+s)
# giriş mili 1800 d/dk = 30 dev/sn, 21 diş: 630 Hz; ara mil ve ikinci kademe 454 Hz
dz('Disli',(ton(L,(630,1260,454,908),(1.,.30,.62,.18),((30,.22),(13.5,.18)))*yv(.10)+.35*gur(L,lambda q:tepe(q,620,.5))),.12)
# 10 m/sn: teker 0,50 m, 3,18 dev/sn; ayna 41 diş 130 Hz, iki dingil hafif ayrı döner
dz('Difer',ton(L,(130.5,261,391.5,133.25,266.5),(.8,1.,.42,.6,.7),((3.25,.25),))*yv(.12,1)+.5*gur(L,lambda q:tepe(q,210,.5),1),.12)
# emiş: hava süzgeci borusu, 1500 d/dk
dz('Emis',gur(L,lambda q:tepe(q,290,.55)+.55*tepe(q,720,.45)+.16*tepe(q,2100,.5),2)*(1+.16*np.sin(2*np.pi*75*t)+.07*np.sin(2*np.pi*37.5*t+1.)),.13)
# hidrolik direksiyon pompası: 10 kanat, 1500 d/dk
dz('Pompa',ton(L,(250,500,750,1000),(.7,1.,.5,.25),((25,.12),))*yv(.06,2)+1.1*gur(L,lambda q:tepe(q,1900,.6),3),.10)
# balata kasnağa sürter; kasnak tam yuvarlak değildir, 3,25 dev/sn
dz('FrenSur',gur(L,lambda q:tepe(q,380,.6)+.5*tepe(q,1300,.5)+.12*tepe(q,3800,.4),4)*(1+.38*np.sin(2*np.pi*3.25*t)+.15*np.sin(2*np.pi*6.5*t+1)),.13)
# keskin dönüşte çift dingilin lastiği yana sürter
dz('LastikSur',gur(L,lambda q:tepe(q,210,.55)+.5*tepe(q,900,.55)+.25*tepe(q,2600,.5),5)*(1+.35*gur(L,lambda q:(q<14)*1.,6)).clip(.2,2.),.13)
# hava kompresörü: iki silindir, motor devrinin yarısı, 1500 d/dk = 25 vuruş/sn; sübap tıkırtısı gerçek metal kaydından
x=np.zeros(N);V_=[lp(oku(ME('light',k),1.1,0,.030),5200) for k in range(5)];G_=[lp(oku(ME('medium',k),.8,0,.035),700) for k in range(5)]
for k in range(100):
    i=int((k/25.+(.0016 if k%2 else 0)+r.normal(0,.0004))*SR)%N;a=r.uniform(.6,1.);y=V_[k%5]*a*.55;np.add.at(x,(i+np.arange(len(y)))%N,y);y=G_[(k*3)%5]*(1. if k%2 else .8);np.add.at(x,(i+np.arange(len(y)))%N,y)
dz('Kompres',x/x.std()+.35*gur(L,lambda q:tepe(q,1500,.8),7),.09)
# rölantide camın çerçevesinde titremesi: ateşleme başına bir ince tık (560 d/dk = 28/sn)
x=np.zeros(N);V_=[bp(oku(ME('light',k),1.9,0,.012),3200,9500) for k in range(5)]
for k in range(112): i=int((k/28.+r.normal(0,.0012))*SR)%N;y=V_[k%5]*r.uniform(.25,1.);np.add.at(x,(i+np.arange(len(y)))%N,y)
dz('CamTitre',x,.045)
