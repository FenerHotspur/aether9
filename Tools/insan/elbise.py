# 1969 mini elbise: üst beden gövdenin kendi yüzeyinden, etek A kesim; kısa kol, yuvarlak yaka, ince beyaz kemer. Bacaklar ayrı kalır, etek ikiye bölünmez.
import numpy as np,open3d as o3d
from scipy.sparse import coo_matrix
F=np.load('bd_tam_LOD1.npz');K=dict(np.load('hd_k.npz'));N=np.load('hd_n.npz')['N'];P=F['P'];T=F['T'];UV=F['UV']
_,b=np.unique(P.round(3),axis=0,return_inverse=True);b=b.ravel();n=b.max()+1;Q=np.zeros((n,3));Q[b]=P;t=b[T];_cc=__import__('scipy.sparse.csgraph',fromlist=['x']).connected_components(coo_matrix((np.ones(2*len(t)),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(n,n)))[1];t=t[_cc[t[:,0]]==np.bincount(_cc[t[:,0]]).argmax()];t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
Tn=o3d.core.Tensor;sc=o3d.t.geometry.RaycastingScene();g=np.isin(K['mi'],(0,10));sc.add_triangles(Tn(N.astype('f')),Tn(K['T'][g].astype(np.uint32)))
def uzak(p):
    r=sc.compute_closest_points(Tn(p.astype('f')));c=r['points'].numpy();nn=r['primitive_normals'].numpy();v=p-c;d=np.linalg.norm(v,axis=1);s=np.sign((v*nn).sum(1));s[s==0]=1;return d*s,np.where((d>.03)[:,None],v/np.maximum(d,1e-6)[:,None]*s[:,None],nn)
# kol ekseni: omuz (16.5, z138) -> dirsek (32, z113)
def kol(p): 
    a=np.array([15.5,3.,137.]);e=np.array([33.,3.,112.]);d=(e-a)/np.linalg.norm(e-a);q=p.copy();q[:,0]=np.abs(q[:,0]);s=(q-a)@d;return s
BEL=109.0;c=Q[t].mean(1);s=kol(c);ax=np.abs(c[:,0]);kolda=(ax>16.2)&(s>0)|((ax>14.5)&(s>4)&(c[:,2]<131))
yaka=lambda p:np.where(p[:,1]<1.5,136.2+.0125*np.abs(p[:,0])**3.0,144.2+.004*np.abs(p[:,0])**3)      # önde yuvarlak yaka, arkada yüksek
sec=(c[:,2]>BEL-1.)&(c[:,2]<yaka(c))&(~kolda|(s<11.5));sec&=~((ax<8.2)&(c[:,2]>144.5))&(c[:,2]<151)
tt=t[sec];u=np.unique(tt);g_=np.zeros(n,int)-1;g_[u]=np.arange(len(u));tt=g_[tt];V=Q[u];ed=np.vstack([tt[:,[0,1]],tt[:,[1,2]],tt[:,[2,0]]]);ea=np.vstack([ed,ed[:,::-1]]);A=coo_matrix((np.ones(len(ea)),(ea[:,0],ea[:,1])),shape=(len(V),len(V))).tocsr();A.data[:]=1;dg=np.maximum(np.asarray(A.sum(1)).ravel(),1)
ek=np.sort(ed,1);_,say=np.unique(ek,axis=0,return_counts=True);uq=np.unique(ek,axis=0);kn=np.unique(uq[say==1]);kb=np.zeros(len(V),bool);kb[kn]=True
# kenarlar: yaka eğrisine, kol ağzına ve bele oturtulur
Vk=V[kn];sk=kol(Vk)
for i,v in zip(kn,Vk):
    ss=kol(v[None])[0]
    if v[2]<BEL+2.5: V[i,2]=BEL-1.2
    elif np.abs(v[0])>17 and ss>8: a_=np.array([np.sign(v[0])*.573,0,-.819]);V[i]+=a_*(11.8-ss)
    else:
        for _ in range(4): V[i,2]+=.5*(np.clip(yaka(V[i][None])[0],0,150)-V[i,2])*(abs(V[i,0])<10.5)
pay=np.full(len(V),.55);d,gr=uzak(V);V=V+gr*(pay-d)[:,None]
for k in range(26):                                                              # kumaş gerilir: çukurlar köprülenir, göğüs altı yumuşar
    L=(A@V)/dg[:,None]-V;L[kb]*=0;V=V+.5*L;d,gr=uzak(V);V=V+gr*np.maximum(pay-d,0)[:,None]
# kenar çizgisini komşu kenarla yumuşat
ke=uq[say==1];B_=coo_matrix((np.ones(len(ke)*2),(np.r_[ke[:,0],ke[:,1]],np.r_[ke[:,1],ke[:,0]])),shape=(len(V),len(V))).tocsr();db=np.maximum(np.asarray(B_.sum(1)).ravel(),1)
for k in range(10): L=(B_@V)/db[:,None]-V;V[kb]+=.5*L[kb]
d,gr=uzak(V);V=V+gr*np.maximum(.45-d,0)[:,None]
# etek: halka halka; üst sıra kemerin altında
S=72;Z=np.r_[np.linspace(BEL+.6,96,8),np.linspace(94,68.5,15)];th=np.linspace(0,2*np.pi,S,endpoint=False);Rr=[];vb=N[np.unique(K['T'][K['mi']==10])];cy=-2.6
def halka(z):
    q=vb[(np.abs(vb[:,2]-z)<1.4)&(np.abs(vb[:,0])<20.6)];a=np.arctan2(q[:,1]-cy,q[:,0]);r=np.hypot(q[:,0],q[:,1]-cy);o=np.zeros(S)
    for i,x in enumerate(th): D=np.array([np.cos(x),np.sin(x)]);o[i]=((q[:,:2]-[0,cy])@D).max()       # destek işlevi: dış bükey
    # destekten yarıçap
    pt=np.array([[np.cos(x),np.sin(x)] for x in th]);H=o;R=np.array([min(H[j]/max(1e-6,pt[i]@pt[j]) for j in range(S) if pt[i]@pt[j]>.15) for i in range(S)]);return R
for z in Z: Rr.append(halka(z)+.7)
Rr=np.array(Rr);kal=Z.searchsorted if 0 else int(np.argmin(np.abs(Z-88)));mx=Rr[0].copy();E=[]
for i,z in enumerate(Z):
    mx=np.maximum(mx,Rr[i]) if z<97 else Rr[i];al=max(0,(92-z)/(92-68.5));kiv=1+.055*al+.016*al**1.3*np.sin(6*th+.7)+.010*al*np.sin(11*th+2.);r=mx*kiv+.9*al;E.append(np.stack([r*np.cos(th),cy+r*np.sin(th),np.full(S,z)+.35*al*np.sin(th)],1))
E=np.vstack(E);nz=len(Z);i,j=np.meshgrid(np.arange(nz-1),np.arange(S),indexing='ij');a=i*S+j;b_=i*S+(j+1)%S;TE=np.vstack([np.stack([a,a+S,b_],-1).reshape(-1,3),np.stack([b_,a+S,b_+S],-1).reshape(-1,3)])
# kemer
ks=np.array([(BEL-1.5,.75),(BEL-1.5,1.15),(BEL+1.5,1.15),(BEL+1.5,.75)]);r0=np.maximum(halka(BEL),0)+.35;KM=np.vstack([np.stack([(r0+q)*np.cos(th),cy+(r0+q)*np.sin(th),np.full(S,z)],1) for z,q in ks]);i,j=np.meshgrid(np.arange(3),np.arange(S),indexing='ij');a=i*S+j;b_=i*S+(j+1)%S;TK=np.vstack([np.stack([a,b_,a+S],-1).reshape(-1,3),np.stack([b_,b_+S,a+S],-1).reshape(-1,3)])
np.savez('elbise.npz',V=V,TV=tt,E=E,TE=TE,KM=KM,TK=TK);print('ust',len(tt),'etek',len(TE),'kemer',len(TK),V.min(0).round(1),V.max(0).round(1),E.min(0).round(1),E.max(0).round(1))
# ayakkabı: krem, alçak topuklu 1960'lar pabucu. Ayağın dış hattından halka halka: burun kapalı, arkada açık ağız
hv=N[np.unique(K['T'][K['mi']==10])];AV,AT=[],[]
for sg in(1,-1):
    f=hv[(hv[:,2]<9)&(hv[:,0]*sg>0)].copy();f[:,0]*=sg;Y=np.r_[np.linspace(-22.6,-20,5),np.linspace(-19,4.6,22),[5.6,6.3]];ax_=np.array([.0,1.]);rg_=[];NP=21
    yy=np.clip(Y,-20.6,5.0);lo,hi,tz=[],[],[]
    for y in yy: q=f[(np.abs(f[:,1]-y)<1.1)&(f[:,2]<5.5)];lo.append(q[:,0].min());hi.append(q[:,0].max());q=f[(np.abs(f[:,1]-y)<1.1)];tz.append(q[:,2].max())
    g3=lambda v:np.convolve(np.pad(v,2,mode='edge'),[.1,.22,.36,.22,.1],'valid');lo,hi,tz=g3(np.array(lo)),g3(np.array(hi)),g3(np.array(tz));cx=(lo+hi)/2;hw=(hi-lo)/2+.40;uc=np.clip((Y+22.9)/3.2,.04,1)**.55;hw=hw*uc;arka=np.clip((6.6-Y)/1.9,.12,1)**.5;hw*=arka
    for i,y in enumerate(Y):
        kap=np.clip((-12.2-y)/1.4,0,1);tepe=max(1.5,min(tz[i],5.4)+.45)*np.clip(uc[i]*1.15,.45,1);agiz=np.interp(y,[-13,-9,-3,1,6],[4.3,3.2,3.3,4.6,6.6]);alt=-.35;P_=[]
        for t_ in np.linspace(-1,1,NP):
            # süper elips kesit: aşağıda düz taban
            an=t_*np.pi;x=np.sin(an);z_=-np.cos(an)                     # an=0 taban ortası, ±pi tepe
            xx=np.sign(x)*abs(x)**.72*hw[i];zz=alt+(z_+1)/2*(tepe-alt);
            if z_<-.35: zz=alt+max(0,(abs(xx)/hw[i]-.80))*.9
            ac=np.array([cx[i]+xx,y,zz])
            if kap<1:                                                           # açık ağız: üstteki yarım ağız çizgisine iner
                u_=abs(t_);yan=np.array([cx[i]+np.sign(t_)*hw[i]*np.interp(u_,[0,.35,.55,1],[0,.86,1.,.90]),y,np.interp(u_,[0,.35,.45,1],[alt,alt,alt+.35,agiz])]);ac=ac*kap+yan*(1-kap)
            P_.append(ac)
        rg_.append(P_)
    R_=np.array(rg_);nr=len(R_);o=len(AV) and sum(len(q) for q in AV) or 0;V_=R_.reshape(-1,3);V_=np.vstack([V_,R_[0].mean(0)-[0,.25,0],R_[-1].mean(0)+[0,.15,0]]);d,gr=uzak(V_*[sg,1,1]);
    i,j=np.meshgrid(np.arange(nr-1),np.arange(NP-1),indexing='ij');a=(i*NP+j).ravel();T_=np.vstack([np.stack([a,a+1,a+NP],1),np.stack([a+1,a+NP+1,a+NP],1)]);k0=nr*NP;T_=np.vstack([T_,[[k0,q+1,q] for q in range(NP-1)],[[k0+1,(nr-1)*NP+q,(nr-1)*NP+q+1] for q in range(NP-1)]])
    ek=[]
    for q in range(nr-1):
        if Y[q+1]<-12.9: ek+=[[q*NP,(q+1)*NP,(q+1)*NP+NP-1],[q*NP,(q+1)*NP+NP-1,q*NP+NP-1]]
    for q in range(NP//2): b0=(nr-1)*NP;ek+=[[b0+q,b0+q+1,b0+NP-1-q],[b0+q+1,b0+NP-2-q,b0+NP-1-q]]
    T_=np.vstack([T_,ek])
    # topuk: 1,4 cm blok zaten tabanda; ayrı kutu
    V_=V_*[sg,1,1]
    if sg<0: T_=T_[:,::-1]
    for _ in range(3): d,gr=uzak(V_);m_=(V_[:,2]>.6);V_+=gr*np.maximum(.20-d,0)[:,None]*m_[:,None]
    AV.append(V_);AT.append(T_+o)
A2=np.vstack(AV);tt2=np.vstack(AT)
np.savez('elbise.npz',V=V,TV=tt,E=E,TE=TE,KM=KM,TK=TK,A2=A2,TA=tt2);print('ayakkabi',len(tt2))
