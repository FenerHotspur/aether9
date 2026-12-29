"""SILO-4'ün betonuna gerçek derinlik (sahip, 29 Aralık 03:49): kalıp deliği 25 mm, döküm derzi 22 mm, pul pul dökülen yer ve çatlak -> Paket/Silo/T_SL_{Beton,Zemin}_D.png (1024, 255 = yüz, 0 = 40 mm içeride). Renk dokusundan ölçülür; ona dokunmaz.
python3 Tools/a9_sl_derinlik.py [bak]"""
import cv2,numpy as np,sys
O='/home/claude/aether9/Kaynak_Varliklar/Paket/Silo/';N=2048;S=lambda t,s:cv2.GaussianBlur(np.tile(t,(3,3)),(0,0),s)[N:2*N,N:2*N]
L=cv2.imread(O+'T_SL_Beton.png')[...,:3].astype('f').mean(2);h=L-S(L,24)
# kalıp delikleri: içi koyu, çevresi açık elips; eşleşme tepesi
yy,xx=np.mgrid[-30:31,-30:31].astype('f');e=np.hypot(xx/17,yy/13.5);k=np.where(e<1,-1.,np.where(e<1.5,.55,0.)).astype('f');k-=k.mean();k/=np.abs(k).sum();hh=np.pad(h,40,mode='wrap');m=cv2.filter2D(hh,-1,k)[40:-40,40:-40];D=np.zeros((N,N),'f');del_=[]
s_=S(L,3).mean(1);b=np.array([np.median(np.take(s_,range(i-60,i+60),mode='wrap')) for i in range(N)]);c=np.clip((b-s_-10)/14,0,1)
for y0,x0 in [(150+256*a,168+342*b) for a in range(4) for b in range(6)]+[(1174+256*a,342*b) for a in range(4) for b in range(6)]:      # delikler kalıbın ızgarasındadır: 1,34 x 1 m; yeri resimde +-14 noktada aranır
    Y=(np.arange(-14,15)+y0)%N;X=(np.arange(-14,15)+x0)%N;w_=m[np.ix_(Y,X)];a_,b_=divmod(int(np.argmax(w_)),29);del_.append((int(X[b_]),int(Y[a_])))
for x,y in del_:
    Y=(np.arange(-30,31)+y)%N;X=(np.arange(-30,31)+x)%N;t=np.clip((1.06-e)/.20,0,1);D[np.ix_(Y,X)]=np.maximum(D[np.ix_(Y,X)],25*t*t*(3-2*t))
# döküm derzi: satır boyunca koyu olan ince kuşak
c=cv2.GaussianBlur(np.tile(c[:,None],(3,1)).astype('f'),(1,0),sigmaX=.1,sigmaY=1.6)[N:2*N,0];kir=.75+.25*np.clip(S(np.random.default_rng(3).normal(0,1,(N,N)).astype('f'),9)*9,-1,1);D=np.maximum(D,22*c[:,None]*kir)
# çatlak, hava kabarcığı, dökülen yer: ince ve koyu olan
g=S(L,1.2)-S(L,8);D=np.maximum(D,np.clip((-g-7)/16,0,1)*9);kb=S(np.abs(L-S(L,3)),9);D=np.maximum(D,np.clip((kb-np.percentile(kb,96.5))/6,0,1)*np.clip((-(L-S(L,14))+4)/22,0,1)*14);D=S(D,1.)
cv2.imwrite(O+'T_SL_Beton_D.png',cv2.resize(np.clip(255-D/40*255,0,255),(1024,1024),interpolation=cv2.INTER_AREA).astype('uint8'));print('delik',len(del_),'derz satiri',int((c>.5).sum()),'dolu %.3f'%(D>1).mean())
Z=cv2.imread(O+'T_SL_Zemin.png')[...,:3].astype('f').mean(2);dz=np.zeros((N,N),'f')
for ek in(0,1):      # 4 m'lik kesik derzler: yeri a9_sl_yuzey.py'nindir
    for c0 in(N//4,3*N//4):
        for j in range(-14,15):
            v=np.take(Z,(c0+j)%N,axis=1-ek);v=cv2.GaussianBlur(v.reshape(-1,1),(1,0),sigmaX=.1,sigmaY=1.5).ravel();o_=.5*(np.take(Z,(c0-34)%N,axis=1-ek)+np.take(Z,(c0+34)%N,axis=1-ek));o_=cv2.GaussianBlur(o_.reshape(-1,1),(1,0),sigmaX=.1,sigmaY=9).ravel();l=np.clip((o_-v-10)/12,0,1)
            if ek==0: dz[:,(c0+j)%N]=np.maximum(dz[:,(c0+j)%N],l)
            else: dz[(c0+j)%N,:]=np.maximum(dz[(c0+j)%N,:],l)
g=S(Z,1.2)-S(Z,7);dz=S(np.maximum(dz*16,np.clip((-g-9)/16,0,1)*5),1.);cv2.imwrite(O+'T_SL_Zemin_D.png',cv2.resize(np.clip(255-dz/40*255,0,255),(1024,1024),interpolation=cv2.INTER_AREA).astype('uint8'))
