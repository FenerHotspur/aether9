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
    q=np.cross(S[F[0][1]]-S[F[0][0]],S[F[0][2]]-S[F[0][0]])
    if q@N[F[0][0]]<0: F=[f[::-1] for f in F]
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
# kaputun üstü: z = f(x,y); ortada geniş çıkıntı, iki yanda omuz
KZ=[(-.62,1.232),(-.40,1.226),(-.10,1.205),(.20,1.172),(.42,1.128),(.58,1.075),(.66,1.02),(.70,.965)]
def ust(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float);a=np.abs(y);z=egri(KZ,x);om=egri(EN,x)*.984;t=np.clip(a/om,0,1);z=z-.030*t**2-(z-1.012)*np.clip((t-.62)/.38,0,1)**2.6;z=z+.016*(yum(.50,.44,a))*yum(.66,.35,x);z=z-.010*np.exp(-(y/.05)**2)*0;return np.c_[x,y,z]
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);BO='MP_Boya';b=.0022
    # ön çamurluk (alt): burundan kapıya, hattın altı
    al=[(.655,Z_OLUK-.004),(.655,.47)]+ON_KEMER+[(-.688,Z_ALT),(-.688,Z_OLUK-.004)];levha('Camurluk_L',kavis(al,[.01,.03]+[0]*len(ON_KEMER)+[.008,.006]),yan,BO,bosluk=b,ayna=True,cizgi=(.875,))
    # kaputun yanı ve tavan önü: hattın üstündeki kuşak kaputla birlikte açılır (resimde kaput çizgisi x=-.40)
    kus=[(.668,Z_OLUK+.004),(-.402,Z_OLUK+.004),(-.402,1.06),(.30,1.06),(.55,1.045),(.665,1.0)];levha('KaputYan_L',kavis(kus,.006),yan,BO,bosluk=b,ayna=True,cizgi=(Z_SIRT,))
    ky=[(-.406,Z_OLUK+.004),(-.688,Z_OLUK+.004),(-.688,1.115),(-.56,1.115),(-.406,1.10)];levha('Torpido_L',kavis(ky,.006),yan,BO,bosluk=b,ayna=True,cizgi=(Z_SIRT,))
    kp=[px(545,497),px(890,497)];kapi=[(-.692,.394),(-.692,1.17),(-1.677,1.17),(-1.677,.394)];levha('Kapi_L',kavis(kapi,[.05,0,0,.05]),yan,BO,bosluk=b,ayna=True,cizgi=(.872,.884,.895,Z_SIRT))
    es=[(-.692,Z_ALT),(-1.776,Z_ALT),(-1.776,1.19),(-1.681,1.19),(-1.681,.39),(-.692,.39)];levha('Kabin_Esik_L',kavis(es,[0,.02,0,0,.05,0]),yan,BO,bosluk=b,ayna=True,cizgi=(.872,.884,.895,Z_SIRT))
    ks=[(-1.80,Z_ALT+.005),(-1.80,KASA_UST),(-3.885,KASA_UST),(-3.885,.40)]+AR_KEMER[::-1];levha('Kasa_Yan_L',kavis(ks,[.02,.012,.012,.03]+[0]*len(AR_KEMER)),yank,BO,bosluk=b,ayna=True,cizgi=(.872,.884,.895,Z_SIRT))
    kap=[(-.40,-.80),(-.40,.80),(.30,.80),(.55,.775),(.655,.74),(.672,.4),(.678,0),(.672,-.4),(.655,-.74),(.55,-.775),(.30,-.80)];levha('Kaput',kavis(kap,.01),ust,BO,bosluk=b,e=.05)
    print('parça',len(PAR),'üçgen',sum(len(p.vertices)-2 for o in PAR.values() for p in o.data.polygons))
    if 'bak' in sys.argv:
        s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.44,.46,1)
        for m in MB.values(): m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(.16,.185,.135,1);q.inputs['Roughness'].default_value=.38
        for p,e,en in(((3,-6,5),900,4),((-6,5,4),500,5),((0,0,8),500,6)): l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=en;q=bpy.data.objects.new('l',l);q.location=p;q.rotation_euler=(V((-1.6,0,.8))-V(p)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(q)
        c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.resolution_x=1000;s.render.resolution_y=480;c.lens=70
        for i,(p,h) in enumerate((((-1.6,9.5,1.1),(-1.6,0,.9)),((6.,5.4,2.1),(-1.4,0,.8)))): co.location=p;co.rotation_euler=(V(h)-V(p)).to_track_quat('-Z','Y').to_euler();s.render.filepath='/tmp/mp%d.png'%i;bpy.ops.render.render(write_still=True)
