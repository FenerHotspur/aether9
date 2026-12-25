# Martı (kanat ucu uv.x=1; çırpma malzemede) ve tünel ağzındaki uçuşan toz (her tane tek noktada toplanmış dörtgen, malzeme kameraya açar) -> Paket/Dis/SM_DV_{Marti,Toz}.fbx
import bpy,numpy as np
K='/home/claude/aether9/Kaynak_Varliklar/Paket/Dis/';rg=np.random.default_rng(6)
def yaz(ad,V,F,U,m,U1=None):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(map(float,v)) for v in V],[],F);me.materials.append(bpy.data.materials.new(m))
    for n,u in(('UV0',U),('UV1',U1)):
        if u is not None: l=me.uv_layers.new(name=n);l.data.foreach_set('uv',np.float32([u[i] for f in F for i in f]).ravel())
    o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,len(F))
V=[];F=[];U=[]
def e(p,u): V.append(p);U.append(u);return len(V)-1
# gövde: iki düzlem kesit; +x baş. uv.x kanat payı, uv.y renk: 0 beyaz, .5 gri, 1 siyah uç, .75 gaga
g=[(-30,0,1,.0),(-18,3.2,2,0),(0,6.5,0,0),(14,5.5,1,0),(22,3.6,3,0),(27,1.2,2.5,.75),(31,.2,2,.75)]
for ek in(0,1):
    for (x0,r0,z0,c0),(x1,r1,z1,c1) in zip(g,g[1:]):
        w=lambda x,r,z,s:(x,s*r,z) if ek==0 else (x,0,z+s*r);a=[e(w(x0,r0,z0,-1),(0,c0)),e(w(x1,r1,z1,-1),(0,c1)),e(w(x1,r1,z1,1),(0,c1)),e(w(x0,r0,z0,1),(0,c0))];F.append(tuple(a))
a=[e((-28,-2,1),(0,0)),e((-28,2,1),(0,0)),e((-44,7,1),(0,0)),e((-44,-7,1),(0,0))];F.append(tuple(a))
for s in(-1,1):
    kn=[(3,12,-8,0.,.5),(20,14,-6,.30,.5),(38,9,-9,.58,.5),(54,0,-12,.82,.5),(66,-12,-16,1.,1.)]
    for (y0,xf0,xb0,u0,c0),(y1,xf1,xb1,u1,c1) in zip(kn,kn[1:]): F.append((e((xb0,s*y0,3),(u0,c0)),e((xf0,s*y0,3),(u0,c0)),e((xf1,s*y1,3),(u1,c1)),e((xb1,s*y1,3),(u1,c1))))
yaz('SM_DV_Marti',V,F,U,'DV_Marti')
V=[];F=[];U=[];U1=[]
for i in range(320):                                                     # UE ekseni aynalanır; tünel ekseni, cm
    c=(rg.uniform(-1500,150),rg.uniform(-420,400),rg.uniform(20,430));b=len(V);r=rg.random(2)
    for q in((0,0),(1,0),(1,1),(0,1)): V.append((c[0]+q[0]*.02,c[1]+q[1]*.02,c[2]));U.append(q);U1.append(tuple(r))
    F.append((b,b+1,b+2,b+3))
yaz('SM_DV_Toz',V,F,U,'DV_Toz',U1)
