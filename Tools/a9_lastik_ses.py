"""Asfaltta lastik sesi (sahip, 28 Aralık 2026 13:49: "o cızırtı ... gerçekçi değil"). Eskisi tek bir renkli gürültüydü, hızla perdesi kaydırılıyordu ve 620 Hz'te tepesi vardı: radyo hışırtısı gibi duyuluyordu.
Yeni yol, sesin doğduğu iki yer ayrıdır: GÖVDE (yolun dokusu -> lastik -> yay -> sac; kabinde duyulan alçak uğultu, lastiğin hava boşluğu 200 Hz dolayı) ve HAVA (sırt desenindeki blokların yere vuruşu ve havanın sıkışması; cam açılınca duyulur).
Üç hız için ayrı ayrı hesaplanır (30, 60, 90 km/s), perde kaydırılmaz. Yaklaşık yöntem: Sandberg & Ejsmont'un tarif ettiği kaynak ayrımı; sayılar KABUL, gerçek kayıt değildir.   python3 Tools/a9_lastik_ses.py"""
import os,numpy as np
from scipy.io import wavfile
O=os.path.dirname(os.path.abspath(__file__))+'/../Kaynak_Varliklar/Florida/Kamyonet/ses/SW_MP_';SR=48000;L=9.;N=int(L*SR);q=np.maximum(np.fft.rfftfreq(N,1/SR),.05);r=np.random.default_rng(1349)
def gur(f): X=(r.standard_normal(len(q))+1j*r.standard_normal(len(q)))*f(q);X[0]=0;x=np.fft.irfft(X,N);return x/x.std()
def yavas(a,b): return gur(lambda f:((f>a)&(f<b))/np.sqrt(f))      # yolun kendisi değişir: yama, tekerlek izi, eğim. Düzenli dalga değil.
tep=lambda f,f0,w: np.exp(-(np.log2(f/f0)/w)**2)
for i,V in enumerate((30/3.6,60/3.6,90/3.6)):
    # yolun dokusu: uzaysal güç dalga boyu büyüdükçe artar; hız onu frekansa çevirir. 16 mm'lik taş V/.016 Hz'te
    ft=V/.016;doku=lambda f:1/(1+(f/ft)**1.6)
    g=gur(lambda f:doku(f)*(f/(f+28))**2*(tep(f,62,.9)*1.+tep(f,118,.5)*.55+tep(f,206,.16)*.34+tep(f,330,.6)*.10)/(1+(f/420)**4))
    # yamalar ve derzler: seyrek, yumuşak, iki dingil 2,9 m arayla
    v=np.zeros(N)
    for t in np.sort(r.uniform(0,L,int(L*V/26))):
        a=r.exponential(1.)
        for d,k in((0,1.),(2.9/V,.8)):
            n=int(.16*SR);e=np.arange(n)/SR;y=np.sin(2*np.pi*(74-60*e)*e)*np.exp(-e/.035)*(1-np.exp(-e/.004));v[(int((t+d)*SR)+np.arange(n))%N]+=a*k*y
    x=g*np.exp(.16*yavas(.15,1.6))+.9*v;x=np.tanh(x/x.std()*.30);x*=10**((-24+2.6*i)/20)/x.std();wavfile.write(O+'YolG_%d.wav'%i,SR,np.int16(np.clip(x,-.85,.85)*32767))
    # sırt deseni: 58 blok, aralıkları bilerek eşit değil (ötmesin diye), dört lastik birbirinden bağımsız
    h=np.zeros(N)
    for w in range(4):
        cev=2.24;al=1+.11*r.standard_normal(58);al/=al.mean();tur=L*V/cev;m=round(tur);faz=r.uniform(0,1);yer=(np.cumsum(al)/58+np.arange(m)[:,None]+faz).ravel()/m*N;b=np.tile(1+.35*r.standard_normal(58),m)*(1+.4*r.standard_normal(58*m))
        a=np.floor(yer).astype(int)%N;np.add.at(h,a,b)
    H=np.fft.rfft(h);f=q;blok=np.fft.irfft(H*tep(f,780,.75)/(1+(f/1500)**3),N);blok/=blok.std()
    x=gur(lambda f:tep(f,820,.95)*.9+tep(f,300,1.1)*.55)+.55*blok;x*=np.exp(.13*yavas(.2,2.5));x=np.tanh(x/x.std()*.28);x*=10**((-27+3*i)/20)/x.std();wavfile.write(O+'YolH_%d.wav'%i,SR,np.int16(np.clip(x,-.85,.85)*32767))
    print(round(V*3.6),'km/s yazıldı')
