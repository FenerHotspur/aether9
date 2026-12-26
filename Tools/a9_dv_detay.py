# Yakın ayrıntı dokusu: üssün bütün dış yüzeylerine iki metreden yakında binen tane. R beton (gözenek, ince çakıl, kılcal çatlak), G boyalı sac (ince çizik, toz, boya pürüzü).
# -> Paket/Dis/T_DV_Detay.png, 1024, dikişsiz, ortalaması 128 (çarpan: değer*2). 1,28 m'de bir tekrar eder; tekrar uzakta zaten görünmez.   python3 Tools/a9_dv_detay.py
import cv2,numpy as np
N=1024;rg=np.random.default_rng(3)
def gur(s): f=np.fft.fftfreq(N);g=np.exp(-2*np.pi**2*s*s*(f[:,None]**2+f[None]**2));a=np.fft.ifft2(np.fft.fft2(rg.normal(0,1,(N,N)))*g).real;return (a/a.std()).astype('f')
goz=np.clip(gur(1.6)-2.0,0,1.2);cak=gur(3.2);r=1+.075*gur(.75)+.060*cak+.045*gur(11)+.05*np.sign(gur(2.2))*np.clip(np.abs(gur(2.2))-1.1,0,1)-.42*goz+.20*np.roll(np.roll(goz,2,0),1,1)      # gözeneğin alt kenarı ışık alır
ct=np.zeros((N,N),'f')
for _ in range(5):
    x,y=rg.uniform(0,N,2);a=rg.uniform(0,6.28);P=[]
    for _ in range(int(rg.integers(60,150))): a+=rg.normal(0,.22);x+=4*np.cos(a);y+=4*np.sin(a);P.append((x,y))
    for dx in(-N,0,N):
        for dy in(-N,0,N): cv2.polylines(ct,[np.int32((np.array(P)+(dx,dy))*8)],False,1.,1,cv2.LINE_AA,3)
r-=.22*ct;r+=.07*np.roll(ct,2,0)
g=1+.030*gur(1.1)+.030*gur(7)-.10*np.clip(gur(1.8)-2.3,0,1.5);ciz=np.zeros((N,N),'f')
for _ in range(170): x,y=rg.uniform(0,N,2);a=rg.normal(0,.5)+(rg.random()<.3)*1.57;L=rg.uniform(10,120);[cv2.line(ciz,(int((x+i)*8),int((y+j)*8)),(int((x+i+L*np.cos(a))*8),int((y+j+L*np.sin(a))*8)),float(rg.uniform(.2,1)),1,cv2.LINE_AA,3) for i in(-N,0,N) for j in(-N,0,N)]
g+=.075*ciz
f=lambda q:np.clip((q-q.mean())*128+128,0,255).astype('uint8');print('sapma',r.std(),g.std())
cv2.imwrite('/home/claude/aether9/Kaynak_Varliklar/Paket/Dis/T_DV_Detay.png',np.dstack([np.full((N,N),128,'uint8'),f(g),f(r)]))
