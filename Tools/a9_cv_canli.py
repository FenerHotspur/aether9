# EARL'ÜN BOSTANI VE TAVUKLARI (sahibin resimleri Ciftlik/sahip/06 ve 07) -> Florida/Ciftlik/SM_CV_{Bostan,Tavuk,Boyun,Bacak,Horoz,HorozBoyun,HorozBacak}.fbx + T_CV_Bostan.png, T_CV_Tavuk.png
#   python3 Tools/a9_cv_canli.py [on]      ('on': /tmp/canli.jpg ön izleme)      Eksen a9_cv_dis.py ile aynıdır; bostan çiftliğin kendi yerine oturur.
# Bitki: yandan görünüş üç kıvrık levha, üstten görünüş kabarık yaprak tacı (gerçek yükseklik farkı). Tavuk: yandan görünüşün çizgisinden Poisson ile şişirilmiş gövde; boyun ve bacak ayrı parça, oyunda oynar.
import cv2,numpy as np,math,sys,json,os
from scipy.spatial import Delaunay
import scipy.sparse as sp,scipy.sparse.linalg as sl
R0='/home/claude/aether9/Kaynak_Varliklar/Florida/';K=R0+'Ciftlik/';rg=np.random.default_rng(1969)
AR=(np.fromfile(R0+'arazi_3km_rampa.r16','<u2').reshape(3025,3025).astype('f')-32768)*15/12800
YZ=json.load(open(K+'yer.json'));YZ=YZ[0] if isinstance(YZ,list) else YZ;YZ=YZ.get('z',2.574) if isinstance(YZ,dict) else 2.574
def yuk(X,Y_): c,d=X+1150,Y_+1700;i9,j9=int(d),int(c);f,g=c-j9,d-i9;return float((AR[i9,j9]*(1-f)+AR[i9,j9+1]*f)*(1-g)+(AR[i9+1,j9]*(1-f)+AR[i9+1,j9+1]*f)*g)
kot=lambda x,y:yuk(-560.-x,-800.+y)-YZ
B=cv2.imread(K+'sahip/07_bostan.jpg').astype('f');H=cv2.imread(K+'sahip/06_tavuk_horoz.jpg').astype('f')
def maske(k,yumusak=1.):      # gri fon: ondan renk ya da koyulukla ayrılan her şey bitkidir
    zem=np.array([np.median(np.r_[k[:6].reshape(-1,3),k[:,:6].reshape(-1,3),k[:,-6:].reshape(-1,3)],0)]);d=np.abs(k-zem);dz=d.max(2);dy=k.max(2)-k.min(2);return np.clip((np.maximum(dz*.75,dy*1.5)-14)/22,0,1)
# ------------------------------------------------ bostan atlası, 4 x 3 hücre: (yan, üst) x 6
T=2048;AT=np.zeros((T,T,4),'f');HX,HY=T//4,T//3
# kes: x0,y0,x1,y1 (özgün resim), toprağın üstünden;  boy m, üst çapı m
BIT=dict(domates=((24,56,226,352),(228,120,446,328),1.55,.95),misir=((462,30,682,350),(676,128,890,338),2.05,1.05),bamya=((906,88,1110,350),(1122,120,1324,332),1.45,.90),fasulye=((46,414,220,706),(218,486,438,698),1.80,.95),kabak=((446,546,682,686),(682,494,890,694),.60,1.20),lahana=((910,528,1116,682),(1122,504,1320,692),.52,.85))
KU={}
for n,(ad,(ya,us,boy,cap)) in enumerate(BIT.items()):
    for m,(x0,y0,x1,y1) in enumerate((ya,us)):
        k=B[y0:y1,x0:x1];a=maske(k)
        if m==0:      # toprak yığını kahverengidir: alttaki yüzde 12'de yeşil olmayan düşer
            h=len(k);yy=np.arange(h)[:,None]/h;yes=k[...,1]-np.maximum(k[...,0],k[...,2]*.92);a=np.where((yy>.93)&(yes<4),0,a)
        s=min((HX-24)/(x1-x0),(HY-24)/(y1-y0));w,hh=int((x1-x0)*s),int((y1-y0)*s);kb=cv2.resize(k,(w,hh),interpolation=cv2.INTER_LANCZOS4);ab=cv2.resize(a,(w,hh),interpolation=cv2.INTER_CUBIC);ab=np.clip((ab-.78)*3.4+.5,0,1);ab=np.clip(cv2.GaussianBlur(cv2.erode(ab,np.ones((3,3))),(0,0),.8)*1.15,0,1);ic9=cv2.erode((ab>.9).astype('f'),np.ones((5,5)))
        # fon rengi kenardan sızmasın: yaprağın rengi dışarı taşınır
        ta=kb.copy();dl=ic9>.5
        for sg in(1.5,4,12,40):
            d=cv2.GaussianBlur(ic9,(0,0),sg);yer9=(~dl)&(d>.03);ta[yer9]=(cv2.GaussianBlur(kb*ic9[...,None],(0,0),sg)/np.maximum(d,1e-4)[...,None])[yer9];dl|=yer9
        ink=(~(ic9>.5))&(ab>.5);par=kb.max(2)-kb.min(2);kr=np.clip((par-26)/26,0,1)[...,None]      # ince sap ve dal kendi renginde kalır; gri fon karışmış kenar içeriden boyanır
        kb=np.where(ink[...,None],kb*kr+ta*(1-kr),np.where((ic9>.5)[...,None],kb,ta))
        kb=np.clip(kb*(1+.05*cv2.GaussianBlur(rg.normal(0,1,(hh,w)).astype('f'),(0,0),1.1)[...,None]*2),0,255)
        X,Y=(n%2)*2*HX+m*HX,(n//2)*HY;X+=12;Y+=12;AT[Y:Y+hh,X:X+w,:3]=kb;AT[Y:Y+hh,X:X+w,3]=ab*255;KU[ad,m]=(X/T,Y/T,(X+w)/T,(Y+hh)/T,(x1-x0)/(y1-y0))
bos=AT[...,3]<1;dol=cv2.GaussianBlur(AT[...,:3]*(~bos)[...,None],(0,0),30)/np.maximum(cv2.GaussianBlur((~bos).astype('f'),(0,0),30),1e-3)[...,None];AT[bos,:3]=dol[bos];cv2.imwrite(K+'T_CV_Bostan.png',np.clip(AT,0,255).astype('u1'))
class Ag:
    def __init__(s): s.V=[];s.F=[];s.U=[];s.W=[];s.N=0
    def izgara(s,P,uv,u1):      # P[i][j]: nokta;  uv, u1 aynı düzende
        a,b=len(P),len(P[0]);i0=len(s.V);s.V+=[tuple(p) for r in P for p in r];L=[t for r in uv for t in r];M=[t for r in u1 for t in r]
        for i in range(a-1):
            for j in range(b-1): f=[i*b+j,i*b+j+1,(i+1)*b+j+1,(i+1)*b+j];s.F.append([i0+x for x in f]);s.U.append([L[x] for x in f]);s.W.append([M[x] for x in f])
BO=Ag()
def bitki(ad,x,y):
    ya,us,boy,cap=BIT[ad];z=kot(x,y)+.155;s=rg.uniform(.82,1.12);a0=rg.uniform(0,6.28);fz=rg.uniform(0,1);U0,V0,U1,V1,or_=KU[ad,0];gen=boy*or_*s;by=boy*s
    for k in range(3):      # yan levhalar: enine hafif kıvrık, tepesi eğik
        a=a0+k*math.pi/3+rg.uniform(-.15,.15);c,d=math.cos(a),math.sin(a);ters=rg.random()<.5;kv=rg.uniform(-.10,.10)*gen;eg=rg.uniform(-.06,.06)*by;P=[];uv=[];u1=[]
        for i in range(4):
            h=i/3.;P.append([]);uv.append([]);u1.append([])
            for j in range(5): t=j/4.-.5;o=kv*(1-4*t*t)+eg*h*h;P[-1].append((x+c*t*gen-d*o,y+d*t*gen+c*o,z+h*by));uu=t+.5;uu=1-uu if ters else uu;uv[-1].append((U0+(U1-U0)*uu,1-(V1+(V0-V1)*h)));u1[-1].append((h*by*.11,fz))
        BO.izgara(P,uv,u1)
    U0,V0,U1,V1,or_=KU[ad,1];kat={'kabak':((.30,1.,.20,-.10),(.52,.62,.10,.06)),'lahana':((.12,1.,.05,.26),(.24,.62,.03,.26)),'misir':((.55,.95,.12,-.35),(.82,.55,.08,-.2)),'fasulye':((.45,.85,.05,-.3),)}.get(ad,((.38,.95,.08,-.22),(.68,.72,.06,-.16)))
    for h,ol,kb,ke in kat:      # taç: ortası kabarık (kb), kenarı sarkar ya da kalkar (ke)
        a=rg.uniform(0,6.28);c,d=math.cos(a),math.sin(a);cc=cap*s*ol;P=[];uv=[];u1=[]
        for i in range(7):
            P.append([]);uv.append([]);u1.append([])
            for j in range(7): p,r=j/6.-.5,i/6.-.5;q=math.hypot(p,r)*2;zz=z+h*by+kb*cc*(1-q*q)+ke*cc*q*q+.05*cc*math.sin(5*math.atan2(r,p)+fz*9)*q;P[-1].append((x+(c*p-d*r)*cc,y+(d*p+c*r)*cc,max(zz,z-.02)));uv[-1].append((U0+(U1-U0)*(p+.5),1-(V0+(V1-V0)*(r+.5))));u1[-1].append(((zz-z)*.11,fz))
        BO.izgara(P,uv,u1)
GX0,GX1,GY0=-19.5,-9.5,-17.
for r,(ad,ara) in enumerate((('domates',.78),('misir',.42),('bamya',.56),('fasulye',1.05),('kabak',1.15),('lahana',.58))):
    y=GY0+.9+1.7*r;x=GX0+.45
    while x<GX1-.3:
        if rg.random()>.05: bitki(ad,x+rg.uniform(-.06,.06),y+rg.uniform(-.06,.06))      # tek tük boş yer: tutmayan fide
        x+=ara
        if ad=='misir' and rg.random()<.6: bitki(ad,x-.2,y+rg.choice((-.22,.22)))
# ------------------------------------------------ tavuk: çizgi, şişirme
TV=np.zeros((2048,1024,3),'f');PR={}
def sis(m,c):      # -lap(u)=c;  y=sqrt(u): kenarı yuvarlak, ortası dolgun
    ix=-np.ones(m.shape,int);ix[m]=np.arange(m.sum());N=m.sum();I=[];J=[];yy,xx=np.nonzero(m)
    for dy,dx in((0,1),(1,0),(0,-1),(-1,0)): t=ix[yy+dy,xx+dx];o=t>=0;I.append(np.arange(N)[o]);J.append(t[o])
    I=np.concatenate(I);J=np.concatenate(J);A=sp.csr_matrix((-np.ones(len(I)),(I,J)),(N,N))+sp.eye(N)*4;u=sl.spsolve(A.tocsc(),np.full(N,c));o=np.zeros(m.shape);o[m]=np.sqrt(np.maximum(u,0));return o
def kus(ad,x0,y0,x1,y1,uy0,boycm,eni,on,kes,kal):
    # on: resmin solu burun;  kes: boyun kesiği (x,y,x,y resimde), kal: bacağın başladığı satır
    k=H[y0:y1,x0:x1];S=4;kb=cv2.resize(k,None,fx=S,fy=S,interpolation=cv2.INTER_LANCZOS4);h,w=kb.shape[:2];zem=cv2.GaussianBlur(k,(0,0),1);dy=k.max(2)-k.min(2);ko=k.max(2);a=((dy>38)|(ko<112)).astype('f');a=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC);a=cv2.GaussianBlur(a,(0,0),2.4)>.5
    n,l,st,_=cv2.connectedComponentsWithStats(a.astype('u1'));a=l==1+np.argmax(st[1:,4]);a=cv2.morphologyEx(a.astype('u1'),cv2.MORPH_CLOSE,np.ones((9,9)))>0;px=boycm/(S*(kal[1]-kal[0]))      # cm / pik
    yy,xx=np.mgrid[0:h,0:w];gov=a&(yy<kal[2]*S);gov=cv2.GaussianBlur(cv2.morphologyEx(gov.astype('u1'),cv2.MORPH_OPEN,np.ones((7,7))).astype('f'),(0,0),3)>.5
    TV[uy0:uy0+h//2,0:w//2]=cv2.resize(kb,(w//2,h//2),interpolation=cv2.INTER_AREA);d=(gov[:h//2*2:2,:w//2*2:2]).astype('f');bcg=(a[:h//2*2:2,:w//2*2:2])&(yy[:h//2*2:2,:w//2*2:2]>(kal[2]-4)*S)
    bl=TV[uy0:uy0+h//2,0:w//2]
    rn=(bl.max(2)-bl.min(2)>45)|(bl.max(2)<105);ic=cv2.erode(d*rn,np.ones((5,5)));r=cv2.GaussianBlur(bl*ic[...,None],(0,0),6)/np.maximum(cv2.GaussianBlur(ic,(0,0),6),1e-3)[...,None];r=np.where((cv2.GaussianBlur(ic,(0,0),6)>.004)[...,None],r,np.float32((38,62,110)));bl[(ic<.5)&~bcg]=r[(ic<.5)&~bcg]      # çizginin dışı kendi tüyünün rengi
    (ax,ay,bx,by_)=[t*S for t in kes];yan=(xx-ax)*(by_-ay)-(yy-ay)*(bx-ax);sg=np.sign((0-ax)*(by_-ay)-(0-ay)*(bx-ax));L=math.hypot(bx-ax,by_-ay);uz=yan*sg/L      # + baş tarafı
    Y=sis(cv2.resize(gov.astype('u1'),(w//4,h//4),interpolation=cv2.INTER_NEAREST)>0,2.);Y=cv2.resize(Y.astype('f'),(w,h),interpolation=cv2.INTER_CUBIC)*4*px;Y*=eni/Y.max();Y=np.minimum(Y,eni)
    z0=kal[1]*S;x9=on*S;parca={}
    for pad,m,ek in(('Tavuk',gov&(uz<26),1.),('Boyun',gov&(uz>-30),1.035)):
        m=cv2.GaussianBlur(m.astype('f'),(0,0),2)>.5;C=max(cv2.findContours(m.astype('u1'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0].astype('f');ad9=12. if pad=='Boyun' else 18.;t=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[C,C[:1]],axis=0).T))];q=np.arange(0,t[-1]-ad9/2,ad9);C=np.stack([np.interp(q,t,np.r_[C[:,i],C[:1,i]]) for i in(0,1)],1)
        dt=cv2.distanceTransform(m.astype('u1'),cv2.DIST_L2,5);g=np.array([(x+(r%2)*ad9*.8,y) for r,y in enumerate(np.arange(0,h,ad9*1.4)) for x in np.arange(0,w,ad9*1.6) if y<h and x+(r%2)*ad9*.8<w and dt[int(y),int(x+(r%2)*ad9*.8)]>ad9*.7]);ek2=[]
        for e in(3.,): ek2+=[p for p in C+0]
        P=np.r_[C,g];D=Delaunay(P).simplices;ce=P[D].mean(1).astype(int);D=D[m[ce[:,1].clip(0,h-1),ce[:,0].clip(0,w-1)]];nk=len(C);xi,yi=P[:,0].astype(int).clip(0,w-1),P[:,1].astype(int).clip(0,h-1);yk=Y[yi,xi]*ek;yk[:nk]=0
        X=-(P[:,0]-x9)*px;Z=(z0-P[:,1])*px;V=np.r_[np.c_[X,yk,Z],np.c_[X[nk:],-yk[nk:],Z[nk:]]];e=lambda i:np.where(i<nk,i,i+len(P)-nk);t0=P[D];yon=np.sign((t0[:,1,0]-t0[:,0,0])*(t0[:,2,1]-t0[:,0,1])-(t0[:,2,0]-t0[:,0,0])*(t0[:,1,1]-t0[:,0,1]));D=np.where((yon>0)[:,None],D,D[:,::-1])
        uv=np.c_[P[:,0]/2/1024,1-(uy0+P[:,1]/2)/2048];uv=np.r_[uv,uv[nk:]];F=np.r_[D[:,::-1],e(D)];parca[pad]=(V,F,uv)
    piv=(-((ax+bx)/2-x9)*px,0,(z0-(ay+by_)/2)*px);V,F,uv=parca['Boyun'];parca['Boyun']=(V-np.array(piv),F,uv);PR[ad]=(parca,piv,px,(z0-kal[2]*S)*px);print(ad,{k:len(v[1]) for k,v in parca.items()},'boyun ekseni',np.round(piv,1),'kalça',round((z0-kal[2]*S)*px,1))
# resim: ayaktan ibiğe tavuk 42 cm, horoz 50 cm (kabul: kızıl çiftlik tavuğu); en 17 ve 19 cm
kus('Tavuk',40,0,340,376,0,42.,8.4,150,(28,128,120,122),(35,352,292));kus('Horoz',40,376,340,756,760,50.,9.4,150,(28,142,120,134),(24,359,296))
def bacak(uy0,h,kal):      # uyluk tüyün içinde başlar; incik, üç ön parmak, bir arka parmak.  Köken kalçada
    V=[];F=[];U=[]
    def bo(P,R,u0,v0,u1,v1,n=8):
        i0=len(V);P=np.float64(P)
        for i,(p,r) in enumerate(zip(P,R)):
            d=P[min(i+1,len(P)-1)]-P[max(i-1,0)];d/=np.linalg.norm(d);a=np.cross(d,(0,1,0) if abs(d[1])<.9 else (1,0,0));a/=np.linalg.norm(a);b=np.cross(d,a)
            for k in range(n+1): t=k/n*2*math.pi;V.append(p+r*(a*math.cos(t)+b*math.sin(t)));U.append(((u0+(u1-u0)*abs(2*k/n-1))*2/1024,1-(uy0+(v0+(v1-v0)*i/(len(P)-1))*2)/2048))
        for i in range(len(P)-1):
            for k in range(n): A=i0+i*(n+1)+k;F.extend([(A,A+1,A+n+2),(A,A+n+2,A+n+1)])
    a9,b9=(152,kal-2);z=-h
    bo([(-.6,0,3.0),(-1.0,0,-.5),(-1.4,0,z*.55),(-.4,0,z+1.0),(0,0,z+.7)],(1.5,.95,.62,.62,.75),154,304,163,330)
    for a,L in((-.42,4.6),(0.,5.6),(.42,4.6)): c,d=math.cos(a),math.sin(a);bo([(-.2,0,z+.8),(c*L*.4,d*L*.4,z+.75),(c*L*.8,d*L*.8,z+.42),(c*L,d*L,z+.12)],(.62,.50,.38,.10),148,341,120,346)
    bo([(0,0,z+.8),(-1.6,-.3,z+.6),(-2.6,-.4,z+.15)],(.5,.38,.10),160,338,166,343);return np.array(V),np.array(F),np.array(U)
for ad,uy,kal in(('Tavuk',0,292),('Horoz',760,296)): pr=PR[ad];pr[0]['Bacak']=bacak(uy,pr[3],kal)
cv2.imwrite(K+'T_CV_Tavuk.png',np.clip(TV,0,255).astype('u1'))
json.dump({ad:dict(boyun=[float(t) for t in pr[1]],kalca=float(pr[3])) for ad,pr in PR.items()},open(K+'tavuk.json','w'))
import bpy
def fbx(ad,V,F,uv,u1=None,kose=False):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F]);l=me.uv_layers.new(name='UV0')
    l.data.foreach_set('uv',np.float32([t for f in uv for t in f] if kose else [uv[i] for f in F for i in f]).ravel())
    if u1: me.uv_layers.new(name='UV1').data.foreach_set('uv',np.float32([t for f in u1 for t in f]).ravel())
    me.materials.append(bpy.data.materials.new('CV_'+ad));o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o;me.shade_smooth()
    if u1 is None:
        import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free()
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,sum(len(f)-2 for f in F))
ALL={}
for ad,(pa,*_) in PR.items():
    for k,(V,F,uv) in pa.items(): n='SM_CV_'+(ad if k=='Tavuk' else ad+k);fbx(n,V,F,uv);ALL[n]=(V,F,uv)
fbx('SM_CV_Bostan',np.array(BO.V)*100,BO.F,BO.U,BO.W,True)
if 'on' in sys.argv:
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
    def mal(ad,f,al):
        m=bpy.data.materials.new(ad);m.use_nodes=True;N=m.node_tree;b=N.nodes['Principled BSDF'];t=N.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f);N.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.75
        if al: g=N.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.4;N.links.new(t.outputs[1],g.inputs[0]);N.links.new(g.outputs[0],b.inputs['Alpha'])
        return m
    MT=mal('t',K+'T_CV_Tavuk.png',0);MB=mal('b',K+'T_CV_Bostan.png',1)
    def ob(V,F,uv,m,yer=(0,0,0),yaw=0.,kose=False,pit=0.):
        c,d=math.cos(yaw),math.sin(yaw);cp,dp=math.cos(pit),math.sin(pit);V=np.array(V,float);V=np.c_[V[:,0]*cp-V[:,2]*dp,V[:,1],V[:,0]*dp+V[:,2]*cp];me=bpy.data.meshes.new('x');me.from_pydata([(c*v[0]-d*v[1]+yer[0],d*v[0]+c*v[1]+yer[1],v[2]+yer[2]) for v in V],[],[tuple(map(int,f)) for f in F]);l=me.uv_layers.new();l.data.foreach_set('uv',np.float32([t for f in uv for t in f] if kose else [uv[i] for f in F for i in f]).ravel());me.materials.append(m);me.shade_smooth();S.collection.objects.link(bpy.data.objects.new('x',me))
    ob(BO.V,BO.F,BO.U,MB,kose=True);g=[(x,y,kot(x,y)-.02) for y in np.linspace(-20,2,23) for x in np.linspace(-24,-4,21)];gf=[(j*21+i,j*21+i+1,j*21+i+22,j*21+i+21) for j in range(22) for i in range(20)];me=bpy.data.meshes.new('z');me.from_pydata(g,[],gf);m=bpy.data.materials.new('z');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.16,.10,.06,1);me.materials.append(m);S.collection.objects.link(bpy.data.objects.new('z',me))
    zz=lambda x,y:kot(x,y)
    for ad,x,y,yaw,pk in(('Tavuk',-8.0,-5.2,.4,0),('Tavuk',-7.2,-5.0,2.2,1),('Horoz',-6.5,-5.5,3.4,0),('Tavuk',-7.4,-6.1,1.3,0)):
        pa,pv,px,kl=PR[ad];a=np.array(pv)*.01;c,d=math.cos(yaw),math.sin(yaw);z=zz(x,y);pi=-.35*pk
        ob(pa['Tavuk'][0]*.01,pa['Tavuk'][1],pa['Tavuk'][2],MT,(x,y,z),yaw);ob(pa['Boyun'][0]*.01,pa['Boyun'][1],pa['Boyun'][2],MT,(x+c*a[0],y+d*a[0],z+a[2]),yaw,pit=-1.6*pk)
        for t in(-.036,.036): ob(pa['Bacak'][0]*.01,pa['Bacak'][1],pa['Bacak'][2],MT,(x-d*t,y+c*t,z+kl*.01),yaw,pit=.3*np.sign(t)*(1-pk))
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.62,.95,1);w.node_tree.nodes['Background'].inputs[1].default_value=.6
    L=bpy.data.lights.new('s','SUN');L.energy=4;L.color=(1,.86,.66);o=bpy.data.objects.new('s',L);o.rotation_euler=(1.0,.0,-1.0);S.collection.objects.link(o);import mathutils
    S.render.engine='CYCLES';S.cycles.transparent_max_bounces=60;S.cycles.samples=14;S.cycles.use_denoising=True;S.render.resolution_x=900;S.render.resolution_y=506;S.view_settings.view_transform='AgX';R=[]
    for k,(p,h9,mm) in enumerate((((-5.9,-4.4,.35),(-7.3,-5.5,.0),30),((-6.8,-12,1.0),(-14,-12.3,.2),26),((-14,-4.4,1.1),(-14.5,-12,.1),24),((-10.4,-10.0,1.0),(-13,-11.5,.6),30))):
        c=bpy.data.cameras.new('c');c.lens=mm;o=bpy.data.objects.new('c',c);o.location=p;o.rotation_euler=(mathutils.Vector(h9)-mathutils.Vector(p)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(o);S.camera=o;S.render.filepath='/tmp/cl%d.png'%k;bpy.ops.render.render(write_still=True);R.append(cv2.imread('/tmp/cl%d.png'%k))
    cv2.imwrite('/tmp/canli.jpg',np.vstack([np.hstack(R[:2]),np.hstack(R[2:])]))
