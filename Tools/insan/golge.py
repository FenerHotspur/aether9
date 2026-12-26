# ortam gölgesi (AO): baş kendi üstüne; kapak altı, burun, dudak, çene, boyun. 1024 doku, 96 ışın
import sys;exec(open('/tmp/cn/uydur.py').read().split('AC=(-55')[0]);import open3d as o3d
K=dict(np.load('hd_k.npz'));P=K['P'];N=np.load('hd_n.npz')['N'];Q=1024;s=np.isin(K['mi'],(0,2,3));T=K['T'][K['mi']==0];U=K['UV'][K['mi']==0];S=np.zeros((len(T),3,3),np.float32);S[...,0]=U[...,0]*Q;S[...,1]=(1-U[...,1])*Q;i,_,b=ras(S,Q,Q);z=np.load('doku_ara.npz');nor=cv2.resize(z['nor'],(Q,Q),interpolation=cv2.INTER_AREA);ii=np.maximum(i,0);pos=np.einsum('hwk,hwkc->hwc',b,N[T][ii]);m=i>=0
sc=o3d.t.geometry.RaycastingScene();sc.add_triangles(o3d.core.Tensor(N.astype(np.float32)),o3d.core.Tensor(K['T'][s].astype(np.uint32)));p=pos[m];n=nor[m];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;rg=np.random.default_rng(1);top=np.zeros(len(p))
for k in range(96):
    d=rg.standard_normal((len(p),3));d/=np.linalg.norm(d,axis=1,keepdims=True);d=d+n*1.02;d/=np.linalg.norm(d,axis=1,keepdims=True);r=np.hstack([p+n*.06+d*.03,d]).astype(np.float32);h=sc.cast_rays(o3d.core.Tensor(r))['t_hit'].numpy();top+=np.clip(h/5.,0,1)**.6
A=np.ones((Q,Q),np.float32);A[m]=top/96;A=cv2.GaussianBlur(A,(0,0),1.1);np.save('AO.npy',A);cv2.imwrite('ao.jpg',A*255)
