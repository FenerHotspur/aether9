# Arşiv kâğıdı: oyun içi panoların zemini. Kendi üretimimiz (gürültü), fotoğraf değil. Çıktı: Kaynak_Varliklar/Arayuz/T_A9_Kagit.png
import numpy as np,cv2,os
rng=np.random.default_rng(1957);N=1024
def ben(s): # döşenebilir yumuşak gürültü
    f=np.fft.fft2(rng.normal(size=(N,N)));y=np.fft.fftfreq(N)[:,None];x=np.fft.fftfreq(N)[None];r=np.sqrt(x*x+y*y)
    a=np.real(np.fft.ifft2(f*np.exp(-(r*s)**2)));return (a-a.mean())/a.std()
def lif(ax): # yatay ve dikey lifler
    f=np.fft.fft2(rng.normal(size=(N,N)));y=np.fft.fftfreq(N)[:,None];x=np.fft.fftfreq(N)[None]
    a=np.real(np.fft.ifft2(f*np.exp(-((x*(26 if ax else 2.2))**2+(y*(2.2 if ax else 26))**2))));return (a-a.mean())/a.std()
g=0.0065*ben(260)+0.0045*ben(60)+0.004*ben(9)+0.0055*lif(1)+0.0045*lif(0)
c=np.array([0.898,0.862,0.780])[None,None]*(1+g[...,None])
s=ben(130);c-=np.clip(s-1.7,0,1)[...,None]*np.array([0.010,0.018,0.032])   # hafif sararma lekeleri
img=np.clip(c*255+rng.normal(0,0.9,(N,N,1)),0,255).astype(np.uint8)
for _ in range(90):                                                           # seyrek koyu lif parçaları
    p=rng.integers(20,N-20,2);a=rng.uniform(0,6.28);l=rng.uniform(3,9);q=(p+l*np.array([np.cos(a),np.sin(a)])).astype(int)
    o=img.copy();cv2.line(o,tuple(int(v) for v in p),tuple(int(v) for v in q),(150,132,104),1,cv2.LINE_AA);img=cv2.addWeighted(o,0.35,img,0.65,0)
os.makedirs('Kaynak_Varliklar/Arayuz',exist_ok=True);cv2.imwrite('Kaynak_Varliklar/Arayuz/T_A9_Kagit.png',img[...,::-1])
