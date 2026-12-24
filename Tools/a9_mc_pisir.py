# a9_mc_mesh.py içinden çalışır: ikinci uv, gök ışığını pişirme, önizleme, fbx.
import numpy as np,cv2
mod=sys.argv[1];S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.render.threads_mode='AUTO'
im=bpy.data.images.load(os.path.abspath(D+'Doku/T_MC_Atlas.png'));im.alpha_mode='CHANNEL_PACKED'
def dug_(m,ek=None):
    m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');b=t.nodes.new('ShaderNodeBsdfDiffuse');i=t.nodes.new('ShaderNodeTexImage');i.image=im;u=t.nodes.new('ShaderNodeUVMap');u.uv_map='UV0';t.links.new(u.outputs[0],i.inputs[0]);t.links.new(i.outputs[0],b.inputs[0]);t.links.new(b.outputs[0],o.inputs[0]);return t
for ad in('M_MC_Kokpit','M_MC_Parca'): dug_(bpy.data.materials[ad])
w=bpy.data.worlds.new('g');S.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputWorld');b=t.nodes.new('ShaderNodeBackground');r=t.nodes.new('ShaderNodeValToRGB');q=t.nodes.new('ShaderNodeSeparateXYZ');c=t.nodes.new('ShaderNodeTexCoord');mm=t.nodes.new('ShaderNodeMapRange');mm.inputs[1].default_value=-1
t.links.new(c.outputs['Generated'],q.inputs[0]);t.links.new(q.outputs[2],mm.inputs[0]);t.links.new(mm.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs[0]);t.links.new(b.outputs[0],o.inputs[0])
e=r.color_ramp.elements;e[0].position=.46;e[0].color=(.30,.155,.08,1);e[1].position=.52;e[1].color=(.95,.70,.47,1);b.inputs[1].default_value=1.
cam.hide_render=True;ek.hide_render=True;[setattr(x,'hide_render',True) for x in HEP[3:]]
# kabin lambaları: panel aydınlatması (güneşliğin altı), konsol ve arka kabin lambası. Gerçek araçta da ışık bunlardan gelir.
def alan(yer,hedef,w,h,guc,renk): L=bpy.data.lights.new('L','AREA');L.shape='RECTANGLE';L.size=w;L.size_y=h;L.energy=guc;L.color=renk;o=bpy.data.objects.new('L',L);S.collection.objects.link(o);o.location=yer;o.rotation_euler=(V(hedef)-V(yer)).to_track_quat('-Z','X').to_euler()
[alan((63,y,100.4),(68,y,72),72,2,4200,(1,.86,.68)) for y in(-66,66)];alan((56,0,114),(66,0,90),40,2,2600,(1,.86,.68));[alan((20,y,163),(10,y,60),16,16,5200,(1,.88,.72)) for y in(-46,46)];alan((-70,0,176),(-70,0,0),60,30,9000,(1,.90,.78))
if mod in('pisir','hepsi'):
    for x in HEP: 
        bpy.ops.object.select_all(action='DESELECT');x.select_set(True);bpy.context.view_layer.objects.active=x
        if x is sabit:
            x.data.uv_layers.new(name='UV1');x.data.uv_layers.active=x.data.uv_layers['UV1'];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0012,area_weight=.3);bpy.ops.object.mode_set(mode='OBJECT')
    B=int(sys.argv[2]) if len(sys.argv)>2 else 1024;li=bpy.data.images.new('LM',B,B,float_buffer=True)
    m=bpy.data.materials['M_MC_Kokpit'];n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=li;u=m.node_tree.nodes.new('ShaderNodeUVMap');u.uv_map='UV1';m.node_tree.links.new(u.outputs[0],n.inputs[0]);m.node_tree.nodes.active=n
    bpy.ops.object.select_all(action='DESELECT');sabit.select_set(True);bpy.context.view_layer.objects.active=sabit;S.cycles.samples=int(sys.argv[3]) if len(sys.argv)>3 else 128;S.cycles.max_bounces=6;S.cycles.diffuse_bounces=6
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=6)
    a=np.array(li.pixels[:],np.float32).reshape(B,B,4)[::-1,:,:3].copy();np.save('/tmp/lm.npy',a)
    a=cv2.bilateralFilter(a,5,.12,1.6);g_=np.clip(a/1.2,0,1)**.5;cv2.imwrite(D+'Doku/T_MC_Isik.png',(g_[:,:,::-1]*255+.5).astype(np.uint8));print('isik ort',a.mean(),a.max())
    import bmesh
    for x in HEP: bpy.ops.object.select_all(action='DESELECT');x.select_set(True);bpy.context.view_layer.objects.active=x;x.data.uv_layers.active=x.data.uv_layers['UV0'];x.data.uv_layers['UV0'].active_render=True;bpy.ops.export_scene.fbx(filepath=D+'Modeller/%s.fbx'%x.name,use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False)
if mod in('bak','hepsi'):
    Y=json.load(open(D+'Belge/yerlesim.json'))
    for x in HEP[2:]: x.hide_render=False
    T_=lambda q:(q[0],-q[1],q[2]);kure.location=T_(Y['kure']);kure.scale=[Y['kure_olcek']]*3;kol.location=T_(Y['gaz']);cub.location=T_(Y['cubuk']);kapak.location=T_(Y['kapak']);dug.location=T_(Y['dugme']);ibre.location=(-300,0,0);capraz.location=(-300,0,0)
    m=bpy.data.materials['M_MC_Ekran'];m.use_nodes=True;m.node_tree.nodes.clear();o=m.node_tree.nodes.new('ShaderNodeOutputMaterial');b=m.node_tree.nodes.new('ShaderNodeEmission');b.inputs[0].default_value=(.02,.09,.04,1);m.node_tree.links.new(b.outputs[0],o.inputs[0])
    for k,(x,y_,z,r_) in Y['ibre'].items(): o=ibre.copy();S.collection.objects.link(o);o.location=(x,-y_,z);o.scale=[r_*.8/9.4]*3;o.rotation_euler=(-1.2,math.radians(20),0);o.hide_render=False
    L=bpy.data.lights.new('G','SUN');L.energy=2.6;L.angle=.006;L.color=(1,.82,.66);lo=bpy.data.objects.new('G',L);S.collection.objects.link(lo);lo.rotation_euler=V((-.55,.45,-.62)).to_track_quat('-Z','Y').to_euler()
    ca=bpy.data.cameras.new('K');co=bpy.data.objects.new('K',ca);S.collection.objects.link(co);S.camera=co;ca.clip_start=.5;ca.clip_end=5000;S.render.resolution_x=960;S.render.resolution_y=540;S.cycles.samples=20;S.cycles.use_denoising=True;S.view_settings.view_transform='Standard';S.view_settings.exposure=1.3
    for i_,(p,h,f_) in enumerate([((-8,-42,119),(60,-34,92),78),((-85,-6,150),(60,0,98),84),((-8,-42,119),(20,-110,96),70)]):
        p,h=(p[0],-p[1],p[2]),(h[0],-h[1],h[2]);co.location=p;co.rotation_euler=(V(h)-V(p)).to_track_quat('-Z','Y').to_euler();ca.angle=math.radians(f_);S.render.filepath='/tmp/mc_%d.png'%i_;bpy.ops.render.render(write_still=True)
