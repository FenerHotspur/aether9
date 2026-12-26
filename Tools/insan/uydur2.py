# 2. adım: bütün kafa. Nokta kaymaları -> yumuşak alan; sonra beş siluet.
import sys;sys.argv=['x'];exec(open('/tmp/cn/uydur.py').read().split('# resim kameraları')[0].replace("print(","(lambda *a,**k:0)("))
z=np.load('uy1.npz');B,Dl,x=z['B'],z['Dl'],z['x'];UZ=180.
exec(open('/tmp/cn/uydur.py').read().split("UZ=180.\n")[1].split("def gor")[0])
from scipy.interpolate import RBFInterpolator as RB
F={k:cv2.imread('f_%s.png'%k)[::3,::3] for k in('sp','s3','on','r3','rp')}
def maske(k):
    I=F[k].astype(int);zem=np.median(I[:20,:40] if k not in('rp',) else I[:20,-40:],axis=(0,1));m=(np.abs(I-zem).max(2)>9).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5)));n,l,st,_=cv2.connectedComponentsWithStats(m);m=(l==1+st[1:,4].argmax()).astype(np.uint8);ff=np.pad(m,1);cv2.floodFill(ff,None,(0,0),2);return ((ff[1:-1,1:-1]!=2)).astype(np.uint8)
MS={k:maske(k) for k in F}
deri=np.unique(K['T'][K['mi']==0]);tz=P[:,2]
# sabitler: boynun altı ve omuz yerinde kalır (bedene bağlanır)
alt=deri[(tz[deri]<tp-31)][::6]
CP=[B];CD=[Dl];CS=[np.full(len(B),.12)]
CP.append(P[alt]);CD.append(np.zeros((len(alt),3)));CS.append(np.full(len(alt),.001))
def alan(Q,ex=()):
    A=np.vstack(CP+[e[0] for e in ex]);DD=np.vstack(CD+[e[1] for e in ex]);S=np.concatenate(CS+[e[2] for e in ex]);_,u=np.unique(A.round(3),axis=0,return_index=True);return RB(A[u],DD[u],kernel='linear',smoothing=S[u]*3,neighbors=None)(Q)
KM={k:x[6*j:6*j+6] for j,k in enumerate(('s3','on','r3','sp','rp'))};ol=x[3::6].mean()
kn=P+alan(P)
def kenar(k,N):
    """görünen dış çizgideki köşeler ve resimdeki en yakın dış çizgi noktası"""
    c=KM[k];e=pro(N,c);S=np.concatenate([e,np.zeros((len(e),1))],1);a=np.radians(0);q=N-MER;S[:,2]=q[:,0]*np.sin(c[0])+q[:,1]*np.cos(c[0]);H,W=482,F[k].shape[1]+160
    S[:,0]+=80;T=K['T'][K['mi']==0];i,_,b=ras(S[T],W,H);m=(i>=0).astype(np.uint8);ic=cv2.erode(m,np.ones((3,3)));kn_=np.argwhere((m>0)&(ic==0));out=[]
    M=np.pad(MS[k],((0,0),(80,80)),mode='edge');gx=cv2.GaussianBlur(cv2.distanceTransform(1-M,2,5)-cv2.distanceTransform(M,2,5),(0,0),1.5);gyy,gxx=np.gradient(gx)
    for y_,x_ in kn_[::2]:
        t=i[y_,x_];p=b[y_,x_]@N[T[t]];p0=b[y_,x_]@P[T[t]]
        if x_<82 or x_>W-83 or y_<2 or y_>H-4: continue
        out.append((p0,p,x_,y_,gx[y_,x_],gxx[y_,x_],gyy[y_,x_]))
    return out
for tur in range(9):
    ex=[];hat={}
    for k in KM:
        c=KM[k];o=kenar(k,kn);h=[]
        ca,sa=np.cos(c[0]),np.sin(c[0])
        for p0,p,x_,y_,g,gx_,gy_ in o:
            zz=tp-p0[2]
            if zz>27 or abs(g)>22: continue                                         # boyun altı ve omuz hariç
            if k in('sp','rp'): 
                if p0[1]>-4 and zz>5: continue                                      # ense: saç
            else:
                if zz>22 : continue
            bone=.18 if zz<8 else 0.
            d=-(g/ c[3]+bone);h.append(abs(d));dx,dz=gx_*d,-gy_*d
            v=np.array([dx*ca,-dx*sa,dz]);cur=p-p0
            ex.append((p0,cur+v))
        hat[k]=np.mean(h) if h else 0
    print(tur,{k:round(v*10,1) for k,v in hat.items()},'mm')
    E0=np.array([e[0] for e in ex]);E1=np.array([e[1] for e in ex]);
    kn=P+alan(P,[(E0,E1,np.full(len(E0),.25))])
# kaymanın pürüzü alınır: aynı yerdeki köşeler birleşik, kenar komşularıyla yumuşatma; göz kapağı ve dudak kenarı daha az
q_=P.round(3);_,bir=np.unique(q_,axis=0,return_inverse=True);bir=bir.ravel();nb=bir.max()+1;U_=(kn-P);u=np.zeros((nb,3));say=np.bincount(bir,minlength=nb);np.add.at(u,bir,U_);u/=say[:,None]
from scipy.sparse import coo_matrix
Tb=bir[K['T'][K['mi']==0]];ed=np.vstack([Tb[:,[0,1]],Tb[:,[1,2]],Tb[:,[2,0]]]);ed=np.vstack([ed,ed[:,::-1]]);A_=coo_matrix((np.ones(len(ed)),(ed[:,0],ed[:,1])),shape=(nb,nb)).tocsr();A_.data[:]=1;dg=np.maximum(np.asarray(A_.sum(1)).ravel(),1)
var_=np.asarray(A_.sum(1)).ravel()>0
for _ in range(7): u[var_]+=.55*((A_@u)/dg[:,None]-u)[var_]
kn=P+u[bir];kn_goz=kn.copy()
# göz küreleri: bükülmez; merkez, iris resimdeki yerine gelecek biçimde; kapaklar küreye değer
Lon=np.load('f_on.npy')[:,:2]/3;c=KM['on'];GZ={}
from scipy.spatial import cKDTree as KT_
# dudak kapanışı: alt ve üst dudağın temas çizgisi resimdeki çizgide buluşur
for m,ir in((2,473),(3,468)):
    v=np.unique(K['T'][K['mi']==m]);c0_=(P[v].max(0)+P[v].min(0))/2;r=(np.ptp(P[v][:,0]))/2;yeni=c0_+np.median((kn-P)[deri][np.linalg.norm(P[deri]-c0_,axis=1)<2.2],axis=0)
    for _ in range(6): e=pro((yeni+[0,-r,0])[None],c)[0];yeni=yeni+np.array([(Lon[ir][0]-e[0])/c[3],0,-(Lon[ir][1]-e[1])/c[3]])
    ha=[471,469] if m==3 else [476,474];print('iris capi cm',np.hypot(*(Lon[ha[0]]-Lon[ha[1]]))/c[3],'kure r',r,'merkez',yeni.round(2),c0_.round(2))
    kapak=[i for i in deri if np.linalg.norm(P[i]-c0_)<r+.16];w=kn[kapak]-yeni;d=np.linalg.norm(w[:,1:2]*0+w,axis=1);on=kn[kapak]
    # y boyunca küre yüzeyine taşı
    rr=r+np.clip(np.linalg.norm(P[kapak]-c0_,axis=1)-r,.015,.16);xz=(on[:,0]-yeni[0])**2+(on[:,2]-yeni[2])**2;ok=xz<rr**2*.92;yy=yeni[1]-np.sqrt(np.maximum(rr**2-xz,0));kay=np.median((on[:,1]-yy)[ok]);yeni[1]+=kay;yy+=kay;on[ok,1]=on[ok,1]*.15+yy[ok]*.85;kn[kapak]=on
    kn[v]=P[v]-c0_+yeni;GZ[m]=(yeni,r)
    for mm in(4,6):                                                     # göz kabuğu ve yaş çizgisi gözle gider
        vv=np.unique(K['T'][K['mi']==mm]);vv=vv[np.linalg.norm(P[vv]-c0_,axis=1)<2.5];kn[vv]=P[vv]-c0_+yeni
dis=np.unique(K['T'][K['mi']==1]);kn[dis]=P[dis]+np.median((kn-P)[deri][(np.abs(P[deri][:,0])<2.2)&(P[deri][:,1]<-10)&(np.abs(P[deri][:,2]-(tp-18))<2)],axis=0)+[0,.35,0]
np.savez('uy2.npz',PG=kn_goz,P=kn,**{'c_'+k:v for k,v in KM.items()})
S=[]
for k in('sp','s3','on','r3','rp'):
    c=KM[k];e=pro(kn,c)*2;q=kn-MER;E=np.column_stack([e,(q[:,0]*np.sin(c[0])+q[:,1]*np.cos(c[0]))*1.]);W=F[k].shape[1]*2;o,i,b=resim(KG,E,D,W,964);f=cv2.resize(F[k],(W,964));m=cv2.morphologyEx((i>=0).astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3)));f2=f.copy();f2[m>0]=(0,255,0);S.append(np.vstack([f2[80:760],o[80:760]]))
cv2.imwrite('uy2.jpg',np.hstack(S)[:,:])
