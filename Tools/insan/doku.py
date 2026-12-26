# 3. adım: cilt dokusu. Her doku noktası beş resimden, en dik bakan açı ağırlıklı; saç bonesi ve boşluklar taban ciltten (renk uydurulur); gözenek taban dokunun ince ayrıntısından.
import sys;exec(open('/tmp/cn/uydur.py').read().split('AC=(-55')[0]);UZ=180.
exec(open('/tmp/cn/uydur.py').read().split("UZ=180.\n")[1].split("def gor")[0])
Z=np.load('uy2.npz');K=dict(np.load('hd_k.npz'));P=K['P'];N=np.load('hd_n.npz')['N'];KM={k:Z['c_'+k] for k in('s3','on','r3','sp','rp')};KA='/home/claude/aether9/Kaynak_Varliklar/Paketler_2612/connie/asil/02_kafa_bes_aci.jpg'
R=2048;s=K['mi']==0;T=K['T'][s];U=K['UV'][s];S=np.zeros((len(T),3,3),np.float32);S[...,0]=U[...,0]*R;S[...,1]=(1-U[...,1])*R
i,_,b=ras(S,R,R);dolu=i>=0;ii=np.maximum(i,0);pos=np.einsum('hwk,hwkc->hwc',b,N[T][ii]).astype(np.float32)
fn=np.cross(N[T[:,1]]-N[T[:,0]],N[T[:,2]]-N[T[:,0]]);vn=np.zeros_like(N)
from scipy.spatial import cKDTree
q=P.round(3);_,bir=np.unique(q,axis=0,return_inverse=True);bir=bir.ravel();acc=np.zeros((bir.max()+1,3))
for k in range(3): np.add.at(acc,bir[T[:,k]],fn)
vn=acc[bir];vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9
if (vn[np.unique(T)]*(N[np.unique(T)]-N[np.unique(T)].mean(0))).sum()<0: vn=-vn
nor=np.einsum('hwk,hwkc->hwc',b,vn[T][ii]);nor/=np.linalg.norm(nor,axis=2,keepdims=True)+1e-9
I0=cv2.imread(KA)[130:612];BO=dict(sp=(0,269),s3=(269,538),on=(538,806),r3=(806,1075),rp=(1075,1344))
top=np.zeros((R,R,3),np.float32);ag=np.zeros((R,R),np.float32);ktm={}
for k,c in KM.items():
    a,e=BO[k];F=I0[:,a:e];h,w=F.shape[:2]
    hsv=cv2.cvtColor(F,cv2.COLOR_BGR2HSV).astype(int);lab=cv2.cvtColor(F,cv2.COLOR_BGR2LAB).astype(int)
    zem=(np.abs(F.astype(int)-F[4,8 if k!='rp' else -8]).max(2)<16);kot=zem.astype(np.uint8)
    # bone ve saç: bone çizgisinin üstü. Kenarı dıştaki ilk 'bone rengi' değil, elle çizilen çokgen (kesit pikseli)
    G4=8;Fb=cv2.resize(F,None,fx=4,fy=4,interpolation=cv2.INTER_LANCZOS4)
    pr=pro(pos.reshape(-1,3),c).reshape(R,R,2).astype(np.float32)
    # görünürlük: derinlik karşılaştırması
    e_=pro(N,c);qq=N-MER;dp=qq[:,0]*np.sin(c[0])+qq[:,1]*np.cos(c[0]);A=np.column_stack([e_*4,dp]);_,z_,_=ras(A[T],w*4,h*4);dt=(pos-MER)[...,0]*np.sin(c[0])+(pos-MER)[...,1]*np.cos(c[0])
    zz=cv2.remap(cv2.erode(np.where(z_>1e20,99,z_).astype(np.float32),np.ones((3,3))),pr[...,0]*4,pr[...,1]*4,cv2.INTER_NEAREST,borderValue=-99);gr=(dt-zz<.35)
    bak=np.array([np.sin(c[0])*np.cos(c[1]),np.cos(c[0])*np.cos(c[1]),0]);dik=np.clip(-(nor@bak),0,1)
    kot=cv2.dilate(kot,np.ones((3,3)));kd=cv2.distanceTransform((1-kot).astype(np.uint8),2,5);kw=np.clip((cv2.remap(kd,pr[...,0],pr[...,1],cv2.INTER_LINEAR,borderValue=0)-1.)/5,0,1)
    gu=cv2.distanceTransform(((gr)&(dik>.12)).astype(np.uint8),2,5);gu=np.clip((gu-3)/26,0,1);gu=gu*gu*(3-2*gu)
    W=gu*kw*np.clip((dik-.18)/.82,0,1)**4*(3.2 if k=='on' else 1.)*(1. if k in('on','sp','rp') else np.clip(1-((pos[...,0]*(1 if k=='s3' else -1))<-.4)*np.clip((-pos[...,0]*(1 if k=='s3' else -1)-.4)/1.2,0,1),0,1));renk=cv2.remap(Fb,pr[...,0]*4+1.5,pr[...,1]*4+1.5,cv2.INTER_CUBIC).astype(np.float32)
    ktm[k]=(renk,W.astype(np.float32))
np.savez('doku_ara.npz',**{'r_'+k:v[0].astype(np.uint8) for k,v in ktm.items()},**{'w_'+k:v[1] for k,v in ktm.items()},pos=pos,nor=nor.astype('f'),dolu=dolu)
# renk eşitleme: ön resme göre her açının düşük frekans farkı ortak bölgede
r0,w0=ktm['on']
for k in ktm:
    if k=='on': continue
    r,w=ktm[k];o=ktm['on'] if k in('s3','r3') else ktm['s3' if k=='sp' else 'r3'];m=(w>.08)&(o[1]>.08);d=np.median((o[0]-r)[m],0) if m.sum()>500 else 0;print(k,'renk farki',np.round(d,1),m.sum());ktm[k]=(r+d,w)
# iki bant: kaba renk geniş, ince ayrıntı tek açıdan (en ağır basan) karışır
def sm(x,s): return cv2.GaussianBlur(x,(0,0),s)
L=0;LW=0;H=0;HW=0
for k,(r,w) in ktm.items():
    wn=w[...,None];lo=sm(r*wn,14)/np.maximum(sm(w,14),1e-4)[...,None];L=L+lo*wn;LW=LW+w;hw=w**4;H=H+(r-lo)*hw[...,None];HW=HW+hw
C=L/np.maximum(LW,1e-5)[...,None]+H/np.maximum(HW,1e-12)[...,None]
cv2.imwrite('C.png',np.clip(C,0,255).astype(np.uint8));cv2.imwrite('W.png',np.clip(LW*255,0,255).astype(np.uint8))
