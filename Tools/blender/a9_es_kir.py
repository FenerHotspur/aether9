# ESKİ ŞEHİR, yüzeyin hafızası: binaların ikinci UV'sine pişen aşınma haritası -> EskiSehir/Yuzey/T_ES_<ad>_Kir.png
# R: dış köşe (boyası önce buradan soyulur)  G: yakın köşe karanlığı (toz burada kalır)  B: üstü açıklık (saçak altı kuru, açık yüz ıslanır ve akar).   python3 Tools/blender/a9_es_kir.py [ad ...]
import bpy,sys,os,time
R='/home/claude/aether9/Kaynak_Varliklar/';C=R+'Florida/EskiSehir/Yuzey/'
AD=sys.argv[1:] or ['CarsiA','CarsiB','CarsiC','Kafe','Tugla','Sinema','Kose','Bakkal','Lokanta','Motel','MotelTabela','Tamir','Benzin','DukA','DukB','Kilise','Okul','Klinik','Itfaiye','EvA','EvB','EvC','EvD']
for ad in AD:
    t0=time.time();bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=R+'Paket/Kasaba/SM_KB_%s.fbx'%ad);o=[x for x in bpy.data.objects if x.type=='MESH'][0]
    if len(o.data.uv_layers)<2: print(ad,'UV1 yok');continue
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.use_denoising=False;s.render.bake.margin=6
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);o.data.uv_layers.active=o.data.uv_layers[1];o.data.uv_layers[1].active_render=True
    bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-.01));o.select_set(True);bpy.context.object.select_set(False);bpy.context.view_layer.objects.active=o
    m=bpy.data.materials.new('p');m.use_nodes=True;t=m.node_tree;[t.nodes.remove(n) for n in list(t.nodes)];N=lambda k:t.nodes.new('ShaderNode'+k);out=N('OutputMaterial');em=N('Emission');cb=N('CombineColor');t.links.new(cb.outputs[0],em.inputs[0]);t.links.new(em.outputs[0],out.inputs[0])
    ge=N('NewGeometry');bv=N('Bevel');bv.samples=8;bv.inputs[0].default_value=.07;dp=N('VectorMath');dp.operation='DOT_PRODUCT';t.links.new(bv.outputs[0],dp.inputs[0]);t.links.new(ge.outputs['True Normal'],dp.inputs[1]);a1=N('AmbientOcclusion');a1.samples=16;a1.inputs['Distance'].default_value=.22;mr=N('MapRange');mr.inputs[1].default_value=1.;mr.inputs[2].default_value=.72;t.links.new(dp.outputs['Value'],mr.inputs[0])
    st=N('MapRange');st.inputs[1].default_value=.72;st.inputs[2].default_value=.97;t.links.new(a1.outputs['AO'],st.inputs[0]);mu=N('Math');mu.operation='MULTIPLY';t.links.new(mr.outputs[0],mu.inputs[0]);t.links.new(st.outputs[0],mu.inputs[1]);t.links.new(mu.outputs[0],cb.inputs[0])
    a2=N('AmbientOcclusion');a2.samples=16;a2.inputs['Distance'].default_value=.55;t.links.new(a2.outputs['AO'],cb.inputs[1]);a3=N('AmbientOcclusion');a3.samples=16;a3.inputs['Distance'].default_value=1.6;v=N('CombineXYZ');v.inputs[2].default_value=1.;t.links.new(v.outputs[0],a3.inputs['Normal']);t.links.new(a3.outputs['AO'],cb.inputs[2])
    im=bpy.data.images.new('k',1024,1024);im.colorspace_settings.name='Non-Color';im.generated_color=(0,1,1,1);n=N('TexImage');n.image=im;t.nodes.active=n;o.data.materials.clear();o.data.materials.append(m)
    for p in o.data.polygons: p.material_index=0
    bpy.ops.object.bake(type='EMIT',use_clear=False);im.filepath_raw=C+'T_ES_%s_Kir.png'%ad;im.file_format='PNG';im.save();print('KIR',ad,round(time.time()-t0,1),'sn',flush=True)
