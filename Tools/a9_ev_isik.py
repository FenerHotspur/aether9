# EVİN DIŞ IŞIĞI: gökten gelen ve yerden seken ışığın payı, Cycles ile (güneş hariç; onu oyun verir) -> Paket/Ev/SM_EV_{Ev,Ahir}.fbx (ikinci UV) + T_EV_{Ev,Ahir}_Isik.png.   python3 Tools/a9_ev_isik.py Ev|Ahir ya da <kasaba binası> kb
# a9_ev_ev.py'den sonra çalışır. R gök payı, G yerden seken pay.
import bpy,sys,numpy as np,cv2,time
AD=sys.argv[1];KB=len(sys.argv)>2;ON='KB' if KB else 'EV';K='/home/claude/aether9/Kaynak_Varliklar/Paket/%s/'%('Kasaba' if KB else 'Ev');N=1536 if AD=='Ev' else 1024;t0=time.time()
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
print('yon',o.matrix_world.to_scale()[0]);S=1;bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,0));y=bpy.context.object;y.data.materials.append(malz('y',(.30,.30,.30)))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];sc.render.engine='CYCLES';sc.cycles.max_bounces=2;sc.cycles.use_denoising=False;sc.render.bake.margin=6
def pis(ns): 
    sc.cycles.samples=ns;[x.select_set(x is o) for x in bpy.data.objects];bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},use_clear=True);a=np.empty(N*N*4,'f');im.pixels.foreach_get(a);return a.reshape(N,N,4)[::-1,:,0].copy()
bg.inputs[0].default_value=(1,1,1,1);gok=pis(28)                                # gök ve ondan seken
y.data.materials.clear();y.data.materials.append(malz('y2',(0,0,0)));e=y.data.materials[0].node_tree;em=e.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(1,1,1,1);e.links.new(em.outputs[0],[n for n in e.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]);bg.inputs[0].default_value=(0,0,0,1);yer=pis(20)      # yalnız aydınlık yer
f=lambda a:cv2.bilateralFilter(cv2.medianBlur(a.astype('f'),3),7,.10,2.5)
print('gok',gok.min(),gok.mean(),gok.max(),'yer',yer.max());cv2.imwrite(K+'T_%s_%s_Isik.png'%(ON,AD),(np.dstack([np.zeros((N,N),'f'),f(yer).clip(0,1)**.5,f(gok).clip(0,1)**.5])*255).astype('uint8'))
for s,x in zip(o.material_slots,yed): s.material=x
bpy.data.objects.remove(y);me.uv_layers.active=me.uv_layers[0];me.uv_layers[0].active_render=True;[x.select_set(x is o) for x in bpy.data.objects]
[setattr(x,'name',ON+'_'+AD) for x in yed];o.matrix_world.identity();o.scale=(1,1,1);o.rotation_euler=(0,0,0)      # köşeler zaten cm: a9_ev_ev.py ile aynı çıkış
bpy.ops.export_scene.fbx(filepath=K+'SM_%s_%s.fbx'%(ON,AD),use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('bitti %.0f sn, köşe %d'%(time.time()-t0,len(me.vertices)),o.dimensions[:])
