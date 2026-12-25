# Mars yaşam kümesi (sahibin REF_Habitat_Modular_MarsBase resmine göre): beş şişme silindir, on kenarlı kubbe, körüklü tünelle bağlı basınçlı altı tekerli gezici, güneş panelleri, tanklar, kablolar.
#   python3 Tools/a9_mu_kume.py [önizleme.jpg]
# Metre. Kendi çerçevesi: +x sağ, +y uzak, bakan -y tarafında. Gerçek arazi yüksekliğine oturur (a9_mars_mesh.py işlevi), bu yüzden oyunda sahnenin sıfırına konur.
# UV0 metre, UV1 = (tür+.5, köşe karanlığı). Türler: 0 kumaş 1 alüminyum 2 boyalı sac 3 güneş gözesi 4 lastik/kablo 5 cam 6 gümüş körük 7 toprak 8 turuncu kutu 9 koyu çelik 10 beton ayak
import sys,os,re,math,numpy as np
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));src=open(P+'/Tools/a9_mars_mesh.py',encoding='utf-8').read()
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
exec(src[src.index('P=os.path'):src.index('Nt,Nr=')].replace("P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/Mars/'","PM=P+'/Kaynak_Varliklar/Mars/'"),globals())
TH=math.atan2(-.907,.421);CT,ST=math.cos(TH),math.sin(TH);MX,MY=30.,14.
def dunya(x,y): return MX+x*CT-y*ST,MY+x*ST+y*CT                  # küme -> sağ el sahne; Unreal y = -y
def gz(x,y): a,b=dunya(np.asarray(x,float),np.asarray(y,float));return yukseklik(np.atleast_1d(a),np.atleast_1d(-b))[0]
g1=lambda x,y:float(gz(x,y)[0])
rs=np.random.default_rng(29);VV=[];FF=[];U0=[];KD=[];NV=0;pi=math.pi
def ekle(V,F,uv,k,yum=False):
    global NV
    V=np.asarray(V,float);uv=np.asarray(uv,float);VV.append(V);U0.append(uv);KD.append(np.full(len(V),k));FF.extend((tuple(i+NV for i in f),yum) for f in F);NV+=len(V)
def cer(z,yukari=(0,0,1)):                                       # z eksenli çerçeve
    z=np.array(z,float);z/=np.linalg.norm(z);u=np.array(yukari,float);u=u if abs(u@z)<.95 else np.array((1.,0,0));x=np.cross(u,z);x/=np.linalg.norm(x);return np.stack([x,np.cross(z,x),z])
def kutu(c,s,k,R=np.eye(3),pah=.02):                             # pahlı kutu: her yüz ayrı, UV metre
    s=np.array(s,float)/2;p=min(pah,min(s)*.6);R=np.asarray(R)
    def koy(Q): 
        Q=np.array(Q);n=np.cross(Q[1]-Q[0],Q[2]-Q[0]);n/=np.linalg.norm(n);
        if n@Q.mean(0)<0: Q=Q[::-1]
        a=int(np.argmax(abs(n)));ij=[(1,2),(0,2),(0,1)][a];ekle(Q@R+c,[tuple(range(len(Q)))],Q[:,ij],k)
    for a in range(3):
        b,d=(a+1)%3,(a+2)%3
        for q in(-1,1):
            f=[]
            for u,v in((-1,-1),(1,-1),(1,1),(-1,1)): e=np.zeros(3);e[a]=q*s[a];e[b]=u*(s[b]-p);e[d]=v*(s[d]-p);f.append(e)
            koy(f)
        for u in(-1,1):
            for v in(-1,1):                                      # kenar pahı
                f=[]
                for t,w in((-1,0),(1,0),(1,1),(-1,1)): e=np.zeros(3);e[a]=t*(s[a]-p);e[b]=u*(s[b]-(p if w else 0));e[d]=v*(s[d]-(0 if w else p));f.append(e)
                koy(f)
def boru(N,r,k,n=8,kapak=True):                                  # nokta dizisi boyunca boru; r sayı ya da dizi
    N=np.asarray(N,float);m=len(N);r=np.broadcast_to(r,(m,));T=np.gradient(N,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;V=[];uv=[];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(N,axis=0),axis=1))];x=cer(T[0])[0]
    for i in range(m):
        x=x-T[i]*(x@T[i]);x/=np.linalg.norm(x);y=np.cross(T[i],x)
        for j in range(n+1): a=2*pi*j/n;V.append(N[i]+(x*math.cos(a)+y*math.sin(a))*r[i]);uv.append((a*max(r[i],.01),L[i]))
    F=[(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j) for i in range(m-1) for j in range(n)];ekle(V,F,uv,k,True)
    if kapak:
        for i,q in((0,-1),(m-1,1)): Q=np.array(V[i*(n+1):i*(n+1)+n]);ekle(Q,[tuple(range(n))[::q]],[(math.cos(2*pi*j/n)*r[i],math.sin(2*pi*j/n)*r[i]) for j in range(n)],k)
def cub(a,b,r,k,n=8): boru([a,b],r,k,n)
def don(c,R,prof,k,n=32,yum=True):                               # döner yüzey: prof (yarıçap, boy)
    V=[];uv=[];s=0;m=len(prof)
    for i,(r,z) in enumerate(prof):
        s+=math.hypot(r-prof[i-1][0],z-prof[i-1][1]) if i else 0
        for j in range(n+1): a=2*pi*j/n;V.append((r*math.cos(a),r*math.sin(a),z));uv.append((a*max(1e-3,max(p[0] for p in prof)),s))
    ekle(np.array(V)@R+c,[(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j) for i in range(m-1) for j in range(n)],uv,k,yum)
# ------------------------------------------------ şişme silindir
RM=2.02
def silindir(c,yon,L,sira):
    """c: kubbeye yakın uç, yon: dışa doğru birim (x,y). döndürür: merkez yüksekliği"""
    d=np.array((*yon,0.));sag=np.array((d[1],-d[0],0));xs=np.linspace(0,L,9);zb=max(g1(*(np.array(c)+np.array(yon)*t+np.array(yon[::-1])*(q,-q))) for t in xs for q in(-1.2,0,1.2));H=zb+RM+.12
    n,m=88,64;kab=np.linspace(0,L,4)[1:-1];kab=np.r_[.55,kab,L-.55];V=[];uv=[];o=np.array((c[0],c[1],H))
    A=np.linspace(0,2*pi,n+1);
    for i in range(m+1):
        t=i/m*L;u=min(t,L-t);uc=math.sqrt(max(0,1-(1-min(u/.62,1))**2)) if u<.62 else 1.;r0=RM*(.62+.38*uc)
        w=np.min(np.abs(t-kab));k=int(np.searchsorted(kab,t));sis=.10*(1-math.exp(-(w/.28)**2))-.02
        x,y=A*RM,np.full(n+1,t);ca,sa=np.cos(A)*2.2,np.sin(A)*2.2
        kr=fb(ca*1.3+sira*9+t*.35,sa*1.3+t*.55,3);ce=fb(ca*.9+t*2.4+sira*3,sa*.9-t*2.1+sira,3)                       # büyük salınım + kemerden çıkan gergi kırışığı
        kir=-.055*np.exp(-(ce/.05)**2)*(.4+.6*math.exp(-w/.55))-.028*np.exp(-((kr-.12)/.035)**2);r=r0+sis+.05*kr+kir
        dik=-.030*np.exp(-((np.mod(A*8/(2*pi)+.5,1)-.5)/.022)**2);r=r+dik
        for j in range(n+1): V.append(o+d*t+(sag*math.sin(A[j])+np.array((0,0,1))*math.cos(A[j]))*r[j]);uv.append((x[j],t))
    ekle(V,[(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j) for i in range(m) for j in range(n)],uv,0,True)
    R=cer(d)
    for q in(0,L): don(o+d*q,R,[(RM*.64,-.03),(RM*.64,.03)] if 0 else [(0,.0),(RM*.63,.0)],0,32)
    for q in kab: don(o+d*q,R,[(RM+.03,-.055),(RM+.085,-.05),(RM+.085,.05),(RM+.03,.055)],1,56,False)                  # çember kiriş
    for a in(-1.05,1.05,-2.1,2.1): 
        s=sag*math.sin(a)+np.array((0,0,1))*math.cos(a);cub(o+d*.55+s*(RM+.13),o+d*(L-.55)+s*(RM+.13),.028,1)
        for q in kab: kutu(o+d*q+s*(RM+.11),(.13,.16,.13),1,np.stack([np.cross(d,s),d,s]))
    for q in(kab[0],kab[-1]):                                       # beşik ayaklar
        for s_ in(-1,1): p=o+d*q+sag*s_*1.25;g=g1(p[0],p[1]);cub((p[0],p[1],H-1.35),(p[0]+sag[0]*s_*.25,p[1]+sag[1]*s_*.25,g-.05),.075,1,10);kutu((p[0]+sag[0]*s_*.25,p[1]+sag[1]*s_*.25,g+.03),(.42,.42,.12),1,np.stack([sag,d,[0,0,1]]))
    for q in kab[:: 1]:                                             # gergi çubukları, beton ayaklar
        for s_ in(-1,1):
            a=o+d*q+(sag*s_*math.sin(1.45)+np.array((0,0,1))*math.cos(1.45))*(RM+.1);b=o+d*q+sag*s_*(RM+1.35);b[2]=g1(b[0],b[1])+.10;cub(a,b,.020,9,6);mm=a+(b-a)*.62;cub(mm,mm+(b-a)*.16,.038,1,8);kutu(b-[0,0,.07],(.5,.36,.16),10,np.stack([sag,d,[0,0,1]]),.03)
    # eteğe yığılmış toprak
    V=[];uv=[];n2,m2=9,30
    for s_ in(-1,1):
        V=[];uv=[]
        for i in range(m2+1):
            t=-.1+(L+.2)*i/m2
            for j in range(n2+1):
                y=(.55+j/n2*1.75)*s_;p=o+d*t+sag*y;yk=math.sin(min(1,j/n2*1.0)*pi*.5+pi*.5)*(.42+.20*float(fb(np.array([t*.7+sira*5]),np.array([s_*3.]))[0])+0)*min(1,(min(t+.1,L+.1-t))/.6+.12);V.append((p[0],p[1],g1(p[0],p[1])+yk-.03));uv.append((p[0],p[1]))
        F=[(i*(n2+1)+j,i*(n2+1)+j+1,(i+1)*(n2+1)+j+1,(i+1)*(n2+1)+j) for i in range(m2) for j in range(n2)];ekle(V,[f[::-s_] for f in F],uv,7,True)
    return o,d,sag,H
def tente(o,d,sag,L,s_):                                            # yan duvardaki güneş saçağı
    for i in range(4):
        t=L*.5-1.86+i*1.24;ic=o+d*t+sag*s_*(RM+.10)+[0,0,.55];a=np.array(sag*s_)*math.cos(.20)-np.array((0,0,1))*math.sin(.20);R=np.stack([d,a,np.cross(d,a)]);panel(ic+a*.78,(1.18,1.5),R if R[2][2]>0 else np.stack([-d,a,np.cross(-d,a)]))
    for t in(L*.5-1.9,L*.5+1.9): a=o+d*t+sag*s_*(RM+.02)+[0,0,-.35];cub(a,o+d*t+sag*s_*(RM+1.35)+[0,0,.28],.022,1,6)
def panel(c,s,R,ince=.035):
    kutu(c,(s[0],s[1],ince),1,R,.006);x,y,z=np.asarray(R);q=np.array(c)+z*(ince/2+.003);a,b=s[0]/2-.03,s[1]/2-.03;ekle([q-x*a-y*b,q+x*a-y*b,q+x*a+y*b,q-x*a+y*b],[(0,1,2,3)],[(0,0),(2*a,0),(2*a,2*b),(0,2*b)],3)
# ------------------------------------------------ kubbe
ZK=max(g1(3.2*math.cos(a),3.2*math.sin(a)) for a in np.arange(12)*pi/6)+.05;RK,HK=4.1,3.5
def kubbe():
    n=10;K=[(RK*math.cos(2*pi*(i+.5)/n),RK*math.sin(2*pi*(i+.5)/n)) for i in range(n)]
    def yama(a,b,c,d_,k=0,m=14,tok=0.):                             # dörtgen yama, kırışık
        a,b,c,d_=map(np.array,(a,b,c,d_));N=np.cross(b-a,d_-a);N=N/np.linalg.norm(N);V=[];uv=[]
        for i in range(m+1):
            for j in range(m+1): u,v=j/m,i/m;p=(a*(1-u)+b*u)*(1-v)+(d_*(1-u)+c*u)*v;e=4*u*(1-u);f=4*v*(1-v);w=float(fb(np.array([p[0]*1.1+p[1]*.7+tok]),np.array([p[2]*1.0+p[1]*.4]),3)[0]);V.append(p+N*(e*f*.10+e*f*(.05*w-.05*math.exp(-(w/.06)**2))));uv.append((u*np.linalg.norm(b-a),v*np.linalg.norm(d_-a)))
        ekle(V,[(i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j) for i in range(m) for j in range(m)],uv,k,True)
    z=[(1.,ZK),(1.,ZK+HK),(.70,ZK+HK+1.25),(.30,ZK+HK+1.85)];nok=lambda i,l:(K[i%n][0]*z[l][0],K[i%n][1]*z[l][0],z[l][1])
    for i in range(n):
        for l in range(3): yama(nok(i,l),nok(i+1,l),nok(i+1,l+1),nok(i,l+1),tok=i*3.1+l)
        for l in range(3): cub(nok(i,l),nok(i,l+1),.05 if l else .06,0 if l else 1,8)
        for l in(0,1): cub(nok(i,l),nok(i+1,l),.055,1,8)
        cub(nok(i,2),nok(i+1,2),.035,0,8);cub(nok(i,3),nok(i+1,3),.035,0,8);a,b=nok(i,3),nok(i+1,3);ekle([a,b,(0,0,ZK+HK+1.98)],[(0,1,2)],[(0,0),(1.2,0),(.6,1.)],0,True)
        kutu(np.array(nok(i,1)),(.18,.18,.2),1);x,y=K[i];g=g1(x*1.02,y*1.02);kutu((x*1.02,y*1.02,(g+ZK)/2),(.34,.34,ZK-g+.25),1)
    # merdiven (öne bakan yüz), üstte tutamak
    y=-RK*math.cos(pi/n)-.16
    for s_ in(-1,1): cub((s_*.26,y,ZK-.2),(s_*.26,y,ZK+HK+.75),.022,1,8)
    for i in range(13): cub((-.26,y,ZK+.12+i*.31),(.26,y,ZK+.12+i*.31),.015,1,6)
    for i in range(3): cub((0,y,ZK+.5+i*1.3),(0,y+.2,ZK+.5+i*1.3),.02,1,6)
kubbe();MOD=[]
for i,(ac,L) in enumerate(((-148,7.6),(-32,7.6),(34,7.0),(92,6.4),(152,8.2))):
    a=math.radians(ac);y=(math.cos(a),math.sin(a));c=(y[0]*5.0,y[1]*5.0);o,d,sag,H=silindir(c,y,L,i);MOD.append((o,d,sag,H,L));R=cer(d)
    prof=[(1.32+.07*(q%2),-1.35+q*.12) for q in range(14)];don(o,R,prof,6 if i%2 else 0,36,False)               # kubbeye körük boyun
    for q in(-1.3,.12): don(o+d*q,R,[(1.38,-.06),(1.52,-.05),(1.52,.05),(1.38,.06)],1,36,False)
# --- sol ön: kapı, rampa, düğme kutusu
o,d,sag,H,L=MOD[0];u=np.array((0,0,1.));R=np.stack([sag,d,u]);e=o+d*(L+.06)
kutu(e-[0,0,.30],(1.62,.34,2.75),1,R,.12);kutu(e+d*.14-[0,0,.30],(1.22,.16,2.25),2,R,.10);don(e+d*.21+[0,0,.35],cer(d),[(.26,0),(.26,.05),(.19,.06),(.19,.02)],1,28,False);don(e+d*.235+[0,0,.35],cer(d),[(0,0),(.2,0)],5,28)
for q in(-1,1): cub(e+d*.30+sag*q*.66-[0,0,1.2],e+d*.30+sag*q*.66+[0,0,.7],.022,1,8)
cub(e+d*.28+sag*.38-[0,0,.55],e+d*.28+sag*.38-[0,0,.15],.03,9,8);kutu(e+d*.22-[0,0,.35],(.34,.03,.20),8,R,.006)
kutu(e+sag*1.12+d*.06-[0,0,.05],(.42,.20,.55),2,R);[kutu(e+sag*(1.0+.12*k)+d*.18+[0,0,.08-.14*j],(.07,.04,.07),(8,9,1)[(k+j)%3],R,.006) for k in range(3) for j in range(2)]
a=e+d*.25-[0,0,1.62];b=e+d*2.1;b[2]=g1(b[0],b[1])+.05;t=(b-a)/np.linalg.norm(b-a);nn=np.cross(sag,t);nn=nn if nn[2]>0 else -nn;kutu((a+b)/2,(1.35,float(np.linalg.norm(b-a)),.06),1,np.stack([sag,t,nn]),.01)
for i in range(9): q=a+(b-a)*(i+.5)/9+nn*.035;cub(q-sag*.6,q+sag*.6,.012,9,5)
tente(o,d,sag,L,1 if sag[1]<0 else -1)
# --- arka modüllerde pencere kutusu
for i in(4,2):
    o,d,sag,H,L=MOD[i];s_=1 if sag[1]<0 else -1
    for z,k in((.35,1),(-.5,1)): c=o+d*(L*.72)+sag*s_*(RM*math.cos(z/RM)+.04)+[0,0,z];kutu(c,(.62,.22,.5),k,np.stack([d,sag*s_,u]),.05);kutu(c+sag*s_*.10,(.40,.06,.28),5,np.stack([d,sag*s_,u]),.03)
# --- sağ ön: hava kilidi, körüklü tünel, gezici
o,d,sag,H,L=MOD[1];tente(o,d,sag,L,1 if sag[1]<0 else -1);e=o+d*(L+.55);V=[];w,h,p=1.45,1.5,.45;S8=[(-w+p,-h),(w-p,-h),(w,-h+p),(w,h-p),(w-p,h),(-w+p,h),(-w,h-p),(-w,-h+p)]
def sekizgen(c,d,sag,S8,boy,k):
    n=len(S8);A=[c-d*boy/2+sag*x+u*z for x,z in S8]+[c+d*boy/2+sag*x+u*z for x,z in S8];N=np.cross(A[1]-A[0],A[2]-A[0]);q=1 if N@d<0 else -1
    ekle(A[:n],[tuple(range(n))[::q]],S8,k);ekle(A[n:],[tuple(range(n))[::-q]],S8,k)
    for i in range(n): j=(i+1)%n;l=np.linalg.norm(A[i]-A[j]);ekle([A[i],A[j],A[n+j],A[n+i]],[(0,1,2,3)[::-q]],[(0,0),(l,0),(l,boy),(0,boy)],k)
sekizgen(e,d,sag,S8,1.25,2);sekizgen(e+d*.64,d,sag,[(x*.93,z*.93) for x,z in S8],.14,1);sekizgen(e-d*.6,d,sag,[(x*1.04,z*1.04) for x,z in S8],.10,1)
s_=1 if sag[1]<0 else -1
for x,z,a,b,k in((-.30,.55,.42,.5,1),(.28,.55,.38,.5,2),(-.3,-.15,.36,.45,8),(.25,-.55,.5,.7,2),(-.33,-.85,.3,.3,1)): kutu(e+d*x+sag*s_*(w+.03)+u*z*1.0,(a,.10,b),k,np.stack([d,sag*s_,u]),.02)
for q in(-.4,.4):
    for s in(-1,1): p=e+d*q+sag*s*.9;g=g1(p[0],p[1]);cub((p[0],p[1],H-1.45),(p[0],p[1],g),.06,1,8);kutu((p[0],p[1],g+.04),(.4,.4,.1),1)
t0=e+d*.72;GB=3.5;t1=t0+d*GB;R=cer(d)
m,n=64,44;V=[];uv=[]
for i in range(m+1):
    t=i/m*GB;k=abs(math.sin(pi*t/GB*5));sar=-.10*math.sin(pi*t/GB);A=np.linspace(0,2*pi,n+1);w_=fb(np.cos(A)*2+t*2.3,np.sin(A)*2-t*1.9,3);r=1.0+.11*k+.10*w_*k-.06*np.exp(-(w_/.05)**2)*k
    for j in range(n+1): V.append(t0+d*t+(R[0]*math.cos(A[j])+R[1]*math.sin(A[j]))*r[j]+u*sar);uv.append((A[j],t))
ekle(V,[(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j) for i in range(m) for j in range(n)],uv,6,True)
for i in range(6): t=i/5*GB;don(t0+d*t-u*.10*math.sin(pi*t/GB),R,[(.99,-.03),(1.06,-.025),(1.06,.025),(.99,.03)],9,40,False)
# ================ gezici: arka gövde + ön kabin, altı teker (yarıçap .66)
bas=t1+d*.05
G0=np.array((bas[0],bas[1],0))+d*3.1;zg=np.mean([g1(*(G0+d*x+sag*y)[:2]) for x in(-2.2,0,2.4) for y in(-1.5,1.5)]);zt=zg+1.02
def yer(x,y,z): return np.array((G0[0],G0[1],zt))+d*x+sag*y+u*z
def govde(X,S,k,uc=True):                                          # kesit listesi boyunca kabuk
    n=len(S[0]);A=[yer(x,a*q[0],b*1.0) if 0 else yer(x,q[0],q[1]) for x,q_ in zip(X,S) for q in q_];
    N=np.cross(A[1]-A[0],A[2]-A[0]);q=1 if N@d<0 else -1
    for i in range(len(X)-1):
        for j in range(n): J=(j+1)%n;a,b,c,e_=A[i*n+j],A[i*n+J],A[(i+1)*n+J],A[(i+1)*n+j];l=np.linalg.norm(a-b);w=np.linalg.norm(a-e_);ekle([a,b,c,e_],[(0,1,2,3)[::-q]],[(0,0),(l,0),(l,w),(0,w)],k)
    ekle(A[:n],[tuple(range(n))[::q]],S[0],k);ekle(A[-n:],[tuple(range(n))[::-q]],S[-1],k)
def sk(w,a,b,p,pu=None): pu=pu or p;return [(-w+p,a),(w-p,a),(w,a+p),(w,b-pu),(w-pu,b),(-w+pu,b),(-w,b-pu),(-w,a+p)]
govde([-3.0,-2.8,-.55,-.40],[sk(1.05,.30,2.25,.35),sk(1.22,.15,2.42,.38),sk(1.22,.15,2.42,.38),sk(1.02,.30,2.22,.36)],2)
govde([-.42,-.12],[sk(.92,.35,2.1,.3)]*2,6)
B=[sk(1.12,.25,2.26,.36),sk(1.24,.10,2.40,.40),sk(1.24,.10,2.40,.40),sk(1.12,.20,2.18,.42),sk(.70,.62,1.36,.24)];XB=[-.14,.02,1.55,2.35,3.25];govde(XB,B,2)
def cam(i,j,ic=.10,k=5):                                             # kabin yüzüne gömülü cam: kesit i, kenar j
    q=lambda i,j:yer(XB[i],*B[i][j%8]);a,b,c,e_=q(i,j),q(i,j+1),q(i+1,j+1),q(i+1,j);m=(a+b+c+e_)/4;N=np.cross(b-a,e_-a);N/=np.linalg.norm(N);N=N if N@(m-yer(1.5,0,1.2))>0 else -N
    Q=[p+(m-p)/np.linalg.norm(m-p)*ic*1.5+N*.018 for p in(a,b,c,e_)];f=(0,1,2,3) if np.cross(Q[1]-Q[0],Q[3]-Q[0])@N>0 else (3,2,1,0);ekle(Q,[f],[(0,0),(1,0),(1,1),(0,1)],k)
    for A_,B_ in zip(Q,Q[1:]+Q[:1]): cub(A_,B_,.022,1,6)
for j in range(8):
    if j in(2,3,4,5,6): cam(3,j)
    if j in(3,5): cam(2,j,.12)
Q=[yer(3.27,x*.72,.99+(z-.99)*.72) for x,z in B[-1]];N=np.cross(Q[1]-Q[0],Q[2]-Q[0]);ekle(Q,[tuple(range(8)) if N@d>0 else tuple(range(8))[::-1]],B[-1],5)
YE=np.stack([d,sag,u])
for s in(-1,1):                                                     # yan kapı, basamak, kargo rafı, tutamak
    kutu(yer(.55,s*1.25,1.28),(.82,.08,1.35),2,YE,.06);kutu(yer(.55,s*1.30,1.62),(.30,.04,.22),5,YE,.02);kutu(yer(.32,s*1.31,1.15),(.07,.05,.24),9,YE,.01);kutu(yer(1.25,s*1.25,1.3),(.34,.06,.9),1,YE,.03);kutu(yer(.55,s*1.42,.12),(.8,.34,.05),1,YE,.01)
    for z in(.55,.95): cub(yer(-2.7,s*1.72,z),yer(-.75,s*1.72,z),.018,1,6)
    kutu(yer(-1.72,s*1.48,.42),(1.98,.50,.05),1,YE,.01)
    for i in range(5): cub(yer(-2.7+i*.4875,s*1.72,.42),yer(-2.7+i*.4875,s*1.72,.95),.014,1,6)
    for i,(k,h) in enumerate(((8,.62),(8,.55),(9,.5),(1,.5))): kutu(yer(-2.42+i*.46,s*1.47,.45+h/2),(.38,.34,h),k,YE,.05);kutu(yer(-2.42+i*.46,s*1.47,.47+h),(.16,.10,.05),9,YE,.015)
    kutu(yer(2.75,s*.62,2.05 if 0 else .28),(.5,.26,.16),9,YE,.03);don(yer(3.02,s*.62,.28),cer(d),[(.085,0),(.10,.05),(.09,.06)],1,16,False);don(yer(3.06,s*.62,.28),cer(d),[(0,0),(.09,0)],5,16);don(yer(3.02,s*.40,.28),cer(d),[(0,.02),(.07,.02),(.07,-.05)],1,14,False)
    kutu(yer(1.95,s*.72,2.40),(.16,.30,.18),9,YE,.03);kutu(yer(2.04,s*.72,2.40),(.03,.24,.12),5,YE,.005)
# tavan: korkuluk, ruloda örtü, çanak, antenler, radyatör
for s in(-1,1):
    cub(yer(-2.6,s*.72,2.78),yer(-.8,s*.72,2.78),.02,1,8);[cub(yer(-2.6+i*.45,s*.72,2.42),yer(-2.6+i*.45,s*.72,2.78),.016,1,6) for i in range(5)]
for x in(-2.6,-.8): cub(yer(x,-.72,2.78),yer(x,.72,2.78),.02,1,8)
cub(yer(-2.5,-.98,2.46),yer(-.9,-.98,2.46),.15,0,18);cub(yer(-2.5,.98,2.46),yer(-.9,.98,2.46),.12,9,18)
for i in range(6): kutu(yer(-2.35+i*.27,0,2.52),(.20,1.1,.05),1,YE,.01)
kutu(yer(.75,0,2.46),(1.1,1.2,.12),2,YE,.04);kutu(yer(.5,.25,2.56),(.4,.4,.16),1,YE,.03)
for x,y,h in((-.35,.8,1.5),(1.2,-.75,1.05),(-2.75,-.7,1.2),(1.45,.7,.8)): cub(yer(x,y,2.38),yer(x,y,2.42+h),.010,9,5);cub(yer(x,y,2.36),yer(x,y,2.50),.03,1,8)
def canak(c,yn,r,direk=None):
    if direk is not None: cub(direk,c,.045,1,10)
    yn=np.array(yn,float);yn/=np.linalg.norm(yn);R=cer(yn);c=np.array(c,float)+yn*.12;pr=[(r*q,r*.26*q*q) for q in np.linspace(0,1,7)];don(c,R,pr[::1],2,30);don(c,R,[(a,b-.025) for a,b in pr][::-1],2,30);don(c,R,[(r*1.0,r*.26-.03),(r*1.02,r*.26+.01),(r*.98,r*.26+.012)],1,30,False);cub(c,c+yn*r*.55,.012,1,6);cub(c+yn*r*.5,c+yn*r*.62,.04,1,8);kutu(c-yn*.10,(.16,.16,.2),1,R)
    for i in range(3): a=2*pi*i/3;cub(c+(R[0]*math.cos(a)+R[1]*math.sin(a))*r*.95+yn*r*.25,c+yn*r*.55,.008,1,5)
canak(yer(-2.75,.55,3.35),d*-.6-sag*.5+u*.7,.42,yer(-2.75,.55,2.4))
# şasi, süspansiyon, tekerler
kutu(yer(.1,0,.16),(5.6,1.05,.24),9,YE,.05)
def teker(c,yan,don_):
    ax=sag*yan;R=cer(ax);r,w=.66,.24;n=88                         # dış yüz düz, sırt zikzak dişli
    prof=[(.30,-w),(.50,-w),(.60,-w*.96),(r-.035,-w*.78),(r-.02,0),(r-.035,w*.78),(.60,w*.96),(.50,w),(.44,w*.86),(.30,w*.62)];don(c,R,prof,4,44)
    don(c,R,[(.44,w*.86),(.42,w*.55),(.20,w*.50),(.19,w*.85),(.12,w*.95),(0,w*.95)],1,32,False);don(c,R,[(0,-w*.9),(.42,-w*.9)][::-1],9,20)
    for i in range(9): a=2*pi*i/9;p=R[0]*math.cos(a)+R[1]*math.sin(a);q=R[0]*math.cos(a+.55)+R[1]*math.sin(a+.55);cub(c+p*.17+ax*w*.70,c+q*.43+ax*w*.78,.030,1,6)     # eğik yaylı kollar
    for i in range(8): a=2*pi*i/8;p=R[0]*math.cos(a)+R[1]*math.sin(a);cub(c+p*.135+ax*w*.8,c+p*.135+ax*(w*.8+.05),.016,9,6)
    for i in range(30):
        a=2*pi*i/30+don_
        for s in(-1,1):
            V=[]
            for z_,da in((.0,.0),(w*.98*s,.17)):
                for dr in(-.035,.018):
                    for e_ in(-.032,.032): p=a+da+e_;V.append(c+(R[0]*math.cos(p)+R[1]*math.sin(p))*(r+dr-(.05 if z_ else 0))+R[2]*z_)
            f=[(2,3,7,6),(0,2,6,4),(3,1,5,7),(4,6,7,5)];ekle(V,[q if s>0 else q[::-1] for q in f],[(0,0)]*8,4)
for x in(-2.15,.0,2.15):
    for s in(-1,1):
        p=yer(x,s*1.52,0);p[2]=g1(p[0],p[1])+.63;teker(p,s,x);cub(yer(x,s*.45,.12),p-sag*s*.18,.075,9,10);a=yer(x,s*.70,.62);b=p-sag*s*.42+u*.05;cub(a,b,.035,1,8);Y=[];[Y.append(a+(b-a)*(.12+.7*i/60)+(cer(b-a)[0]*math.cos(i*.63)+cer(b-a)[1]*math.sin(i*.63))*.085) for i in range(61)];boru(Y,.016,9,5);cub(a-(b-a)*.05,a+(b-a)*.14,.09,1,12)
        kutu(yer(x,s*.60,.30),(.34,.30,.30),1,YE,.04)
don(yer(-3.02,0,1.28),R,[(1.10,.10),(1.16,.0),(1.10,-.08),(.98,-.08)],1,40,False)
# ================ enerji ve depo
def masa(cx,cy,ac,nx=3,ny=2,eg=.30):                               # yere kurulu panel masası
    a=math.radians(ac);x=np.array((math.cos(a),math.sin(a),0));y=np.array((-math.sin(a)*math.cos(eg),math.cos(a)*math.cos(eg),math.sin(eg)));z=np.cross(x,y);sx,sy=1.55,1.02;L,W=nx*sx,ny*sy;yk=max(g1(*(np.array((cx,cy))+x[:2]*q*L/2-y[:2]*W/2)) for q in(-1,0,1))+.32+W/2*math.sin(eg);c=np.array((cx,cy,yk));R=np.stack([x,y,z])
    for i in range(nx):
        for j in range(ny): panel(c+x*((i+.5)*sx-L/2)+y*((j+.5)*sy-W/2),(sx-.03,sy-.03),R)
    for q in(-.72,.72): cub(c-x*L/2+y*q*W/2-z*.06,c+x*L/2+y*q*W/2-z*.06,.03,1,8)
    for t in(-.42,.42):
        for q in(-.72,.72): p=c+x*t*L+y*q*W/2-z*.06;g=g1(p[0],p[1]);cub(p,(p[0],p[1],g),.028,1,8);kutu((p[0],p[1],g+.03),(.34,.34,.12),10,np.stack([x,[-x[1],x[0],0],u]),.03)
for i in range(2): masa(-14.2+i*5.2,-8.6-i*.9,-6);masa(-12.8+i*5.2,-11.6-i*.9,-6)
for i in range(3):
    for j in range(2): masa(15.5+i*5.1,5.6+j*3.2,4)
def tank(x,y,r,h,ayak=.55):
    g=g1(x,y);c=np.array((x,y,g+ayak));Rz=np.eye(3);don(c,Rz,[(r*math.sin(t),r*.45*(1-math.cos(t))) for t in np.linspace(0,pi/2,6)]+[(r,r*.45+h)]+[(r*math.cos(t),r*.45+h+r*.45*math.sin(t)) for t in np.linspace(0,pi/2,7)[1:]],2,34)
    for q in(.12,.55,.92): don(c+u*(r*.45+h*q),Rz,[(r,-.035),(r+.03,-.03),(r+.03,.03),(r,.035)],1,34,False)
    for i in range(4): a=pi/4+i*pi/2;cub(c+[r*.86*math.cos(a),r*.86*math.sin(a),r*.6],(x+r*1.02*math.cos(a),y+r*1.02*math.sin(a),g),.045,1,8);kutu((x+r*1.02*math.cos(a),y+r*1.02*math.sin(a),g+.03),(.28,.28,.1),10)
    don(c+u*(r*.9+h),Rz,[(.12,-.06),(.12,.08),(0,.08)],1,16,False)
tank(11.0,7.6,.95,1.7);tank(13.2,7.2,.95,1.7);tank(17.2,12.2,.42,1.5,.3);kutu((14.7,6.7,g1(14.7,6.7)+.55),(.8,.6,1.1),2,pah=.04);kutu((14.7,6.38,g1(14.7,6.7)+.7),(.5,.05,.4),1)
for a,b in(((11.9,7.0,.9),(12.4,6.9,.9)),((13.9,6.8,.8),(14.4,6.7,.8))): z=g1(a[0],a[1]);cub((a[0],a[1],z+a[2]),(b[0],b[1],z+b[2]),.05,1,8)
g=g1(20,11.5);cub((18.8,11.5,g+.85),(21.2,11.5,g+.85),.58,2,34);don((21.2,11.5,g+.85),cer((1,0,0)),[(.58*math.cos(t),.25*math.sin(t)) for t in np.linspace(0,pi/2,6)],2,34);don((18.8,11.5,g+.85),cer((-1,0,0)),[(.58*math.cos(t),.25*math.sin(t)) for t in np.linspace(0,pi/2,6)],2,34)
for x in(19.2,20,20.8): don((x,11.5,g+.85),cer((1,0,0)),[(.58,-.04),(.61,-.03),(.61,.03),(.58,.04)],1,34,False);kutu((x,11.5,g+.16),(.12,1.1,.34),1)
for x,y in((-15.2,5.6),(-14.0,5.9),(-15.9,6.6)): z=g1(x,y);don((x,y,z+.12),np.eye(3),[(0,0),(.48,.02),(.5,.08),(.5,1.1),(.46,1.18),(0,1.2)],2,28,False);don((x,y,z+.7),np.eye(3),[(.5,-.03),(.53,0),(.5,.03)],1,28,False);kutu((x,y,z+.06),(.9,.9,.14),1)
z=g1(-13.6,-2.4);kutu((-13.6,-2.4,z+.42),(1.05,.62,.6),2,pah=.05);kutu((-13.6,-2.4,z+.78),(.7,.4,.14),9,pah=.03);[cub((-13.6+q*.42,-2.72,z+.16),(-13.6+q*.42,-2.60,z+.16),.16,4,16) for q in(-1,1)];boru([(-13.05,-2.4,z+.5),(-12.7,-2.4,z+1.0),(-12.7,-2.0,z+1.05),(-13.05,-2.0,z+.5)],.02,1,6)
# --- direkler, çanaklar, kafes kule
def tepe(i,t,a=0.): o,d,sag,H,L=MOD[i];return o+d*t+(sag*math.sin(a)+u*math.cos(a))*(RM+.10)
p=tepe(4,5.4);cub(p,p+u*1.5,.06,1,10);don(p+u*1.5,np.eye(3),[(0,-.05),(.30,.0),(.33,.12),(.32,.42),(.22,.58),(0,.64)],2,26)
p=np.array((-3.9,-1.0,ZK));cub(p,p+u*7.0,.035,1,8);cub(p+u*6.8-[.45,0,0],p+u*6.8+[.45,0,0],.018,1,6)
for s in(-1,1):
    q=p+u*6.8+[s*.45,0,0];cub(q,q+u*.2,.012,1,6)
    for i in range(3): a=2.1*i+s;e_=q+u*.2+np.array((math.cos(a),math.sin(a),0))*.13;cub(q+u*.2,e_,.006,9,4);don(e_,cer((-math.sin(a),math.cos(a),0)),[(0,-.02),(.04,.02)],9,10)
kutu(p+u*5.6,(.16,.16,.5),2,pah=.03)
for i,t,r in((2,1.7,.5),(2,5.2,.72),(3,2.,.4),(4,1.6,.4)): p=tepe(i,t);canak(p+u*(1.1+.3*(r>.6)),(-.5,-.55,.65) if r<.6 else (.55,-.5,.5),r,p)
def kule(x,y,h,w=.32):
    z=g1(x,y);K=[(w*math.cos(a),w*math.sin(a)) for a in(pi/2,pi/2+2*pi/3,pi/2+4*pi/3)];m=int(h/.6)
    for a,b in K: cub((x+a,y+b,z-.1),(x+a,y+b,z+h),.024,1,6)
    for i in range(m):
        for k in range(3): a,b=K[k],K[(k+1)%3];s,t=(a,b) if i%2 else (b,a);cub((x+s[0],y+s[1],z+i*.6),(x+t[0],y+t[1],z+i*.6+.6),.012,1,5);cub((x+a[0],y+a[1],z+i*.6+.6),(x+b[0],y+b[1],z+i*.6+.6),.012,1,5)
    cub((x,y,z+h-.4),(x,y,z+h+1.6),.02,1,6);[kutu((x+.42*math.cos(a),y+.42*math.sin(a),z+h-.5),(.16,.22,.8),2,np.stack([[math.cos(a),math.sin(a),0],[-math.sin(a),math.cos(a),0],u]),.05) for a in(.3,2.4,4.5)];kutu((x,y,z+.05),(1.1,1.1,.22),10,pah=.04)
kule(18.6,14.6,5.4);p=np.array((-7.2,5.2,0));z=g1(*p[:2]);cub((p[0],p[1],z),(p[0],p[1],z+6.2),.03,1,6);kutu((p[0],p[1],z+4.6),(.2,.2,.3),2)
# --- kablo demetleri: yerde yatar, kelepçeyle tutulur
def kablo(N,ad=3,r=.034):
    N=np.array(N,float);t=np.linspace(0,1,len(N));q=np.linspace(0,1,14*len(N));from numpy import interp
    C=[]
    P0=np.vstack([2*N[0]-N[1],N,2*N[-1]-N[-2]])
    for s in np.linspace(0,len(N)-1-1e-6,12*len(N)): i=int(s);f=s-i;a,b,c,e_=P0[i:i+4];C.append(.5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-e_)*f*f+(-a+3*b-3*c+e_)*f**3))
    C=np.array(C);T=np.gradient(C,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);Nn=np.stack([-T[:,1],T[:,0]],1)
    for k in range(ad): o_=(k-(ad-1)/2)*r*2.1+.03*np.sin(np.arange(len(C))*.35+k*2.4);X=C+Nn*o_[:,None];boru(np.c_[X,gz(X[:,0],X[:,1])+r*.7+.02*(k%2)],r,4,7)
    for i in range(10,len(C)-6,17): z=g1(*C[i]);kutu((C[i][0],C[i][1],z+.05),(ad*r*2.6+.12,.22,.13),10,np.stack([[*Nn[i],0],[*T[i],0],u]),.02)
e=MOD[1];s1=e[0]+e[1]*(e[4]+.4)+e[2]*(1 if e[2][1]<0 else -1)*1.5
kablo([s1[:2],s1[:2]+[.2,-1.6],(6.6,-10.4),(2.6,-12.2),(-2.2,-12.8),(-6.2,-12.9)],4);kablo([(-6.2,-12.9),(-7.6,-12.5),(-9.0,-11.8)],3);kablo([(-6.2,-12.9),(-4.6,-14.6),(-4.4,-17.0),(-6.4,-19.2),(-6.0,-22.0)],3)
kablo([(-13.1,-2.4),(-11.6,-2.9),(-10.4,-2.5),MOD[0][0][:2]+MOD[0][1][:2]*3+[-1.7,1.5]],2);kablo([(15.0,4.4),(13.4,3.2),(11.6,3.2),(10.4,4.6)],3);kablo([(14.4,6.2),(13.0,5.2),(10.2,5.4)],2)
# ================ birleştir, köşe karanlığı
V=np.concatenate(VV);UV=np.concatenate(U0);K=np.concatenate(KD);X,Y=dunya(V[:,0],V[:,1]);W=np.stack([X,Y,V[:,2]],1);F=[f for f,_ in FF];SM=[s for _,s in FF];uc=sum(len(f)-2 for f in F);print('köşe',len(V),'üçgen',uc,'zemin',round(ZK,2))
bv=BVHTree.FromPolygons(W.tolist(),F);me=bpy.data.meshes.new('SM_MU_Kume');me.from_pydata((W*100).tolist(),[],F);me.polygons.foreach_set('use_smooth',SM);me.update()
nr=np.zeros((len(V),3));fn=np.zeros(len(F)*3);me.polygons.foreach_get('normal',fn);fn=fn.reshape(-1,3)
for f,n_ in zip(F,fn): nr[list(f)]+=n_
nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-9;gy=gz(V[:,0],V[:,1])
q=np.arange(20);yz=1-2*(q+.5)/20;ph=q*2.39996;KU=np.stack([np.sqrt(1-yz*yz)*np.cos(ph),np.sqrt(1-yz*yz)*np.sin(ph),yz],1);ao=np.ones(len(V))
for i in range(len(V)):
    n_=nr[i];p=Vector(W[i]+n_*.03);t=0;w=0
    for k in KU:
        c=k@n_
        if c<.05: continue
        w+=c;h=bv.ray_cast(p,Vector(k),3.5);dm=h[3] if h[0] is not None else 9.
        if k[2]<-.02: dm=min(dm,(p.z-gy[i])/-k[2]);yer_=1
        t+=c*(1. if dm>3.5 else .25+.75*min(1.,dm/3.5) if k[2]<0 else min(1.,dm/3.5)**.6)
    ao[i]=t/max(w,1e-6)
vi=np.array([i for f in F for i in f]);U=me.uv_layers.new(name='UV0');U.data.foreach_set('uv',UV[vi].astype('f').ravel());U=me.uv_layers.new(name='UV1');U.data.foreach_set('uv',np.stack([K+.5,ao],1)[vi].astype('f').ravel());me.materials.append(bpy.data.materials.new('M_MR_Kume'))
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete();ob=bpy.data.objects.new('SM_MU_Kume',me);bpy.context.scene.collection.objects.link(ob);ob.select_set(True);bpy.context.view_layer.objects.active=ob
bpy.ops.export_scene.fbx(filepath=PM+'Modeller/SM_MU_Kume.fbx',use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False)
np.savez_compressed('/tmp/kume.npz',W=W,K=K,ao=ao,UV=UV,F=np.array(F,object),SM=np.array(SM),allow_pickle=True);a_,b_=dunya(G0[0],G0[1]);dd_=dunya(G0[0]+d[0],G0[1]+d[1]);print('gezici Unreal m',round(a_,2),round(-b_,2),'yön',round(-math.degrees(math.atan2(dd_[1]-b_,dd_[0]-a_)),1));print('ao',ao.min().round(2),ao.mean().round(2))
