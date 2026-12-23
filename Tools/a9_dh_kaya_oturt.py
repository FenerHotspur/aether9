# Uzak yuz arazisindeki kayalari zemine oturtur (GLB icinde): python3 Tools/a9_dh_kaya_oturt.py [yaz]
import pygltflib,numpy as np,sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def oku(f):
    g=pygltflib.GLTF2().load(f); b=g.binary_blob(); p=g.meshes[0].primitives[0]
    def acc(i):
        a=g.accessors[i]; v=g.bufferViews[a.bufferView]; t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a.componentType]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a.type]
        o=(v.byteOffset or 0)+(a.byteOffset or 0); return np.frombuffer(b,t,a.count*n,o).reshape(-1,n)
    return g,acc,p
import sys,glob,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.interpolate import LinearNDInterpolator
yaz='yaz' in sys.argv; B=[];Bx=[]
for f in sorted(glob.glob('Kaynak_Varliklar/DarkHorizon/Arazi/*Ay_M_*.glb')):
    g,acc,p=oku(f); pa=g.accessors[p.attributes.POSITION]
    V=acc(p.attributes.POSITION).copy(); I=acc(p.indices).reshape(-1,3).astype(int)
    u,inv=np.unique(np.round(V,3),axis=0,return_inverse=True); inv=inv.ravel(); J=inv[I]
    n=len(u); m=coo_matrix((np.ones(len(J)*2),(np.r_[J[:,0],J[:,1]],np.r_[J[:,1],J[:,2]])),(n,n)); k,l=connected_components(m,False); c=np.bincount(l); big=c.argmax()
    L=l[inv]; Z=V[L==big]; T=u[l==big]
    # ust yuzey: etek dusukleri disarida (ayni xz'de en yuksek)
    o=np.lexsort((-T[:,1],np.round(T[:,2],2),np.round(T[:,0],2))); T=T[o]; q=np.r_[True,np.any(np.abs(np.diff(T[:,[0,2]],axis=0))>.02,axis=1)]; T=T[q]
    li=LinearNDInterpolator(T[:,[0,2]],T[:,1])
    for r in range(k):
        if r==big: continue
        s=np.where(L==r)[0]
        if len(s)==0: continue
        P=V[s]; h=li(P[:,[0,2]]); 
        if np.isnan(h).any(): h=np.where(np.isnan(h),np.nanmean(h) if not np.isnan(h).all() else np.nan,h)
        if np.isnan(h).all(): continue
        size=np.ptp(P[:,1]); d=P[:,1]-h
        # alt yarinin en dusuk zemin noktasina gore bosluk: etrafinda gomulu olmali
        c0=P[:,[0,2]].mean(0); gap=P[:,1].min()-np.min(h); B.append((gap,size,c0[0],c0[1],np.ptp(P[:,0])))
        want=-0.28*size   # taban, altindaki en alcak zeminin %28 boyu altinda
        if gap>want*0.5:
            V[s,1]+=want-gap; Bx.append(gap)
    if yaz:
        v=g.bufferViews[pa.bufferView]; o=(v.byteOffset or 0)+(pa.byteOffset or 0); b=bytearray(g.binary_blob()); b[o:o+V.nbytes]=V.astype('<f4').tobytes()
        pa.min=V.min(0).tolist(); pa.max=V.max(0).tolist(); g.set_binary_blob(bytes(b)); g.save(f)
B=np.array(B); print(len(B),'kaya; havada',(B[:,0]>.02).sum(),'en cok %.2f m'%B[:,0].max(),'duzelen',len(Bx)); 
i=np.argsort(-B[:,0])[:8]; print(np.round(B[i],2)); print('boy',np.round(np.percentile(B[:,1],[5,50,95,100]),2),'bosluk',np.round(np.percentile(B[:,0],[5,25,50,75,95]),2))
