"""SILO-4'ün beton duvarı ve zemini, sahibin resimlerinden (Paketler_2612/yuzey/asil/09_kalip_beton, 06_garaj_zemin; ev/asil/20_beton) -> Paket/Silo/T_SL_{Beton,Zemin}{,_N}.png
Karo 8 x 8 m. A kanalı pürüz. a9_sl_silo.py dokuları yeniden yazarsa bu betik ardından çalışır.  python3 Tools/a9_sl_yuzey.py"""
import cv2,numpy as np
K='/home/claude/aether9/Kaynak_Varliklar/';P=K+'Paketler_2612/';O=K+'Paket/Silo/';N=2048;r=np.random.default_rng(4)
def g(s,n=N):
    k=max(1,int(s/6));m=n//k;a=cv2.GaussianBlur(np.tile(r.normal(0,1,(m,m)).astype('f'),(3,3)),(0,0),s/k)[m:2*m,m:2*m];a=cv2.resize(a,(n,n),interpolation=cv2.INTER_CUBIC);return (a-a.mean())/a.std()
def norm(h,k):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;l=np.sqrt(gx*gx+gy*gy+1);return np.dstack([np.full(h.shape,255.),(-gy/l*.5+.5)*255,(-gx/l*.5+.5)*255])      # BGR: R x, G y (UE: yeşil aşağı)
def yaz(ad,I,pur,h,k):
    cv2.imwrite(O+'T_SL_%s.png'%ad,np.dstack([np.clip(I,0,255),np.clip(pur*255,0,255)]).astype('uint8'));n=norm(h.astype('f'),k);n[...,1]=255-n[...,1];cv2.imwrite(O+'T_SL_%s_N.png'%ad,cv2.resize(n,(1024,1024),interpolation=cv2.INTER_AREA).astype('uint8'))
# ---- duvar: iki döküm katı, her biri 4 m; panel derzleri resmin kendi derzleri
I=cv2.imread(P+'yuzey/asil/09_kalip_beton.jpg').astype('f');f=I.shape[1]/700.;al=lambda x0,y0,x1,y1:I[int(y0*f):int(y1*f),int(x0*f):int(x1*f)]
I[int(138*f):int(162*f),int(176*f):int(346*f)]=I[int(138*f):int(138*f)+int(162*f)-int(138*f),int(526*f):int(526*f)+int(346*f)-int(176*f)]            # yazı yerine komşu panelin aynı yeri
A=[cv2.resize(al(0,82,350,303),(N,N//2),interpolation=cv2.INTER_CUBIC),cv2.resize(al(350,82,700,303)[:,:],(N,N//2),interpolation=cv2.INTER_CUBIC)];A[1]=np.roll(A[1],N//4,1);D=np.vstack(A)
def kapat(D,b,ek):      # karo kenarı: b piksel boyunca karşı kenara geçiş
    n=D.shape[ek];w=np.linspace(.5,0,b,dtype='f');w=w[:,None,None] if ek==0 else w[None,:,None];E=D.copy()
    s=lambda a,c:(slice(a,c),) if ek==0 else (slice(None),slice(a,c));ba=D[s(0,b)];so=np.flip(D[s(n-b,n)],ek);E[s(0,b)]=ba*(1-w)+so*w;E[s(n-b,n)]=np.flip(so*(1-w)+ba*w,ek);return E
D=kapat(D,24,1);al_=cv2.GaussianBlur(np.tile(D,(3,3,1))[N-400:2*N+400,N-400:2*N+400],(0,0),150)[400:-400,400:-400];D=D-(al_-al_.mean((0,1)))*.55                                      # büyük leke yumuşar: tekrar göze batmasın
L=D.mean(2);D=D*(118/L.mean())*np.float32((.97,1.,1.03));D*=(1+.05*g(300)+.02*g(1.2))[...,None];L=D.mean(2);h=L-cv2.GaussianBlur(L,(0,0),22);yaz('Beton',D,.80-.0012*h+.03*g(40),cv2.GaussianBlur(h,(0,0),.8),.030)
# ---- zemin: resmin betonu, 4 m derz, yağ ve teker izi, su birikintisi
Z=cv2.imread(P+'ev/asil/20_beton.jpg').astype('f');Z=kapat(kapat(cv2.resize(Z,(N,N),interpolation=cv2.INTER_CUBIC),160,0),160,1);b=cv2.GaussianBlur(np.tile(Z,(3,3,1))[N-300:2*N+300,N-300:2*N+300],(0,0),110)[300:-300,300:-300];Z=Z-(b-b.mean((0,1)))*.35
Z*=(1+.035*g(1.0)+.05*g(5)+.07*g(60)+.08*g(260))[...,None]
G=cv2.imread(P+'yuzey/asil/06_garaj_zemin.jpg').astype('f');q=G.shape[1]/700.
def leke(x0,y0,x1,y1,cx,cy,w,don,gu=1.):
    p=G[int(y0*q):int(y1*q),int(x0*q):int(x1*q)];h_=int(w*p.shape[0]/p.shape[1]);p=cv2.resize(p,(w,h_),interpolation=cv2.INTER_AREA);p=np.rot90(p,don);o=p/np.maximum(np.percentile(cv2.GaussianBlur(p,(0,0),3),80,axis=(0,1)),1);h_,w_=o.shape[:2]
    yy,xx=np.mgrid[0:h_,0:w_];m=np.clip(1.25-np.hypot((xx-w_/2)/(w_/2),(yy-h_/2)/(h_/2))*1.25,0,1)**.7;o=1+(np.clip(o,.3,1.12)-1)*m[...,None]*gu;iy=(np.arange(h_)+cy-h_//2)%N;ix=(np.arange(w_)+cx-w_//2)%N;Z[np.ix_(iy,ix)]*=o
for a in((20,235,125,330,420,520,420,0),(325,25,420,95,1480,330,380,1),(480,125,600,235,1150,1330,620,0),(560,20,700,120,330,1560,600,1),(280,250,360,330,1720,1720,300,2),(480,60,560,115,900,820,300,0)): leke(*a)
dz=np.zeros((N,N),'f')                                                         # derzler: kesik, kenarı ufalanmış
for e in(0,1):
    for c in(N//4,3*N//4):
        x=(np.arange(N));k=c+3*np.interp(x,np.linspace(0,N,60),np.r_[r.normal(0,1,59),0]);gen=5+2.5*np.clip(np.interp(x,np.linspace(0,N,200),np.r_[r.normal(0,1,199),0]),-.6,2.6)
        d=np.abs(np.arange(N)[None,:]-k[:,None])-gen[:,None];m=np.clip(.5-d/2.5,0,1);dz=np.maximum(dz,m if e==0 else m.T)
kir=np.clip(cv2.GaussianBlur(dz,(0,0),16)*2.4,0,1);Z*=(1-.16*kir)[...,None];Z=Z*(1-dz[...,None])+np.float32((34,38,40))*dz[...,None]
s=g(170)+.35*g(45)+.03*g(9);su=np.clip((s-1.66)/.30,0,1);su=su*su*(3-2*su);nem=np.clip((s-1.30)/.55,0,1);Z*=(1-.30*nem)[...,None];Z*=(1-.18*su)[...,None];print('su payı %.3f'%su.mean())
L=Z.mean(2);Z=Z*(88/L.mean());L=Z.mean(2);h=(L-cv2.GaussianBlur(L,(0,0),14))*(1-np.clip((s-1.42)/.22,0,1))-26*dz*(1-su)      # suyun kıyısı düzdür: pürüz kıyıdan önce biter, yoksa lamba kıyıda beyaz çizgi çizer (sl6, 29 Aralık)
yaz('Zemin',Z,(lambda k_:(.74+.05*g(30)-.10*nem)*(1-k_)+.10*k_)(np.clip((su-.5)*9+.5,0,1)),cv2.GaussianBlur(h,(0,0),.9),.030)
cv2.imwrite('/tmp/x/sly.jpg',cv2.resize(np.hstack([cv2.imread(O+'T_SL_Beton.png')]*1+[np.tile(cv2.resize(cv2.imread(O+'T_SL_Zemin.png'),(1024,1024)),(2,2,1))]),(1600,800),interpolation=cv2.INTER_AREA))
