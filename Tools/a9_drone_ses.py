# Drone sesleri, sıfırdan üretilir (dış ses dosyası yok): pervane (Mars), gövdeden gelen itici tıslaması (Ay). python3 Tools/a9_drone_ses.py
import numpy as np,os,wave
O=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/Mars/Ses/';F=32000;n=F*3;t=np.arange(n)/F;rg=np.random.default_rng(3)
def bant(a,b,egim=0.): f=np.fft.rfftfreq(n,1/F);X=np.fft.rfft(rg.normal(0,1,n));X*=((f>a)&(f<b))*np.maximum(f,20.)**egim;y=np.fft.irfft(X,n);return y/np.abs(y).max()      # tam dönem: döngü dikişsiz
def yaz(ad,x): x=x/np.abs(x).max()*.8;w=wave.open(O+ad+'.wav','wb');w.setparams((1,2,F,0,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes());w.close()
k=lambda f:round(f*3)/3;b1,b2=k(84.),k(82.67);p=sum(np.sin(2*np.pi*b1*h*t+h)/h**1.15+np.sin(2*np.pi*b2*h*t+2.1*h)/h**1.15 for h in range(1,9))
yaz('SW_DR_Pervane',p*.5+bant(300,2600,-.6)*(1+.5*np.sin(2*np.pi*b1*t))*.5+.10*np.sin(2*np.pi*k(1310)*t))
yaz('SW_DR_Itici',bant(40,520,-.7)+.25*bant(520,1500,-1.)+.12*np.sin(2*np.pi*k(61)*t))
