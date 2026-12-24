# Ay mağarası "The Hollow Sea": çökmüş bir lav tüneli. İşaretli uzaklık alanı -> yürüyen küpler -> sadeleştirme -> pişmiş güneş sekmesi (köşe rengi).
# +X tünelin içi, Z yukarı, metre. Tepedeki açıklık (0,0), tavan 9 m kalın. python3 Tools/a9_mg_mesh.py [onizle]
# Köşe rengi: R ilk vuruş (güneş), G iki sekme, B köşe karanlığı. Güneş yönü sabittir (SUN).
import sys,os,math,numpy as np,bpy
from skimage import measure
from scipy.ndimage import gaussian_filter,map_coordinates,zoom
from mathutils import Vector
from mathutils.bvhtree import BVHTree
CIK='Kaynak_Varliklar/Magara/Modeller';os.makedirs(CIK,exist_ok=True);R=np.random.default_rng(1609);H=.40
X0,X1,Y0,Y1,Z0,Z1=-16.,82.,-17.,17.,-5.,17.5
nx,ny,nz=[int((b-a)/H)+1 for a,b in((X0,X1),(Y0,Y1),(Z0,Z1))];x,y,z=np.meshgrid(np.linspace(X0,X1,nx),np.linspace(Y0,Y1,ny),np.linspace(Z0,Z1,nz),indexing='ij')
def gur(boy,seed,an=(1,1,1)):                                    # dalga boyu metre
    r=np.random.default_rng(seed);s=[max(3,int((b-a)/(boy*q))+3) for (a,b),q in zip(((X0,X1),(Y0,Y1),(Z0,Z1)),an)];g=r.standard_normal(s);f=zoom(g,[n/m for n,m in zip((nx,ny,nz),s)],order=3)[:nx,:ny,:nz];return f/f.std()
eks=lambda x:(2.6*np.sin(x/19.+.3)-.8, .0)
ox=2.6*np.sin(x/19.+.3)-2.6*math.sin(.3)
g1,g2,g3=gur(9.,1,(1.6,1,1)),gur(3.4,2),gur(1.3,3)
gen=8.2+1.3*np.sin(x/13.)+.5*np.sin(x/5.1)-3.6*np.clip((x-58)/20,0,1)**1.4-2.4*np.clip((-x-6)/8,0,1);yuk=(6.4+.9*np.sin(x/9.+1.))*(1-.62*np.clip((x-60)/18,0,1))
# tünel: basık elips, tabanı akıntı düzü
e=np.sqrt(((y-ox)/gen)**2+((z-1.2)/yuk)**2);d=(e-1)*np.minimum(gen,yuk)
d=np.maximum(d,np.abs(x-33.)-43.)
taban=-.55*z+0                                                   # z<0 taban altı katıdır
zem=.35*g1+.10*g2+.35*np.exp(-((np.abs(y-ox)-gen*.80)/1.3)**2)*2.2   # kıyıda akıntı seti (lav kenarı)
yig=5.2*np.exp(-((x+.5)**2+(y*.95)**2)/46.)*(1+.16*g2)                # açıklığın altındaki çökme yığını
son=4.5*np.clip((x-66)/10,0,1)**1.5
d=np.maximum(d,(zem+yig+son)-z)
# kuyu
r=np.sqrt(x**2+y**2);d=np.minimum(d,np.where(z>4.,r-(5.3+.35*g1+.05*np.maximum(z-10,0)),9.))
d=np.where(z>4,np.minimum(d,r-(5.3+.35*g1+.10*np.maximum(z-10,0)**1.2)),d)
d+=.55*g2*np.clip((z-.4)/2,.12,1)+.20*g3*np.clip((z-.2)/2,.2,1)+.38*np.abs(np.sin(z*2.1+g1*.7))**3*np.clip((z-1)/2,0,1)*.9   # duvarda akma basamakları
# kayalar: yığında ve tünel boyunca
def kaya(cx,cy,cz,s):
    global d
    A=R.normal(size=(3,3));q,_=np.linalg.qr(A);i=[slice(max(0,int((c-o-s*1.8)/H)),max(1,int((c-o+s*1.8)/H)+2)) for c,o in((cx,X0),(cy,Y0),(cz,Z0))]
    p=np.stack([x[tuple(i)]-cx,y[tuple(i)]-cy,z[tuple(i)]-cz],-1)@q;b=np.abs(p)/np.array([1.,.75,.6])/s;k=((b**4).sum(-1)**.25-1)*s*.6+.08*g3[tuple(i)];d[tuple(i)]=np.maximum(d[tuple(i)],-k)
YZ=lambda a,b:float((.35*map_coordinates(g1,[[(a-X0)/H],[(b-Y0)/H],[(0-Z0)/H]],order=1)[0])+5.2*math.exp(-((a+.5)**2+b*b*.9)/46.))
for _ in range(34): a=R.uniform(0,2*math.pi);q=R.uniform(.5,8.);s=R.uniform(.45,1.55);cx,cy=q*math.cos(a),q*math.sin(a);kaya(cx,cy,YZ(cx,cy)+s*.15,s)
for _ in range(30):
    cx=R.uniform(9,72);yan=R.choice([-1,1]);c0=2.6*math.sin(cx/19.+.3)-2.6*math.sin(.3);cy=c0+yan*R.uniform(3.6,6.6);s=R.uniform(.3,1.1);kaya(cx,cy,YZ(cx,cy)+s*.1,s)
d[0],d[-1],d[:,0],d[:,-1],d[:,:,0]=9,9,9,9,9
v,f,_,_=measure.marching_cubes(d,0.);v=v*H+np.array([X0,Y0,Z0]);print('ham',len(v),len(f))
bpy.ops.wm.read_factory_settings(use_empty=True)
me=bpy.data.meshes.new('SM_MG_Magara');me.from_pydata(v.tolist(),[],f.tolist());o=bpy.data.objects.new('SM_MG_Magara',me);bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
import bmesh
b=bmesh.new();b.from_mesh(me);b.verts.ensure_lookup_table();gor=set();B=[]                                   # en büyük parça kalır
for s in b.verts:
    if s in gor: continue
    L=[s];gor.add(s);P=[s]
    while L:
        q=L.pop()
        for e_ in q.link_edges:
            w=e_.other_vert(q)
            if w not in gor: gor.add(w);L.append(w);P.append(w)
    B.append(P)
B.sort(key=len);[bmesh.ops.delete(b,geom=P,context='VERTS') for P in B[:-1]]
bmesh.ops.delete(b,geom=[q for q in b.verts if q.co.z>Z1-1.2],context='VERTS')                             # kuyunun ağzı açık
# normaller boşluğa bakar
b.normal_update();tst=min(b.faces,key=lambda t:(t.calc_center_median()-Vector((30,0,0))).length)
if tst.normal.z<0: bmesh.ops.reverse_faces(b,faces=b.faces)
b.to_mesh(me);b.free();m=o.modifiers.new('d','DECIMATE');m.ratio=46000/len(me.polygons);bpy.ops.object.modifier_apply(modifier='d');print('son',len(me.vertices),len(me.polygons))
for p in me.polygons: p.use_smooth=True
me.set_sharp_from_angle(angle=.9)
# ---- ışık
V=np.array([q.co for q in me.vertices]);N=np.array([q.normal for q in me.vertices]);T=[tuple(p.vertices) for p in me.polygons];bv=BVHTree.FromPolygons([tuple(q) for q in V],T);TA=np.array(T)
SUN=Vector((-.40,.13,1.)).normalized();n=len(V);dr=np.zeros(n)
for i in range(n):
    c=max(0.,float(N[i]@np.array(SUN)))
    if c>0 and bv.ray_cast(Vector(V[i]+N[i]*.08),SUN)[0] is None: dr[i]=c
K=72;W=R.normal(size=(K,3));W/=np.linalg.norm(W,axis=1)[:,None];hit=np.full((n,K),-1,np.int32);ao=np.zeros(n)
for i in range(n):
    p=Vector(V[i]+N[i]*.08)
    for k in range(K):
        w=W[k]+N[i]*1.001;w=w/np.linalg.norm(w);h=bv.ray_cast(p,Vector(w))
        if h[0] is None: ao[i]+=1
        else: hit[i,k]=TA[h[2]][0];ao[i]+=min(1.,h[3]/5.)
ao/=K;AL=.13;g=np.zeros(n);G=np.zeros(n)
E=np.array([[]]);kom=[set() for _ in range(n)]
for t in T:
    for a in t: kom[a]|=set(t)
yum=lambda q,k=2:q if k==0 else yum(np.array([q[list(s)].mean() if s else q[i] for i,s in enumerate(kom)]),k-1)
src=dr.copy()
for _ in range(4): g=np.where(hit>=0,src[np.maximum(hit,0)],0.).mean(1)*AL;g=yum(g);G+=g;src=g
print('dogrudan',dr.max(),'sekme',G.max(),np.percentile(G,[10,50,90]))
np.save('/tmp/mg.npy',np.c_[V,dr,G,ao])
ca=me.color_attributes.new('Isik','FLOAT_COLOR','POINT');GK=np.clip((G/.02)**.35/2.2,0,1)                       # açılım: G = (g*2.2)^(1/.35)*.02
for i in range(n): ca.data[i].color=(float(min(dr[i],1)),float(GK[i]),float(ao[i]),1.)
me.materials.append(bpy.data.materials.new('MG_Kaya'));uv=me.uv_layers.new(name='UV0')
for l in me.loops: q=me.vertices[l.vertex_index].co;uv.data[l.index].uv=(q.x/8,q.y/8)
bpy.ops.export_scene.fbx(filepath=CIK+'/SM_MG_Magara.fbx',use_selection=True,mesh_smooth_type='FACE',bake_anim=False,colors_type='LINEAR')
for a in range(-6,72,6): h=bv.ray_cast(Vector((a,2.6*math.sin(a/19.+.3)-2.6*math.sin(.3),2.6 if a>9 else 7.5)),Vector((0,0,-1)));print('zemin',a,None if h[0] is None else round(h[0].z,1))
if 'onizle' in sys.argv:
    S=bpy.context.scene;m=me.materials[0];m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='Isik';s=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(a.outputs[0],s.inputs[0]);mm=[]
    p1=nt.nodes.new('ShaderNodeMath');p1.operation='MULTIPLY';p1.inputs[1].default_value=2.2;nt.links.new(s.outputs[1],p1.inputs[0]);p2=nt.nodes.new('ShaderNodeMath');p2.operation='POWER';p2.inputs[1].default_value=1/.35;nt.links.new(p1.outputs[0],p2.inputs[0]);p3=nt.nodes.new('ShaderNodeMath');p3.operation='MULTIPLY_ADD';p3.inputs[1].default_value=.02*60;nt.links.new(p2.outputs[0],p3.inputs[0]);p4=nt.nodes.new('ShaderNodeMath');p4.operation='MULTIPLY';p4.inputs[1].default_value=1.6;nt.links.new(s.outputs[0],p4.inputs[0]);nt.links.new(p4.outputs[0],p3.inputs[2])
    em=nt.nodes.new('ShaderNodeEmission');u=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(p3.outputs[0],em.inputs[1]);nt.links.new(em.outputs[0],u.inputs[0]);S.render.engine='CYCLES';S.cycles.samples=6;S.render.resolution_x=900;S.render.resolution_y=506;c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;c.lens=20
    for i,(p,t) in enumerate((((26,1.,2.4),(0,0,5)),((12,1,3.),(60,-1,1)),((9,-3,2),(0,0,9)),((52,-3,2),(20,0,3)))):
        co.location=p;co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();S.render.filepath='/tmp/mg%d.png'%i;bpy.ops.render.render(write_still=True)
