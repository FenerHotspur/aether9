"""SİREN ODASI'NIN SESLERİ: gerçek CC0 kayıtlardan katman katman (Kayit_CC0), en az üç alış; cam kırığı hesapla; telefon ve telsiz sesleri yerel seslendirme (kurgu kişiler).  python3 Tools/a9_so_ses.py [konusma]
-> Kaynak_Varliklar/Florida/SirenOda/ses/SW_SO_*.wav   Sınav: python3 Tools/a9_ses_olc.py Kaynak_Varliklar/Florida/SirenOda/ses"""
import sys,os,numpy as np,soundfile as sf
from math import gcd
from scipy.signal import butter,sosfilt,resample_poly
SR=48000;B='/home/claude/aether9/Kaynak_Varliklar/';C=B+'08_Ses/Kayit_CC0/';O=B+'Florida/SirenOda/ses/';os.makedirs(O,exist_ok=True);rg=np.random.default_rng(12)
def al(f,perde=1.,sure=None,bas=0.):
    x,s=sf.read(C+f,always_2d=True);x=x.mean(1);s=int(s*perde);g=gcd(SR,s);x=resample_poly(x,SR//g,s//g);k=np.nonzero(np.abs(x)>.02*np.abs(x).max())[0];x=x[max(0,k[0]-60):];x=x[int(bas*SR):]
    if sure: n=min(len(x),int(sure*SR));x=x[:n].copy();m=min(n//3,int(.06*SR));x[-m:]*=np.linspace(1,0,m)
    return x/np.abs(x).max()
f_=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def kat(*L):      # (ses, güç, gecikme sn)
    n=max(int(t*SR)+len(x) for x,_,t in L);o=np.zeros(n)
    for x,g,t in L: i=int(t*SR);o[i:i+len(x)]+=g*x
    return o
def yaz(ad,x,tepe=.80):
    x=x/np.abs(resample_poly(x,4,1)).max()*tepe;n=int(.012*SR);x[-n:]*=np.linspace(1,0,n);sf.write(O+'SW_SO_%s.wav'%ad,x.astype('f4'),SR,subtype='PCM_16')
M=lambda k,i:'impactMetal_%s_%03d.ogg'%(k,i)
def cam(t):      # pencere camı: vuruş, sonra 40-60 parçanın kendi tizinde çınlayıp yere düşmesi
    n=int(1.5*SR);x=np.zeros(n);y=rg.normal(0,1,int(.05*SR))*np.exp(-np.arange(int(.05*SR))/(.006*SR));x[:len(y)]+=1.2*f_(y,900,14000)
    for i in range(58):
        s=0 if i<12 else rg.exponential(.22)+.05;f=rg.uniform(2300,9800);d=rg.uniform(.012,.075);k=int(s*SR);m=min(n-k,int(.35*SR))
        if m<200: continue
        a=np.arange(m)/SR;w=sum(np.sin(2*np.pi*f*r*a+rg.uniform(0,6))*g*np.exp(-a/(d/r)) for r,g in((1,1),(1.52,.6),(2.31,.35)) if f*r<21000);x[k:k+m]+=w*rg.uniform(.10,.42)*np.exp(-s*1.6)
    return x
if 'konusma' not in sys.argv:
    for i in range(3):
        p=(1.,.94,1.07)[i]
        yaz('Dugme_%d'%(i+1),kat((al(M('light',i),1.25*p,.09),.8,0),(al('OGA/tools_04.ogg',1.3*p,.08),.5,.004),(al(M('light',i+1),1.5*p,.07),.35,.085)),.6)
        yaz('Secici_%d'%(i+1),kat((al('OGA/gear0%d.flac'%(1+i),1.25*p,.13),.7,0),(al(M('light',i+2),1.6*p,.06),.6,.012)),.6)
        yaz('Kontaktor_%d'%(i+1),kat((al(M('medium',i),.72*p,.22),.9,0),(al('OGA/metal_hit_01.ogg',.8*p,.20),.6,.003),(al(M('light',i),1.1*p,.08),.35,.055)),.8)
        yaz('Bicak_Kapa_%d'%(i+1),kat((al('OGA/metal_close_01.ogg',1.15*p,.35),.8,0),(al(M('medium',i+1),1.1*p,.20),.8,.035),(f_(rg.normal(0,1,int(.05*SR))*np.exp(-np.arange(int(.05*SR))/(.009*SR)),2500,15000),.30,.030)),.8)
        yaz('Bicak_Ac_%d'%(i+1),kat((al('OGA/metal_open_01.ogg',1.2*p,.32),.8,0),(al(M('light',i+1),.9*p,.14),.7,.02),(f_(rg.normal(0,1,int(.09*SR))*np.exp(-np.arange(int(.09*SR))/(.020*SR)),1800,15000),.35,.012)),.8)
        yaz('Kucuk_%d'%(i+1),al(M('light',i),1.9*p,.07),.45)
        yaz('Cekmece_Ac_%d'%(i+1),kat((al('OGA/metal_sheet_0%d.ogg'%(1+i),.9*p,.42),.35,.03),(al('OGA/gear0%d.flac'%(4+i),.9,.35),.5,.02),(al(M('light',i),.8*p,.12),.5,0)),.6)
        yaz('Cekmece_Kapa_%d'%(i+1),kat((al('OGA/gear0%d.flac'%(4+i),1.,.20),.4,0),(al(M('medium',i),.8*p,.25),.9,.16),(al('OGA/metal_sheet_0%d.ogg'%(4+i),.8*p,.30),.35,.16)),.75)
        yaz('Dolap_Ac_%d'%(i+1),kat((al('OGA/lock_open_01.ogg',1.*p,.30),.7,0),(al('OGA/metal_open_01.ogg',.85*p,.55),.7,.16)),.7)
        yaz('Dolap_Kapa_%d'%(i+1),kat((al('OGA/metal_close_01.ogg',.8*p,.60),.8,0),(al(M('medium',i+2),.65*p,.30),.7,.02),(al(M('light',i),1.1,.09),.3,.17)),.8)
        yaz('Krank_%d'%(i+1),kat((al('OGA/gear%02d.flac'%(8+i),1.*p,.55),.7,0),(al('OGA/gear%02d.flac'%(10+i%3),1.1*p,.40),.5,.28)),.55)
        yaz('Tik_%d'%(i+1),al(M('light',i),2.4*p,.035),.4);yaz('Cam_%d'%(i+1),kat((cam(i),1.,.05),(al(M('light',i),.9*p,.12),.35,0)),.85)
from kokoro_onnx import Kokoro
import re
K=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');v=K.get_voice_style
KIM=dict(Hale=(v('af_kore')*.55+v('af_sarah')*.45,.92),Nobet=(v('am_michael')*.6+v('am_eric')*.4,.95),Kule=(v('am_fenrir')*.7+v('am_onyx')*.3,1.02))
S=dict(Tel1=('Nobet',"Duty desk. Go ahead. ... Is this about the noise? It is always about the noise."),
 Tel2=('Nobet',"Duty desk. Ruth? ... No. Ruth is at the diner. She said if someone picks up, tell them to water the plant."),
 Tel3=('Nobet',"Duty desk. This line is for real emergencies. And, on Thursdays, for pie."),
 Tel4=('Nobet',"Duty desk. ... You know you can just hang up. ... I do not mind. It is quiet here too."),
 Tel_Siren=('Nobet',"Duty desk. Yes. We can hear it. Everybody can hear it. Is it Monday?"),
 Telsiz1=('Kule',"Pad nine, tower. Wind is east, eleven knots. The birds are standing still again. They know something."),
 Telsiz2=('Kule',"Gate, this is tower. One man, walking. Looks lost. Looks happy about it. Let him in."),
 Telsiz3=('Hale',"Siren one, this is Hale. If you are touching my cabinet, put the cover back down when you are done."),
 Telsiz4=('Kule',"All stations, tower. Lights stay on tonight. Somebody up there is trying to find home."))
def soyle(kim,m):
    st,h=KIM[kim];o=[]
    for c in re.split(r'(?<=[.!?])\s+',m):
        if c=='...': o.append(np.zeros(int(24000*.8)));continue
        s,q=K.create(c,voice=st,speed=h,lang='en-us');e=np.where(np.abs(s)>.008)[0];o+=[s[max(e[0]-200,0):e[-1]+1500],np.zeros(int(q*.28))]
    return resample_poly(np.concatenate(o),2,1)
for ad,(kim,m) in S.items():
    x=soyle(kim,m);tel=ad[:4]=='Tel_' or not ad.startswith('Telsiz');x=x/np.sqrt((x[np.abs(x)>.01]**2).mean())*.16
    for _ in range(2): x=sosfilt(butter(3,[330,3300] if tel else [420,2900],'band',fs=SR,output='sos'),x)      # karbon mikrofon / telsiz bandı
    x=np.tanh(x*(2.2 if tel else 3.4))*.32;n=len(x);h=f_(rg.normal(0,1,n+SR//2),400,3200);h/=h.std()
    if tel: bs=al('OGA/tools_04.ogg',1.1,.08);o=np.zeros(n+SR//2);o[SR//5:SR//5+n]=x[:len(o)-SR//5];o+=h[:len(o)]*.0035;o[:len(bs)]+=.12*bs
    else:      # basınca açılan taşıyıcı, bırakınca kuyruk
        o=np.zeros(n+SR//2);o[SR//6:SR//6+n]=x[:len(o)-SR//6];z=np.full(len(o),.010);z[:int(.05*SR)]=.07;z[-int(.22*SR):-int(.05*SR)]=.09;z[-int(.05*SR):]=0;o+=h[:len(o)]*z
    yaz(ad,o,.72)
print(len(os.listdir(O)),'dosya')
