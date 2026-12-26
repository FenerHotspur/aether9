# ön izleme: oyundaki cilt malzemesine yakın ışık (yarım sarma + göz parlaması)
import sys;exec(open('/tmp/cn/uydur.py').read().split('AC=(-55')[0])
K=dict(np.load('hd_k.npz'));P=K['P'];N=np.load('hd_n.npz')['N'];BC=cv2.imread('T_BC.png').astype(np.float32);AO=np.load('AO.npy');DU=np.load('du.npy').astype(np.float32);NM=cv2.imread('/tmp/disao/A9_03/T_Head_LOD3_N.png')
q=P.round(3);_,bir=np.unique(q,axis=0,return_inverse=True);bir=bir.ravel()
def nrm(N):
    T=K['T'];fn=np.cross(N[T[:,1]]-N[T[:,0]],N[T[:,2]]-N[T[:,0]]);a=np.zeros((bir.max()+1,3))
    for k in range(3): np.add.at(a,bir[T[:,k]],fn)
    v=a[bir];return v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-9)
VN=nrm(N);sk=np.unique(K['T'][K['mi']==0])
if (VN[sk]*(N[sk]-N[sk].mean(0))).sum()<0: VN=-VN
def cek(yaw,W=700,H=860,ol=30.,mer=(0,-2,166.5),pitch=0,uz=90.):
    e=kam(N,yaw,pitch,ol,W/2,H/2,np.array(mer),uz);SS=2;E=e*[SS,SS,1];w,h=W*SS,H*SS;T=K['T'];use=np.isin(K['mi'],(0,1,2,3,10));T=T[use];mi=K['mi'][use];U=K['UV'][use]
    i,z,b=ras(E[T],w,h);ii=np.maximum(i,0);uv=np.einsum('hwk,hwkc->hwc',b,U[ii]);n=np.einsum('hwk,hwkc->hwc',b,VN[T][ii]).astype(np.float32);a=np.radians(yaw);R_=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1.]]);n=n@R_.T;n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-9
    o=np.zeros((h,w,3),np.float32);o[:]=(.30,.31,.33);m=np.where(i>=0,mi[ii],-1);pz=np.einsum('hwk,hwkc->hwc',b,N[T][ii]);v=np.array([0,-1.,0]);l=np.array([-.45,-.75,.55]);l/=np.linalg.norm(l);hv=(l+v);hv/=np.linalg.norm(hv)
    for g,t in((0,BC),(1,D[1].astype('f')),(2,GL),(3,GR)):
        s=m==g
        if not s.any(): continue
        c=ornek(t,uv[...,0].astype('f'),1-uv[...,1].astype('f'))[s]/255.;c=c**2.2;nn=n[s];nl=nn@l;hm=.5+.5*nn[:,2]
        if g==0:
            aa=cv2.remap(AO,(uv[...,0]*1024-.5).astype('f'),((1-uv[...,1])*1024-.5).astype('f'),1)[s][:,None];dd=cv2.remap(DU,(uv[...,0]*2048-.5).astype('f'),((1-uv[...,1])*2048-.5).astype('f'),1)[s]
            wr=np.clip((nl+.42)/1.42,0,1)[:,None];kk=np.concatenate([wr**1.28,wr**1.16,wr],1);sp=np.clip(nn@hv,0,1)**26*.05+(1-np.clip(nn@v,0,1))**4*.05;o[s]=c*(.30+hm[:,None]*.42+kk*.85)*1.0*np.stack([aa[:,0]**1.25,aa[:,0]**1.12,aa[:,0]**.85],1)+(sp*aa[:,0]+dd*(np.clip(nn@hv,0,1)**60*.22))[:,None]
        elif g==1: o[s]=c*.5
        else:
            yk=(pz[s]-GM[g][0])@np.array([0,0,1.]);go=1-.55*np.clip((yk+.0-.12)/.42,0,1)            # üst kapağın gölgesi
            o[s]=c*((.42+.5*np.clip(nl,0,1))*go)[:,None]+(np.clip(nn@hv,0,1)**500*1.5)[:,None]
    o=np.clip(o,0,1)**(1/2.2)*255;return cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA).astype(np.uint8)
def goz2(s):
    """gri mavi iris: ışınsal lif, koyu dış halka, açık iç halka; ak: tabanın damarı, sıcak beyaz, köşeye doğru pembe"""
    t=goz(s).astype(np.float32);h=t.shape[0];y,x=np.mgrid[:h,:h].astype(np.float32);dx,dy=x-h/2,y-h/2;r=np.hypot(dx,dy)/h;a=np.arctan2(dy,dx);rg=np.random.default_rng(3 if s=='L' else 4);RI=.158
    def lif(n,sg): z=rg.standard_normal((n,8)).astype(np.float32);z=np.vstack([z,z[:4]]);z=cv2.resize(z,(256,h),interpolation=cv2.INTER_CUBIC);return cv2.remap(z,(r/RI*255).astype('f'),((a+np.pi)/(2*np.pi)*n/(n+4)*h).astype('f'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*sg
    q=r/RI;f=lif(150,.10)+lif(60,.10)+lif(320,.05);ic=np.exp(-((q-.47)/.13)**2);iris=np.array([120,117,104.])[None,None]*(1+f)[...,None]+ic[...,None]*np.array([8,26,34.])*(1+2*f)[...,None];iris=iris*(1-.62*np.clip((q-.80)/.2,0,1)**1.5)[...,None];pp=np.clip((.33-q)/.035+.5,0,1)[...,None];iris=iris*(1-pp)+9*pp
    ak=np.where((r>.19)[...,None],t,0);bl=cv2.GaussianBlur(ak,(0,0),40)/np.maximum(cv2.GaussianBlur((r>.19).astype('f'),(0,0),40),1e-3)[...,None];dt=np.where((r>.2)[...,None],t-bl,0);bb=np.array([186,192,203.])+dt.mean(2,keepdims=True)*.35-np.array([20,20,3.])*np.clip((r-.24)/.14,0,1)[...,None]
    w=np.clip((RI-r)/.012+.5,0,1)[...,None];return np.clip(bb*(1-w)+iris*w,0,255).astype(np.float32)
GM={m:((N[np.unique(K['T'][K['mi']==m])].max(0)+N[np.unique(K['T'][K['mi']==m])].min(0))/2,) for m in(2,3)}
GL,GR=goz2('L'),goz2('R')
if __name__=='__main__':
    cv2.imwrite('b3.jpg',np.hstack([cek(y) for y in(-60,-28,0,28)]))
