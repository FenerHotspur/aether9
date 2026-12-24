# a9_wr_mesh.py içinden: kabuğun ışığı dokuya (1024), makinelerin ışığı altı yönlü örneğe. Çıktı: Kaynak_Varliklar/Atolye + A9WorksPlaces.inl
OK=lambda o:(bpy.ops.object.select_all(action='DESELECT'),o.select_set(True),setattr(bpy.context.view_layer.objects,'active',o))
os.makedirs(K+'Modeller',exist_ok=True);os.makedirs(K+'Doku',exist_ok=True)
S.cycles.use_denoising=False;S.cycles.max_bounces=6;S.cycles.diffuse_bounces=5;S.cycles.samples=int(os.environ.get('OR','96'));B_=1024
# --- kabuk: UV1 ışık haritası
OK(kabuk);l=kabuk.data.uv_layers['UV1'];kabuk.data.uv_layers.active=l;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0010,area_weight=.4);bpy.ops.object.mode_set(mode='OBJECT')
li=bpy.data.images.new('LM',B_,B_,float_buffer=True);m=kabuk.data.materials[0];t=m.node_tree;n=t.nodes.new('ShaderNodeTexImage');n.image=li;u=t.nodes.new('ShaderNodeUVMap');u.uv_map='UV1';t.links.new(u.outputs[0],n.inputs[0]);t.nodes.active=n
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
wm=bpy.data.materials.new('pw');wm.use_nodes=True;wm.node_tree.nodes.clear();oo=wm.node_tree.nodes.new('ShaderNodeOutputMaterial');dd=wm.node_tree.nodes.new('ShaderNodeBsdfDiffuse');wm.node_tree.links.new(dd.outputs[0],oo.inputs[0]);pm.materials.append(wm);OK(pr);S.cycles.samples=1024;S.render.bake.target='VERTEX_COLORS';bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'})
c=np.zeros(len(pm.loops)*4,np.float32);ca_.data.foreach_get('color',c);c=c.reshape(len(f_),4,4)[:,:,:3].mean(1).reshape(len(ND),6,3);print('ornek ort',c.mean((0,1)),'kabuk ort',a[a.sum(2)>0].mean(0))
D_={}
for (q,h),e in zip(ND,c): D_.setdefault(id(q),[]).append(e)
OL=1./np.percentile(a[a.sum(2)>0].mean(1),97);a=cv2.bilateralFilter(a*OL,5,.10,1.6);cv2.imwrite(K+'Doku/T_A9_WR_Isik.png',(np.clip(a/1.4,0,1)[:,:,::-1]**.5*255+.5).astype(np.uint8))
out=['// Tools/a9_wr_pisir.py yazar. Model, yer (cm), yön, DT_A9_Machines satırı ya da ">" ile bağlı olduğu model, altı yönün ışığı (+X -X +Y -Y +Z -Z).']
for q in Y:
    e=np.mean(D_[id(q)],0)*OL if id(q) in D_ else np.mean(D_[id(next(w for w in Y if w['ad']=='SM_A9_'+q['mch'][1:]))],0)*OL
    out.append('{ TEXT("%s"), FVector(%.1f, %.1f, %.1f), %.0ff, TEXT("%s"), { %s } },'%(q['ad'],q['x'],q['y'],q['z'],q['yaw'],q['mch'],', '.join('FVector3f(%.3ff, %.3ff, %.3ff)'%tuple(w) for w in e)))
open('Source/Aether9/Private/Production/A9WorksPlaces.inl','w').write('\n'.join(out)+'\n')
json.dump({q['ad']+'_%d'%i:q for i,q in enumerate(Y)},open(K+'yerlesim.json','w'),indent=0)
for o in(kabuk,lamb): OK(o);o.data.uv_layers.active=o.data.uv_layers['UV0'];o.data.uv_layers['UV0'].active_render=True;bpy.ops.export_scene.fbx(filepath=K+'Modeller/%s.fbx'%o.name,use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False)
print('BITTI',len(out)-1,'yer; kabuk ucgen',len(kabuk.data.polygons))
