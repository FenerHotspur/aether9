import sys;exec(open('/tmp/cn/bak3.py').read().split("def cek(")[0].replace('\nVN=nrm','\nVN=nrm'));import ctypes
exec(open('/tmp/cn/bak3.py').read()[open('/tmp/cn/bak3.py').read().index('def goz2'):].split("if __name__")[0])
GL=GR[:,::-1].copy()
_r=ctypes.CDLL('/tmp/cn/ras2.so');_f=np.ctypeslib.ndpointer(np.float32,flags='C');_i=np.ctypeslib.ndpointer(np.int32,flags='C');_u=np.ctypeslib.ndpointer(np.uint8,flags='C');_r.ras2.argtypes=[ctypes.c_int,_f,_f,_u,ctypes.c_int,ctypes.c_int,ctypes.c_float,ctypes.c_int,ctypes.c_int,_i,_f,_f]
H_=dict(np.load('sac.npz'));KR=dict(np.load('kirpik.npz'));SA=cv2.imread('sac_a.png',-1);SAL=np.ascontiguousarray(SA[...,3]);BB=None
import os
BB=cv2.imread('T_Beden.png').astype(np.float32) if os.path.exists('T_Beden.png') else cv2.imread('/tmp/disao/A9_03/T_Body_BC.png').astype(np.float32)
SG=np.load('sacgolge.npy') if os.path.exists('sacgolge.npy') else None
L0=np.array([-.50,-.72,.50]);RENK=np.array([.115,.300,.545])                 # BGR doğrusal: bal sarısı
def cek(yaw,W=700,H=860,ol=30.,mer=(0,-2,166.5),pitch=0,uz=90.,sac=True,zem=(.23,.24,.255),SS=3,l=None,ek=None):
    e=kam(N,yaw,pitch,ol,W/2,H/2,np.array(mer),uz);E=e*[SS,SS,1];w,h=W*SS,H*SS;use=np.isin(K['mi'],(0,1,2,3,10));T=K['T'][use];mi=K['mi'][use];U=K['UV'][use]
    a,bb_=np.radians(yaw),np.radians(pitch);R_=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1.]]);Rx=np.array([[1,0,0],[0,np.cos(bb_),-np.sin(bb_)],[0,np.sin(bb_),np.cos(bb_)]]);R_=Rx@R_
    i,z,b=ras(E[T],w,h);ii=np.maximum(i,0);uv=np.einsum('hwk,hwkc->hwc',b,U[ii]);n=np.einsum('hwk,hwkc->hwc',b,VN[T][ii]).astype(np.float32)@R_.T;n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-9;pz=np.einsum('hwk,hwkc->hwc',b,N[T][ii])
    o=np.zeros((h,w,3),np.float32);gy=np.linspace(1.12,.82,h)[:,None,None];o[:]=np.array(zem);o*=gy;m=np.where(i>=0,mi[ii],-1);v=np.array([0,-1.,0]);l=np.array(L0 if l is None else l,float);l/=np.linalg.norm(l);hv=(l+v);hv/=np.linalg.norm(hv);l2=np.array([.8,-.35,.25]);l2/=np.linalg.norm(l2)
    for g,t in((0,BC),(10,BB),(1,D[1].astype('f')),(2,GL),(3,GR)):
        s=m==g
        if not s.any(): continue
        uu=uv[...,0]-(1. if g==10 else 0.);c=ornek(t,uu.astype('f'),1-uv[...,1].astype('f'))[s]/255.;c=c**2.2;nn=n[s];nl=nn@l;hm=.5+.5*nn[:,2];hg=np.ones(s.sum())
        if SG is not None and g in(0,): hg=cv2.remap(SG,(uv[...,0]*1024-.5).astype('f'),((1-uv[...,1])*1024-.5).astype('f'),1)[s]
        if g in(0,10):
            aa=cv2.remap(AO,(uv[...,0]*1024-.5).astype('f'),((1-uv[...,1])*1024-.5).astype('f'),1)[s][:,None] if g==0 else np.ones((s.sum(),1));dd=cv2.remap(DU,(uv[...,0]*2048-.5).astype('f'),((1-uv[...,1])*2048-.5).astype('f'),1)[s] if g==0 else 0
            wr=np.clip((nl+.30)/1.30,0,1)[:,None]*hg[:,None];kk=np.concatenate([wr**1.36,wr**1.20,wr],1);nh=np.clip(nn@hv,0,1);sp=(nh**22*.035+nh**70*.035)*hg+(1-np.clip(nn@v,0,1))**5*.05;ao=aa[:,0]*(.45+.55*hg);kn_=np.clip((nn@l2+.2)/1.2,0,1)[:,None]*.16;o[s]=c*((.20+hm[:,None]*.36)*np.stack([ao**1.3,ao**1.15,ao**.88],1)+kn_*ao[:,None]+kk*1.02*(.35+.65*aa))+(sp*aa[:,0]+dd*(nh**55*.16+.012))[:,None]
        elif g==1: o[s]=c*.35
        else:
            yk=(pz[s]-GM[g][0])@np.array([0,0,1.]);go=(1-.72*np.clip((yk-.10)/.36,0,1))*(1-.35*np.clip((np.abs((pz[s]-GM[g][0])[:,0])-.75)/.5,0,1));o[s]=c*((.36+.52*np.clip((nl+.2)/1.2,0,1))*go)[:,None]
            pi=(pz[s]-GM[g][0])@R_.T;lk=np.array([-.17,0,.20]);r_=np.hypot(pi[:,0]-lk[0],pi[:,2]-lk[2]);o[s]+=(np.clip((.085-r_)/.03,0,1)*.85*(pi[:,1]<0))[:,None]
    if ek: ek(locals())
    if sac:
        eh=kam(H_['P'],yaw,pitch,ol,W/2,H/2,np.array(mer),uz)*[SS,SS,1];th=H_['T'];ih=np.full((h,w),-1,np.int32);bh=np.zeros((h,w,3),np.float32);zz=np.ascontiguousarray(z.copy());_r.ras2(len(th),np.ascontiguousarray(eh[th],np.float32),np.ascontiguousarray(H_['UV'][th],np.float32),SAL,SAL.shape[1],SAL.shape[0],.33,w,h,ih,zz,bh);s=ih>=0;t_=th[ih[s]];bw=bh[s];f=lambda q:np.einsum('nk,nkc->nc',bw,q[t_]);u_=f(H_['UV']);nn=f(H_['N'])@R_.T;tg=f(H_['TG'])@R_.T;nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9;kt=np.einsum('nk,nk->n',bw,H_['kat'][t_]);ss=np.einsum('nk,nk->n',bw,H_['s'][t_]);A=SA[np.clip((u_[:,1]*SA.shape[0]).astype(int),0,SA.shape[0]-1),np.clip((u_[:,0]*SA.shape[1]).astype(int),0,SA.shape[1]-1)].astype(np.float32)/255.
        G=H_['G'][t_] if 'G' in H_ else None;gg=np.einsum('nk,nk->n',bw,G) if G is not None else np.ones(len(t_))
        tel,dr,var=A[:,2],A[:,1],A[:,0];sinl=np.sqrt(np.clip(1-(tg@l)**2,0,1));wr=np.clip((nn@l+.45)/1.45,0,1);th_=tg@hv;s1=np.sqrt(np.clip(1-np.clip(th_-.06+.10*(var-.5),-1,1)**2,0,1))**70;s2=np.sqrt(np.clip(1-np.clip(th_+.12+.12*(var-.5),-1,1)**2,0,1))**18;kok_=np.clip(ss/.10,0,1);co=RENK*(.52+.30*kok_+.42*np.clip(ss-.25,0,1))[:,None]*(.62+.60*var)[:,None]*np.array([1.,1,1]);co=co*(.72+.28*dr)[:,None];gol=(.62+.38*np.clip(kt,0,1))*gg
        o[s]=co*((.22+.34*(.5+.5*nn[:,2]))[:,None]*gol[:,None]+(wr*sinl*1.25*gol)[:,None])+(s1*.10*gol*(wr>.05))[:,None]+co*(s2*1.05*gol*wr)[:,None]
        z=np.where(s,zz,z)
    ek_=kam(KR['P'],yaw,pitch,ol,W/2,H/2,np.array(mer),uz)*[SS,SS,1];ik=np.full((h,w),-1,np.int32);bk=np.zeros((h,w,3),np.float32);zz=np.ascontiguousarray(z.copy()).astype(np.float32);_r.ras2(len(KR['T']),np.ascontiguousarray(ek_[KR['T']],np.float32),np.zeros((len(KR['T']),3,2),np.float32),np.full((2,2),255,np.uint8),2,2,.3,w,h,ik,zz,bk);o[ik>=0]=(.012,.014,.020)
    # hafif ton eğrisi + cilt altı saçılma (küçük yarıçaplı kırmızı bulanıklık)
    cs=(m==0)|(m==10);cs=(cs&~(ih>=0 if sac else np.zeros_like(cs))).astype(np.float32);r=ol*SS*.035
    if r>.8:
        k=cv2.GaussianBlur(o*cs[...,None],(0,0),r);kw=cv2.GaussianBlur(cs,(0,0),r)[...,None];yu=k/np.maximum(kw,1e-3);o=o+(yu-o)*cs[...,None]*np.array([.10,.18,.42])*.9
    o=np.clip(o,0,4);o=o*(1+o/5.)/(1+o*.62)*1.18;o=np.clip(o,0,1)**(1/2.2)*255;return cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA).astype(np.uint8)
