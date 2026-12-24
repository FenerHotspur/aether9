# Kokpitin aşınma haritası: R el değmesi (şalter, düğme, tutamak; mürettebatın uzanabildiği), G kuytu (kir), B dışbükey kenar (boya kopması). 2.4 cm voksel, 10x10 dilim.
import numpy as np,cv2,sys
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
z=np.load('/tmp/kok.npz',allow_pickle=True);T,M,ad=z['T'].astype(np.float32),z['M'],list(z['ad']);NX,NY,NZ=100,94,98;L=np.array([-90,-112,340.]);S=2.4
g=np.stack(np.meshgrid(*[np.arange(n) for n in(NX,NY,NZ)],indexing='ij'),-1).reshape(-1,3)*S+L
ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2
def ornekle(k,yog):   # yüzeyden nokta
    A=ar[k];n=np.maximum(1,(A*yog).astype(int));i=np.repeat(np.flatnonzero(k),n);r=np.random.default_rng(3).random((len(i),2));f=r.sum(1)>1;r[f]=1-r[f];t=T[i];return t[:,0]+(t[:,1]-t[:,0])*r[:,:1]+(t[:,2]-t[:,0])*r[:,1:]
adk=lambda *a: np.isin(M,[ad.index(x) for x in a if x in ad])
el=adk('Ic_Krom','Ic_Bakelit_Siyah','Ic_Korumalik_Kirmizi');c=T.mean(1);el&=(c[:,0]>10)&(c[:,2]>395)
# cıvata ve perçinler de kromdur: şalter bulutlarını yoğunluğa göre ayır
P=ornekle(el,1.2);t=cKDTree(P);yg=np.array([len(x) for x in t.query_ball_point(P[::1],4.)]);P=P[yg>np.percentile(yg,35)];print('el noktasi',len(P))
d,_=cKDTree(P).query(g,distance_upper_bound=14);R=np.exp(-(np.minimum(d,14)/4.2)**2)
er=np.minimum(np.linalg.norm(g-np.array([60,-40,480.]),axis=1),np.linalg.norm(g-np.array([60,40,480.]),axis=1));R*=np.clip((105-er)/45,0,1)
# kuytu: yakın yüzey yoğunluğu (12 cm küre) - düz duvarda 0.5, köşede artar
W=ornekle(np.ones(len(T),bool),.5);v=((W-L)/S).round().astype(int);k=((v>=0)&(v<[NX,NY,NZ])).all(1);H=np.zeros((NX,NY,NZ),bool);H[tuple(v[k].T)]=True
h=gaussian_filter(H.astype(np.float32),2.0);yuz=h[H];lo,hi=np.percentile(yuz,45),np.percentile(yuz,96);G=np.clip((h-lo)/(hi-lo),0,1).ravel()
# dışbükey kenar: panel ve çerçevede komşu iki üçgenin normali ayrışıyor
pk=adk('Ic_Panel_Gri','Ic_Yapi_Alu','Ic_Koyu_Metal','Ic_Yuz_Siyah')&(ar>.4);t=T[pk];q=np.round(t*20).astype(np.int64);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;E={}
for i in range(len(t)):
    for a in range(3):
        x,y=tuple(q[i,a]),tuple(q[i,(a+1)%3]);E.setdefault((min(x,y),max(x,y)),[]).append(i)
K=[];YON=-1.  # y ekseni çevrildiği için sarım ters
for (x,y),I in E.items():
    if len(I)!=2: continue
    i,j=I
    if n[i]@n[j]>.75: continue
    x,y=np.array(x)/20,np.array(y)/20;m=t[j].mean(0)-(x+y)/2
    if n[i]@m*YON>0: continue
    b=np.linalg.norm(y-x)
    if b<3: continue
    s=np.arange(0,b,1.)[:,None]/b;K.append(x+(y-x)*s)
K=np.concatenate(K);print('kenar',len(K));d,_=cKDTree(K).query(g,distance_upper_bound=6);B=np.exp(-(np.minimum(d,6)/2.1)**2)
V=np.stack([R,G,B],-1).reshape(NX,NY,NZ,3);O=np.zeros((1024,1024,3),np.uint8)
for k in range(NZ): a,b=k%10,k//10;O[b*NY:(b+1)*NY,a*NX:(a+1)*NX]=np.clip(V[:,:,k].transpose(1,0,2)*255,0,255)
cv2.imwrite(sys.argv[1],O[...,::-1]);print(V.reshape(-1,3).mean(0))
