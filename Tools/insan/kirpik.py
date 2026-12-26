# kirpikler: kapak kenarından çıkan kıvrık teller (tek tek, sivri uçlu üçgen şerit)
import numpy as np,sys;sys.path.insert(0,'/tmp/cn')
from ciz import *
K=dict(np.load('hd_k.npz'));N=np.load('hd_n.npz')['N'];T=K['T'];mi=K['mi'];rg=np.random.default_rng(8);u=np.isin(mi,(0,2,3));TT=T[u];m=mi[u];V=[];F=[]
for g,sx in((2,1),(3,-1)):
    q=np.unique(T[mi==g]);c=(N[q].max(0)+N[q].min(0))/2;W=700;ol=220.;e=np.stack([(N[:,0]-c[0])*ol+W/2,W/2-(N[:,2]-c[2])*ol,N[:,1]],1);i,z,b=ras(e[TT],W,W);mm=np.where(i>=0,m[np.maximum(i,0)],-1);goz=(mm==g);kol=[x for x in range(W) if goz[:,x].sum()>6];x0,x1=kol[0],kol[-1];print('goz acikligi cm',(x1-x0)/ol,'yukseklik',goz.sum(0).max()/ol)
    U=[];A=[]
    for x in kol: y=np.where(goz[:,x])[0];U.append((x,y[0]));A.append((x,y[-1]))
    U,A=np.array(U,float),np.array(A,float);k=np.ones(41)/41
    for Z in(U,A): Z[:,1]=np.convolve(np.pad(Z[:,1],20,mode='edge'),k,'valid')
    def tel(Z,n,boy,yuk,kiv,kal):
        for j in range(n):
            t=(j+rg.uniform(.1,.9))/n;t=.04+.94*t;h=t*(len(Z)-1);x,y=Z[int(h)];yy=int(np.clip(y-yuk*5,0,W-1));d=z[yy,int(x)];d=d if d<1e20 else c[1]-1.3;P0=np.array([(x-W/2)/ol+c[0],d-.01,(W/2-y)/ol+c[2]+yuk*.015]);dis=(t if sx>0 else 1-t);yan=(dis-.35)*1.25*sx+rg.normal(0,.10);L=boy*(.62+.62*np.sin(np.pi*np.clip(dis*.80+.12,0,1)))*rg.uniform(.82,1.12);D=np.array([yan*.75,-1.,yuk*.12]);D/=np.linalg.norm(D);up=np.array([0,0,yuk*1.]);s=np.linspace(0,1,6);p=P0+D*(s[:,None]*L*(1-.25*s[:,None]))+up*(kiv*L*s[:,None]**2.1)-np.array([0,0,yuk])*(.10*L*np.sin(np.pi*s)[:,None]);w=kal*(1-s**1.6)*.5+.0008;b_=np.array([1.,0,0])*w[:,None];o=len(V)
            for q_ in range(6): V.append(p[q_]-b_[q_]);V.append(p[q_]+b_[q_])
            for q_ in range(5): F.extend([(o+2*q_,o+2*q_+1,o+2*q_+2),(o+2*q_+1,o+2*q_+3,o+2*q_+2)])
    tel(U,105,.86,1.,.62,.0125);tel(A,46,.42,-1.,.42,.008)
np.savez('kirpik.npz',P=np.array(V),T=np.array(F));print('kirpik ucgen',len(F))
