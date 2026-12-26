# saçın yüze ve kendine düşürdüğü gölge
import sys,numpy as np,cv2,open3d as o3d;sys.path.insert(0,'/tmp/cn');from ciz import ras
K=dict(np.load('hd_k.npz'));N=np.load('hd_n.npz')['N'];H=dict(np.load('sac.npz'));z=np.load('doku_ara.npz');Q=512;s=K['mi']==0;T=K['T'][s];U=K['UV'][s];S=np.zeros((len(T),3,3),np.float32);S[...,0]=U[...,0]*Q;S[...,1]=(1-U[...,1])*Q;i,_,b=ras(S,Q,Q);nor=cv2.resize(z['nor'],(Q,Q),interpolation=cv2.INTER_AREA);ii=np.maximum(i,0);pos=np.einsum('hwk,hwkc->hwc',b,N[T][ii]);m=i>=0
Tn=o3d.core.Tensor;sc=o3d.t.geometry.RaycastingScene();sc.add_triangles(Tn(H['P'].astype('f')),Tn(H['T'].astype(np.uint32)));sb=o3d.t.geometry.RaycastingScene();k=np.isin(K['mi'],(0,10));sb.add_triangles(Tn(N.astype('f')),Tn(K['T'][k].astype(np.uint32)));rg=np.random.default_rng(1)
def ao(p,n,sah,M,ic):
    top=np.zeros(len(p))
    for _ in range(M):
        d=rg.standard_normal((len(p),3));d/=np.linalg.norm(d,axis=1,keepdims=True);d=d+n*1.02+[0,-.15,.25];d/=np.linalg.norm(d,axis=1,keepdims=True);h=sah.cast_rays(Tn(np.hstack([p+n*ic+d*.05,d]).astype('f')))['t_hit'].numpy();top+=np.clip(h/7.,0,1)**.7
    return top/M
p=pos[m];n=nor[m];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;A=np.ones((Q,Q),np.float32);A[m]=ao(p,n,sc,48,.1);np.save('sacgolge.npy',cv2.resize(cv2.GaussianBlur(A,(0,0),2.),(1024,1024)))
# saçın kendi gölgesi: dış yöne doğru açıklık
P=H['P'];G=np.clip(.25*ao(P,H['N'],sc,40,.35)+.75*ao(P,H['N'],sc,40,.6),0,1);G=.30+.70*np.clip(G*1.5,0,1);np.savez('sac.npz',**{**H,'G':G});print('golge',A[m].mean(),G.mean())
