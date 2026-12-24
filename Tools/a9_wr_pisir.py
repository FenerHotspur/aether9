# a9_wr_mesh.py içinden: kabuğun ışığı dokuya (1024), makinelerin ışığı altı yönlü örneğe. Çıktı: Kaynak_Varliklar/Atolye + A9WorksPlaces.inl
OK=lambda o:(bpy.ops.object.select_all(action='DESELECT'),o.select_set(True),setattr(bpy.context.view_layer.objects,'active',o))
os.makedirs(K+'Modeller',exist_ok=True);os.makedirs(K+'Doku',exist_ok=True)
S.cycles.use_denoising=False;S.cycles.max_bounces=6;S.cycles.diffuse_bounces=5;S.cycles.samples=int(os.environ.get('OR','128'));B_=2048
# --- kabuk: UV1 ışık haritası
OK(kabuk);l=kabuk.data.uv_layers['UV1'];kabuk.data.uv_layers.active=l;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0010,area_weight=.4);bpy.ops.object.mode_set(mode='OBJECT')
o_kagit.hide_render=o_kir.hide_render=True;li=bpy.data.images.new('LM',B_,B_,float_buffer=True);m=kabuk.data.materials[0];t=m.node_tree;n=t.nodes.new('ShaderNodeTexImage');n.image=li;u=t.nodes.new('ShaderNodeUVMap');u.uv_map='UV1';t.links.new(u.outputs[0],n.inputs[0]);t.nodes.active=n
OK(kabuk);bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=5);a=np.array(li.pixels[:],np.float32).reshape(B_,B_,4)[::-1,:,:3].copy();np.save('/tmp/wr_lm.npy',a)
# --- altı yönlü örnek: her makinenin önünde 6 küçük kare; Cycles bunlara düşen ışığı köşe rengine yazar
YON=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)];v_,f_=[],[];ND=[]
for q in Y:
    if q['mch'].startswith('>'): continue
    r=math.radians(q['yaw']);o=(60 if q['z']<5 else 24)
    for h in((45,130) if q['z']<5 else (q['z']+18,)):
        c=V((q['x']+math.cos(r)*o,-(q['y']+math.sin(r)*o),h));ND.append((q,h))
        for d in YON: d=V((d[0],-d[1],d[2]));x=d.orthogonal().normalized();y=d.cross(x);b=len(v_);v_+=[c+d*2+x*a1+y*b1 for a1,b1 in((-1,-1),(1,-1),(1,1),(-1,1))];f_.append((b,b+1,b+2,b+3))
pm=bpy.data.meshes.new('pr');pm.from_pydata(v_,[],f_);pr=bpy.data.objects.new('pr',pm);S.collection.objects.link(pr);ca_=pm.color_attributes.new('C','FLOAT_COLOR','CORNER');pm.color_attributes.active_color=ca_
o_kagit.hide_render=False;wm=bpy.data.materials.new('pw');wm.use_nodes=True;wm.node_tree.nodes.clear();oo=wm.node_tree.nodes.new('ShaderNodeOutputMaterial');dd=wm.node_tree.nodes.new('ShaderNodeBsdfDiffuse');wm.node_tree.links.new(dd.outputs[0],oo.inputs[0]);pm.materials.append(wm);OK(pr);S.cycles.samples=1024;S.render.bake.target='VERTEX_COLORS';bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'})
km=o_kagit.data;kc=km.color_attributes.new('C','FLOAT_COLOR','CORNER');km.color_attributes.active_color=kc;eski=km.materials[0];km.materials[0]=wm;OK(o_kagit);S.cycles.samples=512;bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'});km.materials[0]=eski;kr=np.zeros(len(km.loops)*4,np.float32);kc.data.foreach_get('color',kr);kr=kr.reshape(-1,4)[:,:3]
vi=np.zeros(len(km.loops),np.int32);km.loops.foreach_get('vertex_index',vi);to=np.zeros((len(km.vertices),3));say=np.zeros(len(km.vertices));np.add.at(to,vi,kr);np.add.at(say,vi,1);kr=(to/np.maximum(say,1)[:,None])[vi].astype(np.float32);o_kir.hide_render=False
c=np.zeros(len(pm.loops)*4,np.float32);ca_.data.foreach_get('color',c);c=c.reshape(len(f_),4,4)[:,:,:3].mean(1).reshape(len(ND),6,3);print('ornek ort',c.mean((0,1)),'kabuk ort',a[a.sum(2)>0].mean(0))
D_={}
for (q,h),e in zip(ND,c): D_.setdefault(id(q),[]).append(e)
OL=.150/a[a.sum(2)>0].mean();RNG=2.6;exec(open('Tools/a9_oidn.py').read().split("if __name__")[0]);dolu=a.sum(2)>0;a=oidn(a*OL)*dolu[:,:,None];cv2.imwrite(K+'Doku/T_A9_WR_Isik.png',(np.clip(a/RNG,0,1)[:,:,::-1]**.5*255+.5).astype(np.uint8));print('OL',OL,'yuzde',np.percentile(a[dolu].mean(1),[50,90,97,99.5]))
for ad_,ik in(('UV1',(0,1)),('UV2',(2,2))): l=km.uv_layers.new(name=ad_);l.data.foreach_set('uv',(kr[:,ik]*OL).ravel())
print('kagit isik',(kr*OL).mean(0))
# --- yansıma: her bölmenin ortasından küre görüntüsü; dört pürüz basamağı (.12 .38 .64 .90). 2048x1024: sütun = bölme, satır = basamak
KY=4.27/2.6;S.view_settings.view_transform='Raw';S.render.resolution_x=512;S.render.resolution_y=256;S.cycles.samples=int(os.environ.get('OP','384'));S.cycles.use_denoising=True;S.render.image_settings.file_format='OPEN_EXR';S.render.image_settings.color_depth='32';pr.hide_render=True
ca=bpy.data.cameras.new('PC');co=bpy.data.objects.new('PC',ca);S.collection.objects.link(co);S.camera=co;ca.type='PANO';ca.panorama_type='EQUIRECTANGULAR';ca.clip_start=1;ca.clip_end=9000;co.rotation_euler=(pi/2,0,-pi/2);YA=np.zeros((1024,2048,3),np.float32)
yo=lambda w,h:(lambda t,f:np.stack([np.cos(t)*np.sin(f),np.sin(t)*np.sin(f),np.cos(f)],2))(*np.meshgrid((np.arange(w)+.5)/w*2*pi-pi,(np.arange(h)+.5)/h*pi))
q1=yo(128,64).reshape(-1,3).astype(np.float32);q2=q1;ag=np.sin(np.arccos(np.clip(q2[:,2],-1,1)));
for b in range(3):
    co.location=(720*b,0,150);S.render.filepath='/tmp/wr_pano_%d.exr'%b;bpy.ops.render.render(write_still=True);im_=bpy.data.images.load(S.render.filepath,check_existing=False);im_.colorspace_settings.name='Non-Color';z=np.empty(512*256*4,np.float32);im_.pixels.foreach_get(z);z=z.reshape(256,512,4)[::-1,:,:3]*OL*KY;YA[:256,512*b:512*b+512]=z;kc=cv2.resize(np.minimum(z,12),(128,64),interpolation=cv2.INTER_AREA).reshape(-1,3)
    for i,us in enumerate((24.,2.5,.4)): w=np.maximum(q1@q2.T,0)**us*ag[None];r_=(w@kc)/w.sum(1,keepdims=True);r_=r_.reshape(64,128,3).astype(np.float32);r_=cv2.copyMakeBorder(r_,0,0,8,8,cv2.BORDER_WRAP);YA[256*(i+1):256*(i+2),512*b:512*b+512]=cv2.resize(r_,(576,256),interpolation=cv2.INTER_CUBIC)[:,32:544]
np.save('/tmp/wr_pano.npy',YA);cv2.imwrite(K+'Doku/T_A9_WR_Yansima.png',(np.clip(YA/6.,0,1)[:,:,::-1]**.5*255+.5).astype(np.uint8))
out=['// Tools/a9_wr_pisir.py yazar. Model, yer (cm), yön, DT_A9_Machines satırı ya da ">" ile bağlı olduğu model, altı yönün ışığı (+X -X +Y -Y +Z -Z).']
for q in Y:
    e=np.mean(D_[id(q)],0)*OL if id(q) in D_ else np.mean(D_[id(next(w for w in Y if w['ad']=='SM_A9_'+q['mch'][1:]))],0)*OL
    out.append('{ TEXT("%s"), FVector(%.1f, %.1f, %.1f), %.1ff, TEXT("%s"), { %s } },'%(q['ad'],q['x'],q['y'],q['z'],q['yaw'],q['mch'],', '.join('FVector3f(%.3ff, %.3ff, %.3ff)'%tuple(w) for w in e)))
open('Source/Aether9/Private/Production/A9WorksPlaces.inl','w').write('\n'.join(out)+'\n')
json.dump({q['ad']+'_%d'%i:q for i,q in enumerate(Y)},open(K+'yerlesim.json','w'),indent=0)
for o in(kabuk,lamb,o_kagit,o_kir): OK(o);o.data.uv_layers.active=o.data.uv_layers['UV0'];o.data.uv_layers['UV0'].active_render=True;bpy.ops.export_scene.fbx(filepath=K+'Modeller/%s.fbx'%o.name,use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False)
print('BITTI',len(out)-1,'yer; kabuk ucgen',len(kabuk.data.polygons))
