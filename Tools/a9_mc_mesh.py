# Mars kokpiti modeli: sabit kabuk (ışığı pişmiş), cam, ekran, ibre, küre, gaz kolu, çubuk, acil düğme kapağı. python3 Tools/a9_mc_mesh.py [pisir]
# cm, +X ileri, +Y sağ, +Z yukarı; pivot kabin tabanının ortası. Pilotun gözü GOZ. Ölçüler: Belge/Asset_Master_Manifest.csv
import os,sys,math,bpy,json
from mathutils import Vector as V,Matrix as M
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from a9_mc_doku import YK
D='Kaynak_Varliklar/MarsKokpit/';pi=math.pi;NN=YK['N'];GOZ=V((-8,-42,119))
def pal(a): return YK['PALET'][a]
def px(x,y): return(x/NN,1-y/NN)
class G:
    def __init__(s): s.v=[];s.f=[];s.u=[]
    def yuz(s,p,u):                                     # u: palet adı ya da uv listesi
        i=len(s.v);s.v+=[V(q) for q in p];s.f.append(tuple(range(i,i+len(p))));s.u.append([pal(u)]*len(p) if isinstance(u,str) else list(u))
    def izgara(s,R,u,kap=False,cift=False):              # R: halkalar listesi (eşit sayıda nokta)
        for a,b in zip(R,R[1:]):
            n=len(a)
            for i in range(n if kap else n-1): j=(i+1)%n;s.ek4(a[i],a[j],b[j],b[i],u)
    def ek4(s,a,b,c,d,u): s.yuz([a,b,c,d],u)
    def kutu(s,o,b,u,m=None,r=.4,on=None):               # merkez, boyut, pahlı; on: +X' yüzünün uv'si (4)
        m=m or M();h=[x/2 for x in b];r=min(r,min(h)*.9);T=lambda x,y,z:V(o)+m@V((x,y,z))
        for e in range(3):
            for q in(-1,1):
                a,c=(e+1)%3,(e+2)%3;P=[]
                for x,y in((-1,-1),(1,-1),(1,1),(-1,1)): p=[0,0,0];p[e]=q*h[e];p[a]=x*(h[a]-r);p[c]=y*(h[c]-r);P.append(T(*p))
                if q<0: P=P[::-1]
                s.yuz(P,on if on and e==0 and q<0 else u)
        for e in range(3):                               # pahlar
            a,c=(e+1)%3,(e+2)%3
            for x in(-1,1):
                for y in(-1,1):
                    P=[]
                    for z,w in((-1,0),(1,0),(1,1),(-1,1)):
                        p=[0,0,0];p[e]=z*(h[e]-r);p[a]=x*(h[a]-(r if w else 0));p[c]=y*(h[c]-(0 if w else r));P.append(T(*p))
                    s.yuz(P if x*y>0 else P[::-1],u)
        for x in(-1,1):
            for y in(-1,1):
                for z in(-1,1):
                    P=[T(x*h[0],y*(h[1]-r),z*(h[2]-r)),T(x*(h[0]-r),y*h[1],z*(h[2]-r)),T(x*(h[0]-r),y*(h[1]-r),z*h[2])];s.yuz(P if x*y*z>0 else P[::-1],u)
    def don(s,o,ek,P,u,n=20,uv=None):                      # P: (eksen boyu, yarıçap)
        ek=V(ek).normalized();a=ek.orthogonal().normalized();b=ek.cross(a);R=[[V(o)+ek*z+(a*math.cos(t)+b*math.sin(t))*r for t in[2*pi*i/n for i in range(n)]] for z,r in P]
        for q,(A,B) in enumerate(zip(R,R[1:])):
            for i in range(n):
                j=(i+1)%n;p=[A[i],A[j],B[j],B[i]]
                if P[q][1]<1e-4: p=[A[i],B[j],B[i]]
                elif P[q+1][1]<1e-4: p=[A[i],A[j],B[i]]
                s.yuz(p,u)
    def sil(s,a,b,r,u,n=14,p=.25):
        a,b=V(a),V(b);h=(b-a).length;p=min(p,r*.6,h*.3);s.don(a,b-a,[(0,0),(0,r-p),(p,r),(h-p,r),(h,r-p),(h,0)],u,n)
    def boru(s,P,r,u,n=10,kap=True):
        P=[V(p) for p in P];R=[];q=None
        for i,p in enumerate(P):
            t=((P[min(i+1,len(P)-1)]-p).normalized() if i<len(P)-1 else V())+((p-P[i-1]).normalized() if i else V());t.normalize()
            q=t.orthogonal().normalized() if q is None else (q-t*q.dot(t)).normalized();w=t.cross(q);R.append([p+(q*math.cos(a)+w*math.sin(a))*r for a in[2*pi*k/n for k in range(n)]])
        s.izgara([x for x in R],u,True)
        if kap: s.yuz(R[0][::-1],u);s.yuz(R[-1],u)
    def yastik(s,o,b,u,m=None,sis=2.5,us=2.6,dilim=0,u2=None,oluk=.0):   # yumuşak minder: süper elipsoit; dilim: yatay dikişler
        m=m or M();N1,N2=28,14;R=[]
        sg=lambda c,e:math.copysign(abs(c)**e,c)
        for i in range(N2+1):
            t=-pi/2+pi*i/N2;z=sg(math.sin(t),2/us/1.6);c=sg(math.cos(t),2/us/1.6);R.append([V(o)+m@V((c*sg(math.cos(a),2/us/1.4)*b[0]/2,c*sg(math.sin(a),2/us/1.4)*b[1]/2,z*b[2]/2)) for a in[2*pi*k/N1 for k in range(N1)]])
        s.izgara(R,u,True)
    def yaz(s,ad,pis=False):
        me=bpy.data.meshes.new(ad);me.from_pydata([(q.x,-q.y,q.z) for q in s.v],[],[f[::-1] for f in s.f]);l=me.uv_layers.new(name='UV0');i=0
        for q in s.u:
            for w in q[::-1]: l.data[i].uv=w;i+=1
        o=bpy.data.objects.new(ad,me);bpy.context.collection.objects.link(o)
        import bmesh
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.004);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=.002);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        for f in bm.faces: f.smooth=True
        for e in bm.edges: e.smooth=not(len(e.link_faces)!=2 or e.calc_face_angle(0)>math.radians(24))
        bm.to_mesh(me);bm.free();return o
def civata(g,p,n,r=.75,u='ALUK'):
    n=V(n).normalized();g.don(p,n,[(0,r),(r*.45,r*.9),(r*.6,r*.6),(r*.35,r*.45),(r*.35,0)],u,8)
g=G()
# ---------------------------------------------------------------- pencere bölmesi: beş yüz, üstleri içeri yatık
A=[(6,-138),(84,-106),(108,-35),(108,35),(84,106),(6,138)];ZA=[82,104,104,104,82];ZU=164.
def kose(i,z): q=V((*A[i],0));t=(z-60)/104.;return V((q.x-16*t,q.y*(1-.055*t),z))
CAMLAR=[]
def pencere(i,zb):
    a,b,c,d=kose(i,zb),kose(i+1,zb),kose(i+1,ZU),kose(i,ZU);n=(b-a).cross(d-a).normalized();n=n if n.x<0 else -n       # n: içeri
    w=((b-a).length+(c-d).length)/2;h=((d-a).length+(c-b).length)/2;P=lambda s,t,o=0.:(a*(1-s)+b*s)*(1-t)+(d*(1-s)+c*s)*t+n*o
    K=48;rr=9.
    def halka(pay):                                     # yuvarlak köşeli dikdörtgen, pay: kenardan içeri cm
        hx,hy=w/2-5.5-pay,h/2-5.5-pay;r=max(rr-pay*.4,3);R=[]
        for c_,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):          # köşe yayları 9, düz kenarlar 3 nokta
            for q in range(9): t=pi/2*(c_+q/8);R.append((sx*(hx-r)+math.cos(t)*r,sy*(hy-r)+math.sin(t)*r))
            x1,y1=R[-1];nx,ny=((-1,1),(-1,-1),(1,-1),(1,1))[c_];x2,y2=(nx*(hx-r),ny*hy) if c_%2==0 else (nx*hx,ny*(hy-r));R+=[(x1+(x2-x1)*f,y1+(y2-y1)*f) for f in(.25,.5,.75)]
        R=[(.5+x/w,.5+y/h) for x,y in R]
        return R
    def dis():
        R=[]
        for x,y in halka(-3.2): x,y=x-.5,y-.5;m=max(abs(x),abs(y))*2;R.append((.5+x/m,.5+y/m))
        return R
    Z=lambda R,o:[P(s_,t_,o) for s_,t_ in R]
    g.izgara([Z(dis(),0),Z(halka(-3.2),0)],'BOYA',True);g.izgara([Z(halka(-3.2),0),Z(halka(-3.0),1.1),Z(halka(-.4),1.3),Z(halka(0),.9)],'ALUM',True)
    g.izgara([Z(halka(0),.9),Z(halka(.5),-.4),Z(halka(.6),-2.2)],'LASTIK',True);g.izgara([Z(halka(.6),-2.2),Z(halka(1.3),-2.2),Z(halka(1.5),-4.5)],'ALU',True);g.izgara([Z(halka(1.5),-4.5),Z(halka(2.),-6.),Z(halka(1.),-9),Z(halka(-3),-12)],'KOYU',True)
    g.izgara([Z(halka(-3),-12),Z(dis(),-12)],'DIS',True)
    B=halka(-1.7)
    for q in range(0,K,2): p=P(*B[q],1.25);civata(g,p,n,.8)
    B=halka(1.0);L=Z(B,-3.2)                              # conta boncukları (referans 04)
    for q in range(K):
        for f in(0,.5): p=L[q].lerp(L[(q+1)%K],f);g.don(p,n,[(0,.55),(.45,.42),(.62,0)],'ALUK',6)
    CAMLAR.append((Z(halka(1.6),-5),P(.5,.5,-5),[(s_,t_) for s_,t_ in halka(1.6)]))
    return n
nn=[pencere(i,ZA[i]) for i in range(5)]
for i in range(1,5):                                    # dikmeler
    p,q=kose(i,60),kose(i,ZU+2);d=(nn[i-1]+nn[i]).normalized();g.boru([p+d*1.2,q+d*1.2],3.1,'BOYA',10)
def tutamak(a,b,n,r=1.15,h=6.,u='ALUK'):
    a,b,n=V(a),V(b),V(n).normalized();t=(b-a).normalized();g.boru([a,a+n*h*.6,a+n*h*.92+t*1.2,a+n*h+t*3,b+n*h-t*3,b+n*h*.92-t*1.2,b+n*h*.6,b],r,u,10)
    for p in(a,b): g.sil(p-n*.1,p+n*.9,2.5,'ALUM',14);[civata(g,p+n*.9+t.cross(n)*1.7*k,n,.45) for k in(-1,1)]
for i in(1,2,3,4): p,q=kose(i,112),kose(i,140);d=(nn[i-1]+nn[i]).normalized();tutamak(p+d*4,q+d*4,d,.9,4.5)
# yan pencerelerin altı ve kabuğun geri kalanı
for i in(0,4): a,b=kose(i,0),kose(i+1,0);g.yuz([a,b,kose(i+1,82),kose(i,82)],'BOYA')
def kabuk(y):                                            # yan duvar: x -118 .. 6, kavisli; boyalı taban, bez üst
    N1=9;R=[]
    for k in range(N1+1):
        t=k/N1;z=ZU*t if t<.62 else 0
        if t<.62: R.append((136*(1+.03*math.sin(t*pi)),t/.62*142))
        else: q=(t-.62)/.38*pi/2;R.append((136-(1-math.cos(q))*52,142+math.sin(q)*42))
    X=[6,-24,-54,-84,-118];
    for a,b in zip(X,X[1:]):
        for (p,z),(q,w) in zip(R,R[1:]): g.yuz([(a,y*p,z),(b,y*p,z),(b,y*q,w),(a,y*q,w)],'BEZ' if z>60 else 'BOYA')
    for x in X: g.boru([(x,y*(p-1),z) for p,z in R],2.2,'BOYA',8)
    for (p,z) in R[2:7:2]: g.boru([(6,y*(p-.4),z),(-118,y*(p-.4),z)],.9,'BOYA',6)
    return R
R=kabuk(1);kabuk(-1);ys,zs=R[-1]
for a,b in zip([90,60,30,0,-30,-60,-90,-118],[60,30,0,-30,-60,-90,-118]): w=lambda x:ys if x<6 else ys-(x-6)*.35;g.yuz([(a,-w(a),zs-(max(a,6)-6)*.21),(b,-w(b),zs-(max(b,6)-6)*.21),(b,w(b),zs-(max(b,6)-6)*.21),(a,w(a),zs-(max(a,6)-6)*.21)],'BEZ' if a<20 else 'BOYA')
for y in(-1,1):                                          # tavan ile pencere başlığı arası
    g.yuz([(6,y*136,142),(6,y*ys,184),(kose(0 if y<0 else 5,ZU).x,y*abs(kose(0,ZU).y),ZU)],'BOYA')
    Q=[(6,y*ys,184),(90,y*(ys-29.4),166.4),tuple(kose(2 if y<0 else 3,ZU)),tuple(kose(1 if y<0 else 4,ZU)),tuple(kose(0 if y<0 else 5,ZU))]
    for a,b,c in((0,1,2),(0,2,3),(0,3,4)): g.yuz([Q[a],Q[b],Q[c]],'BOYA')
g.yuz([tuple(kose(2,ZU)),tuple(kose(3,ZU)),(90,ys-29.4,166.4),(90,-(ys-29.4),166.4)],'BOYA')
g.yuz([(-118,-140,0),(-118,140,0),(-118,140,190),(-118,-140,190)],'BOYA');g.yuz([(-130,-150,0),(130,-150,0),(130,150,0),(-130,150,0)],'ZEMIN')
for i in range(-5,6): g.kutu((-10,i*24,.6),(200,.8,1.2),'KOYU')
g.yuz([kose(2,0),kose(3,0),kose(3,104),kose(2,104)],'BOYA');[g.yuz([kose(a,0),kose(b,0),kose(b,104),kose(a,104)],'BOYA') for a,b in((1,2),(3,4))]
# dış kabuk: güneş yalnız camdan girsin
for a,b,z in[(kose(i,0),kose(i+1,0),ZA[i]) for i in range(5)]: n=V((b.y-a.y,a.x-b.x,0)).normalized();n=n if n.x>0 else -n;g.yuz([a+n*12,b+n*12,b+n*12+V((0,0,z)),a+n*12+V((0,0,z))],'DIS')
for i in range(5): a,b=kose(i,ZU),kose(i+1,ZU);n=V((b.y-a.y,a.x-b.x,0)).normalized();n=n if n.x>0 else -n;g.yuz([a+n*11,b+n*11,b+n*11+V((0,0,40)),a+n*11+V((0,0,40))],'DIS')
g.yuz([(110,-150,196),(110,150,196),(-130,150,196),(-130,-150,196)],'DIS')
for y in(-1,1): g.yuz([(20,y*148,0),(-130,y*148,0),(-130,y*148,196),(-6,y*148,196)],'DIS')
g.yuz([(-130,-150,0),(-130,150,0),(-130,150,196),(-130,-150,196)],'DIS')
# ---------------------------------------------------------------- ana panel: 244 x 52, 20 derece arkaya yatık
EGIM=math.radians(20);PO=V((56,0,55));PU=V((math.sin(EGIM),0,math.cos(EGIM)));PN=V((-math.cos(EGIM),0,math.sin(EGIM)));PR=V((0,1,0))
def pn(a,b,o=0.): return PO+PR*a+PU*b+PN*o
Q=NN/244.
def puv(a,b): return px((a+122)*Q,YK['PY']+(52-b)*Q)
GEN=lambda x:min(121,136-(x-6)*48/68-3) if x>6 else 121
na,nb=40,9                                               # ışık haritası için bölünmüş yüz
for i in range(na):
    for j in range(nb):
        q=[(-104+208*i/na,52*j/nb),(-104+208*(i+1)/na,52*j/nb),(-104+208*(i+1)/na,52*(j+1)/nb),(-104+208*i/na,52*(j+1)/nb)];g.yuz([pn(*p) for p in q],[puv(*p) for p in q])
g.kutu(pn(0,-1,2),(3,208,3),'ALUM',M.Rotation(EGIM,4,'Y').to_3x3(),.8)
for a in(-102,-30,30,102):                     # taşıyıcı cıvatalar
    for b in(2.6,49.4): civata(g,pn(a,b),PN,.8)
def pusula(a,b,r,i,n=36):                                # gösterge: yüz, bilezik, dört vida
    x,y=(i%4)*YK['D']+YK['D']/2,(i//4)*YK['D']+YK['D']/2;R=YK['D']/2;rr=r*.93
    g.yuz([pn(a+math.cos(t)*rr,b+math.sin(t)*rr,.35) for t in[2*pi*k/n for k in range(n)]],[px(x+math.cos(t)*R*.985,y-math.sin(t)*R*.985) for t in[2*pi*k/n for k in range(n)]])
    g.don(pn(a,b),PN,[(0,r+.5),(.9,r+.4),(1.5,r-.05),(1.4,r-.35),(.35,rr)],'KOYU',n)
    for t in(.25,.75,1.25,1.75): civata(g,pn(a+math.cos(t*pi)*(r+1.35),b+math.sin(t*pi)*(r+1.35)),PN,.5)
KD={'irtifa':(-58,33.4,6.6,0),'dikey':(-38.5,33.4,6.6,1),'yatay':(-58,17.2,6.6,2),'itki':(-38.5,17.2,6.6,3),'basinc':(-76,33.4,6.0,4),'isi':(-76,17.6,6.0,5),'ruzgar':(-92.5,33.4,6.0,6),'yakit':(-92.5,17.6,6.0,7)}
for a,b,r,i in KD.values(): pusula(a,b,r,i)
# ---- kule: panelin ortasında yükselen göbek (resim 05 ve 08), sekizgen çerçeveli büyük küre
KO=5.;KW,KT=27.,64.                                          # yüz panelden 5 cm önde; yarı en, üst
KM=(0,43.6,14.9);a,b,r=KM;KC=10.
kon=[(-KW,-1),(KW,-1),(KW,KT-KC),(KW-KC,KT),(-KW+KC,KT),(-KW,KT-KC)]
sek=lambda R:[(a+math.cos(math.radians(22.5+45*q))*R,b+math.sin(math.radians(22.5+45*q))*R) for q in range(8)]
def kuv(x,y): return puv(x,y if y<=50 else 100-y)
def ara(x,y):                                                 # köşeden kenara: kulenin dış çizgisinde aynı açıdaki nokta
    d=V((x-a,y-b,0)).normalized();m=1e9
    for (x1,y1),(x2,y2) in zip(kon,kon[1:]+kon[:1]):
        e=V((x2-x1,y2-y1,0));w=d.x*e.y-d.y*e.x
        if abs(w)<1e-6: continue
        t=((x1-a)*e.y-(y1-b)*e.x)/w;u=((x1-a)*d.y-(y1-b)*d.x)/w
        if t>0 and -1e-6<=u<=1+1e-6: m=min(m,t)
    return (a+d.x*m,b+d.y*m)
AC=sorted(set([math.atan2(y-b,x-a)%(2*pi) for x,y in kon]+[2*pi*q/40 for q in range(40)]));DI=[ara(a+math.cos(t),b+math.sin(t)) for t in AC];IC=[(a+math.cos(t)*17.6,b+math.sin(t)*17.6) for t in AC];n_=len(AC)
for q in range(n_):
    w=(q+1)%n_
    for f0,f1 in((0,.33),(.33,.66),(.66,1)): P_=[tuple(IC[c][z]*(1-f)+DI[c][z]*f for z in(0,1)) for c,f in((q,f0),(q,f1),(w,f1),(w,f0))];g.yuz([pn(*z,KO) for z in P_],[kuv(*z) for z in P_])
for (x1,y1),(x2,y2) in zip(kon,kon[1:]+kon[:1]): g.yuz([pn(x1,y1,KO),pn(x1,y1,-2),pn(x2,y2,-2),pn(x2,y2,KO)],'BOYA')
g.yuz([pn(-KW,40,-12),pn(KW,40,-12),pn(KW-KC,KT,-2),pn(-KW+KC,KT,-2)],'BOYA')
for x,y in((-KW+3,3),(KW-3,3),(-KW+3,30),(KW-3,30),(-KW+3,51),(KW-3,51)): civata(g,pn(x,y,KO),PN,.9)
g.izgara([[pn(*z,KO) for z in sek(20.2)],[pn(*z,KO+2.2) for z in sek(20.)],[pn(*z,KO+2.8) for z in sek(19.5)]],'ALU',True)
def sekd(R,m=5):                                              # sekizgen, kenarları bölünmüş: daireye bağlanır
    S_=sek(R);return [(S_[q][0]*(1-f/m)+S_[(q+1)%8][0]*f/m,S_[q][1]*(1-f/m)+S_[(q+1)%8][1]*f/m) for q in range(8) for f in range(m)]
da=lambda R:[(a+(x-a)/math.hypot(x-a,y-b)*R,b+(y-b)/math.hypot(x-a,y-b)*R) for x,y in sekd(19.5)]
g.izgara([[pn(*z,KO+2.8) for z in sekd(19.5)],[pn(*z,KO+2.8) for z in da(17.6)]],'ALU',True)
g.don(pn(a,b,KO+2.8),PN,[(0,17.7),(.9,17.5),(1.3,16.9),(1.1,16.0),(-.6,15.5),(-3,15.2),(-10,14.4),(-15,13.)],'KOYU',48);g.don(pn(a,b,KO+2.7),PN,[(0,17.9),(.9,17.9),(1.2,17.5)],'ALUK',48)
for q in range(8): t=math.radians(22.5+45*q);civata(g,pn(a+math.cos(t)*18.75,b+math.sin(t)*18.75,KO+2.8),PN,1.0)
for q in range(12): t=math.radians(30*q+15);civata(g,pn(a+math.cos(t)*16.9,b+math.sin(t)*16.9,KO+3.9),PN,.42)
for q in(-1,1): g.boru([pn(a+q*15.8,b,KO+3),pn(a+q*15.4,b,KO+8.6),pn(a+q*4.6,b,KO+8.8),pn(a+q*2.6,b-2.0,KO+8.8)],.2,'SARI',5)
g.boru([pn(a-2.6,b-2,KO+8.8),pn(a,b-.4,KO+8.8),pn(a+2.6,b-2,KO+8.8)],.2,'SARI',5)
# pirinç levha
x,y,w,h=YK['LEV'];L0=pn(0,20.2,KO);
for q,(sx,sy) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))): civata(g,pn(sx*20.6,19.4+sy*3.6,KO+.6),PN,.55)
g.yuz([pn(-22,14.4,KO+.6),pn(22,14.4,KO+.6),pn(22,24.4,KO+.6),pn(-22,24.4,KO+.6)],[px(x,y+h),px(x+w,y+h),px(x+w,y),px(x,y)])
for (x1,y1),(x2,y2) in(((-22,14.4),(22,14.4)),((22,14.4),(22,24.4)),((22,24.4),(-22,24.4)),((-22,24.4),(-22,14.4))): g.yuz([pn(x1,y1,KO+.6),pn(x1,y1,KO),pn(x2,y2,KO),pn(x2,y2,KO+.6)],'SARI')
# ekranlar: RT 1024x512 bölgeleri
E=G();EK={'radar':(41.5,29,11,(0,0,340,340)),'harita':(66.5,29,11,(340,0,340,340)),'yol':(91.5,29,11,(680,0,340,340)),'uyari':(-54,46.4,(24,3.6),(0,346,768,115)),'sayi':(-45,4.6,(15,3.9),(0,464,512,48)),'saat':(66.5,9.6,(37,4.2),(512,464,512,48))}
def ekran(ad):
    a,b,h,(x,y,w,q)=EK[ad];hx,hy=(h,h) if not isinstance(h,tuple) else h;n=8 if ad in('radar','harita','yol') else 1
    for i in range(n):
        for j in range(n):
            P=[];U=[]
            for s_,t_ in((i,j),(i+1,j),(i+1,j+1),(i,j+1)): u,v=s_/n*2-1,t_/n*2-1;P.append(pn(a+u*hx,b+v*hy,.5+(.9*(1-u*u)*(1-v*v) if n>1 else 0)));U.append(((x+(u+1)/2*w)/1024,1-(y+(1-v)/2*q)/512))
            E.yuz(P,U)
    rm=M.Rotation(EGIM,4,'Y').to_3x3();c=1.5 if n>1 else .7
    for q_ in(-1,1): g.kutu(pn(a+q_*(hx+c/2),b,.6),(2.6,c,2*hy+2*c),'KOYU',rm,.35);g.kutu(pn(a,b+q_*(hy+c/2),.6),(2.6,2*hx,c),'KOYU',rm,.35)
    if n>1: [civata(g,pn(a+q_*(hx+c/2),b+w_*(hy+c/2),1.9),PN,.5) for q_ in(-1,1) for w_ in(-1,1)]
for ad in EK: ekran(ad)
def dugme(p,n,r=1.5,u='SIYAH'): n=V(n).normalized();g.don(p,n,[(0,r*1.15),(.35,r*1.15),(.4,r),(1.8,r*.9),(2.0,r*.7),(2.0,0)],u,16);g.kutu(V(p)+n*2.05,(.3,.3,.3),'BEYAZ')
def salter(p,n,up,on=True,kafes=False):
    p,n,up=V(p),V(n).normalized(),V(up).normalized();g.don(p,n,[(0,.95),(.5,.9),(.6,.55),(.9,.5),(.9,0)],'ALUM',12);d=(n+up*(.55 if on else -.55)).normalized();g.don(p+n*.7,d,[(0,.22),(1.7,.33),(2.1,.28),(2.2,0)],'ALU',8)
    if kafes: w=n.cross(up);[g.boru([p+w*1.7*q+up*2.2,p+w*1.7*q+up*2.2+n*2.4,p+w*1.7*q-up*2.2+n*2.4,p+w*1.7*q-up*2.2],.24,'ALUM',6) for q in(-1,1)]
# yardımcı pilot tarafı: isim plakası, küçük bölme
HXX=YK['HX'];y=YK['SY'];rm=M.Rotation(EGIM,4,'Y').to_3x3()
def plaka(c,n,up,w,h,x,yy,pw,ph,kal=.35):
    c,n,up=V(c),V(n).normalized(),V(up).normalized();s_=n.cross(up);P=[c-s_*w/2-up*h/2+n*kal,c+s_*w/2-up*h/2+n*kal,c+s_*w/2+up*h/2+n*kal,c-s_*w/2+up*h/2+n*kal];g.yuz(P,[px(x,yy+ph),px(x+pw,yy+ph),px(x+pw,yy),px(x,yy)])
    for q in range(4): a,b=P[q],P[(q+1)%4];g.yuz([b,a,a-n*kal,b-n*kal],'ALUM')
# şalter sıraları (yazıları dokuda): her şalterin tel koruması, her sıranın iki ucunda tutamak kolu
for ad_,a0,b_,L_,ar_ in YK['SIRA']:
    for k,_ in enumerate(L_): salter(pn(a0+k*ar_,b_),PN,PU,(k*7+len(ad_))%5!=0,True)
# çerçeve kolları: referans 02'deki gibi panelin çevresinde koruma çubukları
for a,b0,b1 in((-104.8,10,42),(104.8,10,42)): tutamak(pn(a,b0),pn(a,b1),PN,.75,4.2,'ALU')
# döner seçiciler
def secici(p,n,up,aci=0.,r=1.7):
    p,n,up=V(p),V(n).normalized(),V(up).normalized();g.don(p,n,[(0,r*1.25),(.4,r*1.25),(.5,r),(2.2,r*.86),(2.4,r*.6),(2.4,0)],'SIYAH',18);d=(up*math.cos(aci)+n.cross(up)*math.sin(aci));g.kutu(p+n*2.6+d*r*.35,(.5,.5,r*1.3),'BEYAZ',M((n,n.cross(d),d)).transposed(),.1)
for a,b,q in((-22,7.4,-.6),(22,7.4,.7),(-22.4,31,.3),(22.4,31,-.9)): secici(pn(a,b,KO),PN,PU,q)
# güneşlik
SG=[(-104,72),(-98,82),(-34,102),(34,102),(98,82),(104,72)]
T=lambda y,x0,z:[V((x0,y,z))]
gl=[];
for y in[-104+208*k/52 for k in range(53)]:
    yk=max(0.,min(1.,(38-abs(y))/8.))**1.0;yk=yk*yk*(3-2*yk)*14.;x1=float(next(a[1]+(b[1]-a[1])*(y-a[0])/(b[0]-a[0]) for a,b in zip(SG,SG[1:]) if a[0]-1e-6<=y<=b[0]+1e-6))-4;x0=69.;gl.append([V((0,0,yk))+q_ for q_ in [V((x0+8,y,103)),V((x0-1,y,103.4)),V((x0-3,y,104.6)),V((x0-3,y,106.2)),V((x0-1,y,107.2)),V((x0+4,y,107.3)),V((max(x1,x0+6),y,104.5)),V((max(x1,x0+6)+3,y,98-yk))]])
g.izgara(gl,'KOYU');plaka((65.9,0,119.4),(-1,0,0),(0,0,1),20,3.0,HXX,YK['SY'],284,60,.3)
for y_ in(-1,1): g.yuz([(74,y_*104,107),(56,y_*104,55),(56,y_*104,0),(74,y_*104,0)],'BOYA')
# panel altı: dizlik ve pedallar
g.yuz([(58,-104,54),(58,104,54),(84,104,30),(84,-104,30)],'BOYA')
for s_ in(-1,1):
    for q in(-12,12): g.kutu((62,s_*42+q,16),(3,11,17),'ALUK',M.Rotation(math.radians(-25),4,'Y').to_3x3(),.8);[g.kutu((60.2-k*.0+(k-2)*-.9*0,s_*42+q,10+k*3.2),(1,9.5,.8),'LASTIK',M.Rotation(math.radians(-25),4,'Y').to_3x3()) for k in range(4)];g.boru([(64,s_*42+q,8),(80,s_*42+q,4)],1.2,'ALUM')
# ---------------------------------------------------------------- orta konsol
g.kutu((24,0,31),(66,34,62),'BOYA',None,1.2);SL=M.Rotation(math.radians(24),4,'Y').to_3x3()
KP=lambda a,b,o=0.:V((40,0,61.6))+V((0,1,0))*a+(V((math.cos(math.radians(24)),0,math.sin(math.radians(24)))))*b+V((-math.sin(math.radians(24)),0,math.cos(math.radians(24))))*o
KN=KP(0,0,1)-KP(0,0,0);KU=KP(0,1)-KP(0,0)
# eğik yüz: uçuş bilgisayarı tuşları
g.yuz([KP(-16,-1),KP(16,-1),KP(16,17),KP(-16,17)],'ALUM');g.yuz([KP(-16,-1),KP(-16,17),(60,-16,62)],'BOYA');g.yuz([KP(16,17),KP(16,-1),(60,16,62)],'BOYA')
tx,ty,td=YK['TUS']
for k in range(20):
    a,b=-9.6+(k%5)*4.8,14-(k//5)*4.1;m=M((KU.cross(KN).normalized(),KU,KN)).transposed();c=KP(a,b,.8);w=1.95
    P=[c-V((0,1,0))*w-KU*1.6,c+V((0,1,0))*w-KU*1.6,c+V((0,1,0))*w+KU*1.6,c-V((0,1,0))*w+KU*1.6];x_,y_=tx+(k%5)*td+3,ty+(k//5)*td+3;g.yuz(P,[px(x_,y_+48),px(x_+48,y_+48),px(x_+48,y_),px(x_,y_)])
    for q in range(4): p1,p2=P[q],P[(q+1)%4];g.yuz([p2,p1,p1-KN*.8+(p1-c)*.12,p2-KN*.8+(p2-c)*.12],'TUS')
for q in(-1,1): tutamak(KP(q*13.6,1.5),KP(q*13.6,15),KN,.7,3.2,'ALU')
# gaz kadranı: kemer. Kol ekseni EKG
EKG=V((22,-7,54));R0=13.
def kem(t,r): return V((EKG.x+math.sin(t)*r,0,EKG.z+math.cos(t)*r))
TT=[math.radians(-60+120*k/20) for k in range(21)]
for a,b in zip(TT,TT[1:]):
    f=lambda t:YK['SY']+236-((math.degrees(t)+35)/70)*216
    P=[kem(a,R0)+V((0,-11,0)),kem(a,R0)+V((0,-3,0)),kem(b,R0)+V((0,-3,0)),kem(b,R0)+V((0,-11,0))];uu=lambda x,t:px(YK['TX']+x,min(max(f(t),YK['SY']+2),YK['SY']+254));g.yuz(P[::-1],[uu(4,b),uu(230,b),uu(230,a),uu(4,a)])
    for yy,q in((-11,1),(-3,-1)): P=[kem(a,R0)+V((0,yy,0)),kem(b,R0)+V((0,yy,0)),V((kem(b,R0).x,yy,56)),V((kem(a,R0).x,yy,56))];g.yuz(P if q>0 else P[::-1],'ALUM')
g.sil(EKG+V((0,-13,0)),EKG+V((0,-11,0)),4,'ALUK',20)
# yardımcı çubuk yuvası yerine acil düğme yuvası (sağda), dönmeyen parçalar
AB=V((24,8.5,62));g.kutu(AB+V((0,0,1.2)),(15,12,2.4),'ALUM',None,.6);g.don(AB+V((0,0,2.4)),(0,0,1),[(0,4.2),(.8,4.0),(.8,3.4),(.3,3.3)],'SARI',28)
for q in range(4): x_,y_=[(-1,-1),(1,-1),(1,1),(-1,1)][q];civata(g,AB+V((x_*6.4,y_*4.9,2.4)),(0,0,1),.5)
plaka(AB+V((-7.6,0,1.1)),(-1,0,0),(0,0,1),11.5,2.0,HXX,YK['SY']+108,284,36,.2);plaka((-9.2,0,57),(-1,0,0),(0,0,1),30,4,HXX,YK['SY']+64,284,40,.2)
for a,b in((-2,-11),(-2,-4),(-2,3),(-2,10)): dugme((a,b,62),(0,0,1),1.5)
for b in(-12,-7,-2,3,8,13): salter((6,b,62),(0,0,1),(1,0,0),b%2==0)
# ---------------------------------------------------------------- çubuk ayakları (iki koltuk)
CB=V((32,-42,63))
for s_ in(-1,1): g.boru([(48,s_*42,0),(44,s_*42,30),(32,s_*42,50),(32,s_*42,58)],3.2,'BOYA',14);g.kutu((32,s_*42,59),(9,9,8),'BOYA',None,1)
def cubuk(h,o):
    o=V(o)
    h.don(o,(0,0,1),[(0,4.2),(.7,4.3),(1.2,3.7),(1.8,4.0),(2.3,3.4),(2.9,3.7),(3.4,3.0),(4.0,3.3),(4.5,2.6),(5.0,2.7),(5.4,1.7),(8,1.5)],'LASTIK',24)
    h.don(o+V((0,0,8)),(-.03,0,1),[(0,1.7),(.6,3.2),(1.1,3.2),(1.4,1.9),(3,1.75),(5,2.05),(7,1.95),(9,2.1),(11,2.0),(12.5,2.3),(14,2.9),(15.8,2.9),(16.8,2.2),(17,0)],'SIYAH',20)
    t=o+V((-1.6,0,23.2));h.don(t+V((-.3,1.2,.8)),(-.6,.1,.8),[(0,.8),(1.1,.7),(1.2,0)],'KIRMIZI',12);h.don(t+V((0,-1.1,.9)),(-.5,-.1,.85),[(0,.9),(.7,.6),(1.3,.75),(1.5,0)],'ALUK',12)
    h.kutu(o+V((2.6,0,19.5)),(1.2,1.4,3.6),'KIRMIZI',M.Rotation(.25,4,'Y').to_3x3(),.4);h.yastik(o+V((-1.7,1.6,12.2)),(2.2,2.2,6),'SIYAH')
cubuk(g,(32,42,63))
# ---------------------------------------------------------------- koltuklar (referans 03)
def koltuk(y):
    c=lambda x,b,z:V((x,y+b,z));q=M.Rotation(math.radians(-14),4,'Y').to_3x3()
    for s_ in(-1,1):
        g.boru([c(14,s_*24,40),c(-8,s_*25,41),c(-22,s_*25,50),c(-31,s_*24,72),c(-40,s_*22,104),c(-43,s_*18,117),c(-44,s_*10,121)],2.0,'ALUK',12);g.kutu(c(-10,s_*26,33),(46,1.6,14),'BOYA',None,.5);[civata(g,c(-28+k*9,s_*26.8,37),(0,s_,0),.6) for k in range(5)]
        for x in(8,-26): g.kutu(c(x,s_*25,15),(5,3,30),'BOYA',None,.6);g.kutu(c(x,s_*25,1),(14,9,2),'BOYA',None,.4)
        g.boru([c(14,s_*24,40),c(16,s_*14,39),c(16,0,39)],2.0,'ALUK',12)
        g.kutu(c(-20,s_*22,48),(3,3,5),'ALUM')
    g.boru([c(-44,-10,121),c(-44,10,121)],2.0,'ALUK',12)
    g.kutu(c(-10,0,37),(48,44,3),'BOYA');g.kutu(c(-36,0,78),(3,42,74),'BOYA',q,.8)
    for s_ in(-1,1): g.yastik(c(-4,s_*16,46),(50,17,14),'KUMAS',M.Rotation(math.radians(-5),4,'Y').to_3x3());g.yastik(c(8,s_*12,46.5),(26,18,12),'KREM',M.Rotation(math.radians(-5),4,'Y').to_3x3());g.yastik(c(-31.5,s_*17.5,78),(12,13,62),'KUMAS',q)
    for k in range(3): g.yastik(c(-22+k*9,0,45.6),(10.5,27,11),'KREM',M.Rotation(math.radians(-5),4,'Y').to_3x3())
    for k in range(7): z=54+k*8.2;g.yastik(c(-25.4-(z-50)*.25,0,z),(9,27,9.4),'KREM',q)
    g.yastik(c(-39.5,0,117),(8.5,30,15),'DERI',q);g.yastik(c(-36.6,0,117),(6,24,11.5),'KREM',q)
    def serit(P,w,u):                                      # kayış
        P=[V(p) for p in P]
        for a,b in zip(P,P[1:]):
            t=(b-a).normalized();n=t.cross(V((0,1,0)));n=n.normalized() if n.length>.1 else V((0,0,1));s2=n.cross(t).normalized()*w/2;n=n if n.x<0 or n.z>0 else -n;h=n*.25;g.yuz([a-s2+h,b-s2+h,b+s2+h,a+s2+h],u);g.yuz([a+s2-h,b+s2-h,b-s2-h,a-s2-h],u);g.yuz([a+s2+h,b+s2+h,b+s2-h,a+s2-h],u);g.yuz([a-s2-h,b-s2-h,b-s2+h,a-s2+h],u)
    for s_ in(-1,1): serit([c(-36,s_*8,109),c(-31,s_*8.2,104),c(-25.5,s_*8,88),c(-21.2,s_*6.5,72),c(-17,s_*3.4,59),c(-14.5,s_*1.5,55)],4.6,'KAYIS');serit([c(-15,s_*2,54.6),c(-14,s_*12,54.4),c(-16,s_*22,51),c(-17,s_*25,46)],4.4,'KAYIS');g.kutu(c(-24.3,s_*8,84),(1,6,4),'ALUM',q,.3)
    serit([c(-13,0,54.5),c(0,0,53.2),c(9,0,51.5),c(13,0,46)],4.4,'KAYIS');g.don(c(-14.4,0,54.4),(.12,0,1),[(0,3.6),(1.2,3.5),(1.6,2.9),(1.6,1.2),(2.1,1.0),(2.1,0)],'ALUM',24)
koltuk(-42);koltuk(42)
# ---------------------------------------------------------------- baş üstü paneli 190 x 60, sigortalar, yan paneller, telsiz
OC=V((36,0,166));OE=math.radians(20);OU=V((math.cos(OE),0,-math.sin(OE)));ON=V((-math.sin(OE),0,-math.cos(OE)))
def op(a,b,o=0.): return OC+V((0,1,0))*a+OU*b+ON*o                      # b: ileri; pano tersten okunur: yazının üstü ileride
W2,H2=150.,48.;n1,n2=24,8;ouv=lambda a,b:px((a/W2+.5)*1216,YK['OY']+(.5+b/H2)*384)   # başın üstünde: yazının üstü geriye bakar
for i_ in range(n1):
    for j in range(n2): q=[(-W2/2+W2*i_/n1,-H2/2+H2*j/n2),(-W2/2+W2*(i_+1)/n1,-H2/2+H2*j/n2),(-W2/2+W2*(i_+1)/n1,-H2/2+H2*(j+1)/n2),(-W2/2+W2*i_/n1,-H2/2+H2*(j+1)/n2)];g.yuz([op(*p,3) for p in q],[ouv(*p) for p in q])
for s_ in(-1,1): g.yuz([op(s_*W2/2,-H2/2,3),op(s_*W2/2,H2/2,3),op(s_*W2/2,H2/2,-6),op(s_*W2/2,-H2/2,-6)],'BOYA');g.yuz([op(-W2/2,s_*H2/2,3),op(W2/2,s_*H2/2,3),op(W2/2,s_*H2/2,-6),op(-W2/2,s_*H2/2,-6)],'BOYA')
for k in range(7):
    for r_ in range(2):
        for q in range(3): a=((8+k*26+3+q*8)/190.-.5)*W2;b=-(.5-(30/384.+(11+r_*24)*6.4/384.))*H2;salter(op(a,b,3),ON,-OU,True,k in(3,4))
for a in(-73,-25,25,73): [civata(g,op(a,b,3),ON,.8) for b in(-22,22)]
def yan(s_):                                               # yan konsol: camın altında eğik yüz + üst tabla
    y=s_;P=lambda x,b,o=0.:V((x,y*(131-b*.42),62+b*.62))+V((0,-y*.83,.56))*o;x0,x1=52-0,-34;X0=0 if s_<0 else 740
    n=10;m_=4;xa=lambda k:x0+(x1-x0)*k/n
    lim=lambda x:max(0,(x-6)*.70)                            # öne doğru duvar daralır
    for k in range(n):
        for j in range(m_):
            q=[(xa(k),32*j/m_),(xa(k+1),32*j/m_),(xa(k+1),32*(j+1)/m_),(xa(k),32*(j+1)/m_)];u=[]
            for x,b in q: t=(x0-x)/(x0-x1);t=t if s_<0 else t;tt=(1-t) if s_<0 else t;u.append(px(X0+tt*736,YK['SY']+256-b/32*256))
            p=[P(x,b)-V((0,y*lim(x)*.0,0)) for x,b in q];g.yuz(p if s_>0 else p[::-1],u if s_>0 else u[::-1])
    g.yuz([(x0,y*131,62),(x1,y*131,62),(x1,y*131,0),(x0,y*131,0)],'BOYA');g.yuz([P(x0,0),P(x1,0),V((x1,y*104,60)),V((x0,y*104,60))] if s_>0 else [P(x1,0),P(x0,0),V((x0,y*104,60)),V((x1,y*104,60))],'BOYA')
    g.kutu((9,y*117,30),(86,28,60),'BOYA',None,1)
    N_=V((0,-y*.83,.56));U_=V((0,-y*.56,.83)) if 0 else (P(0,1)-P(0,0)).normalized()
    for k in range(4 if s_>0 else 8):
        x=x0-(12+k*22)*(86/92.) if s_>0 else x0-6-k*10.5
        if s_>0: dugme(P(x,14),N_,1.8) if k<3 else g.kutu(P(x,13,2.5),(7,5,16),'SIYAH',None,1.8)
        else: [salter(P(x,b),N_,U_,True) for b in(8,19)]
    if s_>0: x=x0-78*(86/92.);g.boru([P(x,4,3)]+[P(x,4,3)+V((0,-4-k*.12,-k*.55))+V((math.cos(k*1.05)*1.5,math.sin(k*1.05)*1.5,0)) for k in range(1,56)],.38,'SIYAH',5)
yan(-1);yan(1)
# sigorta panosu ve arka dolap
B0=V((-115,-52,0))
g.kutu((-113,-60,108),(6,92,66),'BOYA',None,1);qb=lambda a,b:px(YK['BX']+a*832,YK['OY']+(1-b)*384);g.yuz([(-109.9,-15,76),(-109.9,-105,76),(-109.9,-105,140),(-109.9,-15,140)],[qb(1,0),qb(0,0),qb(0,1),qb(1,1)][::1])
for r_ in range(8):
    for k in range(8): p=V((-109.9,-88+k*9.3,140-(8.5+r_*5.4)*7.56/384*64));g.don(p,(1,0,0),[(0,.9),(.5,.85),(.5,.5),(1.6,.55),(1.7,0)],'SIYAH',10)
g.kutu((-108,58,92),(16,82,110),'ALUM',None,1.5)
for z in(56,92,128): g.kutu((-99,58,z),(2,74,32),'BOYA',None,.8);tutamak((-98,50,z),(-98,66,z),(1,0,0),.8,3)
for y_ in(34,82): g.kutu((-97.4,y_,92),(.6,5,108),'KAYIS',None,.2)
for y_ in(-1,1): g.boru([(-20,y_*70,178),(-20,y_*66,170),(-12,y_*62,166)],.8,'ALUK',8);g.don((-12,y_*62,166),(.6,-y_*.2,-.8),[(-2,0),(-2,2.2),(3,3),(3.2,2.7),(2.6,0)],'KOYU',16)
# ---------------------------------------------------------------- yaşanmışlık: kapitone duvar, sarmal kablolar, el feneri, not tahtası, kalem ipi, boru ve kablo demetleri
def kapitone(x0,x1,y,z0,z1,nx,nz):                        # dikişli yastıklar, kenarında bant
    dx,dz=(x1-x0)/nx,(z1-z0)/nz
    for i in range(nx):
        for j in range(nz): g.yastik((x0+dx*(i+.5),y,z0+dz*(j+.5)),(abs(dx)*1.03,5.5,abs(dz)*1.03),'KAPITONE',None,2.5,2.2)
for s_ in(-1,1): kapitone(-112,-30,s_*131,72,136,5,4)
def sarmal(a,b,sark,tur=26,r=1.0,k=.28,u='SIYAH'):          # iki uca asılı spiral kordon
    a,b=V(a),V(b);P=[]
    for i in range(tur*8+1): t=i/(tur*8);c=a.lerp(b,t)-V((0,0,sark*4*t*(1-t)));e=(b-a).normalized();n1=e.cross(V((0,0,1))).normalized();n2=e.cross(n1);w=2*pi*tur*t;P.append(c+(n1*math.cos(w)+n2*math.sin(w))*r)
    g.boru(P,k,u,5)
sarmal((8,-58,160),(30,-20,158),7);sarmal((8,62,160),(34,24,158),6,20);[sarmal(tuple(pn(q*25.2,55,KO+2)),tuple(pn(q*25.2,12,KO+2)),-1.5,24,1.0,.28) for q in(-1,1)];sarmal((-20,-128,100),(16,-122,80),10,18,.8,.24)
g.boru([(30,-20,160),(30,-20,150)],1.5,'SIYAH',10);g.boru([(34,24,160),(34,24,152)],1.5,'SIYAH',10)
for k,(u,r) in enumerate((('KAYIS',.8),('SIYAH',.7),('ALUK',1.1),('SARI',.5),('SIYAH',.9))): g.boru([(-112,-108+k*3.2,170-k*.3),(-60,-108+k*3.2,171),(-10,-100+k*3.2,169),(24,-92+k*2.6,163),(40,-84+k*2.4,161)],r,u,7)
for x in(-90,-50,-14): g.kutu((x,-102,171),(3,20,2.6),'KAYIS')
# not tahtası: sol dizin yanında, kıskaçlı; kâğıtta gerçek iniş listesi (dokuda)
NT=V((36,-70,72));nm=M.Rotation(math.radians(-28),4,'Y').to_3x3();g.kutu(NT,(24,17,.8),'ALUK',nm,.3);g.kutu(NT+nm@V((-10.6,0,.9)),(2.4,9,1.2),'ALU',nm,.3)
HX_,HY_=YK['LISTE'];h=[NT+nm@V((x,y,.55)) for x,y in((-9.6,-7.6),(-9.6,7.6),(11,7.6),(11,-7.6))];g.yuz([h[0],h[1],h[2],h[3]],[px(HX_,HY_+200),px(HX_+150,HY_+200),px(HX_+150,HY_),px(HX_,HY_)])
[g.boru([NT+nm@V((-11.4+math.cos(t)*1.1,-7+q*1.0,.4+math.sin(t)*1.1)) for t in[2*pi*z/8 for z in range(9)]],.10,'SIYAH',4,False) for q in range(15)];g.boru([NT+nm@V((-10,7,1.4)),NT+nm@V((-4,11,-2)),NT+nm@V((3,10,1.2))],.12,'BEYAZ',4);g.sil(NT+nm@V((3,10,1.2)),NT+nm@V((9,8.6,1.4)),.42,'SARI',8)
# panel aydınlatma lambası: güneşliğin altında ince kutu
[g.kutu((71,q*73,104.6),(3,60,1.2),'ALU',None,.3) for q in(-1,1)]
sabit=g.yaz('SM_MC_Kokpit')
# ---------------------------------------------------------------- hareketliler (pivot kendi ekseninde)
def tek(ad,f): h=G();f(h);return h.yaz(ad)
def f(h):                                                   # ibre: +Z'ye uzanır, X ekseninde döner (panel normaline çevrilir), boy 1 = 10 cm
    h.yuz([(-.55,.5,-2.4),(-.55,-.5,-2.4),(-.55,-.24,8.6),(-.55,0,9.4),(-.55,.24,8.6)],'BEYAZ');h.don((-.2,0,0),(-1,0,0),[(0,1.3),(.6,1.2),(.8,.8),(.8,0)],'SIYAH',16)
ibre=tek('SM_MC_Ibre',f)
def f(h): h.kutu((-.5,0,0),(.12,.22,13),'SARI')
capraz=tek('SM_MC_Capraz',f)
def f(h):
    X0,Y0,W0,H0=YK['KURE'];n=36;m_=18
    for i_ in range(n):
        for j in range(m_):
            P=[];U=[]
            for a,b in((i_,j),(i_+1,j),(i_+1,j+1),(i_,j+1)): t=2*pi*a/n;e=pi*b/m_-pi/2;P.append(V((math.cos(e)*math.cos(t),math.cos(e)*math.sin(t),math.sin(e)))*8.2);U.append(px(X0+(1-a/n)*W0,Y0+H0-b/m_*H0))
            h.yuz(P,U)
kure=tek('SM_MC_Kure',f)
def f(h): h.kutu((0,0,8),(1.6,1.0,17),'ALU',None,.3);h.sil((0,-3.4,18),(0,3.4,18),1.9,'ALUK',20,.5);h.sil((0,-3.9,18),(0,-3.4,18),1.5,'ALU',16);h.sil((0,3.4,18),(0,3.9,18),1.5,'ALU',16)
kol=tek('SM_MC_GazKolu',f)
cub=tek('SM_MC_Cubuk',lambda h:cubuk(h,(0,0,0)))
def f(h): h.boru([(0,-4.6,0),(0,-4.6,3.4),(-9.4,-4.6,3.6),(-9.4,4.6,3.6),(0,4.6,3.4),(0,4.6,0)],.42,'KIRMIZI',8);h.boru([(-4.7,-4.6,3.5),(-4.7,4.6,3.5)],.32,'KIRMIZI',8);h.sil((0,-5,0),(0,5,0),.55,'ALUM',10)
kapak=tek('SM_MC_AcilKapak',f)
def f(h): h.don((0,0,0),(0,0,1),[(-1,2.6),(1.4,2.6),(1.8,2.3),(1.6,1.6),(1.5,0)],'KIRMIZI',28)
dug=tek('SM_MC_AcilDugme',f)
ek=E.yaz('SM_MC_Ekran')
C=G()
for (H,o,U) in CAMLAR:
    for i_ in range(len(H)): j=(i_+1)%len(H);m1,m2=H[i_].lerp(o,.4),H[j].lerp(o,.4);u=lambda q,t:(q[0]*(1-t)+.5*t,q[1]*(1-t)+.5*t);C.yuz([H[i_],H[j],m2,m1],[u(U[i_],0),u(U[j],0),u(U[j],.4),u(U[i_],.4)]);C.yuz([m1,m2,o],[u(U[i_],.4),u(U[j],.4),(.5,.5)])
cam=C.yaz('SM_MC_Cam')
json.dump(dict(goz=list(GOZ),egim=20,panel=list(PO),ibre={k:list(pn(a,b,0))+[r] for k,(a,b,r,i_) in KD.items()},kure=list(pn(KM[0],KM[1],KO-7.)),kure_olcek=14.9/8.2,gaz=list(EKG),cubuk=list(CB),kapak=list(AB+V((5.2,0,2.6))),dugme=list(AB+V((0,0,3.2)))),open(D+'Belge/yerlesim.json','w'),indent=1)
HEP=[sabit,cam,ek,ibre,capraz,kure,kol,cub,kapak,dug]
def malzeme(o,ad): m=bpy.data.materials.get(ad) or bpy.data.materials.new(ad);o.data.materials.clear();o.data.materials.append(m);return m
for o in HEP: malzeme(o,'M_MC_Cam' if o is cam else 'M_MC_Ekran' if o is ek else 'M_MC_Kokpit' if o is sabit else 'M_MC_Parca')
for o in HEP: print(o.name,sum(len(p.vertices)-2 for p in o.data.polygons))
[bpy.data.objects.remove(o,do_unlink=True) for o in list(bpy.data.objects) if o not in HEP]
if __name__=='__main__' and len(sys.argv)>1: exec(open('Tools/a9_mc_pisir.py').read())
