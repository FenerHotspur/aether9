"""Araç motorları GERÇEK KAYITTAN (sahibin verdiği CC0 paket, 28 Aralık 2026: 13 hızda gerçek motor döngüsü; Kayit_CC0/KAYNAK.md). Sebep: hesaplanan motorlar geğirme ve 8 bit gibi duyuluyordu (sahip 02:46).
Çıktı: kamyonet SW_MP_Motor_0..3, Mars, Dur, Bogul, Disli; çekici SW_CK_ aynıları, Zil, FanHava; öteki araçlar Florida/Araclar/ses/SW_FL_M<motor>_<i>_<B boş|Y yük>. MAY'ın (motor 6) sesi değişmez.
python3 Tools/a9_motor_kayit.py"""
import os,subprocess,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
H=os.path.dirname(os.path.abspath(__file__))+'/../Kaynak_Varliklar/';SR=48000;KK=H+'08_Ses/Kayit_CC0/OGA/';MP=H+'Florida/Kamyonet/ses/SW_MP_';CK=H+'Florida/AgirKurtarma/ses/SW_CK_';FL=H+'Florida/Araclar/ses/';os.makedirs(FL,exist_ok=True)
r=np.random.default_rng(8)
def oku(ad): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',KK+ad+'.flac','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).astype(float)
KAY={k:oku('motorseamless%02d'%k) for k in range(1,10)};VUR={k:32.8*2**((k-1)/6) for k in KAY}      # ateşleme sıklığı (Hz): dosyalar iki yarım ses arayla
def hiz(x,k):      # dönen kaydı k kat hızlandırır (dikişsiz kalır)
    n=int(round(len(x)/k));t=np.arange(n)*len(x)/n;return np.interp(t,np.arange(len(x)+1),np.r_[x,x[:1]])
def suz(x,f):      # Fourier'de kazanç: döngü bozulmaz
    X=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X*f(np.maximum(q,1.)),len(x))
def dB(q,P): return 10**(np.interp(np.log2(q),np.log2([p[0] for p in P]),[p[1] for p in P])/20)
def dongu_kat(x,n):      # n örnek uzunluğa dikişsiz sarar
    k=int(np.ceil((n+4800)/len(x)));y=np.tile(x,k)[:n+4800];w=np.sqrt(np.linspace(0,1,4800));y[:4800]=y[:4800]*w+y[n:n+4800]*w[::-1];return y[:n]
def motor(vur,egri,yuk,sn=5.5,kalin=1.):      # vur: istenen ateşleme Hz. İki komşu kayıt harmanı: tek kaydın tekrarı duyulmaz
    s=sorted(KAY,key=lambda k:abs(np.log(VUR[k]*kalin/vur)));n=int(sn*SR);x=0
    for j,(k,g) in enumerate(((s[0],1.),(s[1],.55))): y=hiz(KAY[k],vur/VUR[k]*(1. if j==0 else 1.004));y=np.roll(y,int(.37*len(y))*j);x=x+g*dongu_kat(y/y.std(),n)
    x=suz(x,lambda q:dB(q,egri));x/=x.std()
    return np.tanh(x*(.55+.65*yuk))/np.tanh(.55+.65*yuk)*1. if yuk else x      # yük: egzoz hafif doyar
def yaz(yol,x,db): x=x/x.std()*10**(db/20);t=np.abs(x).max();x=x*min(1,.80/t);wavfile.write(yol+'.wav',SR,np.int16(x*32767));print(os.path.basename(yol),round(len(x)/SR,2),round(20*np.log10(x.std()),1))
KAM=[(25,-14),(45,-2),(80,0),(160,0),(400,-3),(900,-5),(2000,-9),(4500,-17),(9000,-28),(20000,-46)]      # kamyonet: benzinli altı
TIR=[(18,-10),(35,3),(70,4),(130,2),(300,-2),(700,-4),(1500,-6),(3000,-9),(6000,-17),(12000,-32),(20000,-46)]      # çekici: büyük dizel; alt kalın, üstte tıkırtı
for i,(d,y,g) in enumerate(((580,.15,-20),(1200,.35,-18.5),(2100,.6,-17.5),(3300,.85,-17))): yaz(MP+'Motor_%d'%i,motor(d/20.,KAM,y),g)
def dizel(d,y):
    f=d/20.;x=motor(f,TIR,y,6.,1.);n=len(x);k=int(round(f*n/SR));ph=(np.arange(n)*k/n)%1.;vg=np.interp(np.arange(n)*k/n%6,np.arange(7),[1.,.72,.95,.66,1.05,.78,1.])      # altı silindir, eşit olmayan
    z=suz(KAY[9][np.arange(n)%len(KAY[9])]*0+r.standard_normal(n),lambda q:np.exp(-(np.log2(q/2600)/1.1)**2));z/=z.std();vur=np.exp(-ph/.10)*vg;x=x+z*vur*(.34-.16*(d>1200)-.06*(d>1700));return x*(1+.10*(vg-.85))
for i,(d,y,g) in enumerate(((560,.2,-19),(1000,.45,-17.5),(1500,.7,-16.8),(2050,.9,-16.3))): yaz(CK+'Motor_%d'%i,dizel(d,y),g)
# marş, durma, boğulma: aynı kaydın hızı değişir
def suru(hz,egri,mot=1):
    x=KAY[mot]/KAY[mot].std();ph=np.cumsum(hz/VUR[mot])%len(x);return suz(np.interp(ph,np.arange(len(x)+1),np.r_[x,x[:1]]),lambda q:dB(q,egri))
def el(L,P,S): return np.interp(np.arange(int(L*SR))/SR,P,S)
def mars(yol,egri,cevir,bos,tepe,tm,L):
    n=int(L*SR);t=np.arange(n)/SR;hz=np.where(t<tm,cevir*(1+.16*np.sin(2*np.pi*cevir*t/1.)),np.interp(t,[tm,tm+.12,tm+.42,tm+1.3,L],[cevir*1.5,bos*1.5,tepe,bos*1.06,bos]));x=suru(hz,egri);x/=x.std()
    g=np.where(t<tm,.30+.30*np.maximum(np.sin(2*np.pi*cevir*t),0),np.interp(t,[tm,tm+.10,tm+.4,L],[.6,1.25,1.15,.75]));dis=suru(np.full(n,118.)*(1-.10*np.maximum(np.sin(2*np.pi*cevir*t),0)),[(100,-40),(500,-12),(1100,0),(3200,-2),(7000,-16),(20000,-50)],9);dis/=dis.std()
    x=x*g+dis*.42*np.where(t<tm+.06,1-np.exp(-t/.03),np.exp(-(t-tm-.06)/.05));k=int(.5*SR);x[-k:]*=np.cos(np.linspace(0,np.pi/2,k));yaz(yol,x,-18)
mars(MP+'Mars',KAM,8.5,29,62,.95,2.4);mars(CK+'Mars',TIR,6.2,28,48,1.7,3.4)
for yol,egri,bos,L in((MP,KAM,29,1.7),(CK,TIR,28,2.4)):
    t=np.arange(int(L*SR))/SR;x=suru(np.maximum(bos*(1-t/(L*.72)),2.5),egri);x/=x[:SR//3].std();x*=np.clip(1.1-t/(L*.72),0,1)**.8;yaz(yol+'Dur',x[:int(L*.8*SR)],-24)
    t=np.arange(int(1.3*SR))/SR;x=suru(np.maximum(bos*.9*(1-t/.7)*(1+.35*np.sin(2*np.pi*5.5*t)),2.5),egri);x/=x[:SR//4].std();x*=np.clip(1.15-t/.72,0,1)*(1+.5*np.sin(2*np.pi*5.5*t));yaz(yol+'Bogul',x[:int(.95*SR)],-19)
# dişli kutusu ve fan: ton yok, kaydın orta bandı ve süzülmüş hava
def hava(L,f): n=int(L*SR);x=suz(r.standard_normal(n),f);return x/x.std()
x=suz(dongu_kat(hiz(KAY[9],1.6),4*SR),lambda q:dB(q,[(100,-50),(350,-14),(700,0),(1500,-3),(3000,-16),(9000,-50)]));yaz(MP+'Disli',x/x.std()+.35*hava(4,lambda q:np.exp(-(np.log2(q/900)/.9)**2)),-24)
t=np.arange(3*SR)/SR;x=hava(3,lambda q:(q/(q+80))/(1+(q/520)**2)**.8);yaz(CK+'FanHava',x*(1+.30*np.sin(2*np.pi*24*t)+.10*np.sin(2*np.pi*4*t)),-22);x=hava(3,lambda q:(q/(q+120))/(1+(q/800)**2)**.8);yaz(CK+'Isitici',x*(1+.05*np.sin(2*np.pi*3*t)),-24)
# düşük hava zili: gerçek elektrik vızıltısı
x=oku('oddelectricityseamless');i=int(np.argmin([np.std([x[a:a+4800].std() for a in range(b,b+SR,4800)]) for b in range(0,len(x)-SR-4800,9600)]))*9600;y=dongu_kat(x[i:i+SR+4800],SR);yaz(CK+'Zil',suz(y,lambda q:dB(q,[(80,-30),(250,-6),(700,0),(2500,-2),(6000,-14),(20000,-40)])),-18)
# öteki araçlar: devirler A9Car.cpp MotorAt ile aynı
AT=((700,1300,2200,3400),(600,1150,2000,3000),(600,1000,1500,2100),(620,1250,2100,3200),(650,1100,1650,2200),(850,1700,2900,4500));SIL=(6,8,6,6,6,4);GOV=[(30,-10),(60,0),(130,0),(350,-6),(900,-10),(2200,-16),(5000,-28),(20000,-55)]
for m in range(6):
    for i,d in enumerate(AT[m]):
        f=d/60.*SIL[m]/2
        for b,y in(('B',0.),('Y',.7)): yaz(FL+'SW_FL_M%d_%d_%s'%(m,i,b),motor(min(f,190.),TIR if m in(2,4) else GOV if not y else KAM,y,4.),(-27,-25.5,-24,-23)[i]+(3.2 if y else 0))
# MAY (motor 6; sahip 28 Aralık 02:50: "MAY sesi de 8 bit"): aynı gerçek kayıttan, çekiciden daha yavaş ve tok. Eski ses dosyaları durur; bunlar ayrı addadır.
MAYE=[(16,-8),(30,4),(60,5),(110,3),(240,-1),(600,-5),(1300,-7),(2600,-11),(5200,-20),(10000,-34),(20000,-48)]
TIR_,TIR=TIR,MAYE
for i,(d,y,g) in enumerate(((550,.2,-19.5),(1050,.45,-18),(1650,.7,-17),(2300,.9,-16.5))):
    for b,k in(('B',.25),('Y',1.)): yaz(FL+'SW_FL_M6_%d_%s'%(i,b),dizel(d*.94,y*k),g-(3. if b=='B' else 0))
mars(FL+'SW_FL_M6_Mars',MAYE,5.4,26,42,2.0,3.8)
t=np.arange(int(2.6*SR))/SR;x=suru(np.maximum(26*(1-t/1.9),2.5),MAYE);x/=x[:SR//3].std();x*=np.clip(1.1-t/1.9,0,1)**.8;yaz(FL+'SW_FL_M6_Dur',x[:int(2.1*SR)],-23.5);TIR=TIR_
