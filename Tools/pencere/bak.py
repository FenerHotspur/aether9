import bpy,sys,json,math,numpy as np
sys.path.insert(0,'/tmp/pen');from hazir import *
bpy.ops.wm.read_factory_settings(use_empty=True)
FX=1/(2*math.tan(math.radians(39)))*W               # yatay 78 derece
def ray(p,z): return((p[0]-W/2)/FX*z,(H/2-p[1])/FX*z,-z)
def uv(p): return(p[0]/W,1-p[1]/H)
def mat(ad,yol,alfa=True,add=False):
    m=bpy.data.materials.new(ad);m.use_nodes=True;n=m.node_tree;n.nodes.clear();t=n.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(yol);t.extension='EXTEND';e=n.nodes.new('ShaderNodeEmission');r=n.nodes.new('ShaderNodeBsdfTransparent');o=n.nodes.new('ShaderNodeOutputMaterial');n.links.new(t.outputs[0],e.inputs[0])
    if add: a=n.nodes.new('ShaderNodeAddShader');n.links.new(e.outputs[0],a.inputs[0]);n.links.new(r.outputs[0],a.inputs[1]);n.links.new(a.outputs[0],o.inputs[0])
    else:
        x=n.nodes.new('ShaderNodeMixShader');n.links.new(t.outputs[1],x.inputs[0]);n.links.new(r.outputs[0],x.inputs[1]);n.links.new(e.outputs[0],x.inputs[2]);n.links.new(x.outputs[0],o.inputs[0])
    return m
def nesne(ad,V,F,U,m):
    me=bpy.data.meshes.new(ad);me.from_pydata(V,[],F);l=me.uv_layers.new();[setattr(l.data[i],'uv',U[v.vertex_index]) for i,v in enumerate(me.loops)];o=bpy.data.objects.new(ad,me);bpy.context.collection.objects.link(o);me.materials.append(m);return o
Z0,ZC=62.,73.                                        # taban levhası ve cam uzaklığı, cm
mc=mat('c','/tmp/pen/cerceve.png');N=240
dis=egri(DIS,N);ic=egri(IC,N);
# köşe eşleşmesi: açıya göre hizala
alan=lambda q:float(np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)));mer=ic.mean(0);ang=lambda q:np.arctan2(*(q-mer).T[::-1]);k=np.argmin(np.abs(np.angle(np.exp(1j*(ang(dis)-ang(ic)[0])))));dis=np.roll(dis,-k,0)
if alan(dis)*alan(ic)<0: dis=dis[::-1]
# kademeli derinlik: dış pervaz kabarık, sonra contalar basamak basamak içeri
PR=[(-.06,0),(0,-.8),(.10,-1.),(.22,-.9),(.30,.6),(.42,1.2),(.46,3.4),(.60,4.0),(.64,6.2),(.78,6.8),(.82,9.2),(.95,10.),(1.02,11.),(1.25,11.4)]
V,U,F=[],[],[]
for t,dz in PR:
    for a,b in zip(dis,ic): q=a+(b-a)*t;V.append(ray(q,Z0+dz));U.append(uv(q))
for r in range(len(PR)-1):
    for i in range(N): j=(i+1)%N;F.append((r*N+i,r*N+j,(r+1)*N+j,(r+1)*N+i))
nesne('pervaz',V,F,U,mc)
YP=[(0,0),(.10,-.5),(.25,.8),(.40,2.2),(.50,4.2),(.65,6.),(.80,9.),(.95,10.),(1.12,11.2)]
yk=[]
for D_1,I_1 in((SOLD,SOL),(SAGD,SAG)):
    a_,b_=egri(D_1,120,False),egri(I_1,120,False);yk.append(a_);V,U,F=[],[],[]
    for t,dz in YP:
        for p,r in zip(a_,b_): q=p+(r-p)*t;V.append(ray(q,Z0+dz));U.append((min(max(q[0]/W,0.0005),.9995),1-q[1]/H))
    n=len(a_)
    for r in range(len(YP)-1):
        for k in range(n-1): F.append((r*n+k,r*n+k+1,(r+1)*n+k+1,(r+1)*n+k))
    nesne('yanpervaz',V,F,U,mc)
# taban levhası: dış çevreden resmin kenarına; yan pencereler alfa ile kesik
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
kon=[Vector(dis[i]+(ic[i]-dis[i])*-.06) for i in range(N)];B=[Vector(q) for q in[(0,0),(W,0),(W,H),(0,H)]]
g=[Vector((x,y)) for x in np.arange(80,W,120) for y in np.arange(80,H,120) if cv2.pointPolygonTest(np.array(kon,np.float32),(float(x),float(y)),True)<-25]
kp=[[Vector((min(max(float(x),0.),W),min(max(float(y),0.),H))) for x,y in y_] for y_ in yk]
n0=N+4+len(g);ke=[(n0+j*121+i,n0+j*121+i+1) for j in(0,1) for i in range(len(kp[j])-1)]
v,_,f,_,_,_=delaunay_2d_cdt(kon+B+g+kp[0]+kp[1],ke,[list(range(N)),list(range(N,N+4))],0,1e-3)
F=[q for q in f if cv2.pointPolygonTest(np.array(kon,np.float32),tuple(float(z) for z in sum((v[i] for i in q),Vector((0,0)))/len(q)),False)<0]
YO=[np.r_[y_, [[-14.,H+20.]] if y_[0][0]<W/2 else [[W+14.,H+20.]]].astype(np.float32) for y_ in yk];F=[q for q in F if all(cv2.pointPolygonTest(Y,tuple(float(z) for z in sum((v[i] for i in q),Vector((0,0)))/len(q)),False)<0 for Y in YO)]
yan=[egri(SOLD,160,False),egri(SAGD,160,False)]
def der(q):                                          # yan pencerelerin contası da içeri çöker
    z=0
    for Y,ic_ in zip(yan,(egri(SOL,160,False),egri(SAG,160,False))):
        P_=np.r_[Y];d=cv2.pointPolygonTest(P_.astype(np.float32),(float(q[0]),float(q[1])),True)
        if d>0: z=max(z,min(d/90.,1)*9.)
    return z
nesne('taban',[ray(q,Z0) for q in v],F,[uv(q) for q in v],mc)
# cam üstü
Q=[(0,0),(W,0),(W,H),(0,H)];nesne('cam',[ray(q,ZC+1.) for q in Q],[(0,1,2,3)],[uv(q) for q in Q],mat('e','/tmp/pen/ek.png',add=True))
# tutamaklar: önde yarım silindir kabartması
mt=mat('t','/tmp/pen/tutamak.png')
def boru_(a,b,w,up=5.2):                      # yarım silindir: a, b eksen uçları (resim), w yarıçap (px)
    a,b=P(a),P(b);w*=K;e=(b-a)/np.linalg.norm(b-a);n=np.array((-e[1],e[0]));V,U,F=[],[],[];m=24;L=16
    for i in range(L+1):
        c=a+(b-a)*i/L
        for k in range(m+1):
            t=math.pi*(k/m*1.36-.18);x=math.cos(t)*w;q=c+n*x;rc=w/FX*Z0;z=Z0-up+rc-math.sin(t)*rc;V.append(ray(q,z));q2=c+n*np.clip(x,-w*.97,w*.97);U.append(uv(q2))
    F=[(i*(m+1)+k,i*(m+1)+k+1,(i+1)*(m+1)+k+1,(i+1)*(m+1)+k) for i in range(L) for k in range(m)];nesne('boru',V,F,U,mt)
def blok(L,up,dip=0.):                       # kabartma: ön yüz ve yanlar
    p=P(L);c=p.mean(0);n=len(p);V=[ray(q,Z0-up) for q in p]+[ray(q,Z0-dip) for q in p];ic_=[uv(c+(q-c)*.94) for q in p];U=[uv(q) for q in p]+ic_;F=[tuple(range(n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)];nesne('blok',V,F,U,mb)
mb=mat('b','/tmp/pen/tam.png')
blok([(243,352),(308,342),(312,350),(328,378),(329,400),(318,418),(272,424),(247,404)],1.0);blok([(262,366),(312,362),(327,412),(277,420)],6.2,1.)
blok([(345,775),(414,790),(425,835),(424,862),(412,872),(352,832)],1.0);blok([(366,825),(412,820),(425,866),(384,878)],6.2,1.)
boru_((300,410),(391,830),27)
blok([(1698,352),(1766,354),(1768,372),(1764,420),(1727,440),(1694,418)],1.0);blok([(1740,370),(1797,373),(1796,424),(1734,425)],6.2,1.)
blok([(1612,732),(1650,735),(1660,800),(1632,820),(1600,800),(1598,762)],1.0);blok([(1645,792),(1690,798),(1677,844),(1636,838)],6.2,1.)
boru_((1753,418),(1674,800),30)
# dışarısı: oyunun Dünya'sı (oyundan alınan kare), çok uzakta
D_=cv2.imread('/tmp/k_ge_kas/t/ER_01.png');par=D_[395:720,740:1280];par=np.vstack([np.zeros((230,540,3),np.uint8),par]);  # ufkun üstü siyah
ust=cv2.imread('/tmp/k_ge_kas/t/ER_00.png')[250:395,740:1280];par[230-145:230]=ust;cv2.imwrite('/tmp/pen/dis.png',cv2.resize(par,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC))
z=6000.;q=[(-z*1.15,-z*.95,-z),(z*1.15,-z*.95,-z),(z*1.15,z*1.0,-z),(-z*1.15,z*1.0,-z)];o=nesne('dis',q,[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)],mat('d','/tmp/pen/dis.png'));o.rotation_euler=(0,0,math.radians(-9))
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.cycles.transparent_max_bounces=16;s.cycles.max_bounces=0;s.view_settings.view_transform='Standard';s.render.resolution_x,s.render.resolution_y=1288,724
c=bpy.data.cameras.new('c');c.angle=math.radians(78);co=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(co);s.camera=co
c.clip_end=1e5
for ad,(x,y,zz),(rx,ry) in(('orta',(0,0,0),(0,0)),('sag',(13,3,-4),(2,7)),('sol',(-14,-7,-8),(-4,-8))):
    co.location=(x,y,zz);co.rotation_euler=(math.radians(rx)*-1,math.radians(ry),0);s.render.filepath='/tmp/pen/r_%s.png'%ad;bpy.ops.render.render(write_still=True)
