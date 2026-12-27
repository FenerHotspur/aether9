# ESKİ ŞEHİR, duvar ve metalin dokusu: atlaslardan kabartma ve pürüz (T_ES_<atlas>_KP: R,G eğim  B pürüz  A metal), her yerde kullanılan ince ayrıntı (T_ES_Ince: R,G sıva/boya grenisi eğimi  B pul pul dökülme  A dikey akıntı).
# Asıl atlaslar değişmez.   python3 Tools/a9_es_doku.py
import cv2,numpy as np
K='/home/claude/aether9/Kaynak_Varliklar/';C=K+'Florida/EskiSehir/Yuzey/';G=lambda i,s:cv2.GaussianBlur(i,(0,0),s)
def egim(h,g): x=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)*g;y=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)*g;n=1/np.sqrt(1+x*x+y*y);return -x*n,-y*n      # y: Unreal'ın yeşili aşağı bakar
for k in('Bina','Carsi','Kose','Evler','Kamu','Motel'):
    a=cv2.imread(K+'Paket/Kasaba/T_KB_%s.png'%k,-1).astype(np.float32);l=cv2.cvtColor(a[:,:,:3]/255.,cv2.COLOR_BGR2GRAY);al=a[:,:,3];cam=(al<52);me=((al>=52)&(al<200)).astype(np.float32)
    h=(l-G(l,14.))/(G(l,14.)+.12);h=np.clip(h,-.45,.35);h=h*.75+G(h,1.6)*.6;x,y=egim(h,np.where(cam,0.,np.where(me>0,1.1,1.5)).astype(np.float32))
    b,g,r=[a[:,:,i]/255. for i in range(3)];pas=np.clip((r-b*1.35-.04)*7,0,1)*me*(r<.72);pu=np.where(cam,.08,np.where(me>0,.46+.40*pas,.80+.14*np.clip(-h*3,-1,1)));mt=me*(1-pas)
    o=np.dstack([pu,.5+.5*y,.5+.5*x,mt]);cv2.imwrite(C+'T_ES_%s_KP.png'%k,np.uint8(np.clip(o*255+.5,0,255)));print(k,'metal %.2f pas %.2f'%(me.mean(),pas.mean()))
# ince ayrıntı: 1024, dikişsiz (Fourier'de süzülmüş gürültü)
N=1024;rg=np.random.default_rng(8);fy,fx=np.meshgrid(np.fft.fftfreq(N)*N,np.fft.fftfreq(N)*N,indexing='ij');f=np.hypot(fx,fy)+1e-6
def gur(us,a,b,ax=1.,ay=1.): q=np.hypot(fx*ax,fy*ay)+1e-6;w=q**-us*np.exp(-(q/b)**2)*(1-np.exp(-(q/a)**2));t=np.real(np.fft.ifft2(np.fft.fft2(rg.normal(0,1,(N,N)))*w));return ((t-t.mean())/t.std()).astype(np.float32)
gr=gur(.55,14,260)*.62+gur(1.,5,60)*.7;x,y=egim(np.float32(np.tile(gr,(3,3))),.085);x,y=[q[N:2*N,N:2*N] for q in(x,y)]
pul=gur(1.15,3,300)+.35*gur(.4,60,400);pul=np.argsort(np.argsort(pul.ravel())).reshape(N,N)/float(N*N);ak=gur(1.,3,200,ax=1.,ay=9.)*.8+gur(1.,3,90,1.,5.)*.4;ak=np.argsort(np.argsort(ak.ravel())).reshape(N,N)/float(N*N)
cv2.imwrite(C+'T_ES_Ince.png',np.uint8(np.clip(np.dstack([pul,.5+.5*y,.5+.5*x,ak])*255+.5,0,255)));cv2.imwrite('/tmp/ince.jpg',np.hstack([np.uint8(255*q) for q in(pul,ak,np.clip(.5+gr*.2,0,1))])[::2,::2])
b=cv2.imread(C+'T_ES_Bina_KP.png',-1);cv2.imwrite('/tmp/kp.jpg',np.hstack([b[:1100,:1100,2],b[:1100,:1100,0],b[:1100,:1100,3]])[::2,::2])
