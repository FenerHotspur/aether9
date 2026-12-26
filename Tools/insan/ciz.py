import numpy as np,ctypes,cv2
_l=ctypes.CDLL('/tmp/cn/ras.so');_f=np.ctypeslib.ndpointer(np.float32,flags='C');_i=np.ctypeslib.ndpointer(np.int32,flags='C');_l.ras.argtypes=[ctypes.c_int,_f,ctypes.c_int,ctypes.c_int,_i,_f,_f]
def ras(S,W,H):
    S=np.ascontiguousarray(S,np.float32);i=np.empty((H,W),np.int32);z=np.empty((H,W),np.float32);b=np.zeros((H,W,3),np.float32);_l.ras(len(S),S,W,H,i,z,b);return i,z,b
def kam(P,yaw,pitch,ol,cx,cy,mer,uz=0.):
    """yaw: + baş kendi soluna (resmin sağına) döner. Ön yüz -Y. ol px/cm, uz: kamera uzaklığı cm (0 ortografik)"""
    a,b=np.radians(yaw),np.radians(pitch);Q=P-mer;R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1.]]);Rx=np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]]);Q=Q@(Rx@R).T
    k=ol*(uz/(uz+Q[:,1]) if uz else 1.);return np.stack([cx+Q[:,0]*k,cy-Q[:,2]*k,Q[:,1]],1)
def ornek(im,u,v):
    h,w=im.shape[:2];return cv2.remap(im,(u*w-.5).astype(np.float32),(v*h-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def resim(K,E,D,W,H,zemin=(128,130,130),isik=True):
    i,z,b=ras(E[K['T']],W,H);uv=np.einsum('hwk,hwkc->hwc',b,K['UV'][np.maximum(i,0)]);o=np.zeros((H,W,3),np.uint8);o[:]=zemin;mi=np.where(i>=0,K['mi'][np.maximum(i,0)],-1)
    for m,t in D.items():
        s=mi==m
        if s.any(): c=ornek(t,uv[...,0],1-uv[...,1]);o[s]=c[s]
    if isik:
        t=E[K['T']];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);vn=np.zeros_like(E)
        for k in range(3): np.add.at(vn,K['T'][:,k],n)
        vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9;nn=np.einsum('hwk,hwk->hw',b,np.abs(vn[:,2])[K['T'][np.maximum(i,0)]]);o=np.where((i>=0)[...,None],np.clip(o*(.55+.5*nn)[...,None],0,255),o).astype(np.uint8)
    return o,i,b
