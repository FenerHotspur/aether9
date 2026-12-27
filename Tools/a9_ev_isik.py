# EVİN DIŞ IŞIĞI: gökten gelen ve yerden seken ışığın payı, Cycles ile (güneş hariç; onu oyun verir) -> Paket/Ev/SM_EV_{Ev,Ahir}.fbx (ikinci UV) + T_EV_{Ev,Ahir}_Isik.png.   python3 Tools/a9_ev_isik.py Ev|Ahir ya da <kasaba binası> kb
# a9_ev_ev.py'den sonra çalışır. R gök payı, G yerden seken pay.
import bpy,sys,numpy as np,cv2,time
AD=sys.argv[1];KB=len(sys.argv)>2;ON='KB' if KB else 'EV';K='/home/claude/aether9/Kaynak_Varliklar/Paket/%s/'%('Kasaba' if KB else 'Ev');N=1536 if AD=='Ev' else 2048 if AD in('Park','FcEv') else 512 if AD in('FcLevha','FcKapi') else 1024;t0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def al(n):
    b=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=K+n+'.fbx');return [o for o in bpy.data.objects if o not in b and o.type=='MESH'][0]
o=al('SM_%s_'%ON+AD);me=o.data
while len(me.uv_layers)>1: me.uv_layers.remove(me.uv_layers[-1])
u=me.uv_layers.new(name='UV1');me.uv_layers.active=u;bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.05)
bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0012,area_weight=0.,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
im=bpy.data.images.new('I',N,N,float_buffer=True)
def malz(ad,c,hedef=False):
    m=bpy.data.materials.new(ad);m.use_nodes=True;t=m.node_tree;t.nodes.clear();d=t.nodes.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(*c,1);k=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(d.outputs[0],k.inputs[0])
    if hedef: g=t.nodes.new('ShaderNodeTexImage');g.image=im;t.nodes.active=g
    return m
yed=[s.material for s in o.material_slots];m=malz('b',(.55,.55,.55),True)
for s in o.material_slots: s.material=m
print('yon',o.matrix_world.to_scale()[0]);S=1;bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,-.04 if AD[:4]=='Park' else -.155 if AD in('FcEv','FcLevha','FcKapi') else -.45 if AD=='FcYol' else 0));y=bpy.context.object;y.data.materials.append(malz('y',(.30,.30,.30)))
if AD[:4]=='Park':                                                          # ağaçlar da sahnededir: taç gölgesi yola, banka ve çime iner
    import re,math;tx=open('/home/claude/aether9/Source/Aether9/Private/Expedition/A9ExpeditionTown.cpp',encoding='utf-8').read();tx=tx[tx.index('const FParkGreen Green[]'):];tx=tx[:tx.index('};')];ti=bpy.data.images.load(K+'T_KB_Bitki.png');mb=bpy.data.materials.new('yap');mb.use_nodes=True;t=mb.node_tree;t.nodes.clear()
    f1=t.nodes.new('ShaderNodeBsdfDiffuse');f1.inputs[0].default_value=(.10,.16,.05,1);f2=t.nodes.new('ShaderNodeBsdfTransparent');mx=t.nodes.new('ShaderNodeMixShader');ix=t.nodes.new('ShaderNodeTexImage');ix.image=ti;ux=t.nodes.new('ShaderNodeUVMap');ux.uv_map='UV0';t.links.new(ux.outputs[0],ix.inputs[0]);gt=t.nodes.new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=.27;t.links.new(ix.outputs[1],gt.inputs[0]);t.links.new(gt.outputs[0],mx.inputs[0]);t.links.new(f2.outputs[0],mx.inputs[1]);t.links.new(f1.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],t.nodes.new('ShaderNodeOutputMaterial').inputs[0]);sc.cycles.transparent_max_bounces=12
    for ad_,yer_ in re.findall(r'TEXT\("(SM_KB_\w+)"\)[^{]*\{((?:[^{}]|\{[^{}]*\})*)\}',tx):
        for x_,y_,a_,b_ in re.findall(r'\{\s*([-\d.]+),\s*([-\d.]+),\s*([-\d.]+),\s*([-\d.]+)\s*\}',yer_):
            g_=al(ad_);g_.location=(float(x_),float(y_),0);g_.rotation_euler[2]+=math.radians(float(a_));g_.scale=[v*float(b_) for v in g_.scale]
            for q_ in g_.material_slots: q_.material=mb
            print(ad_,x_,y_)
    if AD=='ParkCim': g_=al('SM_KB_Park')
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];sc.render.engine='CYCLES';sc.cycles.max_bounces=2;sc.cycles.use_denoising=False;sc.render.bake.margin=6
def pis(ns): 
    sc.cycles.samples=ns;[x.select_set(x is o) for x in bpy.data.objects];bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},use_clear=True);a=np.empty(N*N*4,'f');im.pixels.foreach_get(a);return a.reshape(N,N,4)[::-1,:,0].copy()
bg.inputs[0].default_value=(1,1,1,1);gok=pis(28)                                # gök ve ondan seken
y.data.materials.clear();y.data.materials.append(malz('y2',(0,0,0)));e=y.data.materials[0].node_tree;em=e.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(1,1,1,1);e.links.new(em.outputs[0],[n for n in e.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]);bg.inputs[0].default_value=(0,0,0,1);yer=pis(20)      # yalnız aydınlık yer
kir=np.zeros((N,N),'f')
if AD[:2]=='Fc':                                                              # eskitme: köşe kiri, su izi, sıçrama, yosun -> mavi kanal (Tools/a9_fc_pisir.py'nin kir malzemesi)
    import math;k_=open('/home/claude/aether9/Tools/a9_fc_pisir.py',encoding='utf-8').read();mal=lambda ad:(lambda m:(setattr(m,'use_nodes',True),m.node_tree.nodes.clear(),(m,m.node_tree,m.node_tree.nodes.new('ShaderNodeOutputMaterial')))[-1])(bpy.data.materials.new(ad));exec(k_[k_.index('def kirmal('):k_.index('for f,o in O.items():\n    m,(e,si')])
    km,(e_,si_,ln_)=kirmal('kir',im,AD=='FcYol')
    for s_ in o.material_slots: s_.material=km
    def em(ns): sc.cycles.samples=ns;[x.select_set(x is o) for x in bpy.data.objects];bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type='EMIT',use_clear=True);a=np.empty(N*N*4,'f');im.pixels.foreach_get(a);return a.reshape(N,N,4)[::-1].copy()
    a_=em(16);[km.node_tree.links.remove(x) for x in list(e_.inputs[0].links)];ln_(si_,e_.inputs[0]);b_=em(8)[...,0]
    kir=(1-(1-.75*a_[...,0])*(1-.55*a_[...,2])*(1-.60*b_)).clip(0,1);kir=cv2.medianBlur(kir.astype('f'),3);print('kir',kir.mean())
f=lambda a:cv2.bilateralFilter(cv2.medianBlur(a.astype('f'),3),7,.10,2.5)
print('gok',gok.min(),gok.mean(),gok.max(),'yer',yer.max());cv2.imwrite(K+'T_%s_%s_Isik.png'%(ON,AD),(np.dstack([kir,f(yer).clip(0,1)**.5,f(gok).clip(0,1)**.5])*255).astype('uint8'))
for s,x in zip(o.material_slots,yed): s.material=x
bpy.data.objects.remove(y);me.uv_layers.active=me.uv_layers[0];me.uv_layers[0].active_render=True;[x.select_set(x is o) for x in bpy.data.objects]
[setattr(x,'name',ON+'_'+AD) for x in yed];o.matrix_world.identity();o.scale=(1,1,1);o.rotation_euler=(0,0,0)      # köşeler zaten cm: a9_ev_ev.py ile aynı çıkış
bpy.ops.export_scene.fbx(filepath=K+'SM_%s_%s.fbx'%(ON,AD),use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('bitti %.0f sn, köşe %d'%(time.time()-t0,len(me.vertices)),o.dimensions[:])
