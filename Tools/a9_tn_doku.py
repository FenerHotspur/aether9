# Cape Halcyon çıkış tüneli dokuları: sahibin 05 numaralı resminden düzlemlere açılır (kaçış noktası + bilinen ölçüler). python3 Tools/a9_tn_doku.py
# Resmin kamerası: zeminden 1,75 m, sol duvar X=-4,4, sağ duvar +4,6, kaldırım 1,6'dan başlar; odak 1500 piksel. Bir göz 12 m'dir (Z 4,8..16,8).
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R='/home/claude/aether9/';a=cv2.imread(R+'Kaynak_Varliklar/Paketler_2412/tesis_1969/asil/buyuk/05_tunel.jpg');K=R+'Kaynak_Varliklar/Paket/Tunel/';VX,VY,F,CH=1395.,800.,1500.,1.75;Z0,L=4.8,12.
def al(X,Y,Z): return cv2.remap(a,(VX+F*X/Z).astype('f'),(VY-F*(Y-CH)/Z).astype('f'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def keskin(t,k=.55): return np.clip(t.astype('f')+k*(t.astype('f')-cv2.GaussianBlur(t.astype('f'),(0,0),2.2)),0,255)
def detay(t,z,n0,rg):                                                   # uzak kısım bulanıktır: aynı beton dokunun ince taneleri eklenir
    h,w=t.shape[:2];g=rg.normal(0,1,(h,w)).astype('f');g=cv2.GaussianBlur(g,(0,0),.8)*1.6+cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),3)*3.2;m=np.clip((z-6.5)/7,0,1);return np.clip(t*(1+g*n0*m)[...,None],0,255)
rg=np.random.default_rng(5)
zem=np.linspace(-3.9,1.6,900)
# sol duvar: 12 x 4,1 m
W,H=2048,700;zz=np.tile(np.linspace(Z0,Z0+L,W),(H,1));yy=np.tile(np.linspace(4.1,0,H)[:,None],(1,W));D=al(np.full_like(zz,-4.4),yy,zz)
px=lambda z:int((z-Z0)/L*W);py=lambda y:int((4.1-y)/4.1*H)
# patlama kapısının kanadı (Z 13,3'ten sonra) duvardan çıkarılır: aynı duvarın temiz parçası
X_,Z_=np.meshgrid(zem,np.linspace(Z0,Z0+L,W));Y=al(X_,np.zeros_like(X_),Z_)
T_,Zt=np.meshgrid(np.linspace(-np.pi/2,np.pi/2,900),np.linspace(Z0,Z0+L,W));C=al(4.5*np.sin(T_)+.1,4.1+1.85*np.cos(T_),Zt)      # kemer
Q=lambda x:int(x/1500*W)                                                # önizlemede ölçülen yer (1500'lük) -> doku sütunu
BO=Q(900);B=D[:,:BO].copy();zb=zz[:,:BO]                                  # bir göz: 7,2 m
def dik(p,x0,x1,y0,y1,src):                                             # yumuşak kenarlı yama; src aynı boyda
    h,w=y1-y0,x1-x0;m=np.zeros(p.shape[:2],'f');m[y0:y1,x0:x1]=1;m=cv2.GaussianBlur(m,(0,0),5)[...,None];t=p.copy();t[y0:y1,x0:x1]=cv2.resize(src,(w,h));return np.clip(p*(1-m)+t*m,0,255).astype('uint8')
sy=lambda y:int(y/513*H)
bos=dik(B,Q(630),Q(866),sy(252),sy(336),B[sy(400):sy(484),Q(570):Q(806)])      # levhasız duvar
g=cv2.GaussianBlur(B.astype('f'),(0,0),60).mean((0,2));
# levha: aynı yer, aynı yıpranma, bizim yazımız
lx0,lx1,ly0,ly1=Q(588),Q(798),sy(264),sy(322);w_,h_=lx1-lx0,ly1-ly0;S=4;im=Image.new('RGB',(w_*S,h_*S),(166,148,108));dr=ImageDraw.Draw(im);yf=R+'Content/Slate/Fonts/';import glob;fn=[f for f in glob.glob(yf+'*') if 'ondensed' in f] or glob.glob(yf+'Archivo-Medium*');f1=ImageFont.truetype(fn[0],int(h_*S*.44));f2=ImageFont.truetype(fn[0],int(h_*S*.24))
dr.text((w_*S/2,h_*S*.33),'TUNNEL EXIT    LC-9',font=f1,fill=(38,36,32),anchor='mm');dr.text((w_*S/2,h_*S*.76),'AUTHORIZED PERSONNEL ONLY',font=f2,fill=(122,42,30),anchor='mm')
lv=np.asarray(im.resize((w_,h_),Image.LANCZOS))[:,:,::-1].astype('f');kir=cv2.GaussianBlur(rg.normal(0,1,(h_,w_)).astype('f'),(0,0),9)*9;lv=lv*(.80+.10*kir)[...,None]*np.clip(cv2.GaussianBlur(bos[ly0:ly1,lx0:lx1].astype('f').mean(2),(0,0),14)/95,.7,1.2)[...,None];B2=bos.copy();B2[ly0:ly1,lx0:lx1]=np.clip(lv,0,255)
for q in((lx0+7,ly0+7),(lx1-8,ly0+7),(lx0+7,ly1-8),(lx1-8,ly1-8)): cv2.circle(B2,q,3,(60,64,68),-1,cv2.LINE_AA)
def duzle(t,u=.8,s=110):                                              # boyuna parlaklık farkı alınır: ışığı oyun verir
    l=t.astype('f').mean(0);l=cv2.GaussianBlur(np.pad(l,((400,400),(0,0)),'reflect')[None],(0,0),s)[0][400:-400];return np.clip(t*(np.median(l,0)/l)[None]**u,0,255)
def dikis(t,n=70):                                                      # yatayda kesintisiz: iki ucu birbirine karışır
    w=t.shape[1];k=np.linspace(0,1,n)[None,:,None];k=k*k*(3-2*k);o=t[:,:w-n].astype('f').copy();o[:,:n]=t[:,w-n:]*(1-k)+t[:,:n]*k;return o.clip(0,255).astype('uint8')
sol=dikis(keskin(detay(duzle(B2,.7,150),zb,.030,rg)).astype('uint8'))
# sağ duvar: kapısız ve yazısız; temiz iki parça ve aynaları
p1,p2=bos[:,:Q(262)],bos[:,Q(566):Q(880)]
def ekle(L_,n=50):
    o=L_[0].astype('f')
    for q in L_[1:]: k=np.linspace(0,1,n)[None,:,None];q=q.astype('f');o=np.hstack([o[:,:-n],o[:,-n:]*(1-k)+q[:,:n]*k,q[:,n:]])
    return o
r_=ekle([duzle(q,.9,400) for q in[p2[:,::-1],p1,p2,p1[:,::-1]]]);r_=duzle(r_,.9,60).clip(0,255).astype('uint8');sag=dikis(keskin(r_,.5).astype('uint8'))
# yol: ilk 7,2 m, kesintisiz (boyuna)
y=cv2.rotate(Y,cv2.ROTATE_90_COUNTERCLOCKWISE)[:, :Q(1000)];zy=np.tile(np.linspace(Z0,Z0+8,y.shape[1]),(y.shape[0],1))
al_=cv2.GaussianBlur(y.astype('f'),(0,0),130);y=np.clip(y*(np.median(al_,(0,1))/al_)**.75,0,255);yol=dikis(keskin(detay(y,zy,.040,rg)).astype('uint8'),160)
# tavan: iki lamba sırası arasındaki temiz şerit, iki yönde aynalı
c=cv2.rotate(C,cv2.ROTATE_90_COUNTERCLOCKWISE)[int((1392-1073)/700*900):int((1450-1073)/700*900),Q(400):Q(886)];c=cv2.resize(c,(1024,220),interpolation=cv2.INTER_CUBIC);al_=cv2.GaussianBlur(c.astype('f'),(0,0),90);c=np.clip(c*(np.median(al_,(0,1))/al_)**.6,0,255).astype('uint8')
tv=np.vstack([c,c[::-1]]);tv=np.hstack([tv,tv[:,::-1]]);tavan=keskin(tv,.6).astype('uint8')
# kapı kanadı: güneş vuran köşe olmadan, yarısı aynalı
k=D[:,Q(1142):Q(1318)];kapi=keskin(np.hstack([k,k[:,::-1]]),.5).astype('uint8')
for ad,t,b in(('Sol',sol,(2048,1024)),('Sag',sag,(2048,1024)),('Yol',yol,(1024,1024)),('Tavan',tavan,(1024,512)),('Kapi',kapi,(512,512))): cv2.imwrite(K+'T_TN_%s.png'%ad,cv2.resize(t,b,interpolation=cv2.INTER_AREA if t.shape[1]>b[0] else cv2.INTER_CUBIC));print(ad,t.shape)
cv2.imwrite('/tmp/w.jpg',np.vstack([cv2.resize(sol,(1500,420)),cv2.resize(sag,(1500,420)),cv2.resize(yol,(1500,500)),cv2.resize(np.hstack([tavan,tavan]),(1500,240)),np.hstack([cv2.resize(kapi,(400,400)),np.zeros((400,1100,3),'uint8')])]))
