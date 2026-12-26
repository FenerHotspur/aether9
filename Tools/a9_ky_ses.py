# Oksi-asetilen kaynağın sesleri: çakmak, sarı alev (yumuşak, dalgalı), mavi alev (gergin tıslama), sönüş patlaması, metal cızırtısı (sentez).  python3 Tools/a9_ky_ses.py
import os,sys,numpy as np
B=os.path.dirname(os.path.abspath(__file__));sys.argv=['x',os.path.join(B,'..','Kaynak_Varliklar','08_Ses','Expedition')]
exec(open(os.path.join(B,'a9_ex_ses.py'),encoding='utf-8').read().split("t = z(14)")[0]);r=np.random.default_rng(2612)
def dongu(sn,egri,mod):                                                        # tam tur kapanan gürültü: biçimi frekansta verilir
    n=int(sn*SR);F=np.fft.rfftfreq(n,1/SR);x=np.fft.irfft(np.fft.rfft(r.standard_normal(n))*egri(np.maximum(F,1)),n);x/=np.std(x)
    m=np.fft.irfft(np.fft.rfft(r.standard_normal(n))*(F<mod),n);m/=np.std(m);return x*(1+.32*np.clip(m,-2,2))
tepe=lambda F,f0,w:np.exp(-(np.log(F/f0)/w)**2)
yaz('SW_KY_Sari',dongu(5,lambda F:tepe(F,170,.8)+.35*tepe(F,900,.9)+.06*tepe(F,4200,.6),9)*.2,-16)
yaz('SW_KY_Mavi',dongu(5,lambda F:.35*tepe(F,240,.6)+.7*tepe(F,1900,.7)+1.*tepe(F,5200,.55),28)*.2,-14)
t=z(.75);x=np.zeros_like(t)
for k in(.02,.028,.041,.055): x+=(t>=k)*f_(r.standard_normal(len(t)),'band',[2600,9000])*np.exp(-np.maximum(t-k,0)/.012)*.5      # çakmak taşı sürtünür
u=np.maximum(t-.16,0);x+=(t>=.16)*(np.sin(2*np.pi*(70+60*np.exp(-u/.05))*u)*np.exp(-u/.10)*1.1+f_(r.standard_normal(len(t)),'band',[120,1600])*np.exp(-u/.16)*.7);yaz('SW_KY_Yak',np.tanh(x),-7)
t=z(.5);u=np.maximum(t-.03,0);x=(t>=.03)*(np.sin(2*np.pi*(150+320*np.exp(-u/.02))*u)*np.exp(-u/.035)+f_(r.standard_normal(len(t)),'band',[400,7000])*np.exp(-u/.018)*1.1);yaz('SW_KY_Son',np.tanh(x*1.4),-6)
n=int(4*SR);x=np.zeros(n)
for k in range(260):
    i=r.integers(0,n);d=int(.02*SR);b=r.standard_normal(d)*np.exp(-np.arange(d)/SR/r.uniform(.0008,.004))*r.uniform(.1,1)**2
    x[(i+np.arange(d))%n]+=b
F=np.fft.rfftfreq(n,1/SR);yaz('SW_KY_Cizirti',np.fft.irfft(np.fft.rfft(x)*tepe(np.maximum(F,1),4600,.9),n),-9)
