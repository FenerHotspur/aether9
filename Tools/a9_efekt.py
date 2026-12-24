# Sahibin efekt sayfaları (Kaynak_Varliklar/Efekt/Asil) -> iki oyun dokusu. Duman: R ışık, G örtücülük, B kalınlık (2x2). Isik (toplamalı): solda iki alev, sağda buhar konisi ve kıvılcım.
import cv2,numpy as np,os
K=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','Kaynak_Varliklar','Efekt','');O=lambda n:cv2.imread(K+'Asil/%s.jpg'%n).astype(np.float32)/255
def kenar(h,w,p=.06):                                             # karenin kıyısında sıfıra iner
    x=np.minimum(np.arange(w),np.arange(w)[::-1])/(w*p);y=np.minimum(np.arange(h),np.arange(h)[::-1])/(h*p);return np.clip(np.minimum(x[None],y[:,None]),0,1)
d=O('duman');cik=np.zeros_like(d)
for i in range(4):
    y,x=(i//2)*1024,(i%2)*1024;l=d[y:y+1024,x:x+1024].max(2);koyu=i in(0,2);g=np.percentile(l[l>.05],97);l=np.clip(l/g,0,1.1)
    a=np.clip((l-.045)/(.30 if koyu else .85),0,1)
    if koyu: a=np.maximum(a,cv2.GaussianBlur(a,(0,0),9)*.9)
    a*=kenar(1024,1024);r=np.clip(l/np.maximum(a,.35),0,1) if not koyu else np.clip(l,0,1);kal=cv2.GaussianBlur(a,(0,0),45);kal/=kal.max()
    cik[y:y+1024,x:x+1024]=np.dstack([kal,a,np.clip(r,0,1)])       # BGR
os.makedirs(K+'Doku',exist_ok=True);cv2.imwrite(K+'Doku/T_EX_DumanSayfa.png',(cik*255+.5).astype(np.uint8))
f=O('alev');s=np.zeros_like(f);kara=lambda i:np.clip((i-.012)/.988,0,1)
def koy(src,x0,y0,x1,y1,X,Y,W,H,dondur=False):
    i=kara(src[y0:y1,x0:x1]);i=cv2.rotate(i,cv2.ROTATE_90_COUNTERCLOCKWISE) if dondur else i;i=cv2.resize(i,(W,H),interpolation=cv2.INTER_AREA if W*H<i.shape[0]*i.shape[1] else cv2.INTER_CUBIC);k=kenar(H,W,.07)
    s[Y:Y+H,X:X+W]=np.clip(i,0,1)*k[...,None]
def kos(src,x0,y0,x1,y1,X,W):                                     # alev: üst kenar motorda, sönmez
    i=kara(src[y0:y1,x0:x1]);i=cv2.resize(i,(W,2048));u=np.minimum(np.arange(W),np.arange(W)[::-1])/(W*.10);v=np.clip((np.arange(2048)[::-1])/(2048*.12),0,1);s[:,X:X+W]=i*np.clip(u,0,1)[None,:,None]*v[:,None,None]
kos(f,540,285,915,1240,0,512);kos(f,1410,285,1970,1830,512,512)
koy(O('halka'),1080,40,1800,940,1024,0,1024,1024,True);koy(O('kivilcim'),30,1000,930,1900,1024,1024,1024,1024)
# cam: solda kırağı, sağda damla (yavaş geçişler çıkarılmış)
c=O('cam');fc=lambda x,y:cv2.resize(c[y+8:y+862,x+8:x+862],(1024,1024),interpolation=cv2.INTER_CUBIC);b=fc(103,1076);b=np.clip((b-cv2.GaussianBlur(b,(0,0),30))*3.2,0,1);cv2.imwrite(K+'Doku/T_EX_CamSayfa.png',(np.clip(np.hstack([fc(103,103),b]),0,1)*255).astype(np.uint8))
cv2.imwrite(K+'Doku/T_EX_IsikSayfa.png',(s*255+.5).astype(np.uint8))
