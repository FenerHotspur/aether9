# SON YAYIN (Documentation/SON_YAYIN.md): 8 Kasım 1968 akşamının Ay'ı (NASA LROC rengi ve LOLA eğimi; güneş, libration ve evre ephem ile hesaplandı) + açılışın sesleri.
#   python3 Tools/a9_op_uret.py <T_A9_Ay_Albedo.jpg> <T_A9_Ay_Normal.png>     -> Yuzey/T_OP_Ay.png, 08_Ses/Expedition/SW_OP_*.wav
import cv2,numpy as np,math,sys
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
R='/home/claude/aether9/Kaynak_Varliklar/'
if len(sys.argv)>1:
    a=cv2.resize(cv2.imread(sys.argv[1]),(4096,2048),interpolation=cv2.INTER_AREA);nr=cv2.resize(cv2.imread(sys.argv[2]),(4096,2048),interpolation=cv2.INTER_AREA).astype('f')/127.5-1
    H,W=a.shape[:2];N=1024;g=((np.arange(N)+.5)/N*2-1)*1.02;X,Yy=np.meshgrid(g,-g);r=np.hypot(X,Yy);Z=np.sqrt(np.clip(1-r*r,0,1));la0,lo0=math.radians(-6.6),math.radians(-2.0)
    y=Yy*math.cos(la0)+Z*math.sin(la0);z=Z*math.cos(la0)-Yy*math.sin(la0);lat=np.arcsin(np.clip(y,-1,1));lon=lo0+np.arctan2(X,z);u=((lon/math.pi/2+.5)%1*W).astype('f');v=((.5-lat/math.pi)*H).astype('f')
    t=cv2.remap(a,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype('f');q=cv2.remap(nr,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);nx,ny=q[...,2],q[...,1]
    n=np.stack([np.cos(lat)*np.sin(lon),np.sin(lat),np.cos(lat)*np.cos(lon)],-1);dg=np.stack([np.cos(lon),0*lon,-np.sin(lon)],-1);kz=np.stack([-np.sin(lat)*np.sin(lon),np.cos(lat),-np.sin(lat)*np.cos(lon)],-1);n=n+.9*nx[...,None]*dg-.9*ny[...,None]*kz;n/=np.linalg.norm(n,axis=-1,keepdims=True)
    s=math.radians(-44);mu=n@np.array([math.sin(s),0,math.cos(s)]);mv=np.clip(Z,.02,1);ls=np.clip(mu,0,1)/(np.clip(mu,0,1)+mv)*2      # Lommel-Seeliger: dolunaya yakın Ay'ın kenarı kararmaz
    o=np.clip((t/t[r<.9].mean())**1.35*.60*ls[...,None]**.8,0,1);al=np.clip((1-r)*N/2/1.2,0,1);cv2.imwrite(R+'Yuzey/T_OP_Ay.png',(np.dstack([o,al])*255).astype('uint8'))
SR=44100;S=R+'08_Ses/Expedition/';rg=np.random.default_rng(1958)
def yaz(ad,x,k=.8): x=x/np.abs(x).max()*k;wavfile.write(S+ad+'.wav',SR,(x*32767).astype('int16'));print(ad,'%.1f sn'%(len(x)/SR))
bp=lambda x,a,b,n=2:sosfilt(butter(n,[a,b],'bandpass',fs=SR,output='sos'),x);lp=lambda x,a:sosfilt(butter(2,a,'lowpass',fs=SR,output='sos'),x)
# UĞULTU: T, O, M; birim 0,9 sn (nokta 1, çizgi 3). Alıcının vuru sesi: 118 Hz ve harmonikleri, çok yavaş solma (iyonküre), telin kendi zırıltısı
U=.9;d=[1]*3+[0]*3+[1]*3+[0]+[1]*3+[0]+[1]*3+[0]*3+[1]*3+[0]+[1]*3+[0]*9;n=int(U*SR);e=np.repeat(np.float64(d),n);k=np.hanning(int(.30*SR));e=np.convolve(e,k/k.sum(),'same');t=np.arange(len(e))/SR
f=118+.35*np.sin(t*.7);ph=2*np.pi*np.cumsum(f)/SR;x=np.sin(ph)+.42*np.sin(2*ph+.4)+.20*np.sin(3*ph)+.10*np.sin(5*ph)+.05*np.sin(8*ph+1);x*=(1+.10*np.sin(2*np.pi*.31*t))*(1+.05*lp(rg.standard_normal(len(t)),6)*20);yaz('SW_OP_Ugultu',e*x,.7)
# ZİL: 1960'ların masa telefonu: iki çan, saniyede 20 vuruş; 2 sn çalar 4 sn susar
t=np.arange(int(6*SR))/SR;x=np.zeros(len(t))
for i in range(40):
    b=int(i*.05*SR);w=np.arange(int(.9*SR))/SR;F=(1180,2960,4710) if i%2 else (1430,3520,5480);c=sum(a_*np.sin(2*np.pi*fr*w+i)*np.exp(-w*dk) for fr,a_,dk in zip(F,(1,.5,.28),(7,11,17)));m=min(len(c),len(x)-b);x[b:b+m]+=c[:m]
yaz('SW_OP_Zil',x*np.where(t<2.0,1,np.exp(-(t-2.0)*9)),.7)
# KAHVE: sürahiden fincana; perde dolarken incelir
t=np.arange(int(4.2*SR))/SR;w=rg.standard_normal(len(t));x=np.zeros(len(t));ad=int(.05*SR)
for i in range(0,len(t)-ad,ad//2): fr=620+780*(i/len(t))**1.3;seg=sosfilt(butter(2,[fr*.75,fr*1.3],'bandpass',fs=SR,output='sos'),w[i:i+ad])*np.hanning(ad);x[i:i+ad]+=seg*(1+.5*rg.random())
for _ in range(150): b=int(rg.uniform(.2,3.6)*SR);L=int(.03*SR);w_=np.arange(L)/SR;fr=rg.uniform(700,1900);x[b:b+L]+=.5*rg.random()*np.sin(2*np.pi*(fr*w_+fr*4*w_**2))*np.exp(-w_*120)
x*=np.clip(t/.25,0,1)*np.clip((3.9-t)/.35,0,1);b=int(4.0*SR);w_=np.arange(len(t)-b)/SR;x[b:]+=1.2*np.sin(2*np.pi*2350*w_)*np.exp(-w_*60);yaz('SW_OP_Kahve',x,.55)
# RADYOYA VURUŞ: ahşap kasa, içinde yay ve lamba tıngırtısı
t=np.arange(int(1.4*SR))/SR;x=1.6*np.sin(2*np.pi*142*t)*np.exp(-t*26)+np.sin(2*np.pi*327*t)*np.exp(-t*34)+lp(rg.standard_normal(len(t)),1800)*np.exp(-t*90)*2+.10*sum(np.sin(2*np.pi*fr*t+fr)*np.exp(-t*4.5) for fr in(1210,1890,2630))*(1+.6*np.sin(2*np.pi*23*t));yaz('SW_OP_Vur',x,.75)
# ÇANAĞIN KOLU: dökme çark, dişli tıkırtısı, uzun mil iniltisi (döngü, 6 sn)
L=6*SR;t=np.arange(L)/SR;x=np.zeros(L)
for i in range(48): b=int(i*.125*SR);w_=np.arange(int(.10*SR))/SR;c=(np.sin(2*np.pi*(520+60*rg.random())*w_)*np.exp(-w_*55)+.5*rg.standard_normal(len(w_))*np.exp(-w_*160))*(.6+.4*rg.random());m=np.arange(b,b+len(c))%L;x[m]+=c
gr=bp(np.concatenate([w0:=rg.standard_normal(L),w0]),160,420)[L:];x+=gr*1.1*(1+.5*np.sin(2*np.pi*t/1.5));yaz('SW_OP_Kol',x,.6)
