# Usta elinden çıkmış katlı kesim (MetaHuman BobLayered kartları) yeni başa oturtulur; kulak altı uzatılır, dalga verilir, omuza çarpar.
import numpy as np,cv2,open3d as o3d,sys
from scipy.interpolate import RBFInterpolator
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
UZUN=float(sys.argv[1]) if len(sys.argv)>1 else 2.9
S=np.load('sac_03_0.npz');K=dict(np.load('hd_k.npz'));N=np.load('hd_n.npz')['N'];P0=K['P'];P=S['P']*(1 if S['P'][:,2].max()>10 else 100);T=S['T'];U=S['UV']
# köşe başına doku: dikişlerde köşe ayrılır
k=np.column_stack([T.ravel(),U.reshape(-1,2).round(5)]);_,ix,iv=np.unique(k,axis=0,return_index=True,return_inverse=True);iv=iv.ravel();PV=P[T.ravel()[ix]];UV=U.reshape(-1,2)[ix].copy();TT=iv.reshape(-1,3);UV[:,1]=1-UV[:,1]
n,l=connected_components(coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(len(P),len(P))));print('kart',n,'ucgen',len(T),PV.min(0).round(1),PV.max(0).round(1));kid=l[T.ravel()[ix]]
# başın kendi kayması saça taşınır
sk=np.unique(K['T'][(K['mi']==0)]);sk=sk[P0[sk][:,2]>158][::5];D=RBFInterpolator(P0[sk],(N-P0)[sk],neighbors=40,kernel='linear',smoothing=.5)(PV);Q=PV+D
# kart boyunca konum: dokuda v ekseni (kök-uç yönü) ile
zk=170.0;alt=np.clip(zk-Q[:,2],0,None);bz=alt.max();f=1+(UZUN-1)*np.clip(alt/bz,0,1)**.55
Q2=Q.copy();Q2[:,2]=np.where(alt>0,zk-alt*f,Q[:,2])
# uzayan bölüm: bobun içe/dışa kıvrımı açılır, boyna ve omuza doğru toplanır
sc=o3d.t.geometry.RaycastingScene();g=np.isin(K['mi'],(0,10));sc.add_triangles(o3d.core.Tensor(N.astype('f')),o3d.core.Tensor(K['T'][g].astype(np.uint32)))
def uzak(p):
    r=sc.compute_closest_points(o3d.core.Tensor(p.astype('f')));c=r['points'].numpy();nn=r['primitive_normals'].numpy();v=p-c;d=np.linalg.norm(v,axis=1);s=np.sign((v*nn).sum(1));s[s==0]=1;return d*s,np.where((d>.03)[:,None],v/np.maximum(d,1e-6)[:,None]*s[:,None],nn)
m=np.clip((162-Q2[:,2])/14,0,1);m=m*m*(3-2*m);Q2[:,0]*=1-.10*m;on=Q2[:,1]<1.5;Q2[:,1]+=np.where(on,-1.,1.)*0
# dalga: karttan karta yavaş değişen evre
ac=np.arctan2(Q[:,0],Q[:,1]+1.5);km=np.zeros(n);np.add.at(km,kid,ac);km/=np.maximum(np.bincount(kid,minlength=n),1);rg=np.random.default_rng(4);ev=km*1.5+rg.normal(0,.22,n);w=np.clip((163-Q2[:,2])/22,0,1)**1.3;fz=2*np.pi*(163-Q2[:,2])/13.5+ev[kid];di=np.stack([np.sin(ac),np.cos(ac),0*ac],1);ya=np.stack([np.cos(ac),-np.sin(ac),0*ac],1);Q2+=ya*(np.sin(fz)*1.25*w)[:,None]+di*((np.cos(fz)*.85+.25)*w)[:,None]
for _ in range(3): d,gr=uzak(Q2);h=.28+.5*(rg.random(n)[kid]);it=np.maximum(h-d,0)*(Q2[:,2]<168);Q2+=gr*it[:,None]
# yön ve normal
v0,v1,v2=[Q2[TT[:,i]] for i in range(3)];u0,u1,u2=[UV[TT[:,i]] for i in range(3)];e1,e2=v1-v0,v2-v0;d1,d2=u1-u0,u2-u0;de=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];tg=(e2*d1[:,:1]-e1*d2[:,:1])/np.where(np.abs(de)<1e-9,1e-9,de)[:,None];tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9;TG=np.zeros_like(Q2)
for i in range(3): np.add.at(TG,TT[:,i],tg)
TG/=np.linalg.norm(TG,axis=1,keepdims=True)+1e-9
mer=np.stack([0*Q2[:,0],np.full(len(Q2),0.),np.minimum(Q2[:,2],171)],1);NN=Q2-mer;NN[:,2]*=np.clip((Q2[:,2]-165)/6,0,1);NN/=np.linalg.norm(NN,axis=1,keepdims=True)+1e-9;NN=NN-TG*(NN*TG).sum(1,keepdims=True);NN/=np.linalg.norm(NN,axis=1,keepdims=True)+1e-9
np.savez('sac.npz',P=Q2,T=TT,UV=UV,N=NN,TG=TG,kat=np.ones(len(Q2)),s=np.clip((178-Q2[:,2])/50,0,1));print('uzun',Q2.min(0).round(1),Q2.max(0).round(1))
A=cv2.imread('/tmp/disao/A9_03/Hair_S_BobLayered_CardsAtlas_Attribute.png',-1);al=A[...,2];cv2.imwrite('sac_a.png',np.dstack([A[...,1],np.full_like(al,255),A[...,1],al]));print('kapsama',(al>84).mean())
