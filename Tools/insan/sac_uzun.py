# uzun sarı saç, 1969: tepe kabarık, yandan ayrık, yana taranmış ön, omuzdan aşağı dalgalı. Teller baş ve omuz yüzeyine çarparak düşer.
import numpy as np,cv2,open3d as o3d
K=dict(np.load('hd_k.npz'));N=np.load('hd_n.npz')['N'];T=K['T'];mi=K['mi'];UV=K['UV'];rg=np.random.default_rng(1969)
sk=np.isin(mi,(0,10));sc=o3d.t.geometry.RaycastingScene();sc.add_triangles(o3d.core.Tensor(N.astype(np.float32)),o3d.core.Tensor(T[sk].astype(np.uint32)))
def uzak(p):
    q=o3d.core.Tensor(p.astype(np.float32));r=sc.compute_closest_points(q);c=r['points'].numpy();n=r['primitive_normals'].numpy();v=p-c;d=np.linalg.norm(v,axis=1);s=np.sign((v*n).sum(1));s[s==0]=1;g=np.where((d>.02)[:,None],v/np.maximum(d,1e-6)[:,None]*s[:,None],n);return d*s,g
# kökler: saçlı deri (doku düzleminde bone çokgeni + ense)
ust=[(100,985),(118,1010),(150,900),(190,745),(250,652),(312,665),(405,650),(440,580),(482,512),(560,443),(650,398),(780,346),(900,326),(1022,310),(1160,331),(1300,370),(1425,432),(1512,503),(1592,592),(1650,645),(1752,657),(1850,722),(1885,850),(1917,1000),(1945,985)]
m=np.zeros((2048,2048),np.uint8);cv2.fillPoly(m,[np.int32([(0,985)]+ust+[(2047,985),(2047,0),(0,0)])],1);m[985:1200,:150]=1;m[985:1200,1895:]=1
c=UV.mean(1);h=(mi==0)&(m[np.clip(((1-c[:,1])*2048).astype(int),0,2047),np.clip((c[:,0]*2048).astype(int),0,2047)]>0)&(N[T].mean(1)[:,2]>162);TH=T[h];a=np.linalg.norm(np.cross(N[TH[:,1]]-N[TH[:,0]],N[TH[:,2]]-N[TH[:,0]]),axis=1);print('sacli ucgen',h.sum(),'alan',a.sum()/2)
def kok(n):
    # seyrek ve düzgün: aday içinden en uzağı seç
    i=rg.choice(len(TH),n*14,p=a/a.sum());u=rg.random((n*14,2));u=np.where((u.sum(1)>1)[:,None],1-u,u);p=N[TH[i,0]]*(1-u.sum(1))[:,None]+N[TH[i,1]]*u[:,:1]+N[TH[i,2]]*u[:,1:];sec=[0];d=np.linalg.norm(p-p[0],axis=1)
    for _ in range(n-1): k=int(d.argmax());sec.append(k);d=np.minimum(d,np.linalg.norm(p-p[k],axis=1))
    return p[sec]
zt=N[TH].max((0,1))[2];AY=1.9                                                 # ayrık çizgisi x (cm, kendi solu)
def tel(P0,kat,boy,ns=36):
    """kat: 0 iç .. 1 dış"""
    n=len(P0);_,g=uzak(P0+0);d0,g=uzak(P0+g*.3);x,y,z=P0.T;ust_=np.clip((z-(zt-9))/7,0,1);yan=np.where(x>AY,1.,-1.);on=np.clip((-y-3.5)/5,0,1)*np.clip((z-(zt-11))/4,0,1)
    ark=np.clip((y-1.)/6,0,1);comb=np.stack([yan*(.45+.35*on)*(1-.80*ark)+rg.normal(0,.09,n),.55-.45*on+.35*ark,.05*on-.55*(1-ust_)-.30*ark],1);d=g*(.10+.10*ust_)[:,None]*(.5+.7*kat)[:,None]+comb;d/=np.linalg.norm(d,axis=1,keepdims=True)
    p=P0+g*.1;L=boy/(ns-1);Q=[p.copy()];kal=(.22+1.15*np.minimum(kat,1.03)*(.30+.70*ust_))      # yüzeyden uzaklık hedefi
    for k in range(1,ns):
        s=k/(ns-1);yol=k*L;gv=np.clip(.10+.030*yol,0,.42)[:,None];d=d+np.array([0,0,-1.])*gv+rg.normal(0,.004,(n,3));d/=np.linalg.norm(d,axis=1,keepdims=True);p=p+d*L[:,None];u,g=uzak(p);bas_=np.clip((p[:,2]-150)/8,0,1);he=np.minimum(kal*np.clip(yol/3.2,0,1),kal)*(.22+.78*np.clip((163-p[:,2])/9,0,1))*bas_+(.30+.75*kat)*(1-bas_);ic=np.maximum(he-u,0);it=ic*np.where(k<6,.55,.8);p=p+g*it[:,None];d=d+g*(it/L)[:,None]*.75
        # yüzü açık tut: önde, yüz ovalinin içine giren tel dışa itilir
        yz=(p[:,1]<-6)&(p[:,2]<zt-7)&(p[:,2]>150);ox=7.1+.6*kat;gir=yz&(np.abs(p[:,0])<ox);sx=np.where(np.abs(p[:,0])>.8,np.sign(p[:,0]),yan);p[gir,0]+=(sx*(ox-np.abs(p[:,0]))*.35)[gir];d/=np.linalg.norm(d,axis=1,keepdims=True)
        # yanlara taşma: saç kütlesi toplanır
        cek=np.clip(np.abs(p[:,0])-(6.9+1.0*kat),0,5)*(p[:,2]<zt-13)*(p[:,2]>141);p[:,0]-=np.sign(p[:,0])*cek*.30
        Q.append(p.copy())
    Q=np.stack(Q,1);from scipy.ndimage import gaussian_filter1d as gf;w_=np.clip(np.arange(ns)/5.,0,1)[None,:,None];Q=Q*(1-w_)+gf(Q,1.9,axis=1,mode='nearest')*w_
    # dalga: çene altından uca büyür; komşu teller aynı evrede
    s=np.linspace(0,1,ns)[None,:,None];ac=np.arctan2(P0[:,0],P0[:,1]+2);t=np.gradient(Q,axis=1);t/=np.linalg.norm(t,axis=2,keepdims=True);dis=Q-np.array([0,-1.,0])*1.;dis[...,2]=0;dis/=np.linalg.norm(dis,axis=2,keepdims=True)+1e-6;yn=np.cross(t,dis);ev=(ac*1.2+rg.normal(0,.30,n))[:,None,None];ar=np.clip((s-.30)/.55,0,1)**1.2;fr=2*np.pi*(s*boy[:,None,None]/12.5)
    Q=Q+yn*np.sin(fr+ev)*1.55*ar+dis*(np.cos(fr+ev)*1.15+.45)*ar
    u,g=uzak(Q.reshape(-1,3));it=np.maximum(.22-u,0)[:,None]*g;return (Q.reshape(-1,3)+it).reshape(Q.shape)
def kart(Q,gen,sut,seg,kat):
    n,ns,_=Q.shape;i=np.linspace(0,ns-1,seg+1);k=np.minimum(i.astype(int),ns-2);f=(i-k)[None,:,None];q=Q[:,k]*(1-f)+Q[:,k+1]*f;t=np.gradient(q,axis=1);t/=np.linalg.norm(t,axis=2,keepdims=True)
    u,g=uzak(q.reshape(-1,3));g=g.reshape(q.shape);mer=np.stack([np.zeros_like(q[...,0]),np.full(q.shape[:2],-1.5),q[...,2]],-1);r=q-mer;r/=np.linalg.norm(r,axis=2,keepdims=True);w=np.clip((q[...,2:]-150)/10,0,1);g=g*w+r*(1-w);b=np.cross(t,g);b/=np.linalg.norm(b,axis=2,keepdims=True)+1e-6;ro=rg.normal(0,.10,n)[:,None,None];b=b*np.cos(ro)+np.cross(t,b)*np.sin(ro);s=i/(ns-1);wd=gen[:,None]*(.62+.55*np.sin(np.pi*np.clip(s*1.15,0,1))**.8)[None];A=q-b*wd[...,None]/2;B=q+b*wd[...,None]/2;V=np.stack([A,B],2).reshape(-1,3);m0=(np.arange(n)*(seg+1)*2)[:,None];j=np.arange(seg)[None]*2;a_,b_,c_,d_=m0+j,m0+j+1,m0+j+2,m0+j+3;T_=np.stack([np.stack([a_,b_,c_],-1),np.stack([b_,d_,c_],-1)],2).reshape(-1,3)
    uu=np.stack([(sut[:,None]+.02)/8+0*s[None],(sut[:,None]+.98)/8+0*s[None]],2);uu=np.where((rg.random(n)<.5)[:,None,None],uu[:,:,::-1],uu);vv=np.repeat(s[None,:,None],2,2)*np.ones((n,1,1));U=np.stack([uu,.004+vv*.992],-1).reshape(-1,2);nr=np.cross(b,t);nr=np.where((nr*g).sum(-1,keepdims=True)<0,-nr,nr);nr=nr*.12+g*.88;nr/=np.linalg.norm(nr,axis=2,keepdims=True);return V,T_,U,np.repeat(nr,2,1).reshape(-1,3),np.repeat(t,2,1).reshape(-1,3),np.repeat(np.repeat(kat[:,None],seg+1,1),2,1).ravel(),np.repeat(np.tile(s,(n,1)),2,1).ravel()

gz=N[TH].mean(1);al=(gz[:,2]<zt-4.5)&((gz[:,1]>-3.)|(np.abs(gz[:,0])>5.6));TH=TH[al];a=a[al]
par=[];say=0
for n,k0,k1,g0,g1,sut,seg in((150,.02,.22,2.6,3.6,(0,1),18),(210,.25,.6,1.8,2.7,(1,2,3),20),(210,.55,.85,1.4,2.2,(3,4,5),22),(70,.7,.95,1.0,1.6,(6,7),22)):
    P0=kok(n);kat=rg.uniform(k0,k1,n);boy=np.clip(rg.normal(37,1.8,n)-np.clip(zt-P0[:,2]-6,0,14)*.75,20,42);Q=tel(P0,kat,boy);yz=((np.abs(Q[...,0])<6.7)&(Q[...,1]<-5)&(Q[...,2]>150)).any(1)|((np.abs(Q[...,0])<5)&(Q[...,1]<-4)&(Q[...,2]>134)&(Q[...,2]<153)).any(1);Q,kat=Q[~yz],kat[~yz];n=len(Q);say+=n;par.append(kart(Q,rg.uniform(g0,g1,n),rg.choice(sut,n).astype(float),seg,kat))
V,TT,UU,NN,TG,KT,SS_=[],[],[],[],[],[],[];o=0
for v,t,u,nn,tg,k,s in par: V.append(v);TT.append(t+o);UU.append(u);NN.append(nn);TG.append(tg);KT.append(k);SS_.append(s);o+=len(v)
V=np.vstack(V);np.savez('sac_uzun.npz',P=V,T=np.vstack(TT),UV=np.vstack(UU),N=np.vstack(NN),TG=np.vstack(TG),kat=np.concatenate(KT),s=np.concatenate(SS_));print('kart',say,'ucgen',sum(len(t) for t in TT),V.min(0).round(1),V.max(0).round(1))
