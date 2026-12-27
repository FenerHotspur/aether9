# FLORIDA BİNALARININ DIŞ IŞIĞI: gök payı, yerden seken pay, kir ve gece lambalarının payı (güneşi oyun verir) -> aynı fbx (UV1) + T_FL_<ad>_Isik.png (R gök, G yer, B kir, A lamba; karekök, lamba 1/4)
#   python3 Tools/a9_fl_isik.py Lokanta LnEv 2048       lambalar: Florida/<yer>/lamba.json [[x,y,z,guc], ...] aşağı bakan 24 cm'lik gömme lambalar; [x,y,z,guc,"nokta"] her yöne
import bpy,sys,json,math,time,numpy as np,cv2
from mathutils import Vector
R='/home/claude/aether9/';YER,AD,N=sys.argv[1],sys.argv[2],int(sys.argv[3]);K=R+'Kaynak_Varliklar/Florida/%s/'%YER;t0=time.time();YOL=AD.endswith('Yol')
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.max_bounces=3;sc.cycles.use_denoising=False;sc.render.bake.margin=0
def al(n): b=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=K+'SM_FL_%s.fbx'%n);return [o for o in bpy.data.objects if o not in b and o.type=='MESH'][0]
o=al(AD);me=o.data
while len(me.uv_layers)>1: me.uv_layers.remove(me.uv_layers[-1])
u=me.uv_layers.new(name='UV1');me.uv_layers.active=me.uv_layers['UV1'];bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.05);bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=0.,area_weight=0.,correct_aspect=False,scale_to_bounds=False);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(rotate=True,rotate_method='CARDINAL',scale=True,margin_method='FRACTION',margin=.0014,shape_method='AABB');bpy.ops.object.mode_set(mode='OBJECT')
im=bpy.data.images.new('I',N,N,float_buffer=True);im.colorspace_settings.name='Non-Color'
def malz(ad,c,hedef=False,yay=0.):
    m=bpy.data.materials.new(ad);m.use_nodes=True;t=m.node_tree;t.nodes.clear();d=t.nodes.new('ShaderNodeEmission' if yay else 'ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(*c,1);k=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(d.outputs[0],k.inputs[0])
    if yay: d.inputs[1].default_value=yay
    if hedef: g=t.nodes.new('ShaderNodeTexImage');g.image=im;t.nodes.active=g
    return m
yed=[s.material for s in o.material_slots];m=malz('b',(.55,.55,.52),True);[setattr(s,'material',m) for s in o.material_slots]
KOM=json.load(open(K+'komsu.json')).get(AD,[]) if __import__('os').path.exists(K+'komsu.json') else [];g=malz('k',(.45,.44,.42))
for n in KOM: q=al(n);[setattr(s,'material',g) for s in q.material_slots]
bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,-.16 if not YOL else -.30));y=bpy.context.object;y.data.materials.append(malz('y',(.26,.25,.20)))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];NB=[None]
def bak(ns,tip='DIFFUSE',**k):
    sc.cycles.samples=ns;[x.select_set(x is o) for x in bpy.data.objects];bpy.context.view_layer.objects.active=o;me.uv_layers.active=me.uv_layers['UV1'];bpy.ops.object.bake(type=tip,use_clear=True,**k);a=np.empty(N*N*4,'f');im.pixels.foreach_get(a);return a.reshape(N,N,4)[::-1].copy()
PF=dict(pass_filter={'DIRECT','INDIRECT'})
bg.inputs[0].default_value=(1,1,1,1);gok=bak(48,**PF)[...,0]
bg.inputs[0].default_value=(0,0,0,1);y.data.materials[0]=malz('y2',(1,1,1),yay=1.);yer=bak(32,**PF)[...,0];y.data.materials[0]=malz('y3',(.26,.25,.20))
L=[];[L.append(l) for l in(json.load(open(K+'lamba.json')) if __import__('os').path.exists(K+'lamba.json') else [])]
for x,yy,z,gc,*tp in L:
    l=bpy.data.lights.new('l','POINT' if tp else 'AREA');l.energy=gc
    if tp: l.shadow_soft_size=.25
    else: l.shape='DISK';l.size=.24
    q=bpy.data.objects.new('l',l);q.location=(x,yy,z);sc.collection.objects.link(q)
lam=bak(48,**PF)[...,0] if L else np.zeros((N,N),'f')
# kir: köşe birikmesi, su izi, sıçrama (Tools/a9_fc_pisir.py)
k_=open(R+'Tools/a9_fc_pisir.py',encoding='utf-8').read();mal=lambda ad:(lambda m:(setattr(m,'use_nodes',True),m.node_tree.nodes.clear(),(m,m.node_tree,m.node_tree.nodes.new('ShaderNodeOutputMaterial')))[-1])(bpy.data.materials.new(ad));exec(k_[k_.index('def kirmal('):k_.index('for f,o in O.items():\n    m,(e,si')])
km,(e_,si_,ln_)=kirmal('kir',im,YOL);[setattr(s,'material',km) for s in o.material_slots];a_=bak(16,'EMIT');[km.node_tree.links.remove(x) for x in list(e_.inputs[0].links)];ln_(si_,e_.inputs[0]);b_=bak(8,'EMIT')[...,0]
kir=(1-(1-.75*a_[...,0])*(1-.55*a_[...,2])*(1-.60*b_)).clip(0,1)
# adalar: her yüzün kendi dokucuklarında süz, kenar dışına taşır
A=np.zeros((N,N),np.int32);P=list(range(len(me.polygons)));E={}
def bul(i):
    while P[i]!=i: P[i]=P[P[i]];i=P[i]
    return i
T=[]
for p in me.polygons:
    q=np.array([me.uv_layers['UV1'].data[l].uv[:] for l in p.loop_indices])*N;q[:,1]=N-q[:,1];T.append(q)
    for i in range(len(q)): k=tuple(sorted((tuple(np.round(q[i],1)),tuple(np.round(q[(i+1)%len(q)],1)))));j=E.setdefault(k,p.index);P[bul(p.index)]=bul(j)
for i,q in enumerate(T): cv2.fillPoly(A,[np.round((q-.5)*16).astype(np.int32)],bul(i)+1,shift=4)
def suz(a,s=2):
    m_=np.zeros_like(a);t=np.zeros_like(a)
    for yk in range(-s,s+1):
        for xk in range(-s,s+1): e=(np.roll(A,(yk,xk),(0,1))==A)*np.float32(math.exp(-(xk*xk+yk*yk)/(s*1.5)));m_+=e*np.roll(a,(yk,xk),(0,1));t+=e
    a=m_/np.maximum(t,1e-6);z=A==0
    for _ in range(5): b=cv2.blur(np.where(z,0,a),(3,3));c=cv2.blur((~z).astype('f'),(3,3));h=z&(c>0);a=np.where(h,b/np.maximum(c,1e-6),a);z=z&~h
    return a
G,Ye,La,Ki=suz(gok),suz(yer),suz(lam),suz(kir,1);print('gok %.2f yer %.2f lamba %.2f..%.2f kir %.2f dolu %.2f'%(G.mean(),Ye.mean(),La.mean(),La.max(),Ki.mean(),(A>0).mean()))
cv2.imwrite(K+'T_FL_%s_Isik.png'%AD,(np.dstack([Ki.clip(0,1),Ye.clip(0,1)**.5,G.clip(0,1)**.5,(La/4).clip(0,1)**.5])*255+.5).astype('uint8'))
for s,x in zip(o.material_slots,yed): s.material=x
me.uv_layers.active=me.uv_layers[0];me.uv_layers[0].active_render=True;[x.select_set(x is o) for x in bpy.data.objects];[setattr(x,'name','FL_'+AD) for x in yed];o.matrix_world.identity();o.scale=(1,1,1);o.rotation_euler=(0,0,0)
bpy.ops.export_scene.fbx(filepath=K+'SM_FL_%s.fbx'%AD,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('bitti %.0f sn'%(time.time()-t0),o.dimensions[:])
