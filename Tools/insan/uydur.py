import sys,subprocess,os;sys.path.insert(0,'/tmp/cn')
from ciz import *
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
from scipy.interpolate import RBFInterpolator
exec(open('/tmp/cn/bak1.py').read().split("S=[]")[0])
K=dict(np.load('kafa_03.npz'));d='/tmp/disao/A9_03/';P=K['P'].copy();tp=P[:,2].max();MER=np.array([0,-2.,tp-14.])
def goz(s):
    a=cv2.imread(d+'T_EyeSclera%s_BC.png'%s);i=cv2.imread(d+'T_EyeIris%s_BC.png'%s);h=a.shape[0];y,x=np.mgrid[0:h,0:h];r=np.hypot(x-h/2,y-h/2)/h;R=.17;k=cv2.remap(i,((x-h/2)/(2*R)+h/2).astype('f'),((y-h/2)/(2*R)+h/2).astype('f'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);w=np.clip((R-r)/.012,0,1)[...,None];return ((a*(1-w)+k*w)*(1-np.clip((.06-r)/.008,0,1))[...,None]).astype(np.uint8)
D={0:cv2.imread(d+'T_Head_LOD3_BC.png'),1:cv2.imread(d+'T_Teeth_BC.png'),2:goz('L'),3:goz('R')}
s=np.isin(K['mi'],(0,1,2,3));KD=dict(T=K['T'][K['mi']==0],UV=K['UV'][K['mi']==0],mi=K['mi'][K['mi']==0]);KG=dict(T=K['T'][s],UV=K['UV'][s],mi=K['mi'][s])
AC=(-55,-30,0,30,55);dos=[]
if not os.path.exists('tb2.npz'):
    for y in AC:
        o,i,b=resim(KG,kam(P,y,0,34.,400,460,MER,150.),D,800,1040);cv2.imwrite('t_%d.png'%y,o);o_,i,b=resim(KD,kam(P,y,0,34.,400,460,MER,150.),D,800,1040);dos.append((i,b))
    print(subprocess.run(['python3','yer.py']+['t_%d.png'%y for y in AC],capture_output=True,text=True).stdout)
    TOP=np.zeros((478,3));AG=np.zeros(478)
    n=np.cross(P[KD['T'][:,1]]-P[KD['T'][:,0]],P[KD['T'][:,2]]-P[KD['T'][:,0]]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    pass
    for y,(i,b) in zip(AC,dos):
        L=np.load('t_%d.npy'%y);a=np.radians(y)
        for k,(u,v,_) in enumerate(L):
            X,Y=int(np.clip(u,0,799)),int(np.clip(v,0,1039));t=i[Y,X]
            if t<0: continue
            c=abs(n[t]@np.array([np.sin(a),np.cos(a),0]))  # bakışa diklik
            w=max(c,0)**6;TOP[k]+=w*(b[Y,X]@P[KD['T'][t]]);AG[k]+=w
    TB=TOP/np.maximum(AG,1e-9)[:,None];iyi=AG>.15;print('bulunan nokta',iyi.sum())
    np.savez('tb2.npz',TB=TB,iyi=iyi)
TB,iyi=[np.load('tb2.npz')[k] for k in('TB','iyi')]
# iç dudak çizgisi: tabanın dudağı aralık, ışın boşluğa düşer -> o yerdeki en yakın dudak kenarı köşesi
_L=np.load('t_0.npy');_d=np.unique(K['T'][K['mi']==0]);_e=kam(P,0,0,34.,400,460,MER,150.)
for grup,yon in(((13,82,312,81,311,80,310,191,415,78,308),1),((14,87,317,178,402,88,318,95,324),-1)):
    for k_ in grup:
        u=_e[_d];on=u[:,2]<np.percentile(u[:,2],100);f=np.hypot(u[:,0]-_L[k_,0],(u[:,1]-_L[k_,1])*1.0);ad=np.where(f<16)[0]
        if len(ad)==0: continue
        w=np.exp(-(f[ad]/7)**2)*np.exp(-(u[ad,2]-u[ad,2].min())/.25);p_=(P[_d[ad]]*w[:,None]).sum(0)/w.sum();TB[k_]=[(_L[k_,0]-400)/34.*(1+(p_[1]-MER[1])/150),p_[1],MER[2]-(_L[k_,1]-460)/34.*(1+(p_[1]-MER[1])/150)];iyi[k_]=True
iyi[[468,469,470,471,472,473,474,475,476,477]]=False
# resim kameraları
GO=dict(s3=1.,on=1.6,r3=1.,sp=2.,rp=2.);G={k:np.load('f_%s.npy'%k)[:,:2]/3 for k in('s3','on','r3')};ks=list(GO)
# profil: elle okunan noktalar (3x büyütülmüş kesitte piksel)
EL={10:(150,375),151:(133,440),9:(128,505),168:(142,570),6:(138,595),197:(118,625),195:(98,650),5:(80,675),4:(67,700),1:(66,712),19:(80,728),94:(100,736),2:(128,742),164:(130,775),0:(127,806),17:(145,862),18:(160,885),200:(157,915),199:(165,950),152:(205,980)}
der=np.unique(K['T'][K['mi']==0]);Kx=[];n0=478
for sg in(1,-1):
    e=der[(P[der,0]*sg>6.9)&(P[der,2]>tp-19)&(P[der,2]<tp-9)];q=P[e]
    for a in(q[:,2].argmax(),q[:,2].argmin(),q[:,1].argmax()): Kx.append(q[a])
print('kulak',np.round(Kx,1).tolist(),tp)
TB=np.vstack([TB,Kx]);iyi=np.append(iyi,[True]*6);TB[[10,152]]*=[0,1,1]
YP={**EL,263:(248,572),291:(212,828),478:(580,533),479:(540,758),480:(638,600)};SP={**EL,33:(248,572),61:(212,828),481:(580,533),482:(540,758),483:(638,600)}
for k in('s3','on','r3'): G[k]=np.vstack([G[k],np.zeros((6,2))])
for k,Y in(('sp',YP),('rp',SP)):
    G[k]=np.zeros((484,2))
    for i,(u,v) in Y.items(): G[k][i]=((807-u if k=='rp' else u)/3,v/3)
idx=np.where(iyi)[0];M=len(idx);B=TB[idx]
# komşuluk: en yakın 6 nokta, düzgünlük
from scipy.spatial import cKDTree
_,kom=cKDTree(B).query(B,7);kom=kom[:,1:]
ayd,ay=cKDTree(B).query(B*[-1,1,1]);AY=ayd<.6;print('esli',AY.sum())
UZ=180.
def pro(X,c): 
    q=X-MER;a,b_,r=c[:3];ca,sa=np.cos(a),np.sin(a);x=q[:,0]*ca-q[:,1]*sa;y=q[:,0]*sa+q[:,1]*ca;z=q[:,2];cb,sb=np.cos(b_),np.sin(b_);y,z=y*cb-z*sb,y*sb+z*cb;k=c[3]*UZ/(UZ+y);x,z=x*k,z*k;cr,sr=np.cos(r),np.sin(r);return np.stack([c[4]+x*cr-z*sr,c[5]-(x*sr+z*cr)],1)
def gor(yaw): # her görünüşte noktanın güveni: arkada kalan yarı atılır
    a=np.radians(yaw);v=B-np.array([0,B[:,1].max(),0]);yon=np.stack([B[:,0]*1.0,B[:,1]-B[:,1].max()*1.0-3.],1);yon/=np.linalg.norm(yon,axis=1,keepdims=True);return np.clip(-(yon[:,0]*np.sin(a)+yon[:,1]*np.cos(a))*1.6+.1,0,1)
c0={'s3':[np.radians(-32),0,0,11.5,134,165],'on':[0,0,0,11.5,134,165],'r3':[np.radians(32),0,0,11.5,134,165],'sp':[-np.pi/2,0,0,13.7,134,165],'rp':[np.pi/2,0,0,13.7,134,165]}
WG={k:gor({'s3':-32,'on':0,'r3':32}[k])*(idx<478) for k in('s3','on','r3')};WG['sp']=np.isin(idx,list(YP))*1.;WG['rp']=np.isin(idx,list(SP))*1.
def kay(x,Dl,lam):
    r=[]
    for j,k in enumerate(ks): r.append(((pro(B+Dl,x[6*j:6*j+6])-G[k][idx])*(WG[k]*GO[k])[:,None]).ravel())
    r.append(np.array([x[6+0]*4000,(x[0]+x[12])*200,(x[18]+np.pi/2)*600,(x[24]-np.pi/2)*600,(x[21]-x[9])*60,(x[27]-x[9])*60,(x[3]-x[9])*60,(x[15]-x[9])*60]))
    return np.concatenate(r)
x=np.concatenate([c0[k] for k in ks]);Dl=np.zeros((M,3))
for tur in range(30):
    x=least_squares(lambda q:kay(q,Dl,0),x,x_scale=np.tile([.02,.02,.02,.3,3,3],5),max_nfev=40).x
    if tur==0: x[3::6]=x[3::6].mean()
    # noktalar: doğrusal en küçük kareler (kameralar sabit)
    A=[];y=[];h=1e-3;J=[(pro(B+Dl+np.eye(3)[q]*h,x[6*j:6*j+6])-pro(B+Dl,x[6*j:6*j+6]))/h for j in range(5) for q in range(3)]
    from scipy.sparse import coo_matrix
    R,C,V,Yv=[],[],[],[];sat=0
    for j,k in enumerate(ks):
        e=G[k][idx]-pro(B+Dl,x[6*j:6*j+6]);w=WG[k]*GO[k]
        for a in(0,1):
            for q in range(3): R.append(sat+np.arange(M));C.append(np.arange(M)*3+q);V.append(J[3*j+q][:,a]*w)
            Yv.append((e[:,a]+sum(J[3*j+q][:,a]*Dl[:,q] for q in range(3)))*w);sat+=M
    lam=max(2.,9.-tur*.3)
    for q in range(3):
        for m in range(6): R+=[sat+np.arange(M)]*2;C+=[np.arange(M)*3+q,kom[:,m]*3+q];V+=[np.full(M,lam),np.full(M,-lam)];Yv.append(np.zeros(M));sat+=M
        R.append(sat+np.arange(M));C.append(np.arange(M)*3+q);V.append(np.full(M,.5));Yv.append(np.zeros(M));sat+=M
    ii=np.where(AY)[0]          # simetri: x ters, y ve z eşit; tam değil, yüzün küçük eğriliği kalır
    for q,sg in((0,1.),(1,-1.),(2,-1.)): R+=[sat+np.arange(len(ii))]*2;C+=[ii*3+q,ay[ii]*3+q];V+=[np.full(len(ii),9.),np.full(len(ii),9.*sg)];Yv.append(np.zeros(len(ii)));sat+=len(ii)
    from scipy.sparse.linalg import spsolve
    S_=coo_matrix((np.concatenate(V),(np.concatenate(R),np.concatenate(C))),shape=(sat,3*M)).tocsr();Dl=spsolve((S_.T@S_).tocsc(),S_.T@np.concatenate(Yv)).reshape(M,3)
for j,k in enumerate(ks): e=(pro(B+Dl,x[6*j:6*j+6])-G[k][idx])[WG[k]>.3];print(k,'yaw %.1f pitch %.1f roll %.1f olcek %.2f'%(*np.degrees(x[6*j:6*j+3]),x[6*j+3]),'hata px',np.hypot(*e.T).mean().round(2))
print('kayma cm ort',np.linalg.norm(Dl,axis=1).mean().round(2),'en cok',np.linalg.norm(Dl,axis=1).max().round(2))
np.savez('uy1.npz',B=B,Dl=Dl,x=x,idx=idx,MER=MER)
