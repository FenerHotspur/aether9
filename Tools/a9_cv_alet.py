# EARL'ÜN TULUMBASI VE KOVALARI, sahibin resminden (Ciftlik/sahip/05): dökme gövde, kıvrık kol, mil; çinko kova, tel sapı ve ahşap tutamağı -> Florida/Ciftlik/alet/{SM_CV_TulGovde,SM_CV_TulKol,SM_CV_TulMil,SM_CV_Kova,SM_CV_KovaYem,SM_CV_KovaSu}.fbx, T_CV_{Dokum,Cinko,Tahta}{,_N}.png
#   python3 Tools/a9_cv_alet.py [bak]      Eskisi köşeli borulardan ve çizgili bir silindirden oluşuyordu (cv9, 29 Aralık). Birim cm, Unreal ekseni; gövdenin sıfırı taş kaidenin altı, kolunki pimi, kovanınki dibi.
import sys,os,math,numpy as np,cv2
R0='/home/claude/aether9/';KS=R0+'Kaynak_Varliklar/Florida/Ciftlik/sahip/';K=R0+'Kaynak_Varliklar/Florida/Ciftlik/alet/';os.makedirs(K,exist_ok=True);rg=np.random.default_rng(5);S=cv2.imread(KS+'05_tulumba_aletler.jpg').astype('f');N=512
def gr(s,h=N,w=N):
    g=np.fft.rfft2(rg.normal(0,1,(h,w)));fy=np.fft.fftfreq(h)[:,None];fx=np.fft.rfftfreq(w)[None];g*=np.exp(-2*(math.pi*s)**2*(fx**2+fy**2));o=np.fft.irfft2(g,s=(h,w));return (o/o.std()).astype('f')
def ort(k,buy,don=True):      # resimden örnek -> dikişsiz kare: yumuşak kenarlı yamalar, halka üstünde
    k=cv2.resize(k,None,fx=buy,fy=buy,interpolation=cv2.INTER_CUBIC);b=cv2.GaussianBlur(k,(0,0),min(k.shape[:2])/3.);k=k*(k.mean((0,1))/np.maximum(b,8));kh,kw=k.shape[:2];pe=np.outer(np.hanning(kh+2)[1:-1],np.hanning(kw+2)[1:-1]).astype('f')[...,None]**1.4+1e-4;o=np.zeros((N,N,3),'f');w_=np.zeros((N,N,1),'f')
    for y in range(0,N,max(kh//3,12)):
        for x in range(0,N,max(kw//3,12)):
            z=k[::rg.choice((-1,1)),::rg.choice((-1,1))] if don else k[:,::rg.choice((-1,1))];Y=(y+rg.integers(-9,9)+np.arange(kh))%N;X=(x+rg.integers(-9,9)+np.arange(kw))%N;o[np.ix_(Y,X)]+=z*pe;w_[np.ix_(Y,X)]+=pe
    return o/w_
def yaz(ad,t,g,guc):
    t=np.clip(t,0,255);cv2.imwrite(K+'T_CV_%s.png'%ad,t.astype('uint8'));dx=(np.roll(g,-1,1)-np.roll(g,1,1))*guc;dy=(np.roll(g,-1,0)-np.roll(g,1,0))*guc;n=np.dstack([-dx,-dy,np.ones_like(g)]);n/=np.linalg.norm(n,axis=2,keepdims=True);cv2.imwrite(K+'T_CV_%s_N.png'%ad,((n[:,:,::-1]*.5+.5)*255).astype('uint8'))      # Unreal'in yeşili aşağı bakar: satır yönüyle aynı
# dökme demir: kum kalıbının pürüzü, kalkmış boya, oyukta pas
t=ort(S[212:298,144:198],3.);m=t.mean((0,1));k1,k2,k3=gr(1.1),gr(3.),gr(22);p=np.clip(.9*k3+.5*gr(7)+.25*k1-.55,0,1)[...,None];t=(m+(cv2.GaussianBlur(t,(0,0),4)-m)*.55)*(1+.13*k1+.10*k2+.10*gr(30))[...,None];t=t*(1-.75*p)+np.float32((38,62,104))*(1+.22*k1+.15*k2)[...,None]*.75*p;yaz('Dokum',t,.55*k1+.8*k2+.7*p[...,0]*k1,.42)
# galvaniz: kristal lekeler, akmış beyaz tuz
t=ort(S[150:262,372:490],2.2);m=t.mean((0,1));k1,k2,k3=gr(1.),gr(9),gr(40);kr=np.stack([gr(s9) for s9 in(4,8)]);t=(m*1.04+(cv2.GaussianBlur(t,(0,0),5)-m)*.5)*(1+.035*k1+.05*np.abs(kr[0])+.05*np.abs(kr[1])-.08+.05*k3)[...,None];p=np.clip(gr(12)+.6*gr(3)-1.9,0,1)[...,None];t=t*(1-p*.6)+np.float32((44,80,128))*p*.6;yaz('Cinko',t,.25*k1+.5*k2,.16)
t=cv2.resize(S[598:636,985:1255],(N,N),interpolation=cv2.INTER_CUBIC);t=ort(S[598:636,985:1255],3.,False);l=cv2.GaussianBlur(rg.normal(0,1,(N,N)).astype('f'),(0,0),sigmaX=40,sigmaY=.8);l/=l.std();yaz('Tahta',t*(1+.12*l)[...,None],l,.35)
# yem: kırık mısır ve buğday; taneler rastgele elips, üstteki alttakini örter
y9=np.full((N,N,3),(40,66,92),'f');h9=np.zeros((N,N),'f')
for i in range(5200):
    c9=(int(rg.integers(0,N)),int(rg.integers(0,N)));b9=(int(rg.integers(6,11)),int(rg.integers(3,6)));a9=float(rg.uniform(0,180));k9=float(rg.uniform(.7,1.15));rk=np.array(((70,150,200),(92,150,186),(60,120,170),(120,170,196))[int(rg.integers(0,4))],float)*k9
    for ox in(-N,0,N):
        for oy in(-N,0,N):
            if -14<c9[0]+ox<N+14 and -14<c9[1]+oy<N+14: q9=(c9[0]+ox,c9[1]+oy);cv2.ellipse(y9,q9,b9,a9,0,360,(rk*.55).tolist(),-1);cv2.ellipse(y9,(q9[0]-1,q9[1]-1),(b9[0]-1,b9[1]-1),a9,0,360,rk.tolist(),-1);cv2.ellipse(h9,q9,b9,a9,0,360,k9*2,-1)
yaz('Yem',y9,cv2.GaussianBlur(h9,(0,0),1.6),.9)
# ------------------------------------------------ geometri
class B:
    def __init__(s): s.V,s.F,s.U,s.M=[],[],[],[]
    def iz(s,G,uu,vv,mt,kapali=True):      # ızgara: G[i][j] nokta; i boy, j çevre
        a=len(s.V);n,m=len(G),len(G[0]);s.V+=[tuple(p) for r in G for p in r]
        for i in range(n-1):
            for j in range(m if kapali else m-1): q=(j+1)%m;s.F.append((a+i*m+j,a+i*m+q,a+(i+1)*m+q,a+(i+1)*m+j));s.U.append([(uu(j),vv[i]),(uu(j+1),vv[i]),(uu(j+1),vv[i+1]),(uu(j),vv[i+1])]);s.M.append(mt)
    def tor(s,P,mt,m=40,o=(0,0,0),T=16.,ovl=None):      # (yükseklik, yarıçap) aşağıdan yukarı, dıştan içe
        P=[(float(z),max(float(r),.02)) for z,r in P];v=[0.]
        for (z0,r0),(z1,r1) in zip(P,P[1:]): v.append(v[-1]+math.hypot(z1-z0,r1-r0)/T)
        k=max(1,round(2*math.pi*np.percentile([r for _,r in P],70)/T));s.iz([[(o[0]+r*math.cos(2*math.pi*j/m),o[1]+r*math.sin(2*math.pi*j/m),o[2]+z) for j in range(m)] for z,r in P],lambda j:k*j/m,v,mt)
    def boru(s,P,r,mt,m=14,T=16.,dik=(1.,1.),x9=(1,0,0),kap=True):      # P boyunca kesit; r sayı ya da liste; dik: x9 yönünde ve ona dik yönde oran
        P=np.array(P,float);r=np.full(len(P),r,float) if np.isscalar(r) else np.array(r,float);v=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]/T;G=[]
        for i in range(len(P)):
            t=P[min(i+1,len(P)-1)]-P[max(i-1,0)];t/=np.linalg.norm(t);a=np.array(x9,float);a-=t*(a@t);a/=np.linalg.norm(a);b=np.cross(t,a);G.append([P[i]+r[i]*(dik[0]*a*math.cos(2*math.pi*j/m)+dik[1]*b*math.sin(2*math.pi*j/m)) for j in range(m)])
        if kap: G=[[P[0]]*m]+G+[[P[-1]]*m];v=np.r_[v[0],v,v[-1]]
        k=max(1,round(2*math.pi*np.median(r)/T));s.iz(G,lambda j:k*j/m,v,mt)
    def ku(s,c,b,mt,T=16.,p=.5):      # kenarı pahlı kutu
        x,y,z=c;a,e,h=[q/2 for q in b];K=[(-a+p,-e),(a-p,-e),(a,-e+p),(a,e-p),(a-p,e),(-a+p,e),(-a,e-p),(-a,-e+p)];G=[[(x,y,z-h)]*8]+[[(x+X*o,y+Y*o,z+q) for X,Y in K] for q,o in((-h,1-p/min(a,e)),(-h+p,1.),(h-p,1.),(h,1-p/min(a,e)))]+[[(x,y,z+h)]*8];L=np.r_[0,np.cumsum([math.dist(K[i],K[(i+1)%8]) for i in range(8)])]/T;s.iz(G,lambda j:L[j],[0,e/T,e/T,(e+2*h)/T,(e+2*h)/T,(2*e+2*h)/T],mt)
def yum(P,n=7):
    P=[np.array(p,float) for p in P];Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];return [.5*(2*Q[i]+(Q[i+1]-Q[i-1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*t**3) for i in range(1,len(Q)-2) for t in np.linspace(0,1,n,endpoint=False)]+[P[-1]]
D,C,T_,YM=0,1,2,3
def govde():      # ön (musluk) +Y; pim -Y (Unreal). Taş kaide oyunun bahçesindedir: burada yalnız demir
    g=B();g.tor([(17,0),(17,15.2),(17.6,15.6),(18.8,15.6),(19.4,15.0),(19.8,12.5),(20.,9.)],D,44)      # ayak flanşı
    for k in range(4): a=k*math.pi/2+math.pi/4;c,s_=math.cos(a),math.sin(a);g.boru(yum([(12.6*c,12.6*s_,19.),(12.2*c,12.2*s_,23.),(10.4*c,10.4*s_,28.),(7.4*c,7.4*s_,31.5)],5),[2.6,2.2,2.0,2.4,]*0+[2.4]*16,D,12,dik=(1.,.75),x9=(-s_,c,0))      # dört ayak, arası boş
    for k in range(4): a=k*math.pi/2;g.tor([(19.2,1.1),(20.6,1.1),(20.9,.9),(20.95,0)],D,6,(13.2*math.cos(a),13.2*math.sin(a),0))      # cıvata başları
    g.tor([(18.5,0),(18.5,5.6),(30.,5.6),(30.5,8.8),(31.,9.4),(33.,9.4),(33.6,8.8),(33.8,7.3),(34.4,7.1),(36.,8.4),(37.4,8.4),(38.,7.),(39.,6.6),(58.,6.5),(59.4,6.9),(60.8,8.1),(62.6,8.8),(64.,8.9),(79.,8.9),(80.2,9.2),(81.,11.6),(81.6,12.2),(83.4,12.2),(84.,11.7),(84.2,3.2),(86.2,2.9),(86.6,2.2),(86.7,0)],D,44)
    for k in range(4): a=k*math.pi/2+.6;g.tor([(84.,1.05),(85.2,1.05),(85.5,.8),(85.55,0)],D,6,(9.6*math.cos(a),9.6*math.sin(a),0))
    P=yum([(0,6.,74.),(0,13.,76.),(0,20.,76.5),(0,25.5,74.),(0,27.2,68.5)],7);L=len(P);r=np.interp(np.linspace(0,1,L),[0,.3,.7,1],[6.2,4.5,3.9,3.7]);g.boru(P,r,D,20);g.boru([(0,27.0,69.4),(0,27.3,67.6)],4.5,D,20);g.boru([(0,27.31,67.55),(0,27.32,67.5)],3.1,D,16)      # ağız ve bileziği
    g.boru(yum([(0,18.,80.6),(0,20.5,83.),(0,22.,81.2)],5),1.1,D,8)      # kova çengeli
    for sx in(-1,1): g.boru(yum([(sx*3.4,-9.5,82.),(sx*3.4,-13.2,90.),(sx*3.3,-14.2,102.),(sx*3.2,-12.4,113.9)],7),[2.3]*8+[1.9]*8+[1.7]*6,D,12,dik=(.55,1.),x9=(1,0,0))      # kolun iki yanındaki çatal
    g.boru([(-5.2,-12.,114.),(-4.6,-12.,114.),(4.6,-12.,114.),(5.2,-12.,114.)],[1.1,1.5,1.5,1.1],D,10);return g      # pim
def kol():      # sıfır: pim. +Y mile (öne), -Y arkaya ve aşağı; ucu kıvrık (resim)
    g=B();P=yum([(0,12.2,1.2),(0,6.5,4.4),(0,0,3.4),(0,-8.,7.6),(0,-16.5,5.8),(0,-22.5,-4.),(0,-26.5,-18.),(0,-31.5,-33.),(0,-37.5,-44.),(0,-40.,-50.)],6);u=np.linspace(0,1,len(P));r=np.interp(u,[0,.10,.22,.40,.75,.93,1],[1.9,2.1,3.6,3.0,2.3,2.1,2.7]);g.boru(P,r,D,14,dik=(.52,1.))
    g.boru([(-2.3,0,0),(2.3,0,0)],3.1,D,18);g.boru([(-1.9,12.,.4),(1.9,12.,.4)],2.,D,14);g.boru([(0,0,0),(0,0,3.6)],2.2,D,10);return g
def mil(): g=B();g.boru([(0,0,-34.),(0,0,-.5)],.95,C,12);g.boru([(0,0,-3.2),(0,0,1.8)],[1.5,1.7],D,12);return g      # sıfır: kola takıldığı yer
def kova(ic=None):
    g=B();h=27.;P=[(.6,0),(.6,9.6),(0,9.8),(0,10.6),(1.2,10.9)];f=lambda z:10.7+(14.6-10.7)*z/h;P+=[(z,f(z)) for z in(4.,15.4)];P+=[(16.,f(16.)+.35),(16.6,f(16.6)),(18.,f(18.)),(18.6,f(18.6)+.35),(19.2,f(19.2)),(h-1.4,f(h-1.4)),(h-1.1,15.3),(h-.4,15.6),(h,15.2),(h-.2,14.5),(h-1.3,14.2),(12.,12.2),(1.4,10.4),(1.2,0)];g.tor(P,C,44)
    for sx in(-1,1): g.boru([(sx*14.4,0,25.),(sx*15.4,0,24.6),(sx*15.5,0,21.)],[1.5,1.5,1.3],C,10,dik=(1.,1.),x9=(0,1,0));g.boru([(sx*15.6,0,23.6),(sx*16.4,0,23.6)],.6,C,8)
    a=math.radians(62);A=[(16.2*math.cos(t),16.4*math.sin(t)*math.sin(a),23.6+16.4*math.sin(t)*math.cos(a)) for t in np.linspace(0,math.pi,33)];g.boru(A,.24,C,8);g.boru([A[14],A[15],A[16],A[17],A[18]],[.9,1.25,1.3,1.25,.9],T_,14)      # tel sap yana yatık, ortasında ahşap
    if ic is not None:
        z=ic;n9=len(g.V);r9=f(z)-.45;g.V+=[(r9*k*math.cos(a)+0,r9*k*math.sin(a),z+1.6*(1-k*k)) for k in(0,.35,.7,1.) for a in np.linspace(0,2*math.pi,32,endpoint=False)]
        for i in range(3):
            for j in range(32): F=(n9+i*32+j,n9+i*32+(j+1)%32,n9+(i+1)*32+(j+1)%32,n9+(i+1)*32+j)[::-1];g.F.append(F);g.U.append([(g.V[k][0]/11.,g.V[k][1]/11.) for k in F]);g.M.append(YM)
    return g
def su(): g=B();g.tor([(0,1.),(0,.02)],C,40);return g      # suyun yüzü: yarıçap 1; oyun yüksekliğe göre büyütür
M=dict(TulGovde=govde(),TulKol=kol(),TulMil=mil(),Kova=kova(),KovaYem=kova(17.))
import bpy,bmesh
def orgu(ad,g):
    me=bpy.data.meshes.new(ad);me.from_pydata([(x*.01,-y*.01,z*.01) for x,y,z in g.V],[],[f[::-1] for f in g.F]);u=me.uv_layers.new(name='UV0');u.data.foreach_set('uv',np.float32([c for T in g.U for c in T[::-1]]).ravel());me.polygons.foreach_set('material_index',g.M)
    b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.00003);bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=.00002)
    # her kapalı parçanın yüzü dışarı baksın (posta kutusu tersti: 29 Aralık)
    bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(38));return me
for ad,g in M.items():
    bpy.ops.wm.read_factory_settings(use_empty=True);me=orgu(ad,g);[me.materials.append(bpy.data.materials.new(n)) for n in('Dokum','Cinko','Tahta','Yem')];o=bpy.data.objects.new('SM_CV_'+ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+'SM_CV_%s.fbx'%ad,use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',use_tspace=False,axis_forward='-Z',axis_up='Y',apply_unit_scale=True,bake_anim=False);print(ad,'yüz',len(me.polygons))
if 'bak' in sys.argv:
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;MT=[]
    for n in('Dokum','Cinko','Tahta','Yem'):
        mt=bpy.data.materials.new(n);mt.use_nodes=True;t=mt.node_tree;b=t.nodes['Principled BSDF'];i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(K+'T_CV_%s.png'%n);t.links.new(i.outputs[0],b.inputs[0]);j=t.nodes.new('ShaderNodeTexImage');j.image=bpy.data.images.load(K+'T_CV_%s_N.png'%n);j.image.colorspace_settings.name='Non-Color';q=t.nodes.new('ShaderNodeNormalMap');t.links.new(j.outputs[0],q.inputs[1]);t.links.new(q.outputs[0],b.inputs['Normal']);b.inputs['Roughness'].default_value=.55;MT.append(mt)
    for ad,p in(('TulGovde',(0,0,0)),('TulKol',(0,-12,114)),('TulMil',(0,0,114.4)),('Kova',(0,27.3,17)),('KovaYem',(48,20,0))): me=orgu(ad,M[ad]);[me.materials.append(m) for m in MT];o=bpy.data.objects.new(ad,me);sc.collection.objects.link(o);o.location=(p[0]*.01,-p[1]*.01,p[2]*.01)
    cd=bpy.data.cameras.new('c');cd.lens=50;c=bpy.data.objects.new('c',cd);c.location=(1.9,-1.1,1.5);c.rotation_euler=(Vector((.08,-.02,.62))-c.location).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(c);sc.camera=c
    for v,e in(((.6,-.8,.9),3.),((-1,.3,.4),1.)): l=bpy.data.lights.new('s','SUN');l.energy=e;lo=bpy.data.objects.new('s',l);lo.rotation_euler=Vector(v).to_track_quat('Z','Y').to_euler();sc.collection.objects.link(lo)
    sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.6,.65,1);sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.use_denoising=False;sc.render.resolution_x,sc.render.resolution_y=900,900;sc.view_settings.view_transform='Standard';sc.render.filepath='/tmp/alet.png';bpy.ops.render.render(write_still=True)
