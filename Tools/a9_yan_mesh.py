# ITV-01'in yan bölümleri (sahibin oval/halka oda paketi): RING HUB 01, seyir odası, sera. Işık Cycles'ta pişer, köşede taşınır (UV1), Oda ile aynı yöntem.
# python3 Tools/a9_yan_mesh.py [Hub|Gozlem|Bahce ...] [önizleme.jpg]    cm, Unreal ekseni. Oval odalarda kapı X=-270'te, uç +X'te; zemin z=-131.
import os,sys,random
_d=os.path.dirname(os.path.abspath(__file__));_a=sys.argv[1:];_arg=next((a for a in _a if a.endswith('.jpg')),'');_kim=[a for a in _a if not a.endswith('.jpg')] or ['Hub','Gozlem','Bahce']
exec(open(_d+'/a9_alet_mesh.py',encoding='utf-8').read().split('# --- osiloskop')[0])
import numpy as np
V=Vector
def px(R,u,v): return ((R[0]+1.5+u*(R[2]-3))/1024,1-(R[1]+1.5+(1-v)*(R[3]-3))/1024)
DUVAR,KABURGA,IZGARA,TOPRAK,CELIKM,LEVHA=(0,0,400,500),(404,0,90,500),(500,0,300,300),(804,0,200,140),(500,304,300,140),(0,504,400,140)
YAPRAK=[(500+i*100,448,100,140) for i in range(3)]
def yuz(m,P,uv,bak=None,puruz=False):                     # çokgen; bak: yüzün baktığı nokta
    vs=[m.b.verts.new(p) for p in P]
    try: f=m.b.faces.new(vs)
    except ValueError: return
    f.normal_update();ters=bak is not None and f.normal.dot(V(bak)-f.calc_center_median())<0
    for l,u in zip(f.loops,uv): l[m.uv].uv=u
    f.smooth=puruz
    if ters: f.normal_flip()
def koy(h,k,x=0,y=0,z=0,r=0):                             # k parçasını h'ye taşı
    T=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(r),4,'Z');n={v:h.b.verts.new(T@v.co) for v in k.b.verts}
    for f in k.b.faces:
        g=h.b.faces.new([n[v] for v in f.verts]);g.smooth=f.smooth
        for l,q in zip(g.loops,f.loops): l[h.uv].uv=q[k.uv].uv
# --- kesit: (z, içe çekilme)
PROFIL=[(-140,46),(-128,24),(-104,8),(-70,0),(-45,0),(12,0),(44,0),(78,0),(100,10),(120,34),(132,72)]
class Plan:                                               # nokta, içe yön; bölmeler (i0,i1); kapı kenarları
    def halka(s,d): return [V((p[0]-v[0]*d,p[1]-v[1]*d)) for p,v in zip(s.P,s.N)]
def oval(a=310.,b=190.,n=2.6,kes=-270.,bol=9,ara=6):
    s=Plan();t0=math.acos((-kes/a)**(n/2));T=np.linspace(-math.pi+t0,math.pi-t0,4001);f=lambda t:np.array([a*np.sign(np.cos(t))*abs(np.cos(t))**(2/n),b*np.sign(np.sin(t))*abs(np.sin(t))**(2/n)])
    Q=np.array([f(t) for t in T]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];S=np.linspace(0,L[-1],bol*ara+1);X=np.interp(S,L,Q[:,0]);Y=np.interp(S,L,Q[:,1]);s.P=list(zip(X,Y));s.N=[]
    for i in range(len(X)):
        j,k=max(0,i-1),min(len(X)-1,i+1);e=V((X[k]-X[j],Y[k]-Y[j])).normalized();w=min(1,min(i,len(X)-1-i)/5.);v=V((e.y*w,-e.x));s.N.append(v.normalized() if w>=1 else V((v.x,math.copysign(1,v.y))))
    s.bolme=[(i*ara,(i+1)*ara) for i in range(bol)];s.kapi=[(len(X)-1,0)];return s
def sekiz(R=150.,k=95.,ara=2):
    s=Plan();s.P=[];s.N=[];s.bolme=[];s.kapi=[]
    for q in range(4):
        c,n_=math.cos(q*math.pi/2),math.sin(q*math.pi/2);r=lambda x,y:(x*c-y*n_,x*n_+y*c);i0=len(s.P)
        for i in range(ara+1): t=i/ara;s.P.append(r(R+(k-R)*t,k+(R-k)*t));s.N.append(r(t,1-t))
        s.bolme.append((i0,i0+ara))
    s.kapi=[((q*(ara+1)+ara),((q+1)*(ara+1))%len(s.P)) for q in range(4)];return s
def kabuk(m,cam,p,pencere,tavan=True):
    """pencere(b): None ya da (z0,z1)"""
    H=[p.halka(d) for z,d in PROFIL];Z=[z for z,_ in PROFIL];zv=np.r_[0,np.cumsum([math.dist(a,b) for a,b in zip(PROFIL,PROFIL[1:])])];zv=zv/zv[-1]
    for bi,(i0,i1) in enumerate(p.bolme):
        w=pencere(bi)
        for j in range(len(Z)-1):
            for i in range(i0,i1):
                if w and w[0]<=Z[j] and Z[j+1]<=w[1] and i0<i<i1-1: continue
                A=[(H[j],i,j),(H[j],i+1,j),(H[j+1],i+1,j+1),(H[j+1],i,j+1)];yuz(m,[(h[k].x,h[k].y,Z[l]) for h,k,l in A],[px(DUVAR,(k-i0)/(i1-i0),zv[l]) for h,k,l in A],(H[0][i].x*.3,H[0][i].y*.3,Z[j]*.5),True)
        if w:                                             # pencere: pahlı köşe, derin söve, çelik çerçeve
            K0,K1=i0+1,i1-1;kn=[(k,0) for k in range(K0,K1+1)];z0,z1=w;c=13.
            def nk(k,z,o=0): q,v=p.P[k],p.N[k];return V((q[0]+v[0]*o,q[1]+v[1]*o,z))
            def ar(a,b,t,z,o=0): return nk(a,z,o).lerp(nk(b,z,o),t)
            la=(nk(K0,z0)-nk(K0+1,z0)).length;t=min(.9,c/la)
            def cev(o,g=0.): return [ar(K0,K0+1,t,z0-g,o)]+[nk(k,z0-g,o) for k in range(K0+1,K1)]+[ar(K1,K1-1,t,z0-g,o),nk(K1,z0+c,o),nk(K1,z1-c,o),ar(K1,K1-1,t,z1+g,o)]+[nk(k,z1+g,o) for k in range(K1-1,K0,-1)]+[ar(K0,K0+1,t,z1+g,o),nk(K0,z1-c,o),nk(K0,z0+c,o)]
            for a,b_,e in((K0,K0+1,z0),(K1,K1-1,z0),(K0,K0+1,z1),(K1,K1-1,z1)):
                y=1 if e==z0 else -1;yuz(m,[nk(a,e),ar(a,b_,t,e),nk(a,e+y*c)],[px(DUVAR,.1,.5),px(DUVAR,.2,.5),px(DUVAR,.1,.55)],(0,0,0))
            A,B=cev(0),cev(-13.);M_=sum(A,V())/len(A)
            for q in range(len(A)):
                r=(q+1)%len(A);yuz(m,[A[q],A[r],B[r],B[q]],[px(CELIKM,0,.2),px(CELIKM,.3,.2),px(CELIKM,.3,.5),px(CELIKM,0,.5)],M_)
            m.yol(cev(1.2)+cev(1.2)[:2],2.6,CELIK,8)
            for q in cev(3.4)[::1]: m.sil(q,q+(V((0,0,q.z))-q).normalized()*.9,1.0,.7,CELIK,6)
            if cam is not None: yuz(cam,cev(-9.),[(0,0)]*len(A),(0,0,0))
    for a,b_ in p.kapi:                                   # düz kapı duvarı
        P=[V((*H[j][a],Z[j])) for j in range(len(Z))];Q=[V((*H[j][b_],Z[j])) for j in range(len(Z))]
        for j in range(len(Z)-1):
            for k in range(4):
                R=[P[j].lerp(Q[j],k/4),P[j].lerp(Q[j],(k+1)/4),P[j+1].lerp(Q[j+1],(k+1)/4),P[j+1].lerp(Q[j+1],k/4)];yuz(m,R,[px(DUVAR,k/4,zv[j]),px(DUVAR,(k+1)/4,zv[j]),px(DUVAR,(k+1)/4,zv[j+1]),px(DUVAR,k/4,zv[j+1])],(0,0,0))
    if tavan:
        T=H[-1];n=len(T)
        for i in range(n):
            a,b_=T[i],T[(i+1)%n]
            for s0,s1 in((0,.5),(.5,1)):
                R=[a*s0,b_*s0,b_*s1,a*s1] if s0 else [a*0,b_*s1,a*s1];yuz(m,[(q.x,q.y,Z[-1]) for q in R],[px(DUVAR,(q.x/340+.5)%1,(q.y/420+.5)%1) for q in R],(0,0,0))
    for i in sorted({k for b in p.bolme for k in b}):     # kaburgalar
        L=[V((p.P[i][0]-p.N[i][0]*(d+o),p.P[i][1]-p.N[i][1]*(d+o),z)) for o in(-.5,6) for z,d in PROFIL];n=len(PROFIL);t=V((-p.N[i][1],p.N[i][0],0)).normalized()*6;dv=0 if len(p.P)>14 else 1
        for j in range(n-1):
            for s in(-1,1): q=(L[j]+L[n+j+1])/2+t*s*4;yuz(m,[L[j]+t*s,L[j+1]+t*s,L[n+j+1]+t*s,L[n+j]+t*s],[px(KABURGA,.02,zv[j]),px(KABURGA,.02,zv[j+1]),px(KABURGA,.12,zv[j+1]),px(KABURGA,.12,zv[j])],q)
            yuz(m,[L[n+j]-t,L[n+j]+t,L[n+j+1]+t,L[n+j+1]-t],[px(KABURGA,0,zv[j]),px(KABURGA,1,zv[j]),px(KABURGA,1,zv[j+1]),px(KABURGA,0,zv[j+1])],(0,0,L[j].z))
    # zemin: koyu taban, üstünde ızgara
    T=[q for q in p.halka(30)];yuz(m,[(q.x,q.y,-134.5) for q in T],[(( KAUCUK+.5)/8,30/1024)]*len(T),(0,0,0));Y=[tuple(q) for q in p.halka(38)];D=62.
    def kirp(S,A,B):
        ic=lambda q:(B[0]-A[0])*(q[1]-A[1])-(B[1]-A[1])*(q[0]-A[0])>=0;O_=[]
        for a,b_ in zip(S,S[1:]+S[:1]):
            if ic(a): O_.append(a)
            if ic(a)!=ic(b_): d1=(B[0]-A[0])*(a[1]-A[1])-(B[1]-A[1])*(a[0]-A[0]);d2=(B[0]-A[0])*(b_[1]-A[1])-(B[1]-A[1])*(b_[0]-A[0]);k=d1/(d1-d2);O_.append((a[0]+(b_[0]-a[0])*k,a[1]+(b_[1]-a[1])*k))
        return O_
    for i in range(-6,6):
        for j in range(-4,4):
            x,y=i*D,j*D;S=[(x+.6,y+.6),(x+D-.6,y+.6),(x+D-.6,y+D-.6),(x+.6,y+D-.6)]
            for A_,B_ in zip(Y,Y[1:]+Y[:1]):
                S=kirp(S,A_,B_)
                if len(S)<3: break
            if len(S)>2: yuz(m,[(q[0],q[1],-131.5) for q in S],[px(IZGARA,min(1,max(0,(q[0]-x)/D)),min(1,max(0,(q[1]-y)/D))) for q in S],(0,0,0))
def lamba(m,i,x,y,z,L,r):                                 # çubuk lamba: çelik yatak + ışık
    k=M();k.kutu(-L/2-3,L/2+3,-7,7,0,3,.6,dict(rk=CELIK),1);koy(m,k,x,y,z,r);k=M();k.kutu(-L/2,L/2,-4.5,4.5,-1.6,.2,.5,{},1);koy(i,k,x,y,z,r)
# --- konsol: önü -X, genişlik 150; tabla, eğik şerit, dik pano (sahibin resmi)
def konsol():
    m=M();W=75.;PN,ST,TB,GV=(0,0,1000,300),(0,304,1000,120),(0,430,300,300),(304,430,300,340);b=(-900,0,0)
    A=[(-34,0),(-34,56),(-52,62),(-52,65),(-30,67),(-8,76),(0,118),(6,121),(26,121),(26,0)];R=[GV,None,None,TB,ST,PN,TB,TB,GV]
    for (x0,z0),(x1,z1),r in zip(A,A[1:],R):
        n=2 if r is GV else 1
        for k in range(n):
            y0,y1=-W+2*W*k/n,-W+2*W*(k+1)/n;yuz(m,[(x0,y0,z0),(x0,y1,z0),(x1,y1,z1),(x1,y0,z1)],[px(r,0,0),px(r,1,0),px(r,1,1),px(r,0,1)] if r else [((KREM+.3)/8,20/1024)]*4,(x0-100,0,200) if x1<20 else (400,0,60))
    for s in(-1,1): yuz(m,[(x,s*W,z) for x,z in A],[px(TB,(x+52)/78,z/121*.9) for x,z in A],(0,s*900,60))
    for u,v in((.262,.60),(.262,.42)): pass
    for (u,r) in((.322,8.2),(.674,8.2)):                  # iki tüpün çemberi panodan çıkar
        c=V((-4.3,-W+2*W*u,97));m.yol([c+V((.18*0+math.sin(t)*-.0-.6+math.sin(t)*r*1.2*.19,math.cos(t)*r*.92,math.sin(t)*r*1.35)) for t in [k*math.pi/12 for k in range(26)]],.7,CELIK,6)
    for k in range(9): q=V((-19,-W+30+k*11,71.5));m.sil(q,q+V((-.7,0,1.6)),1.5,1.3,BAK,10,.12)
    m.kutu(-36.5,-34,-W,W,0,7,.4,dict(rk=KAUCUK),1);return m
# --- koltuk: önü +X; ayak, oturak, sırt, baş (sahibin resmi), kolçak
def koltuk():
    m=M();SR,BS,OT=(0,0,400,480),(0,484,400,200),(404,0,400,400)
    def yastik(o,ex,ey,ez,w,h,d,R,n=8):                   # bombeli yüz + kenar
        G=[[None]*(n+1) for _ in range(n+1)];o,ex,ey,ez=V(o),V(ex),V(ey),V(ez)
        P=lambda i,j,k:o+ex*((i/n-.5)*w)+ey*((j/n-.5)*h)+ez*(d*(1-(abs(2*i/n-1)**4))**.5*(1-(abs(2*j/n-1)**4))**.5*k)
        for k in(1,-.45):
            for i in range(n):
                for j in range(n): yuz(m,[P(i,j,k),P(i+1,j,k),P(i+1,j+1,k),P(i,j+1,k)],[px(R,i/n,j/n),px(R,(i+1)/n,j/n),px(R,(i+1)/n,(j+1)/n),px(R,i/n,(j+1)/n)] if k>0 else [((KREM+.5)/8,30/1024)]*4,o+ez*k*400,True)
    e=V((.30,0,.954)).normalized()*-1;e=V((-.22,0,.975));f=V((.975,0,.22))
    yastik((4,0,44),(0,1,0),(1,0,.08),(-.08,0,1),50,50,7,OT);yastik((-25,0,78),(0,1,0),e,f,50,62,8,SR);yastik((-33,0,118),(0,1,0),e,f,32,18,6,BS)
    m.kutu(-22,26,-24,24,36,40,.8,dict(rk=CELIK),1);m.sil((2,0,3),(2,0,37),4.2,3.6,CELIK,14);m.sil((2,0,0),(2,0,3),21,17,CELIK,20)
    m.yol([(-23,-17,42),(-32,-17,86),(-37,-17,114)],1.5,CELIK,8);m.yol([(-23,17,42),(-32,17,86),(-37,17,114)],1.5,CELIK,8)
    for s in(-1,1): m.yol([(-24,s*28,42),(-27,s*28,62),(12,s*28,64)],1.4,CELIK,8);m.kutu(-20,14,s*28-3.6,s*28+3.6,64,67.4,1.2,dict(rk=KAUCUK),2)
    return m
def yaprak(m,o,yon,boy,en,egim,tur):                      # iki yüzlü, bükük
    y=V((math.cos(yon),math.sin(yon),0));s=V((-y.y,y.x,0));L=[];n=3
    for i in range(n+1): t=i/n;L.append((V(o)+y*(boy*t*math.cos(egim*(1-.6*t)))+V((0,0,boy*(t*math.sin(egim)-.55*t*t))),en*math.sin(math.pi*min(.97,.12+.86*t))**.8))
    for i in range(n):
        (a,wa),(b_,wb)=L[i],L[i+1];P=[a-s*wa,a+s*wa,b_+s*wb,b_-s*wb];q=YAPRAK[tur];U=[px(q,.5-wa/en/2,i/n),px(q,.5+wa/en/2,i/n),px(q,.5+wb/en/2,(i+1)/n),px(q,.5-wb/en/2,(i+1)/n)];c=sum(P,V())/4
        for k in(400,-400): yuz(m,P,U,c+V((0,0,k)),True)
def bitki(m,x,y,z,r):
    tur=r.choice((0,0,1,1,2));n=r.randint(7,10);h=r.uniform(.8,1.25)
    for k in range(n): yaprak(m,(x+r.uniform(-1,1),y+r.uniform(-1,1),z),k*2.4+r.uniform(-.3,.3),r.uniform(11,19)*h,r.uniform(3.2,5.2),r.uniform(.6,1.35),tur)
def boru(m,p,d,z,r,rk): Q=p.halka(d);m.yol([(q.x,q.y,z) for q in Q],r,rk,8)
# ---------------------------------------------------------------- odalar
def hub():
    y,i,c=M(),M(),M();p=sekiz();kabuk(y,c,p,lambda b:None,False);T=[V((*q,132)) for q in p.halka(72)];n=len(T);W=[V((48*math.cos(math.atan2(q.y,q.x)),48*math.sin(math.atan2(q.y,q.x)),132)) for q in T]
    for k in range(n): a,b=k,(k+1)%n;yuz(y,[T[a],T[b],W[b],W[a]],[px(DUVAR,k/n,.9),px(DUVAR,(k+1)/n,.9),px(DUVAR,(k+1)/n,.6),px(DUVAR,k/n,.6)],(0,0,0))
    N=32;hz=lambda r,z:[V((r*math.cos(k*2*math.pi/N),r*math.sin(k*2*math.pi/N),z)) for k in range(N)]
    A,B,C=hz(56,131.4),hz(45,131.4),hz(45,150)               # tavandaki yuvarlak pencere
    for k in range(N):
        q=(k+1)%N;yuz(y,[A[k],A[q],B[q],B[k]],[px(CELIKM,k/N,.1),px(CELIKM,(k+1)/N,.1),px(CELIKM,(k+1)/N,.4),px(CELIKM,k/N,.4)],(0,0,0));yuz(y,[B[k],B[q],C[q],C[k]],[px(CELIKM,k/N,.4),px(CELIKM,(k+1)/N,.4),px(CELIKM,(k+1)/N,.8),px(CELIKM,k/N,.8)],(0,0,141))
    y.yol(hz(46,130)+hz(46,130)[:2],2.2,CELIK,8);yuz(c,hz(45,146),[(0,0)]*N,(0,0,0))
    for k in range(16): a=(k+.5)*math.pi/8;q=V((51*math.cos(a),51*math.sin(a),131.4));y.sil(q,q-V((0,0,1.3)),1.6,1.2,CELIK,6)
    for k in range(4):                                       # köşeler: çubuk ışık, tutamak, boru, levha
        a=math.pi/4+k*math.pi/2;e=V((math.cos(a),math.sin(a),0));t=V((-e.y,e.x,0));D=122.
        g=M();g.kutu(-1,1,-4.5,4.5,-52,52,.5,{},1);koy(i,g,*(e*(D-5)+V((0,0,18))),math.degrees(a));g=M();g.kutu(-3,3,-7,7,-56,56,.8,dict(rk=CELIK),1);koy(y,g,*(e*(D-1.5)+V((0,0,18))),math.degrees(a))
        for s in(-1,1):
            o=e*(D-2)+t*s*24;y.yol([o+V((0,0,-46)),o-e*7+V((0,0,-42)),o-e*7+V((0,0,54)),o+V((0,0,58))],1.7,KEHRI,10)
        for s,rk,r in((-30,PIRINC,1.4),(-33.5,CELIK,1.2),(31,KIRMIZI,1.3)): o=e*(D-3)+t*s;y.yol([o+V((0,0,-128))-e*8,o+V((0,0,-100)),o+V((0,0,96)),o-e*18+V((0,0,118))],r,rk,8)
    for q in(0,2):                                           # RING HUB 01: baş ve kıç kapının üstünde
        s=1 if q==0 else -1;X=s*148.6;yuz(y,[(X,-38*s,103),(X,38*s,103),(X,38*s,128),(X,-38*s,128)],[px(LEVHA,0,0),px(LEVHA,1,0),px(LEVHA,1,1),px(LEVHA,0,1)],(0,0,110))
    return [('Yan',y),('Isik',i)],c,[]
def gozlem():
    y,i,c,k,s=M(),M(),M(),M(),M();p=oval();kabuk(y,c,p,lambda b:None if b in(0,8) else((12,78) if b in(5,6,7) else(-45,78)));K,S=konsol(),koltuk()
    for x,yy,r in((-118,144,90),(36,150,90),(178,112,58)): koy(k,K,x,yy,-131.5,r)
    for x,yy,r in((-118,66,90),(36,72,90),(-60,-86,-90),(80,-86,-90)): koy(s,S,x,yy,-131.5,r)
    for x in(-90,95):                                        # halka lambalar
        N=28;H=[V((x+34*math.cos(a),34*math.sin(a),92)) for a in [q*2*math.pi/N for q in range(N+2)]];i.yol(H,2.4,KREM,8);y.yol([q+V((0,0,3.4)) for q in H],2.8,CELIK,8)
        for q in range(3): a=q*2*math.pi/3;y.yol([(x+34*math.cos(a),34*math.sin(a),96),(x,0,131)],.5,CELIK,5)
        y.sil((x,0,128),(x,0,132),9,None,CELIK,16)
    for z,r,rk in((-118,2.,PIRINC),(-112,1.6,CELIK),(104,2.,CELIK),(110,1.5,KIRMIZI)): boru(y,p,13 if z<0 else 24,z,r,rk)
    y.yol([V((q.x,q.y,-56)) for q in p.halka(11)[7:29]],1.8,KEHRI,10)       # pencere boyunca tutunma borusu
    for a,b in((-240,-60),(-240,60)): lamba(y,i,-236,b,118,46,90)
    return [('Yan',y),('Konsol',k),('Koltuk',s),('Isik',i)],c,[]
def bahce():
    y,i,c,f=M(),M(),M(),M();p=oval();r=random.Random(7);kabuk(y,c,p,lambda b:None if b in(0,8) else(-45,78));D0,D1=p.halka(9),p.halka(52);n=len(D0);ust=-76.
    for b,(i0,i1) in enumerate(p.bolme):                     # duvar boyunca saksı tekneleri
        if b in(0,8): continue
        A=[D1[q].lerp(D1[i0 if q==i0 else i1],0) for q in range(i0,i1+1)]
        for q in range(i0,i1):
            a,e,g,h=D0[q],D0[q+1],D1[q+1],D1[q];u0,u1=(q-i0)/(i1-i0),(q+1-i0)/(i1-i0);w=lambda v,z:V((v.x,v.y,z))
            yuz(y,[w(h,-131),w(g,-131),w(g,ust),w(h,ust)],[px(DUVAR,u0,.1),px(DUVAR,u1,.1),px(DUVAR,u1,.42),px(DUVAR,u0,.42)],(0,0,-100))
            h2,g2=h.lerp(a,.09),g.lerp(e,.09);yuz(y,[w(h,ust),w(g,ust),w(g2,ust),w(h2,ust)],[px(CELIKM,u0,.1),px(CELIKM,u1,.1),px(CELIKM,u1,.3),px(CELIKM,u0,.3)],(0,0,500));yuz(y,[w(h2,ust),w(g2,ust),w(g2,ust-6),w(h2,ust-6)],[px(CELIKM,u0,.3),px(CELIKM,u1,.3),px(CELIKM,u1,.6),px(CELIKM,u0,.6)],(a.x*2,a.y*2,ust))
            yuz(y,[w(h2,ust-5),w(g2,ust-5),w(e,ust-5),w(a,ust-5)],[px(TOPRAK,u0,0),px(TOPRAK,u1,0),px(TOPRAK,u1,1),px(TOPRAK,u0,1)],(0,0,500))
            for v in(.26,.52,.78):
                if r.random()<.94: o=h.lerp(a,v).lerp(g.lerp(e,v),r.uniform(.3,.7));bitki(f,o.x,o.y,ust-5,r)
        for q in(i0,i1):                                     # tekneyi kapatan yan levha
            v=V((p.N[q][0],p.N[q][1],0)).normalized();t=V((-v.y,v.x,0))*1.2;P,Q=V((*D0[q],0)),V((*D1[q],0))
            for s in(-1,1): yuz(y,[P+t*s+V((0,0,-131)),Q+t*s+V((0,0,-131)),Q+t*s+V((0,0,ust+1)),P+t*s+V((0,0,ust+1))],[px(DUVAR,0,.1),px(DUVAR,.3,.1),px(DUVAR,.3,.4),px(DUVAR,0,.4)],P.lerp(Q,.5)+t*s*90+V((0,0,-100)))
            yuz(y,[P-t+V((0,0,ust+1)),P+t+V((0,0,ust+1)),Q+t+V((0,0,ust+1)),Q-t+V((0,0,ust+1))],[px(CELIKM,0,.1),px(CELIKM,.1,.1),px(CELIKM,.1,.5),px(CELIKM,0,.5)],(0,0,500))
        m0=D0[(i0+i1)//2].lerp(D1[(i0+i1)//2],.62);nn=p.N[(i0+i1)//2];a=math.degrees(math.atan2(nn[1],nn[0]))+90;lamba(y,i,m0.x,m0.y,-8,78,a)     # büyütme lambası iki ayakta
        t=V((math.cos(math.radians(a)),math.sin(math.radians(a)),0))
        for s in(-1,1): o=V((m0.x,m0.y,0))+t*s*44;y.yol([o+V((0,0,-81)),o+V((0,0,-10)),o-t*s*6+V((0,0,-5))],1.1,PIRINC,8)
    for z,rr,rk in((-86,1.6,PIRINC),(-91,1.3,CELIK)): Q=[V((q.x,q.y,z)) for q in p.halka(54.5)[6:-6]];y.yol(Q,rr,rk,8)       # sulama hattı
    N=40;E=lambda a,b,z:[V((a*math.copysign(abs(math.cos(q*2*math.pi/N))**.8,math.cos(q*2*math.pi/N))-10,b*math.copysign(abs(math.sin(q*2*math.pi/N))**.8,math.sin(q*2*math.pi/N)),z)) for q in range(N)]
    A,B=E(104,42,-58),E(104,42,-62.5);y_=lambda v:px(CELIKM,(v.x+116)/212,(v.y+44)/88);yuz(y,A,[y_(v) for v in A],(0,0,500))      # oval çelik masa
    for q in range(N): k=(q+1)%N;yuz(y,[A[q],A[k],B[k],B[q]],[px(CELIKM,q/N,.1),px(CELIKM,(q+1)/N,.1),px(CELIKM,(q+1)/N,.3),px(CELIKM,q/N,.3)],A[q]*6-V((0,0,A[q].z*5)))
    for q in range(N):
        k=(q+1)%N;C,D=E(62,22,-131),E(62,22,-62);yuz(y,[C[q],C[k],D[k],D[q]],[px(DUVAR,q/N,.1),px(DUVAR,(q+1)/N,.1),px(DUVAR,(q+1)/N,.4),px(DUVAR,q/N,.4)],C[q]*6-V((0,0,C[q].z*5)))
    for q in range(6):                                       # fide tepsisi
        x,yy=-78+q%3*17,-12+q//3*18;y.sil((x,yy,-58),(x,yy,-49),5.2,6.6,HAKI,14);y.sil((x,yy,-49.4),(x,yy,-49),6.2,None,BAK,14)
        for k in range(5): yaprak(f,(x,yy,-49),k*1.26+q,r.uniform(6,9),2.2,r.uniform(.7,1.3),q%2)
    y.kutu(-92,-34,-24,18,-58.2,-56.8,.4,dict(rk=CELIK),1)
    y.kutu(24,62,-20,14,-58,-55,.6,dict(rk=KREM),1)          # terazi
    y.sil((43,-3,-55),(43,-3,-53),13,None,CELIK,24);y.kutu(-6,8,-16,8,-58,-56.6,.3,dict(rk=HAKI),1)
    for z,rr,rk in((104,2.,CELIK),(110,1.6,PIRINC)): boru(y,p,24,z,rr,rk)
    for x in(-90,10,110): lamba(y,i,x,0,127,84,0)
    return [('Yan',y),('Yan',f),('Isik',i)],c,[]
# ---------------------------------------------------------------- birleştir, pişir, dışa aktar
sc=bpy.context.scene;sc.render.engine='CYCLES'
def malz():
    for a in bpy.data.materials:
        if a.name=='M_AL_Isik' or a.name.endswith('Cam') and a.name!='M_IV_Cam': continue
        a.use_nodes=True;N=a.node_tree;N.nodes.clear();ou=N.nodes.new('ShaderNodeOutputMaterial')
        if a.name.startswith('M_IV_Isik'): e=N.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(1,.90,.76,1);e.inputs[1].default_value=24.
        elif a.name=='M_IV_Cam': e=N.nodes.new('ShaderNodeBsdfTransparent')
        else:
            e=N.nodes.new('ShaderNodeBsdfDiffuse');t=N.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(D+'Doku/T_AL_%s.png'%a.name[5:],check_existing=True);t.image.alpha_mode='CHANNEL_PACKED';N.links.new(t.outputs[0],e.inputs[0])
        N.links.new(e.outputs[0],ou.inputs[0])
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
YAP=dict(Hub=hub,Gozlem=gozlem,Bahce=bahce)
for ad in _kim:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    P,cam,_=YAP[ad]();G=[]
    for t,m in P:
        o=m.yaz(t);
        if t=='Isik': o.data.materials[0]=bpy.data.materials.get('M_IV_Isik') or bpy.data.materials.new('M_IV_Isik')
        G.append(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in G: o.select_set(True)
    bpy.context.view_layer.objects.active=G[0];bpy.ops.object.join();oda=bpy.context.object;oda.name=oda.data.name='SM_AL_'+ad;me=oda.data
    b=bmesh.new();b.from_mesh(me);bmesh.ops.triangulate(b,faces=b.faces[:])
    for _ in range(3): bmesh.ops.subdivide_edges(b,edges=[e for e in b.edges if e.calc_length()>34],cuts=1);bmesh.ops.triangulate(b,faces=b.faces[:])
    b.to_mesh(me);b.free();malz();print(ad,len(me.polygons),'üçgen',[a.name for a in me.materials])
    sc.cycles.max_bounces=sc.cycles.diffuse_bounces=8;sc.cycles.samples=240;ca=me.color_attributes.new('L','FLOAT_COLOR','CORNER');me.color_attributes.active_color=ca;oda.select_set(True);bpy.context.view_layer.objects.active=oda
    sc.render.bake.target='VERTEX_COLORS';sc.render.bake.use_pass_direct=sc.render.bake.use_pass_indirect=True;sc.render.bake.use_pass_color=False;bpy.ops.object.bake(type='DIFFUSE')
    n=len(me.loops);C_=np.zeros(n*4,np.float32);ca.data.foreach_get('color',C_);C_=C_.reshape(-1,4)[:,:3]
    vi=np.zeros(n,np.int32);me.loops.foreach_get('vertex_index',vi);co=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);no=np.zeros(n*3,np.float32);me.corner_normals.foreach_get('vector',no);no=no.reshape(-1,3)
    k=np.concatenate([np.round(co[vi]*4),np.round(no*3)],1).astype(np.int32);_,iv=np.unique(k,axis=0,return_inverse=True);iv=iv.ravel();c_=np.bincount(iv);C2=np.stack([np.bincount(iv,C_[:,q])/c_ for q in range(3)],1)[iv];L2=C2@np.array([.3,.59,.11])
    al=np.repeat([p.area for p in me.polygons],3);sr=np.argsort(L2);cs=np.cumsum(al[sr]);med=L2[sr[np.searchsorted(cs,cs[-1]/2)]];print('  ışık ortanca (alan)',round(float(med),3),'en çok',round(float(L2.max()),2),'siyah pay',round(float(al[L2<med*.05].sum()/al.sum()),3))
    E_=L2/med*.95;s=np.clip(((C2[:,0]/np.maximum(C2[:,2],1e-5))/1.25-1)/1.1,0,1);u1=me.uv_layers.new(name='UV1');u1.data.foreach_set('uv',np.stack([np.sqrt(np.clip(E_/4,0,1)),1-s],1).astype(np.float32).ravel());me.color_attributes.remove(ca)
    X=dict(use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False)
    bpy.ops.object.select_all(action='DESELECT');oda.select_set(True);bpy.ops.export_scene.fbx(filepath=D+'Modeller/SM_AL_%s.fbx'%ad,**X)
    cm_=cam.yaz(ad+'Cam');cm_.data.materials[0]=bpy.data.materials.get('M_IV_Cam') or bpy.data.materials.new('M_IV_Cam');malz();bpy.ops.object.select_all(action='DESELECT');cm_.select_set(True);bpy.ops.export_scene.fbx(filepath=D+'Modeller/SM_AL_%sCam.fbx'%ad,**X)
    if _arg:
        GZ=dict(Hub=[((-110,20,10),(150,-20,-10)),((0,60,-60),(0,-10,140))],Gozlem=[((-235,-20,25),(120,40,-40)),((230,20,35),(-100,-40,-40)),((-20,60,20),(60,-190,-10))],Bahce=[((-235,-30,30),(120,30,-50)),((225,20,20),(-100,-30,-50))])[ad]
        for q,(e,t) in enumerate(GZ):
            cd=bpy.data.cameras.new('c');cm=bpy.data.objects.new('c',cd);e,t=V((e[0],-e[1],e[2])),V((t[0],-t[1],t[2]));cm.location=e;cm.rotation_euler=(t-e).to_track_quat('-Z','Y').to_euler();cd.lens=17;cd.clip_end=9999;sc.collection.objects.link(cm);sc.camera=cm
            sc.cycles.samples=12;sc.cycles.use_denoising=True;sc.render.resolution_x=960;sc.render.resolution_y=540;sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-1.4;sc.render.image_settings.file_format='JPEG';sc.render.filepath=_arg.replace('.jpg','_%s%d.jpg'%(ad,q));bpy.ops.render.render(write_still=True)
