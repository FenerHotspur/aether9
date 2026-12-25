# a9_sz_mesh.py içinden çalışır: ışık pişirme, fbx, önizleme. Işık kaynakları modeldeki iki lamba ve panel aydınlatmasıdır; pencereden gelen ışık oyunda ayrı eklenir.
import numpy as np,cv2
mod=sys.argv[1];S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU'
im=bpy.data.images.load(os.path.abspath(D+'Doku/T_SZ_Atlas.png'));im.alpha_mode='CHANNEL_PACKED'
for ad in('M_SZ_Kabin','M_SZ_Parca','M_SZ_Lamba','M_SZ_Cam','M_SZ_Dis'):
    m=bpy.data.materials[ad];m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');b=t.nodes.new('ShaderNodeBsdfDiffuse');i=t.nodes.new('ShaderNodeTexImage');i.image=im;u=t.nodes.new('ShaderNodeUVMap');u.uv_map='UV0';t.links.new(u.outputs[0],i.inputs[0]);t.links.new(i.outputs[0],b.inputs[0]);t.links.new(b.outputs[0],o.inputs[0])
w=bpy.data.worlds.new('g');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=0
cam.hide_render=True;dis.hide_render=True
def alan(yer,hedef,w,h,guc,renk): L=bpy.data.lights.new('L','AREA');L.shape='RECTANGLE';L.size=w;L.size_y=h;L.energy=guc;L.color=renk;o=bpy.data.objects.new('L',L);S.collection.objects.link(o);T=lambda q:V((q[0],-q[1],q[2]));o.location=T(yer);o.rotation_euler=(T(hedef)-T(yer)).to_track_quat('-Z','X').to_euler()
for p in LB: p=V(p);n=(V((40,0,0))-p).normalized();alan(p+n*3,p+n*50,11,11,42000,(1,.84,.62))
alan((112,0,13.5),(122,0,-12),84,2,5200,(1,.88,.70))
Y=json.load(open(D+'Belge/yerlesim.json'));T_=lambda q:(q[0],-q[1],q[2])
if mod in('pisir','hepsi'):
    for x in HEP[1:]: x.hide_render=True
    bpy.ops.object.select_all(action='DESELECT');sabit.select_set(True);bpy.context.view_layer.objects.active=sabit
    sabit.data.uv_layers.new(name='UV1');sabit.data.uv_layers.active=sabit.data.uv_layers['UV1'];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0012,area_weight=.3);bpy.ops.object.mode_set(mode='OBJECT')
    B=int(sys.argv[2]) if len(sys.argv)>2 else 1024;li=bpy.data.images.new('LM',B,B,float_buffer=True);m=bpy.data.materials['M_SZ_Kabin'];n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=li;u=m.node_tree.nodes.new('ShaderNodeUVMap');u.uv_map='UV1';m.node_tree.links.new(u.outputs[0],n.inputs[0]);m.node_tree.nodes.active=n
    S.cycles.samples=int(sys.argv[3]) if len(sys.argv)>3 else 96;S.cycles.max_bounces=6;S.cycles.diffuse_bounces=6
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=6)
    a=np.array(li.pixels[:],np.float32).reshape(B,B,4)[::-1,:,:3].copy();a=cv2.bilateralFilter(a,5,.12,1.6);g_=np.clip(a/1.2,0,1)**.5;cv2.imwrite(D+'Doku/T_SZ_Isik.png',(g_[:,:,::-1]*255+.5).astype(np.uint8));print('isik ort',a.mean(),a.max(),flush=True)
    for x in HEP: bpy.ops.object.select_all(action='DESELECT');x.select_set(True);bpy.context.view_layer.objects.active=x;x.data.uv_layers.active=x.data.uv_layers['UV0'];x.data.uv_layers['UV0'].active_render=True;bpy.ops.export_scene.fbx(filepath=D+'Modeller/%s.fbx'%x.name,use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False)
    print('PISTI',flush=True)
if mod in('bak','hepsi'):
    for x in HEP: x.hide_render=x in(cam,dis)
    kure.location=T_(Y['kure']);kapak.location=T_(Y['kapak']);cark.location=T_(Y['cark']);vana.location=T_(Y['vana']);nn_=V(T_(Y['vana_n']));vana.rotation_euler=nn_.to_track_quat('-X','Z').to_euler()
    for l,p in zip(LAM,Y['lamba']): l.location=T_(p)
    ibre.hide_render=True
    for k,(x,y_,z,r_) in Y['ibre'].items(): o=ibre.copy();S.collection.objects.link(o);o.location=(x,-y_,z);o.scale=[r_*.8/9.4]*3;o.rotation_euler=(-1.0,0,0);o.hide_render=False
    ca=bpy.data.cameras.new('K');co=bpy.data.objects.new('K',ca);S.collection.objects.link(co);S.camera=co;ca.clip_start=.5;ca.clip_end=5000;S.render.resolution_x=960;S.render.resolution_y=540;S.cycles.samples=24;S.cycles.use_denoising=True;S.view_settings.view_transform='Standard';S.view_settings.exposure=1.2
    for i_,(p,h,f_) in enumerate([(tuple(GOZ),(118,-6,-8),84),(tuple(GOZ),(188,0,6),70),(tuple(GOZ),(100,-58,-8),50),(tuple(GOZ),(60,60,10),84)]):
        co.location=T_(p);co.rotation_euler=(V(T_(h))-V(T_(p))).to_track_quat('-Z','Y').to_euler();ca.angle=math.radians(f_);S.render.filepath='/tmp/sz_%d.png'%i_;bpy.ops.render.render(write_still=True)
