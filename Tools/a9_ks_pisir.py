# a9_ks_mesh.py pisir: beyaz odanın ışığını önceden hesaplar (Cycles, sekmeli). Çıktı: Yuruyus/SM_KS_Kol.fbx (UV1 ile) + Yuruyus/T_KS_Isik.png (karekök, aralık 3).
import numpy as np,cv2
o=PARCA['SM_KS_Kol'];IM=r.M.inverted();bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();mt=[m.name.split('.')[0] for m in o.data.materials];cev=[]
bm.normal_update()
for f in bm.faces:                                                     # tek yüzlü iç kaplamalar odaya baksın
    if mt[f.material_index] not in('ED_Panel','ED_Kapitone','ED_Aluminyum','ED_Korukk','ED_Kabin') : continue
    c=IM@f.calc_center_median();
    if len(f.verts)==4 and any(abs(e.calc_length())<.0 for e in f.edges): continue
    h=Vector((SH,c.y,zc)) if abs(c.y)>YA+.05 else Vector((min(max(c.x,R0+.4),R1-.4),0,1.2))
    if mt[f.material_index]=='ED_Aluminyum' and len(f.verts)==4 and abs(c.y)<=YA+.001 and abs(abs(c.y)-YA)>.002: continue   # kutular zaten doğru
    if (f.normal).dot(r.M.to_3x3()@(h-c))<0: cev.append(f)
bmesh.ops.reverse_faces(bm,faces=cev);bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0002);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges[:],dist=.0001);bm.to_mesh(o.data);bm.free();print('cevrilen',len(cev))
for q in list(bpy.data.objects):
    if q is not o: bpy.data.objects.remove(q)
S_=bpy.context.scene;S_.render.engine='CYCLES';S_.cycles.samples=int(os.environ.get('OR','96'));S_.cycles.max_bounces=7;S_.cycles.diffuse_bounces=6;S_.cycles.sample_clamp_indirect=2.;S_.cycles.sample_clamp_direct=12.
S_.world=bpy.data.worlds.new('w');S_.world.use_nodes=True;S_.world.node_tree.nodes['Background'].inputs[0].default_value=(.03,.04,.08,1)
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
l=o.data.uv_layers.new(name='UV1');o.data.uv_layers.active=l;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0015,area_weight=.3);bpy.ops.object.mode_set(mode='OBJECT')
RK=dict(ED_IcBeyaz=(.66,.64,.58),ED_IcGri=(.30,.31,.32),ED_IcKoyu=(.05,.05,.052),ED_IcTuruncu=(.45,.18,.04),ED_IcKrem=(.55,.49,.38),ED_IcKirmizi=(.35,.03,.02),ED_IcMavi=(.05,.10,.20),ED_IcSari=(.50,.36,.05),ED_IcCelik=(.42,.42,.42),ED_IcCam=(.03,.028,.022),ED_IcKagit=(.70,.67,.58),ED_Panel=(.62,.58,.48),ED_Kapitone=(.66,.62,.52),ED_Doseme=(.26,.27,.24),ED_Aluminyum=(.5,.5,.5),ED_Beyaz=(.6,.58,.52),ED_Korukk=(.25,.23,.2),ED_Koyu=(.04,.04,.04),ED_Gri=(.35,.35,.35),ED_Kule=(.22,.08,.05),ED_Turuncu=(.45,.18,.04),ED_Kirmizi=(.35,.03,.02),ED_Krem=(.55,.5,.4))
B_=2048;li=bpy.data.images.new('LM',B_,B_,float_buffer=True)
for m in o.data.materials:
    n=m.name.split('.')[0];m.use_nodes=True;t=m.node_tree;b=t.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*RK.get(n,(.4,.4,.4)),1);b.inputs['Roughness'].default_value=.8
    if n=='ED_LambaBeyaz': b.inputs['Emission Color'].default_value=(.92,.97,1,1);b.inputs['Emission Strength'].default_value=14
    if n=='ED_Lamba': b.inputs['Emission Color'].default_value=(1,.76,.46,1);b.inputs['Emission Strength'].default_value=45
    if n=='ED_Kabin': b.inputs['Emission Color'].default_value=(1,.62,.3,1);b.inputs['Emission Strength'].default_value=1.6
    if n in('ED_Iz','ED_Etiket'): 
        if n=='ED_Iz': tr=t.nodes.new('ShaderNodeBsdfTransparent');t.links.new(tr.outputs[0],t.nodes['Material Output'].inputs[0])
    i=t.nodes.new('ShaderNodeTexImage');i.image=li;u=t.nodes.new('ShaderNodeUVMap');u.uv_map='UV1';t.links.new(u.outputs[0],i.inputs[0]);t.nodes.active=i
bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=4);a=np.array(li.pixels[:],np.float32).reshape(B_,B_,4)[::-1,:,:3].copy();dolu=a.sum(2)>1e-5
# Kaplanmayan ya da tek başına kararmış teksel komşusundan dolar (haritadan küçük adalar siyah nokta bırakıyordu)
def doldur(a,m):
    W=[(a*m[:,:,None],m.astype(np.float32))]
    while min(W[-1][1].shape)>2:
        x,w=W[-1];W.append((cv2.resize(x,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.resize(w,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)))
    u=W[-1][0]/np.maximum(W[-1][1],1e-6)[:,:,None]
    for x,w in W[-2::-1]: u=cv2.resize(u,(w.shape[1],w.shape[0]),interpolation=cv2.INTER_LINEAR);q=np.clip(w*4,0,1)[:,:,None];u=np.where(w[:,:,None]>1e-4,x/np.maximum(w,1e-6)[:,:,None]*q+u*(1-q),u)
    return np.where(m[:,:,None],a,u)
g_=a.mean(2);md=cv2.blur(g_*dolu,(25,25))/np.maximum(cv2.blur(dolu.astype(np.float32),(25,25)),1e-3);dolu&=~((g_<.12*md)&(md>np.percentile(g_[dolu],30)));a=doldur(a,dolu)
exec(open(os.path.join(BURA,'a9_oidn.py')).read().split('if __name__')[0]);k=.42/np.percentile(a[dolu].mean(1),70);a=oidn(a*k);print('olcek',k,np.percentile(a[dolu],[5,50,95,99]))
cv2.imwrite(CIK+'/T_KS_Isik.png',(np.clip(a/3.,0,1)[:,:,::-1]**.5*255+.5).astype(np.uint8))
o.data.uv_layers.active=o.data.uv_layers['UV0'];o.data.uv_layers['UV0'].active_render=True
for m in o.data.materials: m.name=m.name.split('.')[0]
bpy.ops.export_scene.fbx(filepath=CIK+'/SM_KS_Kol.fbx',use_selection=True,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False);print('PISTI')
