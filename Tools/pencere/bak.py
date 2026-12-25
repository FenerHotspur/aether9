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
# taban levhası: dış çevreden resmin kenarına; yan pencereler alfa ile kesik
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
kon=[Vector(dis[i]+(ic[i]-dis[i])*-.06) for i in range(N)];B=[Vector(q) for q in[(0,0),(W,0),(W,H),(0,H)]]
g=[Vector((x,y)) for x in np.arange(80,W,120) for y in np.arange(80,H,120) if cv2.pointPolygonTest(np.array(kon,np.float32),(float(x),float(y)),True)<-25]
v,_,f,_,_,_=delaunay_2d_cdt(kon+B+g,[],[list(range(N)),list(range(N,N+4))],0,1e-3)
F=[q for q in f if cv2.pointPolygonTest(np.array(kon,np.float32),tuple(float(z) for z in sum((v[i] for i in q),Vector((0,0)))/len(q)),False)<0]
yan=[egri(SOLD,160,False),egri(SAGD,160,False)]
def der(q):                                          # yan pencerelerin contası da içeri çöker
    z=0
    for Y,ic_ in zip(yan,(egri(SOL,160,False),egri(SAG,160,False))):
        P_=np.r_[Y];d=cv2.pointPolygonTest(P_.astype(np.float32),(float(q[0]),float(q[1])),True)
        if d>0: z=max(z,min(d/90.,1)*9.)
    return z
nesne('taban',[ray(q,Z0+der(q)) for q in v],F,[uv(q) for q in v],mc)
# cam üstü
Q=[(0,0),(W,0),(W,H),(0,H)];nesne('cam',[ray(q,ZC+1.) for q in Q],[(0,1,2,3)],[uv(q) for q in Q],mat('e','/tmp/pen/ek.png',add=True))
# tutamaklar: önde yarım silindir kabartması
mt=mat('t','/tmp/pen/tutamak.png')
for L in json.load(open('/tmp/pen/tu.json')):
    p=P(L);x0,y0=p.min(0)-8;x1,y1=p.max(0)+8;M_=np.zeros((H,W),np.uint8);cv2.fillPoly(M_,[p.astype(int)],255);D=cv2.distanceTransform(M_,cv2.DIST_L2,5);nx,ny=40,110;V,U,F=[],[],[]
    for j in range(ny+1):
        for i in range(nx+1):
            q=(x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny);d=D[min(int(q[1]),H-1),min(max(int(q[0]),0),W-1)];r=34.;h_=math.sqrt(max(r*r-(r-min(d,r))**2,0))/r
            u_=abs((q[1]-p[:,1].min())/(p[:,1].max()-p[:,1].min())-.5)*2;V.append(ray(q,Z0-4.6*min(1,(1-u_)*9+.15)-1.9*h_));U.append(uv(q))
    F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)];nesne('tutamak',V,F,U,mt)
# dışarısı: oyunun Dünya'sı (oyundan alınan kare), çok uzakta
D_=cv2.imread('/tmp/k_ge_kas/t/ER_01.png');par=D_[395:720,740:1280];par=np.vstack([np.zeros((230,540,3),np.uint8),par]);  # ufkun üstü siyah
ust=cv2.imread('/tmp/k_ge_kas/t/ER_00.png')[250:395,740:1280];par[230-145:230]=ust;cv2.imwrite('/tmp/pen/dis.png',cv2.resize(par,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC))
z=6000.;q=[(-z*1.15,-z*.95,-z),(z*1.15,-z*.95,-z),(z*1.15,z*1.0,-z),(-z*1.15,z*1.0,-z)];o=nesne('dis',q,[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)],mat('d','/tmp/pen/dis.png'));o.rotation_euler=(0,0,math.radians(-9))
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.cycles.transparent_max_bounces=16;s.cycles.max_bounces=0;s.view_settings.view_transform='Standard';s.render.resolution_x,s.render.resolution_y=1288,724
c=bpy.data.cameras.new('c');c.angle=math.radians(78);co=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(co);s.camera=co
c.clip_end=1e5
for ad,(x,y,zz),(rx,ry) in(('orta',(0,0,0),(0,0)),('sag',(13,3,-4),(2,7)),('sol',(-14,-7,-8),(-4,-8))):
    co.location=(x,y,zz);co.rotation_euler=(math.radians(rx)*-1,math.radians(ry),0);s.render.filepath='/tmp/pen/r_%s.png'%ad;bpy.ops.render.render(write_still=True)
