# MOTOR POOL 08 KAMYONETİ, sıfırdan (sahibin isteği, 28 Aralık 2026 00:14-00:17). Ölçü: sahibin 360° resmi (09_dis_360.jpg), dingil arası 2,92 m kabul edilip 350 piksel/m'den okundu.
# +X ön, +Y sol, metre, ön dingil x=0, yer z=0. Her saç gerçek bir levhadır: yüzeyi bir işlevden gelir, sınırı çokgendir, kenarı içe kıvrılır; kapı, kaput, arka kapak ayrı parçadır.
# 1. AŞAMA: dış saç. Sıradaki: ızgara, tampon, cam, teker; sonra kabin, kapı içi, motor, alt takım.      python3 Tools/blender/a9_mp08.py [bak]
import bpy,bmesh,math,sys,numpy as np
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
PROF=[(.30,.885),(.343,.905),(.42,.938),(.55,.960),(.70,.970),(.84,.972),(.872,.970),(.880,.962),(.888,.947),(.900,.947),(.97,.972),(.99,.981),(1.0,.984),(1.012,.984),(1.05,.977),(1.09,.958),(1.13,.927),(1.165,.885),(1.20,.82),(1.24,.70)]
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
    al=[(.655,Z_OLUK-.004),(.655,.47)]+ON_KEMER+[(-.688,Z_ALT),(-.688,Z_OLUK-.004)];levha('Camurluk_L',kavis(al,[.01,.03]+[0]*len(ON_KEMER)+[.008,.006]),yan,BO,bosluk=b,ayna=True,cizgi=(.875,))
    levha('Kaput',kavis([(-.402,-1),(-.402,1),(.655,1),(.690,.80),(.698,.4),(.700,0),(.698,-.4),(.690,-.80),(.655,-1)],[.01,.01,0,0,0,0,0,0,0]),kaput,BO,bosluk=b,e=.05,cizgi=(-.83,-.80,-.345,-.31,.31,.345,.80,.83))
    ky=[(-.406,Z_OLUK+.004),(-.688,Z_OLUK+.004),(-.688,1.205),(-.60,1.205),(-.406,1.185)];levha('Torpido_L',kavis(ky,.006),lambda x,z:yanc(x,z),BO,bosluk=b,ayna=True,cizgi=(Z_SIRT,))
    pc=[px(*q) for q in((604,211),(664,84),(818,84),(838,104),(857,211))];dis=[px(545,497),px(545,232),px(580,212),px(648,62),px(832,62),px(858,84),px(890,222),px(890,497)]
    levha('Kapi_L',kavis(dis,[.05,.03,.02,.03,.03,.03,.03,.05]),yanc,BO,delik=[kavis(pc,[.012,.02,.02,.03,.02])],bosluk=b,ayna=True,e=.04,cizgi=(.872,.884,.895,Z_SIRT))
    es=[(-.692,Z_ALT),(-1.776,Z_ALT),(-1.776,1.630),(-1.60,1.640)]+[px(*q) for q in((862,84),(894,222),(894,501),(545,501))];levha('Kabin_Yan_L',kavis(es,[0,.02,0,0,.02,.03,.05,0]),yanc,BO,bosluk=b,ayna=True,cizgi=(.872,.884,.895,Z_SIRT))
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
    kc=[px(*q) for q in((676,216),(676,80),(822,80),(842,102),(861,216))];levha('YanCam_L',kavis(kc,.02),lambda x,z:yanc(x,z)-[[0,.014,0]],'MP_Cam',e=.09,kiv=0,ayna=True)
    kk=[px(*q) for q in((602,214),(664,80),(668,80),(668,214))];levha('Kelebek_L',kavis(kk,.006),lambda x,z:yanc(x,z)-[[0,.010,0]],'MP_Cam',e=.09,kiv=0,ayna=True)
    y_=lambda x,z,d=0.:tuple(yanc([x],[z])[0]-np.array((0,d,0)));xk=px(672,0)[0];boru('Kelebek_Dikme_L',[y_(xk,z,.006) for z in np.linspace(1.205,1.590,8)],.0085,'MP_Kaucuk',8);aynala('Kelebek_Dikme_L')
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
    print('parça',len(PAR),'üçgen',sum(len(p.vertices)-2 for o in PAR.values() for p in o.data.polygons))
    if 'bak' in sys.argv:
        s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.44,.46,1)
        for m in MB.values(): m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];rn=dict(MP_Boya=((.16,.185,.135),.38,0),MP_Krom=((.62,.61,.59),.24,1),MP_Jant=((.62,.58,.48),.5,0),MP_Lastik=((.022,.022,.022),.85,0),MP_Pas=((.10,.06,.04),.7,.4),MP_Kara=((.01,.01,.01),.8,0),MP_Kaucuk=((.015,.015,.015),.7,0),MP_Turuncu=((.55,.12,.01),.15,0),MP_Kirmizi=((.35,.01,.01),.15,0),MP_Ayna=((.85,.85,.85),.12,1),MP_Rozet=((.30,.015,.012),.3,0),MP_Mese=((.25,.17,.10),.8,0)).get(m.name,((.4,.5,.5),.03,0));q.inputs['Base Color'].default_value=(*rn[0],1);q.inputs['Roughness'].default_value=rn[1];q.inputs['Metallic'].default_value=rn[2];q.inputs['Alpha'].default_value=.16 if m.name in('MP_Cam','MP_FarCam') else 1.
        for x in(0,-DB):
            for y in(.80,-.80): q=PAR['Teker'].copy();q.location=(x,y,RT);q.rotation_euler=(0,0,0 if y>0 else math.pi);s.collection.objects.link(q)
        PAR['Teker'].hide_render=True;bpy.ops.mesh.primitive_plane_add(size=40);bpy.context.object.data.materials.append(mal('MP_Yer'))
        for p,e,en in(((3,-6,5),900,4),((-6,5,4),500,5),((0,0,8),500,6)): l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=en;q=bpy.data.objects.new('l',l);q.location=p;q.rotation_euler=(V((-1.6,0,.8))-V(p)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(q)
        c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.resolution_x=1000;s.render.resolution_y=480;c.lens=62
        for i,(p,h) in enumerate((((-10.2,5.0,2.5),(-1.9,0,.8)),((5.,5.2,1.75),(-1.4,0,.8)))): co.location=p;co.rotation_euler=(V(h)-V(p)).to_track_quat('-Z','Y').to_euler();s.render.filepath='/tmp/mp%d.png'%i;bpy.ops.render.render(write_still=True)
