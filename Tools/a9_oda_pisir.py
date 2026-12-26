# Üssün odalarının ışığı (Cycles, sekmeli, gürültüsü giderilmiş ışık haritası): gün = camdan güneş ve gök (rgb), lamba (alfa); karekök, aralık 4.
#   python3 Tools/a9_oda_pisir.py ym bak cikti.jpg gun|lamba|iki "x,y,z,yaw,egim,mm|..."      python3 Tools/a9_oda_pisir.py ym pisir [örnek]
# Girdi: /tmp/t/<oda>.blend (a9_ym_yemek.py gibi). Çıktı: Paket/<klasör>/SM_XX_Oda.fbx (UV0 doku, UV1 ışık) + T_XX_Isik.png.  Güneş yönü bütün odalarda aynı sabahtır (tünel ekseninde -0,69 -0,69 -0,21).
import bpy,math,sys,time,os,json,numpy as np
from mathutils import Vector,Matrix
ODA=dict(ym=dict(ad='YM',klasor='Yemekhane',yaw=0.,guc=26.,boy=(1.2,.56),renk=(1,.95,.84),z=3.24),yk=dict(ad='YK',klasor='Yatakhane',yaw=0.,guc=17.,boy=(.24,1.12),renk=(1,.90,.70),z=2.62),ao=dict(ad='AO',klasor='Atesleme',yaw=-22.2,guc=21.,boy=(.26,3.2),renk=(1,.96,.86),z=5.14))
o_=ODA[sys.argv[1]];NE=sys.argv[2];R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/%s/'%o_['klasor'];AD=o_['ad'];t0=time.time()
bpy.ops.wm.open_mainfile(filepath='/tmp/t/%s.blend'%sys.argv[1]);sc=bpy.context.scene;ob=bpy.data.objects['SM_%s_Oda'%AD];sys.path.insert(0,R+'Tools');import a9_yuz_yonu;print('yuz yonu',a9_yuz_yonu.duzelt(ob),flush=True);m=ob.data.materials[0];m.use_nodes=True;t=m.node_tree;t.nodes.clear();L=t.links.new
o=t.nodes.new('ShaderNodeOutputMaterial');x=t.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(K+'T_%s_Esya.png'%AD);x.image.alpha_mode='CHANNEL_PACKED';u=t.nodes.new('ShaderNodeUVMap');u.uv_map='UV0';L(u.outputs[0],x.inputs[0])
b=t.nodes.new('ShaderNodeBsdfPrincipled' if NE=='bak' else 'ShaderNodeBsdfDiffuse');L(x.outputs[0],b.inputs[0]);e=t.nodes.new('ShaderNodeEmission');L(x.outputs[0],e.inputs[0])
if NE=='bak': L(x.outputs[1],b.inputs['Roughness'])
c=t.nodes.new('ShaderNodeMath');c.operation='LESS_THAN';L(x.outputs[1],c.inputs[0]);c.inputs[1].default_value=45/255;mx=t.nodes.new('ShaderNodeMixShader');L(c.outputs[0],mx.inputs[0]);L(b.outputs[0],mx.inputs[1]);L(e.outputs[0],mx.inputs[2]);L(mx.outputs[0],o.inputs[0])
sun=bpy.data.lights.new('s','SUN');sun.angle=.012;sun.color=(1,.80,.56);so=bpy.data.objects.new('s',sun);sc.collection.objects.link(so);so.rotation_euler=(Matrix.Rotation(math.radians(-o_['yaw']),3,'Z')@Vector((-.69,-.69,-.21))).to_track_quat('-Z','Y').to_euler()
LO=[]
for X,y in json.load(open('/tmp/t/%s_isik.json'%sys.argv[1])): l=bpy.data.lights.new('f','AREA');l.shape='RECTANGLE';l.size,l.size_y=o_['boy'][1],o_['boy'][0];l.color=o_['renk'];q=bpy.data.objects.new('f',l);sc.collection.objects.link(q);q.location=(X,y,o_['z']);LO.append(l)
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;nt=sc.world.node_tree;W=nt.nodes['Background'];g_=nt.nodes.new('ShaderNodeTexCoord');s_=nt.nodes.new('ShaderNodeSeparateXYZ');r_=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(g_.outputs['Generated'],s_.inputs[0]);nt.links.new(s_.outputs[2],r_.inputs[0]);nt.links.new(r_.outputs[0],W.inputs[0]);r_.color_ramp.elements[0].position=0.;r_.color_ramp.elements[0].color=(.20,.23,.15,1);r_.color_ramp.elements[1].position=.02;r_.color_ramp.elements[1].color=(.95,.92,.86,1);q=r_.color_ramp.elements.new(.5);q.color=(.42,.60,.92,1)   # yer yeşili, ufuk, gök
def kur(g,la): sun.energy=9.*g;W.inputs[1].default_value=1.5*g;[setattr(l,'energy',o_['guc']*la) for l in LO];e.inputs[1].default_value=(1.6 if NE=='bak' else .4)*la
sc.render.engine='CYCLES';sc.cycles.max_bounces=7;sc.cycles.diffuse_bounces=6;sc.cycles.use_denoising=False;sc.cycles.sample_clamp_indirect=6.
if NE=='bak':
    import cv2;cik,mod,VW=sys.argv[3:6];kur(1. if mod!='lamba' else 0.,1. if mod!='gun' else 0.);c=bpy.data.cameras.new('c');q=bpy.data.objects.new('c',c);sc.collection.objects.link(q);sc.camera=q;sc.cycles.samples=int(os.environ.get('OR','32'));sc.cycles.use_denoising=True;sc.render.resolution_x=960;sc.render.resolution_y=540;sc.view_settings.view_transform='AgX';sc.view_settings.exposure=float(os.environ.get('EV','0'));sc.render.image_settings.file_format='PNG';S=[]
    for i,v in enumerate(VW.split('|')): x_,y_,z_,yaw,eg,mm=map(float,v.split(','));c.lens=mm;q.location=(x_,y_,z_);q.rotation_euler=(math.radians(90+eg),0,math.radians(yaw-90));sc.render.filepath='/tmp/t/_a%d.png'%i;bpy.ops.render.render(write_still=True);S.append(cv2.imread(sc.render.filepath))
    if len(S)%2: S.append(S[-1]*0)
    cv2.imwrite(cik,np.vstack([np.hstack(S[i:i+2]) for i in range(0,len(S),2)]));sys.exit()
import cv2;exec(open(R+'Tools/a9_oidn.py').read().split('if __name__')[0]);kk=lambda a:np.sqrt(np.clip(a/4,0,1));B_=2048;me=ob.data
sc.cycles.samples=int(sys.argv[3]) if len(sys.argv)>3 else 48;sc.render.bake.use_pass_color=False;bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
l=me.uv_layers.new(name='UV1');me.uv_layers.active=l;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.0005);bpy.ops.uv.smart_project(angle_limit=math.radians(50),island_margin=.0008,area_weight=.3,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT');print('uv %.0f sn'%(time.time()-t0),flush=True)
li=bpy.data.images.new('LM',B_,B_,float_buffer=True);li.colorspace_settings.name='Non-Color';i=t.nodes.new('ShaderNodeTexImage');i.image=li;u=t.nodes.new('ShaderNodeUVMap');u.uv_map='UV1';L(u.outputs[0],i.inputs[0]);t.nodes.active=i;S=[]
for gu,la in((1,0),(0,1)):
    kur(gu,la);bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=4,margin_type='EXTEND');a=np.empty(B_*B_*4,np.float32);li.pixels.foreach_get(a);a=a.reshape(B_,B_,4)[::-1,:,:3].copy();d=a.sum(2)>1e-6;print('yüzdelik',np.round(np.percentile(a[d].mean(1),[2,20,50,80,98]),3),'dolu %.2f'%d.mean(),'%.0f sn'%(time.time()-t0),flush=True)
    a=oidn(np.minimum(a,12.));h=(~d).astype('uint8');a8=np.dstack([cv2.inpaint((kk(a[...,k])*255).astype('uint8'),cv2.dilate(h,None)*0+h,3,cv2.INPAINT_TELEA) for k in range(3)]) if 0 else kk(a);S.append(a8)
cv2.imwrite(K+'T_%s_Isik.png'%AD,(np.dstack([S[0][:,:,::-1],(S[1]**2).dot([.33,.34,.33])**.5])*255+.5).astype('uint8'))
me.transform(Matrix.Scale(100,4));bpy.ops.export_scene.fbx(filepath=K+'SM_%s_Oda.fbx'%AD,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('bitti %.0f sn'%(time.time()-t0))
