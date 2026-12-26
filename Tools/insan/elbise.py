# 1969 mini elbise: üst beden gövdenin kendi yüzeyinden, etek A kesim; kısa kol, yuvarlak yaka, ince beyaz kemer. Bacaklar ayrı kalır, etek ikiye bölünmez.
import numpy as np,open3d as o3d
from scipy.sparse import coo_matrix
F=np.load('bd_body_LOD1.npz');K=dict(np.load('hd_k.npz'));N=np.load('hd_n.npz')['N'];P=F['P'];T=F['T'];UV=F['UV']
_,b=np.unique(P.round(3),axis=0,return_inverse=True);b=b.ravel();n=b.max()+1;Q=np.zeros((n,3));Q[b]=P;t=b[T];t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
Tn=o3d.core.Tensor;sc=o3d.t.geometry.RaycastingScene();g=np.isin(K['mi'],(0,10));sc.add_triangles(Tn(N.astype('f')),Tn(K['T'][g].astype(np.uint32)))
def uzak(p):
    r=sc.compute_closest_points(Tn(p.astype('f')));c=r['points'].numpy();nn=r['primitive_normals'].numpy();v=p-c;d=np.linalg.norm(v,axis=1);s=np.sign((v*nn).sum(1));s[s==0]=1;return d*s,np.where((d>.03)[:,None],v/np.maximum(d,1e-6)[:,None]*s[:,None],nn)
# kol ekseni: omuz (16.5, z138) -> dirsek (32, z113)
def kol(p): 
    a=np.array([15.5,3.,137.]);e=np.array([33.,3.,112.]);d=(e-a)/np.linalg.norm(e-a);q=p.copy();q[:,0]=np.abs(q[:,0]);s=(q-a)@d;return s
BEL=106.0;c=Q[t].mean(1);s=kol(c);ax=np.abs(c[:,0]);kolda=(ax>16.2)&(s>0)|((ax>14.5)&(s>4)&(c[:,2]<131))
yaka=lambda p:np.where(p[:,1]<-1,129.5+.115*np.abs(p[:,0])**1.92,141.0+.02*np.abs(p[:,0])**2)      # önde yuvarlak yaka, arkada yüksek
sec=(c[:,2]>BEL-1.)&(c[:,2]<yaka(c))&(~kolda|(s<11.5));sec&=~((ax<7.6)&(c[:,2]>143))
tt=t[sec];u=np.unique(tt);g_=np.zeros(n,int)-1;g_[u]=np.arange(len(u));tt=g_[tt];V=Q[u];ed=np.vstack([tt[:,[0,1]],tt[:,[1,2]],tt[:,[2,0]]]);ea=np.vstack([ed,ed[:,::-1]]);A=coo_matrix((np.ones(len(ea)),(ea[:,0],ea[:,1])),shape=(len(V),len(V))).tocsr();A.data[:]=1;dg=np.maximum(np.asarray(A.sum(1)).ravel(),1)
ek=np.sort(ed,1);_,say=np.unique(ek,axis=0,return_counts=True);uq=np.unique(ek,axis=0);kn=np.unique(uq[say==1]);kb=np.zeros(len(V),bool);kb[kn]=True
# kenarlar: yaka eğrisine, kol ağzına ve bele oturtulur
Vk=V[kn];sk=kol(Vk)
for i,v in zip(kn,Vk):
    ss=kol(v[None])[0]
    if v[2]<BEL+2.5: V[i,2]=BEL-1.2
    elif np.abs(v[0])>17 and ss>8: a_=np.array([np.sign(v[0])*.573,0,-.819]);V[i]+=a_*(11.8-ss)
    else:
        for _ in range(4): V[i,2]+=.5*(np.clip(yaka(V[i][None])[0],0,146)-V[i,2])*(abs(V[i,0])<11.5)
pay=np.full(len(V),.55);d,gr=uzak(V);V=V+gr*(pay-d)[:,None]
for k in range(26):                                                              # kumaş gerilir: çukurlar köprülenir, göğüs altı yumuşar
    L=(A@V)/dg[:,None]-V;L[kb]*=0;V=V+.5*L;d,gr=uzak(V);V=V+gr*np.maximum(pay-d,0)[:,None]
# kenar çizgisini komşu kenarla yumuşat
ke=uq[say==1];B_=coo_matrix((np.ones(len(ke)*2),(np.r_[ke[:,0],ke[:,1]],np.r_[ke[:,1],ke[:,0]])),shape=(len(V),len(V))).tocsr();db=np.maximum(np.asarray(B_.sum(1)).ravel(),1)
for k in range(10): L=(B_@V)/db[:,None]-V;V[kb]+=.5*L[kb]
d,gr=uzak(V);V=V+gr*np.maximum(.45-d,0)[:,None]
# etek: halka halka; üst sıra kemerin altında
S=72;Z=np.r_[np.linspace(BEL+.6,96,6),np.linspace(94,69.5,15)];th=np.linspace(0,2*np.pi,S,endpoint=False);Rr=[];vb=N[np.unique(K['T'][K['mi']==10])];cy=-2.6
def halka(z):
    q=vb[(np.abs(vb[:,2]-z)<1.4)&(np.abs(vb[:,0])<21)];q=q[~((np.abs(q[:,0])>17.5)&(z>92))];a=np.arctan2(q[:,1]-cy,q[:,0]);r=np.hypot(q[:,0],q[:,1]-cy);o=np.zeros(S)
    for i,x in enumerate(th): D=np.array([np.cos(x),np.sin(x)]);o[i]=((q[:,:2]-[0,cy])@D).max()       # destek işlevi: dış bükey
    # destekten yarıçap
    pt=np.array([[np.cos(x),np.sin(x)] for x in th]);H=o;R=np.array([min(H[j]/max(1e-6,pt[i]@pt[j]) for j in range(S) if pt[i]@pt[j]>.15) for i in range(S)]);return R
for z in Z: Rr.append(halka(z)+.7)
Rr=np.array(Rr);kal=Z.searchsorted if 0 else int(np.argmin(np.abs(Z-88)));mx=Rr[0].copy();E=[]
for i,z in enumerate(Z):
    mx=np.maximum(mx,Rr[i]) if z<96 else Rr[i];al=max(0,(92-z)/(92-69.5));kiv=1+.055*al+.016*al**1.3*np.sin(6*th+.7)+.010*al*np.sin(11*th+2.);r=mx*kiv+.9*al;E.append(np.stack([r*np.cos(th),cy+r*np.sin(th),np.full(S,z)+.35*al*np.sin(th)],1))
E=np.vstack(E);nz=len(Z);i,j=np.meshgrid(np.arange(nz-1),np.arange(S),indexing='ij');a=i*S+j;b_=i*S+(j+1)%S;TE=np.vstack([np.stack([a,a+S,b_],-1).reshape(-1,3),np.stack([b_,a+S,b_+S],-1).reshape(-1,3)])
# kemer
ks=np.array([(BEL-1.5,.75),(BEL-1.5,1.15),(BEL+1.5,1.15),(BEL+1.5,.75)]);r0=np.maximum(halka(BEL),0)+.35;KM=np.vstack([np.stack([(r0+q)*np.cos(th),cy+(r0+q)*np.sin(th),np.full(S,z)],1) for z,q in ks]);i,j=np.meshgrid(np.arange(3),np.arange(S),indexing='ij');a=i*S+j;b_=i*S+(j+1)%S;TK=np.vstack([np.stack([a,b_,a+S],-1).reshape(-1,3),np.stack([b_,b_+S,a+S],-1).reshape(-1,3)])
np.savez('elbise.npz',V=V,TV=tt,E=E,TE=TE,KM=KM,TK=TK);print('ust',len(tt),'etek',len(TE),'kemer',len(TK),V.min(0).round(1),V.max(0).round(1),E.min(0).round(1),E.max(0).round(1))
