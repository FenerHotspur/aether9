# yüksek çözünürlüklü yüz: FullBody LOD0'ın baş kısmı (aynı kişi, aynı yer). Kayma alanı oraya taşınır.
import numpy as np
from scipy.spatial import cKDTree
F=np.load('bd_tam_LOD0.npz');K=dict(np.load('kafa_03.npz'));P=F['P'];T=F['T']
# bağlı parçalar
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
_,b=np.unique(P.round(3),axis=0,return_inverse=True);b=b.ravel();t=b[T];n=b.max()+1;e=np.vstack([t[:,[0,1]],t[:,[1,2]]]);k,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)));lt=l[t[:,0]]
uv=F['UV'];ky=cKDTree(K['P'][np.unique(K['T'][K['mi']==0])])
for i in np.argsort(-np.bincount(lt))[:16]:
    s=lt==i;v=np.unique(T[s]);d=ky.query(P[v])[0];print(i,'ucgen',s.sum(),P[v].min(0).round(1),P[v].max(0).round(1),'uv',uv[s].min((0,1)).round(2),uv[s].max((0,1)).round(2),'yuze uzaklik',d.mean().round(3),d.max().round(2))
from scipy.interpolate import RBFInterpolator
Pl=K['P'];N=np.load('uy2.npz')['P'];DE=N-Pl;D=np.load('uy2.npz')['PG']-Pl
par=lt;bas=(par==0)&(uv[...,0].max(1)<=1.0001);bed=(par==0)&~bas;print('bas',bas.sum(),'beden',bed.sum(),'bas z',P[np.unique(T[bas])].min(0).round(1))
e2=np.vstack([T[bas][:,[0,1]],T[bas][:,[1,2]]]);k2,l2=connected_components(coo_matrix((np.ones(len(e2)),(e2[:,0],e2[:,1])),shape=(len(P),len(P))));lb=l2[T[bas][:,0]]
sy=np.bincount(lb);kab=np.zeros(bas.sum(),bool)
for i in np.argsort(-sy)[:8]:
    if sy[i]<20: continue
    v=np.unique(T[bas][lb==i]);print('  alt parca',sy[i],P[v].min(0).round(1),P[v].max(0).round(1))
    if np.ptp(P[v][:,2])<6 and np.abs(P[v][:,2].mean()-168.2)<1.5 and sy[i]>60: kab|=lb==i
mi=np.full(len(T),9);mi[np.where(bas)[0]]=np.where(kab,4,0);mi[bed]=10;mi[par==60]=1;mi[par==30]=3;mi[par==94]=2;mi[np.isin(par,(64,62))]=8;mi[np.isin(par,(31,89))]=6
kucuk=np.bincount(lt)[lt]<=60;mi[kucuk]=5                                     # kirpik şeritleri
ku=np.array([P[np.unique(T[lt==i])].mean(0) for i in np.unique(lt[kucuk])]);print('kirpik seridi',len(ku),'z',ku[:,2].min().round(1),ku[:,2].max().round(1),'diger',np.bincount(mi))
S=np.zeros_like(P);sk=np.unique(K['T'][K['mi']==0]);_,u=np.unique(Pl[sk].round(3),axis=0,return_index=True);sk=sk[u]
R=RBFInterpolator(Pl[sk],D[sk],kernel='linear',neighbors=28,smoothing=.02)
v=np.unique(T[(mi==0)|(mi==5)|(mi==4)]);S[v]=R(P[v])
# boyundan bedene geçişte kayma söner
for m,kk in((2,2),(3,3),(1,1)):
    a=np.unique(K['T'][K['mi']==kk]);q=np.unique(T[mi==m]);S[q]=np.median(DE[a],axis=0)
for m in(6,8): q=np.unique(T[mi==m]);S[q]=R(P[q]) if m==6 else np.median(DE[np.unique(K['T'][K['mi']==1])],axis=0)
vb=np.unique(T[mi==10]);z=P[vb][:,2];S[vb]=R(P[vb])*np.clip((z-138)/9,0,1)[:,None]*(np.abs(P[vb][:,0])<16)[:,None]
H=P+S
# göz küresi: kapaklar yine küreye oturur
nb=b.max()+1
for m in(2,3):
    q=np.unique(T[mi==m]);c=(H[q].max(0)+H[q].min(0))/2;c0=(P[q].max(0)+P[q].min(0))/2;r=np.ptp(H[q][:,0])/2;kv=np.unique(T[mi==0]);d0=np.linalg.norm(P[kv]-c0,axis=1);k_=kv[d0<r+.45];yon=(P[k_]-c0);on=np.clip((-yon[:,1]/r-.25)/.2,0,1);w=H[k_]-c;d=np.linalg.norm(w,axis=1);h0=np.linalg.norm(P[k_]-c0,axis=1);ast=h0<r+.004;f=np.clip((r+.45-h0)/.30,0,1)*on;f=np.where(ast,1.,f);hd=np.where(ast,np.minimum(h0,r-.02),np.maximum(h0,r+.012));H[k_]=c+w/d[:,None]*(d*(1-f)+hd*f)[:,None];print('goz',c.round(2),'r',r.round(3),len(k_),'astar',ast.sum())
np.savez('hd_k.npz',P=P,T=T,mi=mi,UV=uv,W=b);np.savez('hd_n.npz',N=H)
