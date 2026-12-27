# MOTOR POOL 08 KAMYONETİ, sıfırdan (sahibin isteği, 28 Aralık 2026 00:14-00:17). Ölçü: sahibin 360° resmi (09_dis_360.jpg), dingil arası 2,92 m kabul edilip 350 piksel/m'den okundu.
# +X ön, +Y sol, metre, ön dingil x=0, yer z=0. Her saç gerçek bir levhadır: yüzeyi bir işlevden gelir, sınırı çokgendir, kenarı içe kıvrılır; kapı, kaput, arka kapak ayrı parçadır.
# 1. AŞAMA: dış saç. Sıradaki: ızgara, tampon, cam, teker; sonra kabin, kapı içi, motor, alt takım.      python3 Tools/blender/a9_mp08.py [bak]
import os;import bpy,bmesh,math,sys,numpy as np
from mathutils import Vector as V
from mathutils.geometry import delaunay_2d_cdt
ya=lambda a,b,t:a+(b-a)*t
def yum(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def egri(n,x):      # tekdüze kübik (kıvrım taşmaz)
    n=np.asarray(n,float);X,Y=n[:,0],n[:,1];h=np.diff(X);d=np.diff(Y)/h;m=np.r_[d[0],(d[1:]+d[:-1])/2,d[-1]]
    for i in range(len(d)):
        if d[i]==0: m[i]=m[i+1]=0
        else:
            a,b=m[i]/d[i],m[i+1]/d[i]
            if a<0: m[i]=0
            if b<0: m[i+1]=0
            s=a*a+b*b
            if s>9: t=3/math.sqrt(s);m[i]=t*a*d[i];m[i+1]=t*b*d[i]
    x=np.clip(np.asarray(x,float),X[0],X[-1]);i=np.clip(np.searchsorted(X,x,'right')-1,0,len(h)-1);t=(x-X[i])/h[i];return (2*t**3-3*t*t+1)*Y[i]+(t**3-2*t*t+t)*h[i]*m[i]+(3*t*t-2*t**3)*Y[i+1]+(t**3-t*t)*h[i]*m[i+1]
MB={}
def mal(ad): MB.setdefault(ad,bpy.data.materials.get(ad) or bpy.data.materials.new(ad));return MB[ad]
PAR={}
def nesne(ad,P,F,mt,duz=False,uv=None,N=None):
    me=bpy.data.meshes.new(ad);me.from_pydata([tuple(map(float,p)) for p in P],[],[tuple(map(int,f)) for f in F]);me.materials.append(mal(mt));me.polygons.foreach_set('use_smooth',[not duz]*len(me.polygons));o=bpy.data.objects.new(ad,me);bpy.context.collection.objects.link(o)
    l=me.uv_layers.new(name='UV0');A=np.asarray(uv if uv is not None else [(p[0],p[2]) for p in P],float);i=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',i);l.data.foreach_set('uv',A[i].ravel())
    if N is not None: me.normals_split_custom_set_from_vertices([tuple(n) for n in N])
    PAR[ad]=o;return o
def sik(c,e):      # çokgenin kenarını en çok e aralıkla böler
    c=[np.array(p,float) for p in c];o=[]
    for a,b in zip(c,c[1:]+c[:1]): n=max(1,int(math.ceil(np.linalg.norm(b-a)/e)));o+=[a+(b-a)*k/n for k in range(n)]
    return o
def kavis(c,r,n=6):      # köşeleri yuvarlar; r sayı ya da köşe başına
    o=[];m=len(c);r=[r]*m if np.isscalar(r) else r
    for i in range(m):
        p=np.array(c[i],float);a=np.array(c[i-1],float);b=np.array(c[(i+1)%m],float);u=(a-p);w=(b-p);lu,lw=np.linalg.norm(u),np.linalg.norm(w)
        if r[i]<=0: o.append(p);continue
        u/=lu;w/=lw;ko=np.clip(u@w,-1,1);al=math.acos(ko)
        if al>3.05: o.append(p);continue
        t=min(r[i]/math.tan(al/2),lu*.48,lw*.48);A,B=p+u*t,p+w*t
        for k in range(n+1): q=k/n;o.append((1-q)**2*A+2*q*(1-q)*p+q*q*B)
    return o
def daralt(c,d):      # çokgeni içeri alır (saçlar arası boşluk)
    c=np.array(c,float);al=.5*np.sum(c[:,0]*np.roll(c[:,1],-1)-np.roll(c[:,0],-1)*c[:,1]);c=c if al>0 else c[::-1];e=np.roll(c,-1,0)-c;e/=np.linalg.norm(e,axis=1)[:,None]+1e-12;n=np.c_[-e[:,1],e[:,0]];q=np.roll(n,1,0)+n;q/=np.maximum(np.sum(q*n,1),.35)[:,None];return c+q*d
def levha(ad,cev,yuz,mt,delik=(),e=.045,cizgi=(),kiv=.016,bosluk=.0,ayna=False,kal=0.):
    """cev: (u,v) çokgeni; yuz(u,v)->(n,3); cizgi: üzerinde köşe istenen v değerleri (keskin hatlar); kiv: kenarın içe kıvrımı"""
    c=sik(daralt(cev,bosluk),e*.55);dl=[sik(d,e*.55) for d in delik];P=[V(p) for p in c];K=[(i,(i+1)%len(c)) for i in range(len(c))]
    for d in dl: b=len(P);P+=[V(p) for p in d];K+=[(b+i,b+(i+1)%len(d)) for i in range(len(d))]
    A=np.array(c);u0,v0=A.min(0);u1,v1=A.max(0);us=np.arange(u0+e*.5,u1,e);vs=sorted(set(np.round(np.r_[np.arange(v0+e*.5,v1,e),[z+dz for z in cizgi for dz in(-.012,-.004,.004,.012)]],5)));vs=[z for z in vs if v0<z<v1]
    from matplotlib.path import Path
    G=np.array([(a,b) for b in vs for a in us]);ic=Path(A).contains_points(G,radius=-1e-9)
    for d in dl: ic&=~Path(np.array(d)).contains_points(G,radius=1e-9)
    tum=np.vstack([A]+[np.array(d) for d in dl]);from scipy.spatial import cKDTree
    G=G[ic];G=G[cKDTree(tum).query(G)[0]>e*.30] if len(G) else G;P+=[V(p) for p in G]
    co,_,fa,ov,_,_=delaunay_2d_cdt(P,K,[],0,1e-6);co=np.array([tuple(p) for p in co]);mer=np.array([co[list(f)].mean(0) for f in fa]);ic=Path(A).contains_points(mer)
    for d in dl: ic&=~Path(np.array(d)).contains_points(mer)
    F=[f for f,k in zip(fa,ic) if k];kul=sorted({i for f in F for i in f});yer={i:k for k,i in enumerate(kul)};co=co[kul];F=[tuple(yer[i] for i in f) for f in F];S=yuz(co[:,0],co[:,1]);h=1e-3;du=yuz(co[:,0]+h,co[:,1])-yuz(co[:,0]-h,co[:,1]);dv=yuz(co[:,0],co[:,1]+h)-yuz(co[:,0],co[:,1]-h);N=np.cross(du,dv);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    # dış yön: gövde parçası arabanın içinden uzağa, kabin ve kasa içi parçası odanın ortasına bakar (yanlışsa kıvrım dışarı taşar, UE'de yüz görünmez)
    kb=ad.startswith(('Doseme','Ates_','Yan_Ic','Arka_Ic','Tavan_Ic','Gogus','Gosterge_Dip','Torpido_Kapak','Kapi_Ic','Kapi_CerceveIc','Paspas','kp'));ks_=ad.startswith(('Kasa_Ic','Kasa_On','Arka_Kapak_Ic'));mr=np.array((-1.25,0,1.35) if kb else (-2.85,0,1.0) if ks_ else (-1.7,0,.7));y_o=np.sum(N*(S-mr))
    if (y_o>0)==(kb or ks_): N=-N
    f_=np.array(F);q=np.cross(S[f_[:,1]]-S[f_[:,0]],S[f_[:,2]]-S[f_[:,0]])
    if np.sum(q*N[f_[:,0]])<0: F=[f[::-1] for f in F]
    # dış yön: arabanın orta çizgisinden uzağa
    say=np.zeros(len(co),int);ks={}
    for f in F:
        for a,b in zip(f,f[1:]+f[:1]): ks[(a,b)]=ks.get((a,b),0)+1
    ke=[(a,b) for a,b in ks if (b,a) not in ks];S=list(S);N=list(N);UV=[tuple(x) for x in co];ek={}
    if kiv:      # kenar: dar bir pah, sonra içe kıvrım
        for a,b in ke:
            for i in(a,b):
                if i not in ek: ek[i]=(len(S),len(S)+1);n=N[i];S+=[S[i]-n*.0022,S[i]-n*kiv];N+=[n*.4,n*.0];UV+=[UV[i],UV[i]]
        kn={}
        for a,b in ke:
            d=np.array(S[b])-np.array(S[a]);t=np.cross(d,N[a]);t/=np.linalg.norm(t)+1e-12
            for i in(a,b): kn.setdefault(i,[]).append(t)
        for i,(p,r) in ek.items():
            t=np.mean(kn[i],0);t/=np.linalg.norm(t)+1e-12;n=N[i];S[p]=S[i]+t*.0016-n*.0018;S[r]=S[p]-n*kiv;N[p]=n*.55+t*.83;N[r]=t
        for a,b in ke: F+=[(b,a,ek[a][0],ek[b][0]),(b_:=ek[b][0],ek[a][0],ek[a][1],ek[b][1])]
    S=np.array(S);N=np.array(N);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;o=nesne(ad,S,F,mt,uv=UV,N=N)
    if ayna: nesne(ad.replace('_L','_R'),S*[1,-1,1],[f[::-1] for f in F],mt,uv=UV,N=N*[1,-1,1])
    return o
# ------------------------------------------------ resimden okunan ölçüler
px=lambda x,y:((303-x)/350.,(635-y)/350.)
DB=2.92;RT=.346;RJ=.215
Z_ALT,Z_OLUK,Z_SIRT=.343,.886,1.0
PROF=[(.30,.885),(.343,.905),(.42,.938),(.55,.960),(.70,.970),(.84,.972),(.872,.971),(.880,.967),(.888,.958),(.900,.957),(.97,.974),(.99,.981),(1.0,.984),(1.012,.984),(1.05,.977),(1.09,.958),(1.13,.927),(1.165,.885),(1.20,.82),(1.24,.70)]
EN=[(-4.05,.975),(-3.89,.985),(-3.4,.998),(-1.0,1.0),(-.3,.996),(.2,.985),(.5,.965),(.70,.935)]      # burna doğru daralır
def yan(x,z): x,z=np.asarray(x,float),np.asarray(z,float);return np.c_[x,egri(PROF,z)*egri(EN,x),z]
KASA_UST=1.143
PROFK=[(z,y) for z,y in PROF if z<1.03]+[(1.05,.978),(1.09,.968),(1.12,.955),(1.143,.938),(1.16,.90)]
def yank(x,z): x,z=np.asarray(x,float),np.asarray(z,float);return np.c_[x,egri(PROFK,z)*egri(EN,x),z]
ON_KEMER=[px(*p) for p in((146,497),(150,466),(163,424),(188,386),(226,365),(270,358),(335,357),(384,365),(418,388),(441,424),(462,470),(487,515))]
AR_KEMER=[px(*p) for p in((1188,507),(1191,470),(1202,434),(1226,406),(1262,392),(1330,387),(1386,391),(1424,410),(1450,440),(1476,472),(1506,498))]
def kemer(c,n=44):      # resimden okunan kemer noktalarından pürüzsüz eğri; iki uç düz iner
    c=np.array(c,float);t=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];from scipy.interpolate import UnivariateSpline as U
    w=np.ones(len(c));w[[0,-1]]=30;u=np.linspace(0,t[-1],n);return [tuple(q) for q in np.c_[U(t,c[:,0],w=w,s=2.2e-4*len(c))(u),U(t,c[:,1],w=w,s=2.2e-4*len(c))(u)]]
ON_KEMER,AR_KEMER=kemer(ON_KEMER),kemer(AR_KEMER)
# KAPUT: yarım kesit, ortadan yan hattın altına (s: 0 orta, 1 alt kenar). Üst düz, omuzda yuvarlanır, sırtta keskinleşir, altta içe girer.
KZ=[(-.62,1.232),(-.40,1.224),(-.10,1.203),(.20,1.168),(.42,1.122),(.56,1.074),(.63,1.040),(.68,1.004),(.70,.985)]
def kaput(x,v):      # v: -1 (sağ alt kenar) .. 0 (orta) .. 1 (sol alt kenar)
    x,v=np.asarray(x,float),np.asarray(v,float);a=np.abs(v);z0=egri(KZ,x);e=egri(EN,x);k=np.clip((z0-1.006)/.22,.02,1)
    Y=np.stack([0*e,.30*e,.455*e,.50*e,.66*e,.80*e,.90*e,.955*e,.984*e,.978*e,.947*e]);Z=np.stack([z0,z0-.003*k,z0-.007*k,z0-.021*k,z0-.034*k,z0-.062*k-.0*k,1.006+(z0-1.006)*.50,1.006+(z0-1.006)*.22,0*z0+1.002,0*z0+.985,0*z0+.890]);S=np.array([0,.20,.31,.345,.46,.57,.665,.735,.80,.83,1.])
    y=np.empty(len(x));z=np.empty(len(x))
    for i in range(len(x)): y[i]=egri(np.c_[S,Y[:,i]],[a[i]])[0];z[i]=egri(np.c_[S,Z[:,i]],[a[i]])[0]
    return np.c_[x,y*np.sign(v),z]
# KABİN: gövdenin üstünde omuz içeri girer, cam bölümü hafif içe yatık yükselir
PROFC=[(z,y) for z,y in PROF if z<1.03]+[(1.05,.977),(1.095,.957),(1.135,.922),(1.165,.880),(1.19,.842),(1.215,.818),(1.26,.804),(1.40,.785),(1.62,.752),(1.70,.735)]
def yanc(x,z): x,z=np.asarray(x,float),np.asarray(z,float);return np.c_[x,egri(PROFC,z)*egri(EN,x),z]
def on_cam(y,z):      # ön cam düzlemi: eğik ve kenarlara doğru geriye kıvrık
    y,z=np.asarray(y,float),np.asarray(z,float);return np.c_[-.535-(z-1.19)*.565-.16*(np.abs(y)/.80)**2.6,y,z]
def arka(y,z): y,z=np.asarray(y,float),np.asarray(z,float);return np.c_[-1.776+(z-1.19)*.018+.03*(np.abs(y)/.80)**3,y,z]
def tavan(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float);u=(x+.735)/(-1.775+.735);z=egri([(-1.80,1.672),(-1.70,1.700),(-1.50,1.722),(-1.25,1.730),(-1.0,1.724),(-.85,1.705),(-.76,1.676),(-.72,1.655)],x);return np.c_[x,y,z-.030*(np.abs(y)/.70)**2-.055*np.clip((np.abs(y)-.60)/.17,0,1)**2]
def on_kusak(y,z): y,z=np.asarray(y,float),np.asarray(z,float);return np.c_[.700-.020*(1-np.clip((z-.886)/.10,0,1))-.055*(np.abs(y)/.92)**3,y,z]
# ------------------------------------------------ parça yapıcılar
def don(ad,prof,mt,n=48,eks='y',yer=(0,0,0),kapali=True,duz=False,acik=False):      # prof: (eksen boyunca, yarıçap)
    P=[];F=[];m=len(prof)
    for k in range(n):
        a=2*math.pi*k/n;c,q=math.cos(a),math.sin(a)
        for h,r in prof: P.append({'y':(r*c,h,r*q),'x':(h,r*c,r*q),'z':(r*c,r*q,h)}[eks])
    for k in range(n):
        for j in range(m-1): a,b=k*m+j,((k+1)%n)*m+j;F.append((a,a+1,b+1,b))
    return bit(ad,P,F,mt,yer,duz)
def bit(ad,P,F,mt,yer=(0,0,0),duz=False,aci=32):      # yönü tutarlı, keskin kenarı keskin
    b=bmesh.new();v=[b.verts.new(tuple(np.array(p,float)+yer)) for p in P]
    for f in F:
        g=[]
        for i in f:
            if v[i] not in g: g.append(v[i])
        if len(g)>2:
            try: b.faces.new(g)
            except ValueError: pass
    bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5);bmesh.ops.recalc_face_normals(b,faces=b.faces);me=bpy.data.meshes.new(ad);b.to_mesh(me);b.free();me.materials.append(mal(mt));me.polygons.foreach_set('use_smooth',[not duz]*len(me.polygons))
    if not duz: me.set_sharp_from_angle(angle=math.radians(aci))
    o=bpy.data.objects.new(ad,me);bpy.context.collection.objects.link(o);l=me.uv_layers.new(name='UV0')
    for p in me.polygons:
        n=p.normal;a=max(range(3),key=lambda q:abs(n[q]))
        for li in p.loop_indices: c=me.vertices[me.loops[li].vertex_index].co;l.data[li].uv=((c.y,c.z),(c.x,c.z),(c.x,c.y))[a]
    PAR[ad]=o;return o
def kutu(ad,a,b,mt,r=.004,n=2):
    b_=bmesh.new();bmesh.ops.create_cube(b_,size=1.);a,b=np.array(a,float),np.array(b,float)
    for v in b_.verts: v.co=V((a+b)/2+np.array(v.co)*(b-a))
    if r: bmesh.ops.bevel(b_,geom=b_.edges[:],offset=min(r,.45*min(abs(b-a))),segments=n,profile=.5,affect='EDGES')
    P=[tuple(v.co) for v in b_.verts];b_.verts.index_update();F=[tuple(v.index for v in f.verts) for f in b_.faces];b_.free();return bit(ad,P,F,mt)
def boru(ad,yol,r,mt,n=10,kapak=True):
    Y=[np.array(p,float) for p in yol];P=[];F=[];up=np.array((0,0,1.));m=len(Y);R_=[r]*m if np.isscalar(r) else r;e=None
    for i,p in enumerate(Y):
        t=Y[min(i+1,m-1)]-Y[max(i-1,0)];t/=np.linalg.norm(t)+1e-12
        if e is None: e=np.cross(t,up if abs(t@up)<.9 else (1.,0,0))
        e=e-t*(e@t);e/=np.linalg.norm(e)+1e-12;g=np.cross(t,e);P+=[p+R_[i]*(math.cos(2*math.pi*k/n)*e+math.sin(2*math.pi*k/n)*g) for k in range(n)]
    for i in range(m-1): F+=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for k in range(n)]
    if kapak: F+=[tuple(range(n))[::-1],tuple((m-1)*n+k for k in range(n))]
    return bit(ad,P,F,mt,aci=50)
def supur(ad,kes,yol,mt,aci=28):      # kes: (dışa, yukarı) kesiti; yol: (x,y) çizgisi, z; dışa = yolun solu
    Y=np.array(yol,float);P=[];F=[];m=len(kes)
    for i in range(len(Y)):
        t=Y[min(i+1,len(Y)-1)]-Y[max(i-1,0)];t/=np.linalg.norm(t);n=np.array((t[1],-t[0]))
        for d,z in kes: P.append((Y[i][0]+n[0]*d,Y[i][1]+n[1]*d,z))
    for i in range(len(Y)-1): F+=[(i*m+k,i*m+(k+1)%m,(i+1)*m+(k+1)%m,(i+1)*m+k) for k in range(m)]
    F+=[tuple(range(m)),tuple((len(Y)-1)*m+k for k in range(m))];return bit(ad,P,F,mt,aci=aci)
def aynala(ad):
    o=PAR[ad];me=o.data.copy();me.transform(__import__('mathutils').Matrix.Scale(-1,4,(0,1,0)));me.flip_normals();q=bpy.data.objects.new(ad.replace('_L','_R'),me);bpy.context.collection.objects.link(q);PAR[q.name]=q;return q
def birles(ad,L):
    for o in bpy.context.selected_objects: o.select_set(False)
    L=[PAR[q] if isinstance(q,str) else q for q in L]
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]
    for q in [k for k,v in PAR.items() if v in L]: PAR.pop(q)
    bpy.ops.object.join();L[0].name=L[0].data.name=ad;PAR[ad]=L[0];return L[0]
def lastik(ad):      # 7.00-15 çapraz katlı: yuvarlak omuz, dört zikzak olukla beş sıra diş, yanakta kuşaklar. Merkez 0, eksen y, dış yüz +y
    n=120;G=.092;yan_=[(-.066,RJ+.004),(-.083,RJ+.018),(-.094,.262),(-.095,.285),(-.0925,.292),(-.0925,.298),(-.090,.308),(-.082,.325),(-.076,.3345)]
    olu=(-.046,-.0155,.0155,.046);P=[];F=[];sat=[]
    for k in range(n):
        a=2*math.pi*k/n;zz=.0042*(1 if k%4<2 else -1);pr=list(yan_)
        for q in olu: pr+=[(q-.0048+zz,None),(q-.0030+zz,-1),(q+.0030+zz,-1),(q+.0048+zz,None)]
        pr=[(h,(RT-.0068*(h/.076)**2 if r is None else RT-.0105 if r==-1 else r)) for h,r in pr]+[(-h,r) for h,r in yan_[::-1]];sat=len(pr)
        # omuz çentikleri
        pr=[(h,r-(.0035 if .080<abs(h)<.088 and k%4==0 else 0)) for h,r in pr];P+=[(r*math.cos(a),h,r*math.sin(a)) for h,r in pr]
    for k in range(n): F+=[(k*sat+j,k*sat+j+1,((k+1)%n)*sat+j+1,((k+1)%n)*sat+j) for j in range(sat-1)]
    return bit(ad,P,F,'MP_Lastik',aci=40)
def jant(ad):      # 15 inç basma çelik jant: kenar, çukur, kubbe, altı bijon, ortada göbek
    pr=[(.066,RJ-.001),(.076,RJ+.006),(.080,RJ+.002),(.078,RJ-.006),(.062,RJ-.013),(.050,RJ-.018),(.030,RJ-.021),(.022,.186),(.026,.176),(.040,.168),(.050,.156),(.053,.142),(.050,.124),(.044,.108),(.043,.070),(.046,.052)]
    L=[don(ad+'0',pr,'MP_Jant',64),don(ad+'1',[(-.066,RJ-.001),(-.074,RJ+.004),(-.070,RJ-.010),(-.02,RJ-.020),(.024,.187)],'MP_Jant',64),don(ad+'2',[(.040,.054),(.066,.050),(.070,.046),(.092,.044),(.096,.038),(.097,0)],'MP_Pas',32)]
    for k in range(6):
        a=math.pi*k/3+.3;x,z=.090*math.cos(a),.090*math.sin(a);L+=[don(ad+'b%d'%k,[(.040,.0145),(.056,.0135),(.062,.009),(.070,.0075),(.071,0)],'MP_Pas',6,yer=(x,0,z),duz=True)]
    return birles(ad,L)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);BO='MP_Boya';b=.0022
    # ön çamurluk (alt): burundan kapıya, hattın altı
    al=[(.655,Z_OLUK-.0006),(.655,.47)]+ON_KEMER+[(-.688,Z_ALT),(-.688,Z_OLUK-.0006)];levha('Camurluk_L',kavis(al,[.01,.03]+[0]*len(ON_KEMER)+[.008,.006]),yan,BO,bosluk=b,ayna=True,cizgi=(.875,))
    levha('Kaput',kavis([(-.402,-1),(-.402,1),(.655,1),(.690,.80),(.698,.4),(.700,0),(.698,-.4),(.690,-.80),(.655,-1)],[.01,.01,0,0,0,0,0,0,0]),kaput,BO,bosluk=b,e=.05,cizgi=(-.83,-.80,-.345,-.31,.31,.345,.80,.83))
    ky=[(-.406,Z_OLUK+.0006),(-.688,Z_OLUK+.0006),(-.688,1.205),(-.60,1.205),(-.406,1.185)];levha('Torpido_L',kavis(ky,.006),lambda x,z:yanc(x,z),BO,bosluk=b,ayna=True,cizgi=(Z_SIRT,))
    # KAPI (resim 05 ve 09): tek çevre çizgisi hem kapıyı hem kasanın boşluğunu keser; aralık her yerde 4.4 mm
    from shapely.geometry import Polygon as Pg
    pc=[px(*q) for q in((604,211),(664,84),(836,84),(857,211))];PC=kavis(pc,[.016,.030,.060,.022],10)
    dis=[px(545,497),px(545,232),px(580,212),px(648,60),px(850,60),px(890,222),px(890,497)];KD=kavis(dis,[.016,.05,.04,.022,.030,.10,.016],10)
    levha('Kapi_L',KD,yanc,BO,delik=[PC],bosluk=b,ayna=True,e=.034,cizgi=(.872,.884,.895,Z_SIRT))
    es=Pg([(-.691,Z_ALT),(-.691,1.19),(-.920,1.650),(-1.60,1.650),(-1.776,1.640),(-1.776,Z_ALT)]).difference(Pg(KD)).buffer(-b,join_style=2);es=[g for g in getattr(es,'geoms',[es]) if g.area>4e-4]
    for k,g in enumerate(es):
        ad='Kabin_Yan%s_L'%('' if k==0 else k);levha(ad,[tuple(q) for q in list(g.exterior.coords)[:-1]],yanc,BO,ayna=True,e=.034,cizgi=(.872,.884,.895,Z_SIRT))
    def serit(ad,c,der,mt,ters=False):      # çevre boyunca derinliğe inen bant: der(x,z) -> dıştan içe y basamakları
        c=sik(c,.022);n=len(c);P=[];F=[]
        for x,z in c:
            y0=float(yanc([x],[z])[0][1]);D_=der(x,z);m=len(D_);P+=[(x,y0-d,z) for d in D_]
        for i in range(n): F+=[(i*m+k,i*m+k+1,((i+1)%n)*m+k+1,((i+1)%n)*m+k) for k in range(m-1)]
        bit(ad,P,F,mt,aci=40);aynala(ad)
    ic_d=lambda x,z:float(.112+(.046-.112)*yum(1.10,1.20,z))      # kapının kalınlığı: altta 11 cm, cam çerçevesinde 4.6 cm
    serit('Kapi_Kenar_L',list(daralt(KD,b+.0016)),lambda x,z:(.010,.5*ic_d(x,z),ic_d(x,z)),BO)
    serit('Kapi_CamYuva_L',PC,lambda x,z:(.010,.026,.046),BO)
    serit('Kasa_Pervaz_L',list(daralt(KD,-.0030)),lambda x,z:(.010,.5*ic_d(x,z),ic_d(x,z)+.012),BO)
    # pervazın basamağı: kapının arkasını kapatan sac ve üstündeki siyah kauçuk fitil
    levha('Kasa_Basamak_L',list(daralt(KD,-.0035)),lambda x,z:yanc(x,z)-np.c_[0*np.asarray(x),np.array([ic_d(a_,b_)+.012 for a_,b_ in zip(np.atleast_1d(x),np.atleast_1d(z))]),0*np.asarray(x)],BO,delik=[kavis([tuple(q) for q in daralt(dis,.036)],[.05,.05,.04,.03,.04,.10,.05],8)],e=.05,kiv=0,ayna=True)
    q=[(x,float(yanc([x],[z])[0][1])-ic_d(x,z)-.006,z) for x,z in sik(list(daralt(KD,.016)),.03)];boru('Kapi_Fitil_L',q+q[:1],.0065,'MP_Kaucuk',8,False);aynala('Kapi_Fitil_L')
    # camın iç çerçevesi
    levha('Kapi_CerceveIc_L',kavis([px(549,232),px(580,214),px(649,63),px(849,63),px(888,222),(px(888,222)[0],1.165),(px(549,232)[0],1.165)],[.02,.04,.02,.03,.08,0,0],8),lambda x,z:yanc(x,z)-np.c_[0*np.asarray(x),np.array([ic_d(a_,b_) for a_,b_ in zip(np.atleast_1d(x),np.atleast_1d(z))]),0*np.asarray(x)],BO,delik=[PC],e=.045,kiv=0,ayna=True)
    levha('OnCam_Cerceve',kavis([(-.80,1.185),(.80,1.185),(.735,1.655),(-.735,1.655)],.02),on_cam,BO,delik=[kavis([(-.725,1.225),(.725,1.225),(.675,1.615),(-.675,1.615)],.07)],e=.05)
    levha('Arka_Panel',kavis([(-.90,.60),(.90,.60),(.90,1.02),(.80,1.20),(.735,1.635),(-.735,1.635),(-.80,1.20),(-.90,1.02)],.02),arka,BO,delik=[kavis([(-.655,1.235),(.655,1.235),(.625,1.555),(-.625,1.555)],.07)],e=.06)
    levha('Tavan',kavis([(-.728,-.60),(-.722,0),(-.728,.60),(-.80,.755),(-1.70,.755),(-1.80,.66),(-1.812,0),(-1.80,-.66),(-1.70,-.755),(-.80,-.755)],[.05,0,.05,.09,.08,.06,0,.06,.08,.09]),tavan,BO,e=.05,kiv=.026)
    levha('On_Kusak',kavis([(-.905,.890),(.905,.890),(.925,.985),(-.925,.985)],.01),on_kusak,BO,delik=[kavis([(k*.70-.105,.915),(k*.70+.105,.915),(k*.70+.105,.965),(k*.70-.105,.965)],.018) for k in(-1,1)]+[kavis([(k*.19-.155,.925),(k*.19+.155,.925),(k*.19+.155,.957),(k*.19-.155,.957)],.012) for k in(-1,1)],e=.05)
    ks=[(-1.80,Z_ALT+.005),(-1.80,KASA_UST),(-3.885,KASA_UST),(-3.885,.40)]+AR_KEMER[::-1];levha('Kasa_Yan_L',kavis(ks,[.02,.012,.012,.03]+[0]*len(AR_KEMER)),yank,BO,bosluk=b,ayna=True,cizgi=(.872,.884,.895,Z_SIRT))
    # ---- tekerler: tek model, dört yerde
    lastik('Lastik');jant('Jant');birles('Teker',['Lastik','Jant'])
    # ---- tamponlar: resimde kalın, köşede geriye döner, ortada oluklu
    def tampon(ad,x0,isa,z0,z1,cukur=0.):
        n=41;Y=[];yy=np.linspace(-.955,.955,n)
        for y in yy: a=abs(y);Y.append((x0+isa*(-.075*max(0,(a-.80)/.155)**2-.030*(a/.95)**2),y))
        if isa<0: Y=Y[::-1]
        kes=[(0,0),(.022,.004),(.038,.020),(.045,.050),(.040,.074),(.047,.084),(.047,.112),(.036,.140),(.014,.152),(0,.152),(-.010,.140),(.028,.108),(.030,.050),(.010,.014)];P=[];F=[];m=len(kes)
        for i in range(n):
            t=np.array(Y[min(i+1,n-1)])-np.array(Y[max(i-1,0)]);t/=np.linalg.norm(t);nn=np.array((t[1],-t[0]));y=Y[i][1];c=cukur*yum(.36,.24,abs(y));u=1-.12*yum(.86,.95,abs(y))
            for d,z in kes: P.append((Y[i][0]+nn[0]*d,y+nn[1]*d,z0+(z*(1-c)+0*c)*u*(z1-z0)/.152+.004))
        for i in range(n-1): F+=[(i*m+k,i*m+(k+1)%m,(i+1)*m+(k+1)%m,(i+1)*m+k) for k in range(m)]
        F+=[tuple(range(m)),tuple((n-1)*m+k for k in range(m))];bit(ad,P,F,'MP_Krom',aci=30)
        for k,y in enumerate((-.80,-.32,.32,.80)): don(ad+'v%d'%k,[(0,.014),(.004*isa,.014),(.009*isa,.009),(.010*isa,0)],'MP_Krom',12,'x',yer=(x0+isa*(.044-.030*(y/.95)**2),y,z0+.100))
        birles(ad,[ad]+[ad+'v%d'%k for k in range(4)])
    tampon('Tampon_On',.722,1,.372,.530);tampon('Tampon_Arka',-3.930,-1,.372,.525,.42)
    # ---- ızgara: çukur kara yuva, krom çerçeve, ince kafes, kare çerçeveli yuvarlak farlar (kendi çizgimiz: ortada üç dikey çıta, marka yok)
    def yuva(y,z): y,z=np.asarray(y,float),np.asarray(z,float);return np.c_[.690-.045*(np.abs(y)/.92)**3-0*z,y,z]
    levha('On_Yuz',kavis([(-.945,.44),(.945,.44),(.925,.880),(-.925,.880)],[.05,.05,.02,.02]),yuva,BO,delik=[kavis([(-.865,.545),(.865,.545),(.865,.835),(-.865,.835)],.045)],e=.05,kiv=.055)
    kutu('Izgara_Dip',(.560,-.86,.545),(.566,.86,.835),'MP_Kara',0)
    L=[]
    for k,z in enumerate((.628,.770)): kutu('ig%d'%k,(.655,-.62,z-.017),(.684,.62,z+.017),'MP_Krom',.009,3);L.append('ig%d'%k)
    for k in range(8): z=.649+.0145*k;kutu('iy%d'%k,(.640,-.61,z-.0017),(.664,.61,z+.0017),'MP_Krom',0);L.append('iy%d'%k)
    for k in range(61): y=-.60+.02*k;kutu('id%d'%k,(.642,y-.0013,.640),(.660,y+.0013,.758),'MP_Krom',0);L.append('id%d'%k)
    for k in(-1,0,1): kutu('io%d'%k,(.660,k*.030-.006,.640),(.680,k*.030+.006,.758),'MP_Krom',.003);L.append('io%d'%k)
    birles('Izgara',L)
    for ad,y0 in(('L',.735),('R',-.735)):
        c=[(y0-.115,.578),(y0+.115,.578),(y0+.115,.808),(y0-.115,.808)];t=np.linspace(0,2*math.pi,40,endpoint=False);d=[(y0+.092*math.cos(q),.693+.092*math.sin(q)) for q in t]
        levha('Far_Cerceve_'+ad,kavis(c,.040),lambda y,z:np.c_[.672+.010*np.clip((np.hypot(y-y0,z-.693)-.09)/.03,0,1)*0+.004*np.cos(np.clip((np.hypot(y-y0,z-.693)-.092)/.05,0,1)*math.pi),y,z],'MP_Krom',delik=[d],e=.022,kiv=.030)
        don('Far_Ayna_'+ad,[(.590,.0),(.592,.030),(.605,.060),(.630,.080),(.655,.090)],'MP_Ayna',40,'x',(0,y0,.693));don('Far_Halka_'+ad,[(.648,.093),(.664,.0955),(.670,.092),(.668,.086),(.660,.085)],'MP_Krom',40,'x',(0,y0,.693))
        don('Far_Cam_'+ad,[(.662,.0865),(.670,.070),(.677,.045),(.681,.020),(.682,0)],'MP_FarCam',40,'x',(0,y0,.693))
        kutu('Sinyal_'+ad,(.655,y0*.952-.098,.918),(.672,y0*.952+.098,.962),'MP_Turuncu',.008)
    # ---- camlar
    def cam(ad,c,yz,k=.006,e=.08): levha(ad,c,lambda a,b:yz(a,b)-np.array(k)*[[1,0,0]] if isinstance(k,tuple) else yz(a,b),'MP_Cam',e=e,kiv=0)
    levha('OnCam',kavis([(-.735,1.215),(.735,1.215),(.685,1.625),(-.685,1.625)],.06),lambda y,z:on_cam(y,z)-[[.010,0,0]],'MP_Cam',e=.09,kiv=0);levha('ArkaCam',kavis([(-.665,1.225),(.665,1.225),(.635,1.565),(-.635,1.565)],.06),lambda y,z:arka(y,z)+[[.010,0,0]],'MP_Cam',e=.09,kiv=0)
    kc=[px(*q) for q in((676,213),(676,82),(838,82),(859,213))];levha('YanCam_L',kavis(kc,[.004,.004,.06,.02],8),lambda x,z:yanc(x,z)-[[0,.026,0]],'MP_Cam',e=.09,kiv=0,ayna=True)
    kk=[px(*q) for q in((602,213),(664,82),(669,82),(669,213))];levha('Kelebek_L',kavis(kk,.006),lambda x,z:yanc(x,z)-[[0,.022,0]],'MP_Cam',e=.09,kiv=0,ayna=True)
    y_=lambda x,z,d=0.:tuple(yanc([x],[z])[0]-np.array((0,d,0)));xk=px(672,0)[0]
    q=[y_(x,z,.014) for x,z in sik(PC,.02)];boru('Cam_Fitil_L',q+q[:1],.0072,'MP_Kaucuk',8,False);aynala('Cam_Fitil_L')
    boru('kd_a',[y_(xk,z,.016) for z in np.linspace(1.212,1.574,10)],.0075,'MP_Kaucuk',8);kq=[px(*q) for q in((612,207),(664,92),(667,92),(667,207))];q=[y_(x,z,.018) for x,z in sik(kavis(kq,.012),.02)];boru('kd_b',q+q[:1],.0042,'MP_Krom',8,False);boru('kd_c',[y_(xk+.020,1.255,.030),y_(xk+.045,1.262,.044),y_(xk+.075,1.262,.046)],[.005,.0055,.004],'MP_Krom',8);birles('Kelebek_Cerceve_L',['kd_a','kd_b','kd_c']);aynala('Kelebek_Cerceve_L')
    def fitil(ad,c,f,r=.010): q=[f(a,b) for a,b in sik(c,.05)];boru(ad,q+q[:1],r,'MP_Kaucuk',8,False)
    fitil('OnCam_Fitil',kavis([(-.725,1.225),(.725,1.225),(.675,1.615),(-.675,1.615)],.07),lambda a,b:tuple(on_cam([a],[b])[0]+(.002,0,0)),.013);fitil('ArkaCam_Fitil',kavis([(-.655,1.235),(.655,1.235),(.625,1.555),(-.625,1.555)],.07),lambda a,b:tuple(arka([a],[b])[0]),.012)
    # ---- KASA: iç saç, meşe taban, çelik şeritler, teker davlumbazı, ön duvar, arka direkler
    XK0,XK1,YK,ZT=-1.815,-3.86,.800,.640
    def dik(ad,c,f,**k): levha(ad,c,f,BO,**k)
    levha('Kasa_Ic_L',kavis([(XK0,ZT-.01),(XK1,ZT-.01),(XK1,1.128),(XK0,1.128)],0),lambda x,z:np.c_[x,YK+.012*np.sin(np.clip((np.asarray(z)-.80)/.22,0,1)*math.pi)**2,z],BO,e=.09,kiv=0,ayna=True)
    levha('Kasa_Kupeste_L',kavis([(XK0-.0,.795),(XK1,.795),(XK1,.940),(XK0,.940)],.004),lambda x,y:np.c_[x,y,1.139-.010*np.clip((np.asarray(y)-.915)/.025,0,1)**2],BO,e=.07,kiv=.02,ayna=True)
    levha('Kasa_On',kavis([(-.80,ZT-.01),(.80,ZT-.01),(.80,1.128),(-.80,1.128)],0),lambda y,z:np.c_[XK0-.010*yum(.68,.60,np.abs(y))*yum(.72,.78,z)*yum(1.06,1.0,z),y,z],BO,e=.07,kiv=.02)
    for k in range(8): a=-.795+k*1.59/8;kutu('mt%d'%k,(XK1,a+.012,ZT-.022),(XK0,a+1.59/8-.012,ZT),'MP_Mese',.002,1)
    for k in range(9):
        a=-.795+k*1.59/8;kutu('ms%d'%k,(XK1,a-.018,ZT-.004),(XK0,a+.018,ZT+.004),'MP_Pas',.003,1)
        for q in range(7): don('mc%d_%d'%(k,q),[(0,.009),(.0025,.0075),(.004,0)],'MP_Pas',8,'z',(XK0-.12-q*.30,a,ZT+.003))
    birles('Kasa_Taban',[q for q in PAR if q[:2] in('mt','ms','mc')])
    P=[];F=[];n=22
    for k in range(n+1):
        t=math.pi*k/n;x=-DB+.430*math.cos(t);z=ZT-.01+.265*math.sin(t)**.8
        for y,dz in((.800,0),(.690,0),(.655,-.012),(.640,-.045)): P.append((x if dz>-.04 else -DB+.415*math.cos(t),y,max(ZT-.01,z+dz)))
        P.append((-DB+.41*math.cos(t),.640,ZT-.01))
    for k in range(n): F+=[(k*5+j_,k*5+j_+1,(k+1)*5+j_+1,(k+1)*5+j_) for j_ in range(4)]
    bit('Davlumbaz_L',P,F,BO,aci=40);aynala('Davlumbaz_L')
    # arka yüz: lamba direği ile kapak arası
    fr=[(.812,.60),(.812,1.135),(.945,1.135),(.968,1.04),(.975,.995),(.958,.90),(.972,.86),(.968,.62),(.955,.55),(.812,.55)]
    d1=kavis([(.868,.728),(.940,.728),(.940,.890),(.868,.890)],.022);t=np.linspace(0,2*math.pi,20,endpoint=False);d2=[(.904+.030*math.cos(q),.655+.030*math.sin(q)) for q in t]
    levha('Arka_Direk_L',kavis(fr,[0,.01,.02,.03,.01,.01,.01,.02,.02,0]),lambda y,z:np.c_[-3.888-.006*np.sin(np.clip((np.asarray(y)-.81)/.16,0,1)*math.pi),y,z],BO,delik=[d1,d2],e=.035,kiv=.022,ayna=True)
    q=[(-3.896,a,b) for a,b in sik(d1,.012)];boru('Stop_Cerceve_L',q+q[:1],.0065,'MP_Krom',8,False);aynala('Stop_Cerceve_L')
    levha('Stop_L',daralt(d1,.002),lambda y,z:np.c_[-3.893-.010*(1-((np.asarray(y)-.904)/.037)**2).clip(0)-.0015*np.cos((np.asarray(z)-.73)*2*math.pi/.016),y,z],'MP_Kirmizi',e=.0045,kiv=0,ayna=True)
    don('Geri_Halka_L',[(-3.886,.034),(-3.898,.032),(-3.899,.027),(-3.890,.025)],'MP_Krom',24,'x',(0,.904,.655));aynala('Geri_Halka_L');don('Geri_Cam_L',[(-3.890,.026),(-3.897,.016),(-3.899,0)],'MP_FarCam',24,'x',(0,.904,.655));aynala('Geri_Cam_L')
    # arka kapak: basma çukur panel, üstte ve altta kabarık kuşak; yazı yerine kendi damgamız dokuda. Menteşe altta (z=.60)
    def kapak(y,z):
        y,z=np.asarray(y,float),np.asarray(z,float);ic=yum(.745,.700,np.abs(y));return np.c_[-3.872-.014*ic*(yum(.62,.645,z)*yum(.735,.710,z)+yum(.985,1.01,z)*yum(1.10,1.075,z))+.010*ic*yum(.735,.755,z)*yum(.970,.950,z),y,z]
    levha('Arka_Kapak',kavis([(-.806,.605),(.806,.605),(.806,1.125),(-.806,1.125)],.012),kapak,BO,e=.045,kiv=.030,cizgi=(.625,.64,.715,.73,.745,.96,.99,1.0,1.08,1.09))
    levha('Arka_Kapak_Ic',kavis([(-.800,.612),(.800,.612),(.800,1.118),(-.800,1.118)],.010),lambda y,z:np.c_[-3.838+.008*np.clip(np.sin((np.asarray(y)+.80)*2*math.pi/.32)*3,-1,1)*yum(.66,.70,z)*yum(1.08,1.04,z),y,z],BO,e=.035,kiv=0)
    # zincirler: kauçuk kılıflı; kapalıyken sarkar
    for ad,i in(('L',1),('R',-1)):
        Y=[(-3.80+.02*math.sin(math.pi*t),i*(.780-.02*math.sin(math.pi*t)),1.085-.16*math.sin(math.pi*t)) for t in np.linspace(0,1,15)];boru('Zincir_'+ad,Y,[.011 if 3<k<11 else .006 for k in range(15)],'MP_Kaucuk',8)
    # ---- dış donanım: kapı kolu, ayna, silecek, anten, benzin kapağı, rozet
    xk,zk=px(845,256);yk=float(yanc([xk],[zk])[0][1]);boru('Kol_L',[(xk+.088,yk-.004,zk),(xk+.080,yk+.022,zk+.002),(xk+.02,yk+.031,zk+.004),(xk-.05,yk+.030,zk+.002),(xk-.088,yk+.020,zk-.002)],[.010,.011,.0115,.0125,.007],'MP_Krom',12);don('Kol_Dugme_L',[(0,.013),(.024,.013),(.027,.010),(.027,0)],'MP_Krom',16,'y',(xk+.080,yk-.002,zk));birles('KapiKolu_L',['Kol_L','Kol_Dugme_L']);aynala('KapiKolu_L')
    ax,az=px(592,240);ay=float(yanc([ax],[az])[0][1]);tx,tz=px(655,195);kutu('Ayna_Taban_L',(ax-.045,ay-.010,az-.012),(ax+.045,ay+.006,az+.010),'MP_Krom',.005);boru('Ayna_Kol_L',[(ax,ay,az),(ax-.03,ay+.05,az+.03),(tx+.02,ay+.150,tz-.055),(tx+.012,ay+.165,tz-.01)],.0055,'MP_Krom',10)
    don('Ayna_Tas_L',[(.020,0),(.018,.022),(.008,.052),(-.004,.064),(-.009,.0655),(-.011,.063)],'MP_Krom',36,'x',(tx,ay+.168,tz));don('Ayna_Yuz_L',[(-.008,.0625),(-.0085,0)],'MP_Ayna',36,'x',(tx,ay+.168,tz));birles('Ayna_L',['Ayna_Taban_L','Ayna_Kol_L','Ayna_Tas_L','Ayna_Yuz_L']);aynala('Ayna_L')
    for ad,y0 in(('L',.40),('R',-.18)):
        a=on_cam([y0-.40],[1.262])[0]+(.012,0,0);b0=np.array((-.500,y0,1.222));don('Sil_Mil_'+ad,[(-.012,.013),(.006,.013),(.016,.008),(.018,0)],'MP_Krom',14,'z',tuple(b0));boru('Sil_Kol_'+ad,[b0+(0,0,.010),b0+(.004,-.10,.022),a+(.010,.02,.004)],[.006,.005,.0035],'MP_Krom',8)
        boru('Sil_Lastik_'+ad,[on_cam([y0-.40+d],[1.262+.018*abs(d)/.2])[0]+(.006,0,0) for d in np.linspace(-.20,.20,9)],.0045,'MP_Kaucuk',6);birles('Silecek_'+ad,['Sil_Mil_'+ad,'Sil_Kol_'+ad,'Sil_Lastik_'+ad])
    q=yanc([-.52],[1.175])[0];don('Anten_D',[(-.006,.016),(.012,.013),(.020,.006),(.022,.004)],'MP_Krom',14,'z',(q[0],-q[1]+.01,q[2]));boru('Anten_C',[(q[0],-q[1]+.01,q[2]+.01),(q[0]-.01,-q[1]+.01,q[2]+.78)],[.0022,.0012],'MP_Krom',6);birles('Anten',['Anten_D','Anten_C'])
    gx,gz=px(909,241);gy=float(yanc([gx],[gz])[0][1]);don('Benzin_Kapagi',[(-.01,.034),(.006,.034),(.014,.031),(.017,.022),(.018,0)],'MP_Krom',28,'y',(gx,gy,gz))
    rx,rz=px(496,365);ry=float(yan([rx],[rz])[0][1]);kutu('Rozet_L',(rx-.066,ry-.004,rz-.040),(rx+.066,ry+.005,rz+.040),'MP_Krom',.008);kutu('Rozet_i_L',(rx-.058,ry+.003,rz-.032),(rx+.058,ry+.0065,rz+.032),'MP_Rozet',.004);birles('Rozet_L',['Rozet_L','Rozet_i_L']);aynala('Rozet_L')
    # ================================================= KABİN (resim 05-08). Sürücü solda (+y .40), göz (-1.42, .42, 1.41)
    ZD=.500
    def taban(x,y):      # döşeme: şanzıman tümseği, öne doğru yükselen ayaklık
        x,y=np.asarray(x,float),np.asarray(y,float);z=ZD+.235*yum(-.84,-.62,x)**1.2;t=.135*yum(.215,.095,np.abs(y))*yum(-1.72,-1.35,x)+.045*yum(.26,.12,np.abs(y))*yum(-.95,-.70,x);return np.c_[x,y,z+t]
    levha('Doseme',kavis([(-1.745,-.835),(-1.745,.835),(-.635,.835),(-.635,-.835)],0),taban,BO,e=.05,kiv=0)
    levha('Ates_Duvari',kavis([(-.84,.70),(.84,.70),(.80,1.20),(-.80,1.20)],0),lambda y,z:np.c_[-.640+.0*z,y,z],BO,e=.09,kiv=0)
    levha('Yan_Ic_L',kavis([(-.655,ZD),(-.72,ZD),(-.72,1.17),(-.655,1.17)],0),lambda x,z:np.c_[x,.838-.02*np.clip((np.asarray(z)-1.0)/.2,0,1),z],BO,e=.07,kiv=0,ayna=True)
    levha('Arka_Ic',kavis([(-.83,ZD),(.83,ZD),(.84,1.05),(.775,1.20),(.715,1.61),(-.715,1.61),(-.775,1.20),(-.84,1.05)],.02),lambda y,z:arka(y,z)+[[.030,0,0]]-np.c_[.010*np.clip(np.sin(np.asarray(z)*2*math.pi/.14)*2,-1,1)*(np.asarray(z)<1.12),0*y,0*y],BO,delik=[kavis([(-.650,1.240),(.650,1.240),(.620,1.550),(-.620,1.550)],.07)],e=.05,kiv=.012)
    levha('Tavan_Ic',kavis([(-.80,-.68),(-.80,.68),(-1.735,.68),(-1.735,-.68)],.08),lambda x,y:np.c_[x,y,1.655-.030*(np.abs(y)/.70)**2-.02*((np.asarray(x)+1.25)/.5)**2-.004*np.clip(np.sin((np.asarray(x)+1.25)*2*math.pi/.23)*4,-1,1)*yum(.62,.55,np.abs(y))],BO,e=.05,kiv=0)
    kutu('mata',(-1.70,.24,0),(-1.69,.25,.01),'MP_Paspas',0);PAR.pop('mata').hide_render=True;bpy.data.objects.remove(bpy.data.objects['mata'])
    def paspas(x,y): p=taban(x,y);p[:,2]+=.006+.0022*np.clip(np.sin(np.asarray(y)*2*math.pi/.017)*3,-1,1);return p
    for ad,a,b_ in(('Sol',.235,.80),('Sag',-.80,-.235)): levha('Paspas_'+ad,kavis([(-1.42,a),(-1.42,b_),(-.70,b_),(-.70,a)],.03),paspas,'MP_Paspas',e=.030,kiv=.005)
    # ---- GÖGÜS: üstü yuvarlak sac, sürücünün önünde çukur gösterge yuvası, sağda torpido
    def gog(y,z):
        y,z=np.asarray(y,float),np.asarray(z,float);x=egri([(.930,-.838),(.945,-.872),(.970,-.884),(1.05,-.878),(1.125,-.866),(1.150,-.852),(1.166,-.825),(1.173,-.780),(1.174,-.70)],z);return np.c_[x,y,z]
    gy=kavis([(.195,.958),(.655,.958),(.655,1.128),(.195,1.128)],.030);tp=kavis([(-.245,.962),(-.715,.962),(-.715,1.122),(-.245,1.122)],.026)
    ra=kavis([(-.085,.992),(.075,.992),(.075,1.040),(-.085,1.040)],.006)
    levha('Gogus',kavis([(-.815,.932),(.815,.932),(.800,1.1738),(-.800,1.1738)],.004),gog,BO,delik=[gy,tp,ra],e=.032,kiv=.018,cizgi=(.945,.955,1.15,1.16,1.168,1.172))
    levha('Gogus_Ust',kavis([(-.705,-.79),(-.705,.79),(-.625,.76),(-.600,0),(-.625,-.76)],.01),lambda x,y:np.c_[x,y,1.1735-.0*y],BO,e=.07,kiv=0)
    levha('Gosterge_Dip',daralt(gy,-.004),lambda y,z:gog(y,z)+[[.022,0,0]],'MP_Gosterge',e=.05,kiv=0)
    q=[tuple(gog([a],[b])[0]) for a,b in sik(gy,.02)];boru('Gosterge_Cerceve',q+q[:1],.0055,'MP_Krom',8,False)
    SA=[('Hiz',.425,1.052,.0610),('Yakit',.600,1.073,.0315),('Amper',.527,1.073,.0315),('Isi',.323,1.073,.0315),('Yag',.250,1.073,.0315)]
    for ad,y0,z0,r in SA:
        x0=float(gog([y0],[z0])[0][0])+.018;don('Sh_'+ad,[(x0+.004,r+.004),(x0-.007,r+.004),(x0-.010,r+.0015),(x0-.007,r-.002),(x0,r-.004)],'MP_Krom',40,'x',(0,y0,z0));o=don('Sk_'+ad,[(x0-.0005,r-.002),(x0-.0007,0)],'MP_Kadran',40,'x',(0,y0,z0));i=[q[0] for q in SA].index(ad);h=(i%4*.25,.5*(i//4))      # kadran dokusu: 4x2 yuva
        for p_ in o.data.polygons:
            for li in p_.loop_indices: c_=o.data.vertices[o.data.loops[li].vertex_index].co;o.data.uv_layers[0].data[li].uv=(h[0]+.125-(c_.y-y0)/r*.118,h[1]+.25+(c_.z-z0)/r*.236)
        kutu('Ibre_'+ad,(x0-.0030,y0-.0011,z0-.10*r),(x0-.0020,y0+.0011,z0+.80*r),'MP_Ibre',0);don('Ig_'+ad,[(x0-.0045,0),(x0-.0043,.10*r),(x0-.001,.12*r)],'MP_Kara',14,'x',(0,y0,z0));don('Sc_'+ad,[(x0-.0085,r-.001),(x0-.0095,r*.5),(x0-.0098,0)],'MP_GostergeCam',32,'x',(0,y0,z0))
    birles('Gosterge',[q for q in PAR if q[:3] in('Sh_','Sk_','Ig_')]+['Gosterge_Dip','Gosterge_Cerceve'])
    def dugme(ad,y0,z0,r=.011,b=.026,mt='MP_Krom'): x0=float(gog([y0],[z0])[0][0]);x0+=.021 if .20<y0<.65 and z0>.96 else 0.;L=[don(ad+'a',[(x0+.004,.0045),(x0-b+.010,.0045)],'MP_Krom',10,'x',(0,y0,z0)),don(ad+'b',[(x0-b+.012,r*.8),(x0-b+.010,r),(x0-b-.002,r),(x0-b-.006,r*.8),(x0-b-.007,0)],mt,20,'x',(0,y0,z0)),don(ad+'c',[(x0+.002,r*1.35),(x0-.003,r*1.2),(x0-.003,.004)],'MP_Krom',20,'x',(0,y0,z0))];birles(ad,L)
    dugme('Dugme_Far',.610,.985);dugme('Dugme_Silecek',.555,.985);dugme('Dugme_Jikle',.275,.985);dugme('Dugme_Isik',.232,.985,.009)
    y0,z0=.160,1.000;x0=float(gog([y0],[z0])[0][0]);don('Kontak',[(x0+.004,.015),(x0-.006,.0145),(x0-.009,.012),(x0-.009,.0)],'MP_Krom',24,'x',(0,y0,z0));kutu('ank1',(x0-.030,y0-.0010,z0-.004),(x0-.006,y0+.0010,z0+.004),'MP_Celik',.0006,1);don('ank2',[(-.0010,0),(-.0010,.012),(.0010,.012),(.0010,0)],'MP_Celik',18,'y',(x0-.038,y0,z0));kutu('ank3',(x0-.050,y0-.0022,z0-.085),(x0-.034,y0+.0022,z0-.018),'MP_Pirinc',.003);birles('Anahtar',['ank1','ank2','ank3'])
    # radyo, kalorifer, küllük, hava ızgarası, torpido
    kutu('rd0',(-.868,-.083,.994),(-.80,.073,1.038),'MP_Kara',.003);kutu('rd1',(-.8745,-.060,1.016),(-.866,.050,1.034),'MP_RadyoCam',.002);L=['rd0','rd1']
    for k in range(5): kutu('rb%d'%k,(-.882,-.058+k*.0225,.997),(-.866,-.058+k*.0225+.019,1.010),'MP_Krom',.003);L.append('rb%d'%k)
    q=[tuple(gog([a],[b])[0]-(.001,0,0)) for a,b in sik(ra,.02)];boru('rc',q+q[:1],.0042,'MP_Krom',8,False);birles('Radyo',L+['rc']);dugme('Radyo_Ses',-.108,1.016,.0125,.022);dugme('Radyo_Ayar',.098,1.016,.0125,.022)
    kutu('kl0',(-.880,-.075,1.070),(-.862,.065,1.112),'MP_Krom',.004);L=['kl0']
    for k in range(3): kutu('kl%d'%(k+1),(-.8815,-.062,1.077+k*.0115),(-.872,.052,1.0805+k*.0115),'MP_Kara',0);L.append('kl%d'%(k+1))
    birles('Kalorifer',L)
    for k,(y0,z0) in enumerate(((-.030,1.0787),(.015,1.0902),(.030,1.1017))): kutu('Kalorifer_Kol%d'%k,(-.893,y0-.007,z0-.004),(-.876,y0+.007,z0+.004),'MP_Krom',.002)
    kutu('Kulluk',(-.892,-.075,.938),(-.850,.065,.976),BO,.008,3);kutu('kd',(-.898,-.022,.960),(-.888,.012,.966),'MP_Krom',.002);birles('Kulluk',['Kulluk','kd'])
    levha('Torpido_Kapak',daralt(tp,.003),lambda y,z:gog(y,z)+[[-.002,0,0]]-np.c_[.004*yum(.0,.02,np.minimum.reduce([np.asarray(y)+.700,-.260-np.asarray(y),np.asarray(z)-.975,1.108-np.asarray(z)])),0*y,0*y],BO,e=.03,kiv=.012);don('Torpido_Kilit',[(0,.013),(-.010,.012),(-.013,.009),(-.013,0)],'MP_Krom',20,'x',(-.870,-.480,1.098));xe=float(gog([-.48],[1.0])[0][0]);kutu('Torpido_Etiket',(xe-.0082,-.640,.984),(xe-.0062,-.320,1.006),'MP_Etiket',0);birles('Torpido',['Torpido_Kapak','Torpido_Kilit','Torpido_Etiket'])
    # ---- DİREKSİYON: ince siyah çember, üç kol, krom korna halkası. Ayrı parça: merkezi göbekte, ekseni +x yerel
    don('Kolon',[(-.52,.034),(0,.034),(.004,.041),(.045,.046),(.055,.040),(.055,.0)],BO,28,'x');nx=.386;R_=.212;D_L=[]
    t=np.linspace(0,2*math.pi,73);boru('di0',[(.030,R_*math.cos(q),R_*math.sin(q)) for q in t],[.0118+.0009*(k%3==0) for k in range(73)],'MP_Bakalit',12,False);D_L.append('di0')
    for k,a in enumerate((math.radians(-8),math.radians(188),math.radians(90+180))):
        P_=[(.012,.040*math.cos(a),.040*math.sin(a)),(.020,.11*math.cos(a),.11*math.sin(a)),(.029,.204*math.cos(a),.204*math.sin(a))];boru('dk%d'%k,P_,[.020,.014,.011],'MP_Bakalit',10);D_L.append('dk%d'%k)
        if k<2: boru('dx%d'%k,[(c_[0]+.012,c_[1]*.92,c_[2]*.92) for c_ in P_],[.012,.010,.007],'MP_Krom',8);D_L.append('dx%d'%k)
    t=np.linspace(math.radians(188),math.radians(352),40);boru('dh',[(.040,.150*math.cos(q),.150*math.sin(q)) for q in t],.0042,'MP_Krom',8);don('dg',[(-.004,.050),(.020,.052),(.046,.046),(.052,.040),(.050,.036),(.056,.030),(.058,0)],'MP_Krom',40,'x');birles('Direksiyon',D_L+['dh','dg'])
    boru('Sinyal_Kolu',[(.018,.030,.010),(.022,.100,.022),(.024,.165,.030),(.024,.185,.032)],[.0042,.0042,.0045,.0085],'MP_Krom',10);boru('Vites_Isareti',[(.022,-.032,.022),(.028,-.090,.085),(.030,-.108,.106)],[.0045,.0045,.009],'MP_Krom',10)
    GOB=V((-1.035,.42,1.030));EG=math.radians(38)      # kolon 38 derece yatık
    from mathutils import Matrix as Mx
    dn=Mx.Translation(GOB)@Mx.Rotation(math.pi,4,'Z')@Mx.Rotation(-EG,4,'Y')
    for ad in('Kolon','Direksiyon','Sinyal_Kolu','Vites_Isareti'): PAR[ad].data.transform(dn);PAR[ad].data.update()
    kutu('Kolon_Kelepce',(-.885,.375,.915),(-.850,.465,.945),BO,.01)
    # ---- PEDALLAR: asma debriyaj ve fren, menteşeli gaz
    for ad,y0,xp in(('Debriyaj',.535,-.835),('Fren',.385,-.830)):
        boru(ad+'a',[(-.700,y0,.930),(-.735,y0,.80),(-.790,y0,.700),(xp,y0,.655)],[.010,.0095,.009,.009],'MP_Demir',10);kutu(ad+'b',(xp-.010,y0-.046,.612),(xp+.006,y0+.046,.690),'MP_Celik',.007,3);L=[ad+'a',ad+'b']
        for k in range(9): yy=y0-.036+k*.009;kutu(ad+'c%d'%k,(xp-.0165,yy-.003,.620),(xp-.009,yy+.003,.682),'MP_Kaucuk',.0012,1);L.append(ad+'c%d'%k)
        birles('Pedal_'+ad,L)
    kutu('ga',(-.012,-.027,0),(.004,.027,.215),'MP_Kaucuk',.006,3);L=['ga']
    for k in range(5): kutu('gb%d'%k,(-.0165,-.021+k*.009,.012),(-.010,-.0165+k*.009,.203),'MP_Kaucuk',.001,1);L.append('gb%d'%k)
    birles('Pedal_Gaz',L);PAR['Pedal_Gaz'].data.transform(Mx.Translation((-.915,.262,float(taban([-.915],[.262])[0][2])+.008))@Mx.Rotation(math.radians(40),4,'Y'))
    # ---- VİTES, körük, el freni
    vx,vz=-1.035,float(taban([-1.035],[0])[0][2]);pr=[(0,.092),(.006,.094),(.010,.088)]
    don('Vites_Halka',pr+[(.010,.070)],'MP_Celik',36,'z',(vx,0,vz));ko=[]
    for k in range(5): r=.078-.0125*k;ko+=[(.008+k*.017,r),(.016+k*.017,r+.004),(.022+k*.017,r-.004)]
    don('Vites_Koruk',ko+[(.098,.016),(.104,.012)],'MP_Kaucuk',30,'z',(vx,0,vz))
    boru('vt0',[(vx,0,vz+.09),(vx-.004,0,vz+.20),(vx-.030,.012,vz+.29),(vx-.060,.022,vz+.345)],[.010,.009,.0085,.0080],'MP_Demir',12);c_=(vx-.066,.0245,vz+.372);don('vt1',[(-.029,.010),(-.022,.021),(-.008,.0275),(.006,.0285),(.018,.0235),(.026,.012),(.0275,0)],'MP_Bakalit',28,'z',c_);birles('Vites_Kolu',['vt0','vt1'])
    kutu('ElFreni_Taban',(-1.235,-.155,vz-.045),(-1.105,-.120,vz+.055),BO,.012,3);boru('ElFreni',[(-1.130,-.138,vz+.02),(-1.170,-.138,vz+.12),(-1.200,-.138,vz+.185)],[.008,.008,.008],'MP_Demir',10);boru('ef1',[(-1.200,-.138,vz+.185),(-1.245,-.138,vz+.285)],[.0125,.0125],'MP_Bakalit',12);don('ef2',[(0,.006),(.016,.006),(.018,0)],'MP_Krom',10,'z',(-1.248,-.138,vz+.284));birles('ElFreni',['ElFreni','ef1','ef2'])
    # ---- KOLTUK: tek sıra; vinil gövde, ortada iki dokuma pano, biye
    def yastik(ad,prof,mt,yar,pano=False):      # prof: (x,z) kapalı kesit; uçlarda yuvarlanır
        n=45;P=[];F=[];m=len(prof);pc=np.mean(prof,0)
        for i in range(n+1):
            t=-1+2*i/n;y=yar*math.copysign(1-(1-abs(t))**1.35,t);k=(1-max(0,(abs(y)-(yar-.075))/.075)**2.4*.34);cb=.010*math.cos(y/yar*math.pi*2)*0
            for x,z in prof: P.append((pc[0]+(x-pc[0])*k,y,pc[1]+(z-pc[1])*k+cb))
        for i in range(n): F+=[(i*m+q,i*m+(q+1)%m,(i+1)*m+(q+1)%m,(i+1)*m+q) for q in range(m)]
        F+=[tuple(range(m)),tuple(n*m+q for q in range(m))];return bit(ad,P,F,mt,aci=60)
    ot=kavis([(-1.085,.625),(-1.075,.755),(-1.130,.805),(-1.40,.790),(-1.615,.755),(-1.620,.640)],[.03,.045,.05,.2,.03,.03],8);yastik('kt0',ot,'MP_Vinil',.735)
    sr=kavis([(-1.545,.750),(-1.475,.775),(-1.540,1.05),(-1.590,1.215),(-1.660,1.225),(-1.690,1.17),(-1.660,.76)],[.02,.04,.25,.04,.035,.03,.02],8);yastik('kt1',sr,'MP_Vinil',.735)
    def pano(ad,c,f): levha(ad,c,f,'MP_Dokuma',e=.024,kiv=.004)
    fo=lambda x:egri([(-1.62,.757),(-1.50,.776),(-1.40,.789),(-1.25,.800),(-1.16,.806),(-1.12,.800)],x);fs=lambda z:egri([(.78,-1.477),(.88,-1.499),(1.0,-1.528),(1.10,-1.553),(1.19,-1.580)],z);di=lambda q,h:.0075*np.abs(np.sin(np.asarray(q)*math.pi/h))**.6
    for i_,ad in((1,'Sol'),(-1,'Sag')):
        pano('kp0'+ad,kavis([(-1.545,i_*.10),(-1.545,i_*.66),(-1.165,i_*.625),(-1.165,i_*.135)],.05),lambda x,y:np.c_[x,y,fo(x)+.0035+di(np.asarray(x)+1.6,.062)*.8]);pano('kp1'+ad,kavis([(i_*.13,.835),(i_*.655,.835),(i_*.640,1.160),(i_*.145,1.160)],.06),lambda y,z:np.c_[fs(z)+.0035+di(np.asarray(z)-.83,.055),y,z])
        for k,(c,f) in enumerate(((kavis([(-1.550,i_*.095),(-1.550,i_*.665),(-1.160,i_*.630),(-1.160,i_*.130)],.05),lambda a,b:(a,b,float(fo([a])[0])+.004)),(kavis([(i_*.125,.830),(i_*.660,.830),(i_*.645,1.165),(i_*.140,1.165)],.06),lambda a,b:(float(fs([b])[0])+.004,a,b)))): q=[f(*w_) for w_ in sik(c,.03)];boru('kb%d%s'%(k,ad),q+q[:1],.0036,'MP_Vinil',6,False)
    birles('Koltuk',[q for q in PAR if q[:2] in('kt','kp','kb')])
    for i_,ad in((1,'L'),(-1,'R')): kutu('kr0'+ad,(-1.60,i_*.60-.022,taban([-1.4],[.6])[0][2]),(-1.14,i_*.60+.022,.545),'MP_Pas',.004);kutu('kr1'+ad,(-1.55,i_*.60-.015,.545),(-1.20,i_*.60+.015,.632),'MP_Pas',.01);birles('Koltuk_Ray_'+ad,['kr0'+ad,'kr1'+ad])
    boru('Koltuk_Kolu',[(-1.30,.735,.60),(-1.22,.760,.635),(-1.17,.765,.665)],[.007,.007,.011],'MP_Kaucuk',8)
    # ---- KAPI İÇİ: basma çelik, iki çerçeveli pano, cam kolu, açma kolu, kolçak, kilit
    yi=lambda x,z,d:yanc(x,np.minimum(z,1.02))-np.c_[0*np.asarray(x),d+0*np.asarray(x),np.minimum(z,1.02)-z]
    def kapi_ic(x,z):
        x,z=np.asarray(x,float),np.asarray(z,float);p1=np.minimum.reduce([x+1.600,-.775-x,z-.735,1.075-z]);p2=np.minimum.reduce([x+1.600,-.775-x,z-.440,.690-z]);d=.118+.012*yum(-.006,.004,p1)+.012*yum(-.006,.004,p2)-.006*yum(.030,.038,p1)-.006*yum(.030,.038,p2);y=.968-d-.050*yum(1.06,1.175,z);return np.c_[x,y,z]
    levha('Kapi_Ic_L',kavis([(-.700,.405),(-.700,1.172),(-1.668,1.172),(-1.668,.405)],[.05,.01,.01,.05]),kapi_ic,BO,e=.032,kiv=0,ayna=True,cizgi=(.44,.446,.475,.69,.735,.74,.77,1.045,1.07,1.075));yp=float(kapi_ic([-1.2],[.9])[0][1])
    L=[]
    for k,(x_,z_) in enumerate([(-1.60,.745),(-1.40,.745),(-1.19,.745),(-.98,.745),(-.785,.745),(-1.60,1.065),(-1.40,1.065),(-1.19,1.065),(-.98,1.065),(-.785,1.065),(-1.592,.905),(-.785,.905)]): L.append(don('kv%d'%k,[(.012,.007),(-.001,.0068),(-.004,.004),(-.0045,0)],'MP_Krom',10,'y',(x_,float(kapi_ic([x_],[z_])[0][1]),z_)))
    birles('Kapi_Vida_L',L);aynala('Kapi_Vida_L')
    boru('kc0',[(-1.545,yp-.003,.925),(-1.535,yp-.038,.930),(-1.47,yp-.050,.932),(-1.33,yp-.050,.932),(-1.265,yp-.038,.930),(-1.255,yp-.003,.925)],[.017,.020,.021,.021,.020,.017],'MP_Vinil',14);PAR['Kolcak_L']=PAR.pop('kc0');PAR['Kolcak_L'].name='Kolcak_L';aynala('Kolcak_L')
    don('Kapi_AcTaban_L',[(0,.019),(-.012,.017),(-.018,.012),(-.018,0)],'MP_Krom',20,'y',(-1.300,yp,1.010));boru('ka1',[(-1.300,yp-.016,1.010),(-1.262,yp-.026,1.008),(-1.180,yp-.028,1.004)],[.008,.0085,.0065],'MP_Krom',10);birles('Kapi_Ac_L',['Kapi_AcTaban_L','ka1']);aynala('Kapi_Ac_L')
    don('kd0',[(0,.018),(-.014,.016),(-.020,.011),(-.020,0)],'MP_Krom',20,'y',(-.930,yp,.930));boru('kd1',[(-.930,yp-.018,.930),(-.955,yp-.026,.905),(-.990,yp-.030,.862)],[.0078,.007,.0062],'MP_Krom',10);don('kd2',[(-.022,.0085),(-.030,.012),(-.050,.0125),(-.058,.009),(-.059,0)],'MP_Bakalit',16,'y',(-.992,yp-.002,.858));birles('Cam_Kolu_L',['kd0','kd1','kd2']);aynala('Cam_Kolu_L')
    don('Kilit_L',[(0,.0035),(.030,.0035),(.032,.006),(.040,.006),(.042,0)],'MP_Krom',12,'z',(-1.590,.790,1.172));aynala('Kilit_L')
    # ---- güneşlikler, ayna, tavan lambası
    for ad,i_ in(('L',1),('R',-1)): kutu('Guneslik_'+ad,(-1.010,i_*.385-.285,1.590),(-.845,i_*.385+.285,1.608),'MP_Vinil' if 0 else BO,.008,3);PAR['Guneslik_'+ad].data.transform(Mx.Translation((-.85,0,1.60))@Mx.Rotation(math.radians(-14),4,'Y')@Mx.Translation((.85,0,-1.60)))
    boru('ay0',[(-.870,0,1.625),(-.880,0,1.585),(-.892,0,1.545)],[.0055,.005,.006],'MP_Krom',10);kutu('ay1',(-.900,-.115,1.495),(-.884,.115,1.550),'MP_Krom',.012,3);kutu('ay2',(-.9018,-.108,1.501),(-.8995,.108,1.544),'MP_Ayna',.0008,1);birles('Dikiz',['ay0','ay1','ay2'])
    kutu('tl0',(-1.30,-.055,1.632),(-1.20,.055,1.652),'MP_Krom',.008,3);kutu('Tavan_Lamba_Cam',(-1.285,-.042,1.622),(-1.215,.042,1.640),'MP_FarCam',.006,3);PAR['Tavan_Lamba']=PAR.pop('tl0')
    # ================================================= ALT TAKIM (resim 03): merdiven şasi, bağımsız ön yaylar, arka yaprak yay, tek egzoz, yedek teker
    def cizgi_(ad,yol,kes,mt):      # kesiti 3B yol boyunca süpürür: kes (yana, yukarı)
        Y=np.array(yol,float);n=len(Y);m=len(kes);P=[];F=[]
        for i in range(n):
            t=Y[min(i+1,n-1)]-Y[max(i-1,0)];t/=np.linalg.norm(t);b_=np.cross((0,0,1.),t);b_/=np.linalg.norm(b_);u=np.cross(t,b_);P+=[tuple(Y[i]+b_*a+u*c) for a,c in kes]
        for i in range(n-1): F+=[(i*m+k,i*m+(k+1)%m,(i+1)*m+(k+1)%m,(i+1)*m+k) for k in range(m)]
        F+=[tuple(range(m)),tuple((n-1)*m+k for k in range(m))];return bit(ad,P,F,mt,aci=30)
    def topla(ad,f):      # f'nin kurduğu yeni parçaları tek ada toplar
        on=set(PAR);f();return birles(ad,[k for k in PAR if k not in on])
    def yum3(P,n=8): P=np.array(P,float);t=np.arange(len(P));u=np.linspace(0,len(P)-1,(len(P)-1)*n+1);return [tuple(egri(np.c_[t,P[:,k]],[q])[0] for k in range(3)) for q in u]
    RY=[(.64,.355,.515),(.25,.355,.470),(-.25,.375,.430),(-.75,.420,.415),(-2.25,.420,.430),(-2.62,.420,.505),(-3.20,.420,.515),(-3.96,.420,.490)]
    def sase():
        ck=[(-.028,-.066),(.030,-.066),(.030,-.059),(-.020,-.059),(-.020,.059),(.030,.059),(.030,.066),(-.028,.066)]
        for i_ in(1,-1): cizgi_('rl%d'%i_,yum3([(x,i_*y,z) for x,y,z in RY],5),[(a*-i_,c) for a,c in ck],'MP_Sase')
        for k,(x,z,h) in enumerate(((.60,.505,.05),(-1.30,.400,.055),(-2.05,.43,.045),(-2.62,.52,.04),(-3.30,.52,.045),(-3.92,.49,.05))): kutu('tr%d'%k,(x-.045,-.40,z-h),(x+.045,.40,z+h*.4),'MP_Sase',.008)
        for k,x in enumerate((-1.95,-2.45,-2.95,-3.45)): kutu('kt_%d'%k,(x-.035,-.74,ZT-.055),(x+.035,.74,ZT-.030),'MP_Sase',.005)
        for k,x in enumerate((-.80,-1.55)):
            for i_ in(1,-1): kutu('kk%d%d'%(k,i_),(x-.05,min(i_*.42,i_*.80),.440),(x+.05,max(i_*.42,i_*.80),.470),'MP_Sase',.006)
        for i_ in(1,-1):
            for k,x in enumerate(np.arange(.55,-3.9,-.37)): z=float(egri([(a,c) for a,_,c in RY[::-1]],[x])[0]);y=float(egri([(a,b_) for a,b_,_ in RY[::-1]],[x])[0]);don('pc%d%d'%(k,i_),[(0,.010),(.006,.009),(.009,.005),(.010,0)] if i_>0 else [(0,.010),(-.006,.009),(-.009,.005),(-.010,0)],'MP_Pas',8,'y',(x,i_*(y+.027),z))
    topla('Sase',sase)
    def on_koprü():
        cizgi_('ok0',yum3([(0,-.44,.40),(0,-.30,.35),(0,-.15,.30),(0,.15,.30),(0,.30,.35),(0,.44,.40)],4),[(-.06,-.035),(.06,-.035),(.075,.03),(.045,.045),(-.045,.045),(-.075,.03)],'MP_Demir')
        for i_ in(1,-1): kutu('ok1%d'%i_,(-.075,i_*.40-.05,.40),(.075,i_*.40+.05,.565),'MP_Demir',.015,3)
        boru('ok2',[(-.215,-.60,.335),(-.225,-.25,.365),(-.225,.25,.365),(-.215,.60,.335)],[.011,.013,.013,.011],'MP_Demir',10);boru('ok3',[(.16,-.56,.30),(.20,-.44,.36),(.235,-.32,.385),(.235,.32,.385),(.20,.44,.36),(.16,.56,.30)],.010,'MP_Demir',10);kutu('ok4',(-.36,.29,.46),(-.20,.37,.60),'MP_Dokum',.02,3);boru('ok5',[(-.28,.33,.47),(-.27,.32,.40),(-.225,.27,.37)],[.02,.016,.014],'MP_Demir',10)
    topla('On_Travers',on_koprü)
    def on_kol(i_):      # bir yanın salıncakları; tekerle birlikte oynar
        Y=lambda y:i_*y
        for ad,z0,z1,y0,g,r in(('a',.300,.245,.27,.17,.020),('u',.545,.500,.40,.10,.015)):
            for q in(1,-1): boru('sl%s%d'%(ad,q),[(q*g,Y(y0),z0),(q*g*.62,Y((y0+.66)/2),(z0+z1)/2-.006),(0,Y(.665),z1)],[r,r*1.15,r*1.25],'MP_Demir',10)
            don('sb'+ad,[(-g-.03,.013),(g+.03,.013)],'MP_Pas',10,'x',(0,Y(y0),z0));don('sm'+ad,[(-.030,.020),(-.018,.030),(.018,.030),(.034,.016),(.046,.014),(.048,0)],'MP_Pas',16,'z',(0,Y(.665),z1))
        kutu('sy',(-.075,min(Y(.36),Y(.51)),.262),(.075,max(Y(.36),Y(.51)),.278),'MP_Demir',.006)
        boru('sd',[(0,Y(.70),.235),(.0,Y(.705),.345),(-.01,Y(.685),.510)],[.022,.034,.018],'MP_Demir',12)
    for i_,ad in((1,'L'),(-1,'R')): topla('On_Salincak_'+ad,lambda:on_kol(i_))
    for i_,ad in((1,'L'),(-1,'R')): boru('On_Yay_'+ad,[(.056*math.cos(t),i_*.435+.056*math.sin(t),.275+.235*t/(6.5*2*math.pi)) for t in np.linspace(0,6.5*2*math.pi,120)],.0078,'MP_Demir',7);boru('On_Amortisor_'+ad,[(0,i_*.435,.262),(0,i_*.435,.40),(0,i_*.435,.402),(0,i_*.435,.52)],[.022,.022,.009,.009],'MP_Kara',12)
    def kampana(ad): don(ad,[(-.060,0),(-.060,.140),(-.052,.150),(.012,.152),(.018,.147),(.024,.120),(.030,.060),(.034,.045)],'MP_Dokum',36)
    kampana('Kampana')
    def arka():
        don('ar0',[(-.72,.040),(-.60,.040),(-.58,.036),(-.20,.038),(-.15,.050),(-.13,.075),(-.11,.075),(.11,.075),(.13,.075),(.15,.050),(.20,.038),(.58,.036),(.60,.040),(.72,.040)],'MP_Demir',20,'y',(-DB,0,RT));don('ar1',[(-.175,0),(-.165,.055),(-.13,.105),(-.105,.128),(-.10,.138),(-.088,.138),(-.075,.128),(.03,.125),(.08,.095),(.12,.052),(.185,.044),(.20,.036)],'MP_Demir',28,'x',(-DB,0,RT));kampana('arL');PAR['arL'].data.transform(__import__('mathutils').Matrix.Translation((-DB,.705,RT)));q=PAR['arL'].copy();q.data=q.data.copy();q.data.transform(__import__('mathutils').Matrix.Rotation(math.pi,4,'Z'));q.data.transform(__import__('mathutils').Matrix.Translation((-2*DB,0,2*RT-2*RT)));bpy.context.collection.objects.link(q);PAR['arR']=q
        for i_ in(1,-1):
            for k in(-.045,.045): boru('ub%d%d'%(i_,k*1000),[(-DB+k,i_*.52-.035,RT+.115),(-DB+k,i_*.52-.035,RT-.035),(-DB+k,i_*.52,RT-.048),(-DB+k,i_*.52+.035,RT-.035),(-DB+k,i_*.52+.035,RT+.115)],.0065,'MP_Pas',7)
            kutu('up%d'%i_,(-DB-.075,i_*.52-.048,RT+.102),(-DB+.075,i_*.52+.048,RT+.114),'MP_Pas',.004)
        for k in range(8): a=2*math.pi*k/8;don('db%d'%k,[(-.008,0),(-.006,.008),(.004,.008)],'MP_Pas',6,'x',(-DB-.098,.122*math.cos(a),RT+.122*math.sin(a)))
    topla('Arka_Dingil',arka)
    for i_,ad in((1,'L'),(-1,'R')):
        def yapr():
            for k in range(5): L_=.68-.115*k;cizgi_('yp%d'%k,[(-DB+u*L_,i_*.52,RT+.054+.0085*(4-k)*-1+.040+.085*(u*L_/.68)**2) for u in np.linspace(-1,1,15)],[(-.029,-.0036),(.029,-.0036),(.029,.0036),(-.029,.0036)],'MP_Demir')
            for u in(-1,1): don('gz%d'%u,[(-.033,.018),(.033,.018)],'MP_Demir',14,'y',(-DB+u*.69,i_*.52,RT+.182))
            kutu('yk',(-DB-.725,i_*.49-.012,.50),(-DB-.665,i_*.49+.004,.60),'MP_Demir',.006);kutu('yo',(-DB+.63,min(i_*.44,i_*.56),.505),(-DB+.75,max(i_*.44,i_*.56),.60),'MP_Demir',.01)
        topla('Arka_Yay_'+ad,yapr);boru('Arka_Amortisor_'+ad,[(-DB+.10,i_*.46,RT-.03),(-DB+.18,i_*.44,.46),(-DB+.182,i_*.44,.462),(-DB+.24,i_*.425,.60)],[.024,.024,.010,.010],'MP_Kara',12)
    def sanz():      # debriyaj çanı, dört ileri şanzıman, uzatma
        don('sz0',[(-.560,.0),(-.560,.205),(-.580,.210),(-.590,.198),(-.640,.170),(-.720,.120),(-.745,.105),(-.750,.0)],'MP_Alu',32,'x',(0,0,.500));kutu('sz1',(-1.035,-.098,.385),(-.735,.098,.585),'MP_Alu',.022,3);kutu('sz2',(-1.01,-.085,.578),(-.78,.085,.612),'MP_Alu',.01);don('sz3',[(-1.030,.085),(-1.09,.062),(-1.20,.048),(-1.225,.052),(-1.245,.050),(-1.25,0)],'MP_Alu',24,'x',(0,0,.490))
        for k in range(5): kutu('szk%d'%k,(-1.00+k*.055,-.106,.40),(-.992+k*.055,.106,.57),'MP_Alu',.002,1)
        for k in range(10): a=2*math.pi*k/10;don('szv%d'%k,[(-.600,0),(-.598,.008),(-.586,.008)],'MP_Pas',6,'x',(0,.196*math.cos(a),.50+.196*math.sin(a)))
    topla('Sanziman',sanz)
    dz=(RT+.0-.49)/(-DB+.21+1.27);sf=lambda x:(x,0,.49+dz*(x+1.27))
    def saft():
        boru('sf0',[sf(-1.33),sf(-1.36),sf(-1.37),sf(-2.55),sf(-2.56),sf(-2.60)],[.022,.026,.036,.036,.026,.022],'MP_Demir',18)
        for k,x in enumerate((-1.29,-2.66)): kutu('sm%d'%k,(x-.040,-.040,sf(x)[2]-.016),(x+.040,.040,sf(x)[2]+.016),'MP_Pas',.008);kutu('sn%d'%k,(x-.040,-.016,sf(x)[2]-.040),(x+.040,.016,sf(x)[2]+.040),'MP_Pas',.008)
    topla('Saft',saft)
    def egz():
        boru('eg0',yum3([(-.10,.235,.62),(-.14,.250,.42),(-.30,.20,.335),(-.52,.0,.300),(-.72,-.22,.320),(-1.10,-.27,.345),(-1.62,-.27,.345)],6),.0235,'MP_Egzoz',12);don('eg1',[(-1.60,.024),(-1.615,.060),(-1.64,.082),(-1.66,.084),(-2.14,.084),(-2.16,.082),(-2.185,.060),(-2.20,.024)],'MP_Egzoz',28,'x',(0,-.27,.345));PAR['eg1'].data.transform(__import__('mathutils').Matrix.Translation((0,-.27,.345))@__import__('mathutils').Matrix.Diagonal((1,1.18,.78,1))@__import__('mathutils').Matrix.Translation((0,.27,-.345)))
        boru('eg2',yum3([(-2.18,-.27,.345),(-2.48,-.27,.38),(-2.72,-.28,.52),(-2.98,-.29,.535),(-3.22,-.31,.44),(-3.55,-.46,.375),(-3.88,-.62,.345)],6),.0215,'MP_Egzoz',12,False)
        for k,x in enumerate((-1.45,-2.35)): boru('ea%d'%k,[(x,-.30,.35 if k==0 else .36),(x,-.33,.42),(x,-.36,.47)],.005,'MP_Pas',6)
    topla('Egzoz',egz)
    q=PAR['Teker'].copy();q.data=q.data.copy();q.data.transform(__import__('mathutils').Matrix.Translation((-3.44,0,.425))@__import__('mathutils').Matrix.Rotation(-math.pi/2,4,'X'));q.name=q.data.name='Yedek_Teker';bpy.context.collection.objects.link(q);PAR['Yedek_Teker']=q
    boru('Fren_Borusu',yum3([(-.62,.44,.90),(-.60,.42,.52),(-1.2,.45,.47),(-2.3,.45,.47),(-2.62,.30,.52),(-2.90,.12,.48)],5),.0032,'MP_Pas',6)
    # ================================================= MOTOR BÖLMESİ (resim 04): turuncu sıralı altı, pirinç radyatör. +y sürücü yanı: emme, egzoz, ana merkez
    MX=.255;SIL=[MX-.04-.108*k for k in range(6)]
    def motor():
        kutu('m0',(-.475,-.105,.545),(.255,.105,.815),'MP_Motor',.016,3);kutu('m1',(-.470,-.115,.800),(.250,.100,.880),'MP_Motor',.012,3);kutu('m2',(-.45,-.098,.40),(.235,.098,.548),'MP_MotorKara',.03,3)
        n=33;P=[];F=[];pr=[(-.082,.878),(-.084,.930),(-.072,.955),(-.045,.966),(.045,.966),(.072,.955),(.084,.930),(.082,.878)];m=len(pr)      # külbütör kapağı
        for i in range(n):
            u=i/(n-1);x=-.462+.70*u;k=1-.28*max(0,abs(u-.5)*2-.93)/.07
            for y,z in pr: P.append((x,y*k,.878+(z-.878)*k))
        for i in range(n-1): F+=[(i*m+k,i*m+k+1,(i+1)*m+k+1,(i+1)*m+k) for k in range(m-1)]
        F+=[tuple(range(m)),tuple((n-1)*m+k for k in range(m))];bit('m3',P,F,'MP_Motor',aci=50);kutu('m4',(-.466,-.092,.872),(.242,.092,.882),'MP_Motor',.003,1)
        for k in range(4):
            for i_ in(1,-1): x=.20-.205*k;don('mv%d%d'%(k,i_),[(0,.011),(.004,.010),(.006,.006),(.012,.006),(.013,0)],'MP_Pas',8,'z',(x,i_*.088,.880))
        don('m5',[(.962,.026),(.985,.026),(.988,.034),(1.004,.035),(1.010,.030),(1.011,0)],'MP_Kara',24,'z',(.12,0,0))
        for k,x in enumerate(SIL): don('bj%d'%k,[(-.115,.016),(-.135,.013),(-.150,.008),(-.175,.0065),(-.18,0)],'MP_Seramik',10,'y',(x,0,.835))
        don('m6',[(.72,.022),(.80,.026),(.81,.044),(.845,.046),(.85,.050),(.885,.048),(.895,.036),(.898,0)],'MP_Bakalit',24,'z',(-.06,-.165,0))      # distribütör
        for k,x in enumerate(SIL): a=k*math.pi/3;boru('bk%d'%k,yum3([(-.06+.032*math.cos(a),-.165+.032*math.sin(a),.895),(-.06+.05*math.cos(a),-.165+.05*math.sin(a),.945),((x-.06)/2,-.215,.955+.006*k),(x,-.195,.885),(x,-.172,.836)],4),.0042,'MP_Kaucuk',6)
        don('m7',[(-.195,.034),(-.200,.052),(-.255,.054),(-.265,.045),(-.27,0)],'MP_Beyaz',24,'y',(.13,0,.62))      # yağ süzgeci
    topla('Motor',motor)
    def manif():
        for k,x in enumerate(SIL):
            if k%2==0: boru('mi%d'%k,yum3([(x-.02,.09,.845),(x-.03,.16,.855),(-.105,.225,.865)],4),.024,'MP_Dokum',12)
            boru('me%d'%k,yum3([(x+.012,.09,.800),(x+.01,.175,.785),((x-.10)*.55-.045,.225,.745)],4),[.021]*9,'MP_Dokum',12)
        boru('mg',yum3([(.17,.215,.765),(.02,.235,.745),(-.10,.240,.735),(-.22,.235,.745),(-.37,.215,.765)],5),.029,'MP_Dokum',14);boru('mh',[(-.10,.24,.735),(-.10,.237,.68),(-.10,.235,.60)],[.03,.027,.026],'MP_Dokum',14);don('mj',[(.655,.026),(.655,.045),(.672,.045),(.672,.026)],'MP_Pas',14,'z',(-.10,.236,0))
    topla('Manifold',manif)
    def karb():
        kutu('k0',(-.150,.170,.872),(-.060,.270,.886),'MP_Alu',.004);kutu('k1',(-.150,.180,.886),(-.062,.262,.945),'MP_Alu',.010,3);kutu('k2',(-.175,.190,.915),(-.140,.250,.955),'MP_Alu',.008,3);don('k3',[(.940,.036),(.975,.040),(.978,.046),(.99,.046)],'MP_Alu',24,'z',(-.105,.22,0));boru('k4',yum3([(.02,.13,.60),(.06,.185,.80),(-.02,.225,.915),(-.065,.225,.925)],5),.0042,'MP_Celik',7)
        boru('k5',[(-.12,.265,.90),(-.30,.33,.93),(-.60,.36,.95)],.0038,'MP_Demir',7);boru('k6',[(-.155+.0075*math.sin(t)-t*.0011,.280+.0075*math.cos(t),.895+t*.0003) for t in np.linspace(0,60,150)],.0014,'MP_Celik',5)
    topla('Karburator',karb)
    don('Hava_Filtresi',[(.985,.05),(.985,.150),(.992,.158),(1.004,.160),(1.008,.150),(1.044,.150),(1.049,.160),(1.060,.158),(1.066,.146),(1.058,.128),(1.064,.105),(1.072,.075),(1.074,.030),(1.074,0)],'MP_FiltreKara',44,'z',(-.115,.150,0));boru('fk',[(-.115-.03,.15,1.078),(-.115-.015,.15,1.092),(-.115+.015,.15,1.092),(-.115+.03,.15,1.078)],.0032,'MP_Celik',7);birles('Hava_Filtresi',['Hava_Filtresi','fk'])
    # kayışlar ve pervane: dönen parçalar ayrı
    def kasnak(ad,r,x,y,z,mt='MP_Demir'): don(ad,[(x-.014,0),(x-.014,r),(x-.006,r-.010),(x+.006,r-.010),(x+.014,r),(x+.013,r-.016),(x+.004,r-.022),(x+.004,.022),(x+.022,.020),(x+.024,0)],mt,32,'x',(0,y,z))
    kasnak('Krank_Kasnak',.082,.300,0,.520)
    def perv():
        kasnak('pv0',.066,.300,0,.745);don('pv1',[(.30,.030),(.355,.030),(.360,.026),(.362,0)],'MP_Demir',16,'x',(0,0,.745))
        for k in range(4):
            a=k*math.pi/2+.4;c,s_=math.cos(a),math.sin(a);P=[];F=[]
            for i in range(7):
                r=.03+.185*i/6;w=.030+.022*min(1,i/2.5)-.006*(i==6);t=.62-.20*i/6
                for q in(-1,1): u=q*w;P.append((.338+u*math.sin(t),c*r-s_*u*math.cos(t),.745+s_*r+c*u*math.cos(t)))
            F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(6)];o=bit('pk%d'%k,P,F,'MP_Alu',aci=60);md=o.modifiers.new('s','SOLIDIFY');md.thickness=.0025;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='s')
    topla('Pervane',perv)
    def alt_():
        don('al0',[(.125,0),(.125,.050),(.135,.064),(.165,.066),(.166,.069),(.200,.069),(.201,.066),(.232,.064),(.243,.052),(.246,.030),(.262,.028)],'MP_Alu',32,'x',(0,.255,.690));kasnak('al1',.036,.300,.255,.690)
        for k in range(12): a=2*math.pi*k/12;kutu('af%d'%k,(.268,-.0015,.018),(.284,.0015,.056),'MP_Alu',0);PAR['af%d'%k].data.transform(__import__('mathutils').Matrix.Translation((0,.255,.69))@__import__('mathutils').Matrix.Rotation(a,4,'X'))
        boru('al2',[(.225,.09,.80),(.235,.17,.775),(.235,.24,.762)],.009,'MP_Demir',8)
    topla('Alternator',alt_)
    def teget(C_):      # dairelerin dış teğet çevresi: kayış
        P=[]
        for (y,z,r) in C_: P+=[(y+r*math.cos(t),z+r*math.sin(t)) for t in np.linspace(0,2*math.pi,60,False)]
        from scipy.spatial import ConvexHull
        P=np.array(P);return P[ConvexHull(P).vertices]
    H_=teget([(0,.520,.074),(0,.745,.058),(.255,.690,.029)]);boru('Kayis',[(.300,y,z) for y,z in H_]+[(.300,*H_[0])],.0062,'MP_Kaucuk',6,False)
    # ---- radyatör ve ön sac
    def rady():
        kutu('r0',(.470,-.315,.470),(.520,.315,.930),'MP_Kara',.004)
        for k in range(24): z=.485+k*.0185;kutu('rf%d'%k,(.4685,-.312,z),(.5215,.312,z+.0028),'MP_Demir',0,1)
        n=61;P=[];F=[];pr=[(.462,.925),(.460,.965),(.472,.990),(.495,.997),(.518,.990),(.530,.965),(.528,.925)];m=len(pr)
        for i in range(n):
            u=i/(n-1);y=-.325+.65*u;k=1-.05*(.5+.5*math.cos(u*2*math.pi*10))-.25*(max(0,abs(u-.5)*2-.95)/.05)**2
            for x,z in pr: P.append((.495+(x-.495)*k,y,.925+(z-.925)*k))
        for i in range(n-1): F+=[(i*m+k,i*m+k+1,(i+1)*m+k+1,(i+1)*m+k) for k in range(m-1)]
        F+=[tuple(range(m)),tuple((n-1)*m+k for k in range(m))];bit('r1',P,F,'MP_RadPirinc',aci=45);don('r2',[(.990,.024),(1.004,.024),(1.006,.032),(1.014,.034),(1.018,.030),(1.020,.016),(1.026,.014),(1.027,0)],'MP_Pas',10,'z',(.495,-.05,0))
        boru('r3',[(.462,-.205,.955),(.44,-.205,.957)],.024,'MP_RadPirinc',14)
    topla('Radyator',rady)
    boru('Hortum_Ust',yum3([(.455,-.205,.956),(.40,-.20,.965),(.33,-.12,.955),(.285,-.03,.915),(.262,-.01,.880)],6),.0235,'MP_Kaucuk',12);don('Termostat',[(.840,.030),(.862,.036),(.870,.034),(.905,.028)],'MP_Motor',18,'z',(.235,0,0))
    boru('Hortum_Alt',yum3([(.465,.22,.52),(.42,.21,.52),(.36,.13,.60),(.30,.06,.70)],6),.022,'MP_Kaucuk',12)
    def onsac():
        for i_ in(1,-1): kutu('o%d'%i_,(.520,min(i_*.33,i_*.90),.50),(.535,max(i_*.33,i_*.90),.975),'MP_Sase',.004)
        kutu('oa',(.515,-.90,.985),(.640,.90,.998),'MP_Sase',.005);kutu('ob',(.520,-.90,.440),(.560,.90,.475),'MP_Sase',.006);kutu('oc',(.560,-.065,.86),(.640,.065,.992),'MP_Pas',.02,3)
    topla('On_Sac',onsac)
    # ---- iç çamurluklar: tekerin üstünde kabarır
    def ic_c(x,u):      # u: 0 dış üst .. 1 iç alt
        x,u=np.asarray(x,float),np.asarray(u,float);kb=np.sqrt(np.clip(1-(x/.47)**2,0,1));y=.895-.36*np.clip(u/.45,0,1)-.06*np.clip((u-.45)/.55,0,1);z=.985-.055*np.clip(u/.45,0,1)*(1-kb)-.02*u-.36*np.clip((u-.45)/.55,0,1)-.012*np.clip(np.sin(x*2*math.pi/.16)*3,-1,1)*yum(.05,.12,u)*yum(.42,.34,u)*.4;return np.c_[x,y,z]
    levha('Ic_Camurluk_L',kavis([(-.625,0),(.515,0),(.515,1),(-.625,1)],0),ic_c,'MP_Sase',e=.045,kiv=0,ayna=True)
    def aku():
        kutu('a0',(.23,-.80,.78),(.46,-.57,.965),'MP_Kara',.008,3);kutu('a1',(.225,-.805,.955),(.465,-.565,.982),'MP_Bakalit',.006)
        for k in range(6): don('at%d'%k,[(.980,.013),(.990,.013),(.992,0)],'MP_Kaucuk',12,'z',(.255+.036*k,-.685,0))
        for k,(x,mt) in enumerate(((.27,'MP_Kirmizi'),(.42,'MP_Kaucuk'))): don('au%d'%k,[(.980,.010),(1.000,.009),(1.001,0)],'MP_Demir',12,'z',(x,-.605,0));boru('aw%d'%k,yum3([(x,-.605,.995),(x-.02,-.53,1.005),(x-.20,-.42,.90),(x-.32,-.25,.66)],5),.0062,mt,8)
        kutu('a2',(.20,-.825,.755),(.49,-.545,.782),'MP_Pas',.004)
    topla('Aku',aku)
    # ---- ateş duvarı: ana merkez, kampana gibi servo, yıkama suyu, konjektör, demetler
    def duvar():
        kutu('d0',(-.612,-.80,.62),(-.600,.80,1.075),'MP_Boya',.004);don('d1',[(-.602,.118),(-.585,.122),(-.560,.116),(-.545,.095),(-.520,.060),(-.515,0)],'MP_Pas',36,'x',(0,.455,.900));kutu('d2',(-.525,.415,.875),(-.385,.495,.945),'MP_Dokum',.012,3);kutu('d3',(-.523,.418,.943),(-.387,.492,.962),'MP_Celik',.008,3)
        for x in(-.49,-.42): don('d4%d'%(x*100),[(.955,.026),(.968,.024),(.974,.014),(.976,0)],'MP_Celik',20,'z',(x,.455,0))
        for k,x in enumerate((-.48,-.42)): boru('d5%d'%k,yum3([(x,.415,.90),(x+.01,.39,.86),(x-.04,.40,.72),(x-.07,.42,.55)],5),.0034,'MP_Celik',6)
        boru('d6',yum3([(-.605,.62,.98),(-.52,.60,.985),(-.30,.62,.93),(.10,.60,.93),(.42,.62,.94)],5),.009,'MP_Kaucuk',8);boru('d7',yum3([(-.60,-.20,1.01),(-.55,.05,1.03),(-.56,.30,1.02),(-.60,.60,.99)],6),.0065,'MP_Kaucuk',7)
        kutu('d8',(.05,.62,.955),(.14,.70,1.020),'MP_Pas',.006)
    topla('Ates_Duvari_On',duvar)
    def su():
        don('s0',[(.86,0),(.86,.050),(.868,.056),(.985,.056),(1.000,.050),(1.004,.044)],'MP_SuCam',28,'z',(-.535,-.46,0));don('s1',[(.870,0),(.870,.0525),(.945,.0525),(.945,0)],'MP_Su',28,'z',(-.535,-.46,0));don('s2',[(1.002,.050),(1.022,.050),(1.026,.044),(1.027,0)],'MP_Pas',28,'z',(-.535,-.46,0))
        for z in(.90,.975): boru('s3%d'%(z*1000),[(-.535+.059*math.cos(t),-.46+.059*math.sin(t),z) for t in np.linspace(0,2*math.pi,25)],.0026,'MP_Pas',6,False)
    topla('Yikama_Suyu',su)
    for i_,ad in((1,'L'),(-1,'R')): boru('Kaput_Mentese_'+ad,[(-.56,i_*.735,.955),(-.42,i_*.735,1.02),(-.50,i_*.735,1.045)],.010,'MP_Sase',8)
    print('parça',len(PAR),'üçgen',sum(len(p.vertices)-2 for o in PAR.values() for p in o.data.polygons))
    if 'cik' in sys.argv:      # Unreal'a: parçalar menteşesine göre gruplanır, köşe rengi pişer (R dış köşe, G köşe karanlığı, B üstü açıklık), veri A9_MP08.json
        import json,time
        from mathutils.bvhtree import BVHTree
        from mathutils import Matrix as Mx
        CK=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','Kaynak_Varliklar','Florida','Kamyonet','fbx')+'/';os.makedirs(CK,exist_ok=True)
        yan=lambda k:[k+'_L',k+'_R'];G={}      # ad -> (parçalar, menteşe, üst, tür)
        for S,i_ in(('L',1),('R',-1)):
            G['Kapi_'+S]=(['Kapi_','Kapi_Kenar_','Kapi_CamYuva_','Kapi_Fitil_','Cam_Fitil_','Kelebek_Cerceve_','Kapi_CerceveIc_','Kapi_Ic_','Kapi_Vida_','Kolcak_','KapiKolu_','Ayna_'],(-.700,i_*.945,0),'Govde')
            for a,pv in(('YanCam_',(0,0,0)),('Kelebek_',(-1.05,i_*.77,1.4)),('Kapi_Ac_',(-1.300,i_*.835,1.010)),('Cam_Kolu_',(-.930,i_*.835,.930)),('Kilit_',(-1.590,i_*.790,1.172))): G[a+S]=([a],pv,'Kapi_'+S)
            G['Silecek_'+S]=(['Silecek_'],None,'Govde');G['Guneslik_'+S]=(['Guneslik_'],(-.85,0,1.60),'Govde');G['On_Salincak_'+S]=(['On_Salincak_'],(0,i_*.30,.29),'Govde');G['Far_Cam_'+S]=(['Far_Cam_'],(0,0,0),'Govde');G['Stop_'+S]=(['Stop_'],(0,0,0),'Govde');G['Sinyal_'+S]=(['Sinyal_'],(0,0,0),'Govde');G['Geri_Cam_'+S]=(['Geri_Cam_'],(0,0,0),'Govde')
            G={k:([q if q in PAR else q+S for q in v[0]],)+v[1:] for k,v in G.items()}
        yer=lambda k:tuple(sum((V(c) for c in PAR[k].bound_box),V((0,0,0)))/8)
        for S in 'LR': b_=[V(c) for c in PAR['Silecek_'+S].bound_box];G['Silecek_'+S]=(['Silecek_'+S],(-.505,(.395 if S=='L' else -.185),1.212),'Govde')
        G.update(Kaput=(['Kaput'],(-.42,0,1.175),'Govde'),Arka_Kapak=(['Arka_Kapak','Arka_Kapak_Ic'],(-3.862,0,.612),'Govde'),Direksiyon=(['Direksiyon'],tuple(GOB),'Govde'),Sinyal_Kolu=(['Sinyal_Kolu'],tuple(GOB),'Govde'),Vites_Kolu=(['Vites_Kolu'],(vx,0,vz+.08),'Govde'),ElFreni=(['ElFreni'],(-1.130,-.138,vz+.02),'Govde'),Pedal_Debriyaj=(['Pedal_Debriyaj'],(-.700,.535,.930),'Govde'),Pedal_Fren=(['Pedal_Fren'],(-.700,.385,.930),'Govde'),Pedal_Gaz=(['Pedal_Gaz'],(-.915,.262,.515),'Govde'),Torpido=(['Torpido'],(-.868,-.48,.962),'Govde'),Anahtar=(['Anahtar'],(-.90,.160,1.000),'Govde'),Teker=(['Teker'],(0,0,0),''),Kampana=(['Kampana'],(0,0,0),''),Pervane=(['Pervane'],(.32,0,.745),'Govde'),Krank=(['Krank_Kasnak'],(.30,0,.520),'Govde'))
        for k in('Hiz','Yakit','Amper','Isi','Yag'): y0,z0,r_=next((a,b_,c) for q,a,b_,c in SA if q==k);G['Ibre_'+k]=(['Ibre_'+k],(yer('Ibre_'+k)[0],y0,z0),'Govde')
        for k in('Far','Silecek','Jikle','Isik'): G['Dugme_'+k]=(['Dugme_'+k],yer('Dugme_'+k),'Govde')
        for k in('Ses','Ayar'): G['Radyo_'+k]=(['Radyo_'+k],yer('Radyo_'+k),'Govde')
        ALT=['Sase','On_Travers','Arka_Dingil','Arka_Yay_L','Arka_Yay_R','Arka_Amortisor_L','Arka_Amortisor_R','On_Yay_L','On_Yay_R','On_Amortisor_L','On_Amortisor_R','Sanziman','Saft','Egzoz','Yedek_Teker','Fren_Borusu']
        MTR=['Motor','Manifold','Karburator','Hava_Filtresi','Alternator','Kayis','Radyator','Hortum_Ust','Hortum_Alt','Termostat','Aku','Ates_Duvari_On','Yikama_Suyu','Ic_Camurluk_L','Ic_Camurluk_R','On_Sac']+yan('Kaput_Mentese')
        KBN=['Doseme','Ates_Duvari','Yan_Ic_L','Yan_Ic_R','Arka_Ic','Tavan_Ic','Paspas_Sol','Paspas_Sag','Gogus','Gogus_Ust','Gosterge','Radyo','Kalorifer','Kalorifer_Kol0','Kalorifer_Kol1','Kalorifer_Kol2','Kulluk','Kontak','Kolon','Kolon_Kelepce','Vites_Isareti','Vites_Halka','Vites_Koruk','ElFreni_Taban','Koltuk','Koltuk_Kolu','Koltuk_Ray_L','Koltuk_Ray_R','Dikiz','Tavan_Lamba','Tavan_Lamba_Cam']+[k for k in PAR if k[:3]=='Sc_']
        CM=['OnCam','ArkaCam'];al={q for v in G.values() for q in v[0]}|set(ALT+MTR+KBN+CM)
        G.update(Alt=(ALT,(0,0,0),'Govde'),Motor=(MTR,(0,0,0),'Govde'),Kabin=(KBN,(0,0,0),'Govde'),Camlar=(CM,(0,0,0),'Govde'),Govde=([k for k in PAR if k not in al],(0,0,0),''))
        print('govde',G['Govde'][0])
        # ---- köşe rengi: bütün araç birbirini gölgeler
        t0=time.time();W=[];F=[];ha=[k for k in PAR if not any(q in k for q in('Cam_L','Cam_R','OnCam','ArkaCam','Kelebek_L','Kelebek_R','Teker','Kampana','Sc_')) or 'Cerceve' in k or 'Fitil' in k]
        for k in ha:
            me=PAR[k].data;b0=len(W);W+=[v.co[:] for v in me.vertices];F+=[tuple(b0+i for i in p.vertices) for p in me.polygons]
        for x in(0,-DB):
            for y in(.80,-.80):
                me=PAR['Kampana'].data;b0=len(W);W+=[(v.co.x*2.1+x,v.co.y+y,v.co.z*2.1+RT) for v in me.vertices];F+=[tuple(b0+i for i in p.vertices) for p in me.polygons]
        b0=len(W);W+=[(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)];F.append((b0,b0+1,b0+2,b0+3));bv=BVHTree.FromPolygons(W,F);rg=np.random.default_rng(3);YN=[]
        for i in range(20): r_=math.sqrt((i+.5)/20);a=i*2.39996;YN.append((r_*math.cos(a),r_*math.sin(a),math.sqrt(1-r_*r_)))
        def pis(o):
            me=o.data;n=len(me.vertices);NV=[V((0,0,0)) for _ in range(n)]
            for p in me.polygons:
                for i in p.vertices: NV[i]+=p.normal*max(p.area,1e-9)
            # dış köşe: aynı yerdeki noktaların yüz yönleri ne kadar ayrışıyor
            H={}
            for p in me.polygons:
                for i in p.vertices: H.setdefault(tuple(round(c*2500) for c in me.vertices[i].co),[]).append((p.normal,p.center))
            R_=np.zeros((n,3),np.float32);tek=o.name.startswith(('Teker','Kampana'))
            for i,v in enumerate(me.vertices):
                L=H[tuple(round(c*2500) for c in v.co)];m_=min((a[0].dot(b[0]) for a in L for b in L),default=1.);dis=sum((c-v.co).dot(q) for q,c in L)<=0;R_[i,0]=min(1,max(0,(.92-m_)*1.6)) if dis else 0
                N=NV[i];N=N.normalized() if N.length>0 else V((0,0,1));
                if tek: R_[i,1]=1;R_[i,2]=1;continue
                t=N.orthogonal().normalized();u=N.cross(t);O=v.co+N*.004;vur=0.
                for a,b,c in YN:
                    h=bv.ray_cast(O,(t*a+u*b+N*c),.9)
                    if h[0] is not None: vur+=1-(h[3]/.9)**.6
                R_[i,1]=1-vur/len(YN);h=bv.ray_cast(v.co+V((0,0,.012))+N*.004,V((.05,.02,1)),3.);R_[i,2]=1. if h[0] is None else 0.
            at=me.color_attributes.new('Renk','BYTE_COLOR','CORNER');li=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',li);C_=np.ones((len(li),4),np.float32);C_[:,:3]=R_[li];at.data.foreach_set('color',C_.ravel());me.color_attributes.active_color=at
        for k,o in PAR.items(): pis(o)
        print('pisti',round(time.time()-t0,1),flush=True);J={}
        for ad,(L,pv,ust) in G.items():
            for o in bpy.context.selected_objects: o.select_set(False)
            Q=[]
            for k in L: q=PAR[k].copy();q.data=PAR[k].data.copy();q.data.transform(Mx.Translation(-V(pv)));q.data.transform(Mx.Scale(100,4));bpy.context.collection.objects.link(q);Q.append(q)
            for q in Q: q.select_set(True)
            bpy.context.view_layer.objects.active=Q[0]
            if len(Q)>1: bpy.ops.object.join()
            o=Q[0];o.name=o.data.name='SM_MP_'+ad;bpy.ops.export_scene.fbx(filepath=CK+'SM_MP_%s.fbx'%ad,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='OFF',bake_anim=False,path_mode='STRIP',colors_type='LINEAR',use_tspace=False)
            J[ad]=dict(pv=[round(float(c)*100*(-1 if i==1 else 1),3) for i,c in enumerate(pv)],ust=ust,ucgen=sum(len(p.vertices)-2 for p in o.data.polygons),mal=[m.name for m in o.data.materials]);bpy.data.objects.remove(o)
        J['_']=dict(egim=38.,goz=[-142.,-42.,141.],mal=sorted({m for v in J.values() for m in v['mal']}));json.dump(J,open(CK+'A9_MP08.json','w'),indent=0);print('ÇIKTI',len(J)-1,'parça',sum(v.get('ucgen',0) for v in J.values()),'üçgen',round(time.time()-t0,1),'sn')
    if 'ad' in sys.argv:
        for k,o in sorted(PAR.items()): b_=[V(c) for c in o.bound_box];print('AD',k,sum(len(p.vertices)-2 for p in o.data.polygons),'|'.join(sorted({m.name[3:] for m in o.data.materials})),'%.2f..%.2f %.2f..%.2f %.2f..%.2f'%(min(c.x for c in b_),max(c.x for c in b_),min(c.y for c in b_),max(c.y for c in b_),min(c.z for c in b_),max(c.z for c in b_)))
    if 'bak' in sys.argv:
        s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.44,.46,1)
        for m in MB.values(): m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];rn=dict(MP_Sase=((.050,.046,.042),.72,.3),MP_Dokum=((.085,.055,.042),.75,.4),MP_Alu=((.36,.36,.35),.45,.9),MP_Egzoz=((.20,.13,.095),.62,.7),MP_Motor=((.55,.075,.018),.42,0),MP_MotorKara=((.03,.028,.026),.45,.2),MP_Beyaz=((.6,.6,.56),.5,0),MP_Seramik=((.62,.60,.55),.3,0),MP_FiltreKara=((.012,.012,.013),.28,0),MP_RadPirinc=((.42,.29,.085),.38,.9),MP_SuCam=((.6,.7,.72),.05,0),MP_Su=((.10,.22,.26),.1,0),MP_Boya=((.16,.185,.135),.38,0),MP_Krom=((.62,.61,.59),.24,1),MP_Jant=((.62,.58,.48),.5,0),MP_Lastik=((.022,.022,.022),.85,0),MP_Pas=((.10,.06,.04),.7,.4),MP_Kara=((.01,.01,.01),.8,0),MP_Kaucuk=((.015,.015,.015),.7,0),MP_Turuncu=((.55,.12,.01),.15,0),MP_Kirmizi=((.35,.01,.01),.15,0),MP_Ayna=((.85,.85,.85),.12,1),MP_Paspas=((.02,.02,.02),.85,0),MP_Gosterge=((.012,.012,.012),.55,0),MP_Kadran=((.02,.02,.02),.6,0),MP_Ibre=((.6,.05,.02),.4,0),MP_Pirinc=((.45,.30,.10),.4,1),MP_Celik=((.45,.45,.45),.35,1),MP_Demir=((.05,.045,.04),.55,.6),MP_Bakalit=((.012,.012,.012),.30,0),MP_Vinil=((.040,.045,.045),.45,0),MP_Dokuma=((.10,.085,.07),.95,0),MP_Etiket=((.45,.43,.36),.5,0),MP_RadyoCam=((.05,.05,.04),.1,0),MP_Rozet=((.30,.015,.012),.3,0),MP_Mese=((.25,.17,.10),.8,0)).get(m.name,((.4,.5,.5),.03,0));q.inputs['Base Color'].default_value=(*rn[0],1);q.inputs['Roughness'].default_value=rn[1];q.inputs['Metallic'].default_value=rn[2];q.inputs['Alpha'].default_value=.16 if m.name in('MP_Cam','MP_FarCam','MP_GostergeCam','MP_SuCam') else 1.
        for x in(0,-DB):
            for y in(.80,-.80): q=PAR['Teker'].copy();q.location=(x,y,RT);q.rotation_euler=(0,0,0 if y>0 else math.pi);s.collection.objects.link(q)
        PAR['Teker'].hide_render=PAR['Kampana'].hide_render=True
        if 'motor' in sys.argv:
            PAR['Kaput'].hide_render=True;[setattr(PAR[k],'hide_render',True) for k in PAR if k.startswith('Kaput') and 'Mentese' not in k]
            for y_ in(.80,-.80): q=PAR['Kampana'].copy();q.location=(0,y_*.88,RT);q.rotation_euler=(0,0,0 if y_>0 else math.pi);q.hide_render=False;s.collection.objects.link(q)
            l=bpy.data.lights.new('l2','AREA');l.energy=350;l.size=5;q=bpy.data.objects.new('l2',l);q.location=(-1.6,2,-5);q.rotation_euler=(V((-1.6,0,.4))-V((-1.6,2,-5))).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(q)
        else: bpy.ops.mesh.primitive_plane_add(size=40);bpy.context.object.data.materials.append(mal('MP_Yer'))
        for p,e,en in(((3,-6,5),900,4),((-6,5,4),500,5),((0,0,8),500,6)): l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=en;q=bpy.data.objects.new('l',l);q.location=p;q.rotation_euler=(V((-1.6,0,.8))-V(p)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(q)
        KAM=(((1.75,.62,2.05),(-.03,0,.80)),((-1.65,-.02,-6.2),(-1.65,0,.4))) if 'motor' in sys.argv else (((-1.2,6.5,1.0),(-1.2,0,.98)),((1.1,3.4,1.5),(-1.15,.9,.95))) if 'kapi' in sys.argv else (((-1.62,.10,1.46),(-.80,.02,1.02)),((-1.35,-.55,1.30),(-1.1,.5,.80))) if 'ic' in sys.argv else (((-10.2,5.0,2.5),(-1.9,0,.8)),((5.,5.2,1.75),(-1.4,0,.8)))
        c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;s.render.engine='CYCLES';s.cycles.samples=12 if 'ic' not in sys.argv else 24;s.cycles.use_denoising=True;s.render.resolution_x=1000;s.render.resolution_y=480;c.lens=(32 if 'motor' in sys.argv else 20 if 'ic' in sys.argv else 75 if 'kapi' in sys.argv else 62);c.clip_start=.02
        for i,(p,h) in enumerate(KAM): co.location=p;co.rotation_euler=(V(h)-V(p)).to_track_quat('-Z','Y').to_euler();s.render.filepath='/tmp/mp%d.png'%i;bpy.ops.render.render(write_still=True)
