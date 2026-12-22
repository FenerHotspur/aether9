# Earth Return modelleri (Blender bpy). Servis modulu: NASA 3D Resources "Apollo Soyuz.glb" (yalniz geometri).
import bpy,math,sys,os
from mathutils import Vector
O=sys.argv[1];NASA=sys.argv[2];pi=math.pi
def yeni(): bpy.ops.wm.read_factory_settings(use_empty=True)
def mesh(ad,V,F,UV,M,mats,UV1=None,smooth=True):
    me=bpy.data.meshes.new(ad);me.from_pydata(V,[],F)
    for m in mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    l=me.uv_layers.new(name='UV0')
    l1=me.uv_layers.new(name='UV1') if UV1 else None
    k=0
    for i,p in enumerate(me.polygons):
        p.material_index=M[i] if isinstance(M,list) else M;p.use_smooth=smooth
        for j in range(len(p.vertices)):
            l.data[k].uv=UV[i][j]
            if l1: l1.data[k].uv=UV1[i][j]
            k+=1
    o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);return o
def lathe(ad,prof,n,mats,mi=0,uvf=None,x0=(0,0,0),kapat=False):
    # prof: (r,z,v)
    V=[];F=[];U=[];M=[]
    for r,z,v in prof:
        for i in range(n): a=2*pi*i/n;V.append((x0[0]+r*math.cos(a),x0[1]+r*math.sin(a),x0[2]+z))
    for j in range(len(prof)-1):
        for i in range(n):
            i2=(i+1)%n;F.append((j*n+i,j*n+i2,(j+1)*n+i2,(j+1)*n+i))
            c=[(i/n,j),((i+1)/n,j),((i+1)/n,j+1),(i/n,j+1)]
            U.append([(uvf(a,prof[q],(i+.5)/n) if uvf else (a,prof[q][2])) for a,q in c]);M.append(mi[j] if isinstance(mi,list) else mi)
    return mesh(ad,V,F,U,M,mats)
def torus(ad,R,r,n,m,mats,z=0,lob=0,c=(0,0)):
    V=[];F=[];U=[]
    for i in range(n):
        a=2*pi*i/n;rr=r*(1-.16*(1 if lob else 0)*abs(math.cos(a*lob/2))**10 if lob else 1)
        for j in range(m):
            b=2*pi*j/m;V.append((c[0]+(R+rr*math.cos(b))*math.cos(a),c[1]+(R+rr*math.cos(b))*math.sin(a),z+rr*math.sin(b)))
    for i in range(n):
        for j in range(m):
            F.append((i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m));U.append([(i/n*8,j/m),((i+1)/n*8,j/m),((i+1)/n*8,(j+1)/m),(i/n*8,(j+1)/m)])
    return mesh(ad,V,F,U,0,mats)
def kutu(ad,c,s,mat,rz=0,ry=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=(0,ry,rz));o=bpy.context.object;o.scale=s;o.name=ad;o.data.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat));return o
def loft(ad,secs,n,mats,mi=0):
    # secs: (x, yarigen, yariyuk, zmerkez, us)
    V=[];F=[];U=[]
    for x,w,h,z,e in secs:
        for i in range(n):
            a=2*pi*i/n;c,s=math.cos(a),math.sin(a);V.append((x,w*math.copysign(abs(c)**e,c),z+h*math.copysign(abs(s)**e,s)))
    for j in range(len(secs)-1):
        for i in range(n):
            i2=(i+1)%n;F.append((j*n+i,(j+1)*n+i,(j+1)*n+i2,j*n+i2));U.append([(j/len(secs),i/n)]*4)
    F.append(tuple(range(n)));U.append([(0,0)]*n);F.append(tuple(reversed(range((len(secs)-1)*n,len(secs)*n))));U.append([(1,0)]*n)
    return mesh(ad,V,F,U,mi,mats)
def yaz(ad,obs=None):
    bpy.ops.object.select_all(action='DESELECT')
    ob=[o for o in bpy.context.scene.objects if o.type=='MESH']
    for o in ob:o.select_set(True)
    bpy.context.view_layer.objects.active=ob[0]
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    if len(ob)>1:bpy.ops.object.join()
    o=bpy.context.object;o.name=ad;o.data.name=ad
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
    if ad not in('SM_ER_Plazma','SM_ER_Parasut','SM_ER_Okyanus','SM_ED_Zemin'): bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.export_scene.fbx(filepath=O+'/'+ad+'.fbx',use_selection=True,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False)
    P=[v.co for v in o.data.vertices]
    print('%-18s ucgen %6d  kutu %s %s  %s'%(ad,sum(len(p.vertices)-2 for p in o.data.polygons),[round(min(p[i] for p in P),2) for i in range(3)],[round(max(p[i] for p in P),2) for i in range(3)],[m.name for m in o.data.materials]))
# ---- Komuta modulu
RB=1.956;H=2.95;RT=.42
def cm_uv(a,p,mid):
    seg=min(3,int(mid*4));t=(a*4-seg)*2-1
    if seg%2:t=-t
    r,z,v=p;k=max(0,min(1,z/H));y=700-570*k;hw=446-(446-128)*k
    sx=512+math.sin(t*pi/4)*hw*1.12
    return (sx/1024,1-y/1024)
yeni()
pr=[(RB*.985,-.06,0),(RB,.0,0),(RB,.05,0)]+[(RB+(RT-RB)*t,.05+(H-.05)*t,t) for t in [i/14 for i in range(1,15)]]+[(RT*.9,H+.05,1),(.34,H+.05,1),(.33,H+.25,1),(.0001,H+.25,1)]
lathe('g',pr,64,['CM_Exterior'],0,cm_uv)
for i in range(6): a=pi/6+i*pi/3;kutu('p%d'%i,(RB*.80*math.cos(a),RB*.80*math.sin(a),.62),(.16,.10,.10),'CM_Detail',rz=a,ry=.57)
yaz('SM_ER_Kapsul')
yeni();R=4.694;d=R-math.sqrt(R*R-(RB*.985)**2)
pr=[(max(.0001,RB*.985*t),-.06-d+R-math.sqrt(R*R-(RB*.985*t)**2),t) for t in [i/16 for i in range(17)]]
lathe('k',pr,64,['HeatShield'],0,lambda a,p,m:(.5+.5*p[2]*math.cos(a*2*pi),.5+.5*p[2]*math.sin(a*2*pi)));yaz('SM_ER_IsiKalkani')
# ---- Servis modulu (NASA geometrisi)
yeni();bpy.ops.import_scene.gltf(filepath=NASA)
o=[x for x in bpy.data.objects if x.type=='MESH'][0];bpy.context.view_layer.objects.active=o;o.select_set(True)
if o.parent: mw=o.matrix_world.copy();o.parent=None;o.matrix_world=mw
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
import bmesh
bm=bmesh.new();bm.from_mesh(o.data)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if sum(v.co.x for v in f.verts)/len(f.verts)>-3.42],context='FACES')
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005);bm.to_mesh(o.data);bm.free()
xs=[v.co.x for v in o.data.vertices];ys=[v.co.y for v in o.data.vertices];zs=[v.co.z for v in o.data.vertices]
import statistics
cy=0;cz=(max(zs)+min(zs))/2;cy=(max(ys)+min(ys))/2;x1=max(xs);k=.766
for v in o.data.vertices: x,y,z=v.co;v.co=((y-cy)*k,(z-cz)*k,(x-x1)*k-.50)
for i,m in enumerate(o.data.materials): print('  NASA mat',i,m.name,sum(1 for p in o.data.polygons if p.material_index==i))
md=o.modifiers.new('d','DECIMATE');t=sum(len(p.vertices)-2 for p in o.data.polygons);md.ratio=min(1,9000/t);bpy.ops.object.modifier_apply(modifier='d')
ad=[m.name for m in o.data.materials];yn=['SM_Body','SM_Panel','SM_Nozzle','SM_RCS'];hd={'blinn11SG':0,'blinn14SG':1,'blinn4SG':2,'blinn13SG':3,'apollohorns_blin':3,'apollohorns_bli1':3}
ix=[p.material_index for p in o.data.polygons];o.data.materials.clear()
for m in yn:o.data.materials.append(bpy.data.materials.new(m))
for p,i in zip(o.data.polygons,ix): p.material_index=hd.get(ad[i],0)
lathe('kapak',[(1.93,-.50,0),(1.2,-.46,1),(.0001,-.46,1)],48,['SM_Dark'])
yaz('SM_ER_ServisModulu')
# ---- Parasut: UV0=(u, s) ; s 0..1 kubbe, 1..2 aski ipi. Sekil malzemede hesaplanir. Mesh = tam acik hal (sinir kutusu icin)
yeni();N=72;S=14;V=[];F=[];U=[];U1=[];M=[]
def P(u,s,off=0):
    if s<=1: r=8.6*math.sin(s*pi/2);z=30+5.6*math.cos(s*pi/2)
    else: r=8.6*(2-s);z=30*(2-s)
    r+=off;return (r*math.cos(2*pi*u),r*math.sin(2*pi*u),z)
def q(c,m):
    b=len(V);V.extend(P(*x) for x in c);F.append((b,b+1,b+2,b+3));U.append([(x[0],1-x[1]) for x in c]);U1.append([(x[2] if len(x)>2 else 0,0) for x in c]);M.append(m)
sv=[.07+.93*j/S for j in range(S+1)]
for i in range(N):
    for j in range(S): q([(i/N,sv[j]),(i/N,sv[j+1]),((i+1)/N,sv[j+1]),((i+1)/N,sv[j])],0)
for g in range(24):
    u=g/24;ss=[1+.25*t for t in range(5)]
    for a,b in zip(ss,ss[1:]):
        q([(u-.0005,a),(u-.0005,b),(u+.0005,b),(u+.0005,a)],1);q([(u,a,-.02),(u,b,-.02),(u,b,.02),(u,a,.02)],1)
mesh('p',V,F,U,M,['Fabric','Suspension_Line'],U1);yaz('SM_ER_Parasut')
# ---- Yuzdurme yakasi, toplar, sal
yeni();torus('y',2.02,.37,144,14,['Collar'],.12,12);yaz('SM_ER_Yaka')
yeni()
for i in range(3):
    a=2*pi*i/3+.5;bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=16,radius=.56,location=(.62*math.cos(a),.62*math.sin(a),3.45));bpy.context.object.data.materials.append(bpy.data.materials.get('Ball') or bpy.data.materials.new('Ball'));bpy.ops.object.shade_smooth()
yaz('SM_ER_Toplar')
yeni();o=torus('s',1.25,.27,48,12,['Collar'],.15);o.scale=(1.35,.85,1);bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=1.1,depth=.06,location=(0,0,.05));o=bpy.context.object;o.scale=(1.4,.85,1);o.data.materials.append(bpy.data.materials.new('Raft_Floor'));yaz('SM_ER_Sal')
# ---- YER TUTUCU helikopter (donem tipi orta sinif deniz kurtarma; ileri +X)
yeni();mt=['Heli_Body','Heli_Glass','Heli_Rotor','Heli_Dark']
loft('g',[(6.6,.15,.2,-.35,.9),(6.3,.75,.62,-.25,.85),(5.6,1.05,1.0,-.1,.8),(4.6,1.1,1.25,.1,.72),(2,1.1,1.3,.12,.68),(-2.5,1.1,1.28,.14,.7),(-4.2,.9,.95,.42,.8),(-6,.55,.58,.75,.9),(-9.2,.28,.36,1.05,1),(-10.2,.2,.3,1.2,1)],28,mt)
loft('hull',[(5.6,.3,.2,-1.1,1),(4,.8,.4,-1.2,1),(-2,.85,.4,-1.2,1),(-4,.2,.2,-.8,1)],20,mt)
loft('motor',[(3.4,.45,.3,1.55,.9),(3,.8,.5,1.6,.85),(0,.85,.55,1.65,.8),(-2.2,.4,.3,1.45,1)],20,mt)
loft('cam',[(6.28,.70,.30,.18,.8),(5.9,.93,.42,.38,.75),(5.2,1.07,.50,.55,.7),(4.7,1.09,.46,.62,.7)],24,mt,1)
for s in(-1,1):
    for i in range(4): kutu('w',(2.6-i*1.35,s*1.095,.45),(.5,.03,.5),'Heli_Glass')
    loft('sp%d'%s,[(1.9,.1,.1,-.9,1),(1.4,.32,.34,-.9,1),(-.4,.32,.34,-.9,1),(-1.1,.1,.1,-.9,1)],14,mt).location=(0,s*1.75,0)
    kutu('k',(.6,s*1.35,-.7),(.5,.7,.1),'Heli_Body');kutu('eg',(1.5,s*.95,1.6),(.7,.35,.3),'Heli_Dark')
    bpy.ops.mesh.primitive_cylinder_add(vertices=18,radius=.33,depth=.22,location=(.9,s*1.75,-1.32),rotation=(pi/2,0,0));bpy.context.object.data.materials.append(bpy.data.materials['Heli_Dark'])
kutu('kapi',(.2,1.11,.0),(1.5,.03,1.6),'Heli_Dark')
kutu('fin',(-10.3,0,2.1),(1.0,.16,2.3),'Heli_Body',ry=-.45);kutu('stab',(-10.7,-.75,2.95),(.7,1.5,.1),'Heli_Body')
bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.2,depth=1.0,location=(.6,0,2.45));bpy.context.object.data.materials.append(bpy.data.materials['Heli_Dark'])
for i in range(5): a=2*pi*i/5;kutu('tr',(-10.85+.8*math.cos(a),.38,2.7+.8*math.sin(a)),(1.5,.03,.17),'Heli_Rotor',ry=-a)
yaz('SM_ER_Helikopter')
yeni()
for i in range(5): a=2*pi*i/5;kutu('r',(4.8*math.cos(a),4.8*math.sin(a),0),(9.0,.46,.05),'Heli_Rotor',rz=a)
bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.45,depth=.3,location=(0,0,0));bpy.context.object.data.materials.append(bpy.data.materials.new('Heli_Dark'));yaz('SM_ER_Rotor')
# ---- YER TUTUCU ucak gemisi (uzak siluet, 270 m)
yeni()
loft('h',[(135,1,6,8,1),(110,9,9,7,.8),(60,15,10,6,.6),(-110,15.5,10,6,.5),(-134,13,8,8,.5)],20,['Ship_Hull'])
kutu('gd',(-2,-3,17.4),(264,44,1.6),'Ship_Deck');kutu('ad',(10,-21,30),(38,9,24),'Ship_Hull');kutu('a2',(14,-21,45),(22,8,8),'Ship_Hull');kutu('baca',(0,-21,50),(12,7,12),'Ship_Hull');kutu('dir',(12,-21,62),(1.6,1.6,28),'Ship_Hull');kutu('ant',(12,-21,66),(1,12,3.5),'Ship_Hull')
for i in range(5): kutu('uc%d'%i,(-60-i*14,-14,20),(11,8,3.2),'Ship_Deck',rz=.3)
yaz('SM_ER_Gemi')
# ---- Plazma kabugu: UV (u, s)
yeni();pr=[]
for i in range(29):
    s=i/28
    if s<.36: t=s/.36;r=2.62*math.sin(t*pi/2);z=-.98+.95*(1-math.cos(t*pi/2))
    else: t=(s-.36)/.64;r=2.62+.9*t-1.9*t*t;z=-.03+11.5*t
    pr.append((max(r,.0001),z,s))
lathe('pl',pr,56,['Plasma']);yaz('SM_ER_Plazma')
# ---- Okyanus: radyal izgara, 6 km
yeni();rs=[0.01]+[1.2*1.150**i for i in range(62)];rs=[r for r in rs if r<6000]+[6000]
lathe('o',[(r,0,0) for r in rs],96,['Ocean'],0,lambda a,p,m:(.5+p[0]*math.cos(a*2*pi)/12000,.5+p[0]*math.sin(a*2*pi)/12000)).data.flip_normals();yaz('SM_ER_Okyanus')
