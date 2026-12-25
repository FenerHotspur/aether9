# A9-NEO-442: iki yüzlü bir kaya. SM_RK_Gevsek (taş yığını) ve SM_RK_Sert (tek parça). python3 Tools/a9_rk_mesh.py
# Metre, çap yaklaşık 180. Güneş yönü (-.72,-.25,.65) (M_CK_Zemin ile aynı). Köşe rengi: R güneş x eğim (karekök, gölgeli), G açık gök payı, B 0.
import re,math,numpy as np
kod=open('Tools/a9_sl_mesh.py',encoding='utf-8').read()
import bpy,bmesh
from mathutils import Vector,noise
from mathutils.bvhtree import BVHTree
K='Kaynak_Varliklar/Kaya/';N=118
exec(kod[kod.index('def yaz('):kod.index("nx,ny=x.shape")])
bpy.ops.wm.read_factory_settings(use_empty=True)
SU=Vector((-.72,-.25,.65)).normalized()
def kup():
    V=[];ix={};F=[]
    for ek in range(3):
        for yon in(-1,1):
            I=np.zeros((N+1,N+1),int)
            for i in range(N+1):
                for j in range(N+1):
                    a,b=math.tan((i/N*2-1)*math.pi/4),math.tan((j/N*2-1)*math.pi/4);p=[0,0,0];p[ek]=yon;p[(ek+1)%3]=a;p[(ek+2)%3]=b
                    k=tuple(round(q,7) for q in p)
                    if k not in ix: ix[k]=len(V);V.append(p)
                    I[i,j]=ix[k]
            for i in range(N):
                for j in range(N): q=(I[i,j],I[i+1,j],I[i+1,j+1],I[i,j+1]);q=q if yon>0 else q[::-1];F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
    V=np.array(V,float);return V/np.linalg.norm(V,axis=1,keepdims=True),F
D,F=kup();print('köşe',len(D),'üçgen',len(F))
def alan(f,s,o=4): return np.array([sum(noise.noise(Vector(d*f*2**k)+Vector((s*7.3,s*1.7,k*5.1)))*.5**k for k in range(o)) for d in D])
def taslar(P,n,r0,r1,us,s,basik=.55):
    """yüzeye oturmuş yuvarlak taşlar: en yüksek olan kazanır"""
    q=np.random.default_rng(s);h=np.zeros(len(D));C=q.standard_normal((n,3));C/=np.linalg.norm(C,axis=1,keepdims=True);R=r0+(r1-r0)*q.random(n)**us
    for c,r in zip(C,R):
        i=np.argmax(D@c);e=q.uniform(.75,1.3);d=np.linalg.norm(P-P[i],axis=1)/r;m=d<1
        kn=1+.22*np.array([noise.noise(Vector(p/r*1.9)+Vector((float(r),0,0))) for p in P[m]]) if m.any() else 1;h[m]=np.maximum(h[m],r*basik*e*np.sqrt(np.clip(1-(d[m]*kn)**2,0,1)))
    return h
def yap(ad,ol,sert):
    P=D*np.array(ol)*90.
    if sert:
        # tek parça: düz kırık yüzler, birkaç çukur, az taş
        q=np.random.default_rng(5);n=q.standard_normal((26,3));n/=np.linalg.norm(n,axis=1,keepdims=True);u=q.uniform(.80,1.02,26)*90;r=np.min(u[None]/np.maximum(D@n.T,.05),axis=1);r=np.minimum(r,104)
        P=D*np.array(ol)*(r*.86+90*.14)[:,None];h=alan(1.6,2)*7+alan(6,4)*2.2+np.abs(alan(3.2,8))*-5
        for c,a,d in(((-.3,-.8,.5),26,8),((.5,-.8,-.1),15,5),((-.6,-.5,-.6),19,6),((.1,-.9,-.5),9,3)):
            c=np.array(c)/np.linalg.norm(c);t=np.linalg.norm(P-P[np.argmax(D@c)],axis=1)/a;h+=np.where(t<1,-d*(1-t*t),0)+d*.28*np.exp(-((t-1.05)/.16)**2)
        h+=taslar(P,130,2.2,7.,3.5,3,.5)
    else:
        h=alan(1.3,1)*13+alan(4,3)*3;P=P+D*h[:,None];h=taslar(P,1500,2.4,6.5,1.6,7)*.9;h=np.maximum(h,taslar(P,170,6.,15.,2.2,11,.62));h+=alan(14,6,2)*.7
    P=P+D*h[:,None];me=bpy.data.meshes.new('t');me.from_pydata(P.tolist(),[],[tuple(int(k) for k in f) for f in F]);me.update();no=np.zeros(len(D)*3);me.vertices.foreach_get('normal',no);no=no.reshape(-1,3)
    b=BVHTree.FromPolygons([Vector(p) for p in P],[tuple(int(k) for k in f) for f in F]);R=np.clip(no@np.array(SU),0,1);G=np.ones(len(D))
    yb=[Vector(v).normalized() for v in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1),(1,1,1),(-1,1,1),(1,-1,1),(1,1,-1),(-1,-1,1),(-1,1,-1),(1,-1,-1),(-1,-1,-1))]
    for i,(p,n_) in enumerate(zip(P,no)):
        o=Vector(p)+Vector(n_)*.25
        if R[i]>0 and b.ray_cast(o,SU)[0] is not None: R[i]=0
        ac=[v for v in yb if v.dot(Vector(n_))>.15];G[i]=sum(b.ray_cast(o,v,40.)[0] is None for v in ac)/max(len(ac),1)
    # gölge kenarı tek köşelik basamak olmasın
    kom=np.zeros(len(D));say=np.zeros(len(D));f=np.array(F)
    for a,b_ in((0,1),(1,2),(2,0)): np.add.at(kom,f[:,a],R[f[:,b_]]);np.add.at(say,f[:,a],1);np.add.at(kom,f[:,b_],R[f[:,a]]);np.add.at(say,f[:,b_],1)
    R=R*.6+kom/say*.4;print(ad,'boyut',np.ptp(P,axis=0).round(),'güneşli',(R>.05).mean().round(2));np.savez_compressed('/tmp/%s.npz'%ad,P=P,R=R,no=no,F=f)
    return yaz(ad,P.tolist(),[tuple(int(k) for k in q) for q in F],'M_CK_Zemin',np.stack([R**.5,G,np.zeros_like(R)],-1))
O=[yap('SM_RK_Gevsek',(1.10,.96,.90),0),yap('SM_RK_Sert',(1.16,.92,.86),1)]
exec(kod[kod.rindex('for o in O:'):])
