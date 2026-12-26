# uzun boyların dokusu: usta kesimin kendi tel demetleri yan yana ve üst üste dizilir, uçlar incelir
import cv2,numpy as np
A=cv2.imread('/tmp/disao/A9_03/Hair_S_BobLayered_CardsAtlas_Attribute.png',-1);al=A[...,2];ge=A[...,1];n,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate((al>50).astype(np.uint8),np.ones((9,13))));ad=[i for i in range(1,n) if st[i,3]>700 and st[i,2]<150 and (al[l==i]>84).mean()>.22];print('demet',len(ad),[tuple(st[i,:4]) for i in ad[:14]])
H,W=2048,2048;cw=256;O=np.zeros((H,W),np.float32);G=np.zeros((H,W),np.float32);rg=np.random.default_rng(3)
def demet(i):
    x,y,w,h=st[i,:4];a=np.where(l[y:y+h,x:x+w]==i,al[y:y+h,x:x+w],0).astype(np.float32);g=ge[y:y+h,x:x+w].astype(np.float32);return a,g
for c in range(8):
    for k in range((22,20,14,12,10,8,5,2)[c]):
        a,g=demet(int(rg.choice(ad)));w=int(rg.uniform(55,120));L=int(H*(rg.uniform(.90,1.) if k%4 else rg.uniform(.72,.9)));a=cv2.resize(a,(w,L),interpolation=cv2.INTER_AREA);g=cv2.resize(g,(w,L),interpolation=cv2.INTER_AREA)
        if rg.random()<.5: a,g=a[:,::-1],g[:,::-1]
        x=int(c*cw+rg.uniform(3,cw-w-3));y=int(rg.uniform(0,20)) ;L=min(L,H-y);a,g=a[:L],g[:L];t=np.linspace(0,1,L)[:,None];a=np.clip(a*(1.5-.6*t**3),0,255);s=O[y:y+L,x:x+w];m=a>s*.7;G[y:y+L,x:x+w]=np.where(m,g*.62+rg.uniform(20,95),G[y:y+L,x:x+w]);O[y:y+L,x:x+w]=np.maximum(s,a)
G=np.clip(G,0,255).astype(np.uint8);O=np.clip(O,0,255).astype(np.uint8);cv2.imwrite('sac_u.png',np.dstack([G,np.full_like(G,255),G,O]));print([round((O[:,i*cw:(i+1)*cw]>84).mean(),2) for i in range(8)])
