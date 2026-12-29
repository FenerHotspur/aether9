# Gazeteci çocuğun çıplak elleri ve kolları: /Game/Florida/Bisiklet (sahip, 29 Aralık 2026 03:32: "Bisiklette eller yamuk duruyor").  py Tools/a9_kos.py a9_bk_kol_kur.py   Rapor: Saved/A9_BK_Kol.json
# Kaynak: Tools/insan/cocuk_el.py (el), Tools/blender/a9_cocuk_kol.py (kol, tişört)
import unreal,os
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Yol malzemeleri')")].replace('A9_FL_Kur','A9_BK_Kol'))
exec(compile(open(P+'Tools/a9_arac_malzeme.py',encoding='utf-8').read(),'a9_arac_malzeme','exec'),globals())
KB_='Bisiklet';S=unreal.MaterialSamplerType;SM=unreal.MaterialShadingModel;F1=unreal.CustomMaterialOutputType.CMOT_FLOAT1;TC=unreal.TextureCompressionSettings;MA={}
TEN=(.355,.141,.095)      # el dokusunun düz teni, doğrusal: 161, 105, 86
@adim('Dokular')
def _():
    for ad in('T_BK_El_BC','T_BK_El_N'):
        t=iceri(KF+'Bisiklet/%s.png'%ad,KB_,ad);nr=ad.endswith('_N')
        for k,v in dict(srgb=not nr,compression_settings=TC.TC_NORMALMAP if nr else TC.TC_DEFAULT,max_texture_size=2048).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t,False);MA[ad]=t
YAN='float fr=pow(1.-saturate(dot(normalize(nw),normalize(cv))),4.);yan_=am*(.045*fr+c*float3(.10,.025,.012));'
@adim('Malzemeler')
def _():
    # el: ön hesaplı saçılmalı ten; bilekten gerisi kesilir (Bilek, Yon oyundan gelir)
    m=MatF('M_BK_El',KB_,blend_mode=unreal.BlendMode.BLEND_MASKED,shading_model=SM.MSM_PREINTEGRATED_SKIN,used_with_skeletal_mesh=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');cv=m.n('CameraVectorWS')
    b=m.n('VectorParameter',parameter_name='Bilek',default_value=unreal.LinearColor(0,0,0,0));y=m.n('VectorParameter',parameter_name='Yon',default_value=unreal.LinearColor(0,0,0,0));m.cik(m.h('return dot(wp-b,y)+4.5;',F1,wp=wp,b=b,y=y),'MP_OPACITY_MASK')
    t=m.n('TextureSample',texture=MA['T_BK_El_BC'],sampler_type=S.SAMPLERTYPE_COLOR);n=m.n('TextureSample',texture=MA['T_BK_El_N'],sampler_type=S.SAMPLERTYPE_NORMAL);m.cik(n,'MP_NORMAL','RGB');c=m.h('return t.rgb;',t=(t,'RGB'))
    m.cik(m.n('Constant',r=.52),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.36),'MP_SPECULAR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.h('return c*float3(.80,.34,.24);',c=c),'MP_SUBSURFACE_COLOR');m.cik(m.n('Constant',r=.5),'MP_OPACITY');isikla(m,c,wp,cam,nw,yan=YAN,cv=cv);m.bit();eal.save_loaded_asset(m.m,False);MA['El']=m.m
    # kol teni: aynı renk, hafif leke ve gözenek
    m=MatF('M_BK_Ten',KB_,shading_model=SM.MSM_PREINTEGRATED_SKIN);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('VertexNormalWS');cv=m.n('CameraVectorWS');uv=m.n('TextureCoordinate');vc=m.n('VertexColor')
    d=m.n('TextureSample',texture=INCE_,sampler_type=ALIN);u=m.h('return uv*float2(.9,2.);',unreal.CustomMaterialOutputType.CMOT_FLOAT2,uv=uv);mel.connect_material_expressions(u,'',d,'UVs')
    c=m.h('return float3(%g,%g,%g)*(.93+.14*d.b)*lerp(float3(.72,.60,.56),1.,k);'%TEN,d=(d,'RGB'),k=(vc,'G'))
    m.cik(m.n('Constant',r=.54),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.36),'MP_SPECULAR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.h('return c*float3(.80,.34,.24);',c=c),'MP_SUBSURFACE_COLOR');m.cik(m.n('Constant',r=.5),'MP_OPACITY');isikla(m,c,wp,cam,nw,yan=YAN,cv=cv);m.bit();eal.save_loaded_asset(m.m,False);MA['Ten']=m.m
    # tişört: soluk çizgili penye (1969), çizgiler kolu dolanır
    m=MatF('M_BK_Tisort',KB_,two_sided=True);wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('VertexNormalWS');cv=m.n('CameraVectorWS');uv=m.n('TextureCoordinate');vc=m.n('VertexColor');d=m.n('TextureSample',texture=INCE_,sampler_type=ALIN);u=m.h('return uv*float2(3.,9.);',unreal.CustomMaterialOutputType.CMOT_FLOAT2,uv=uv);mel.connect_material_expressions(u,'',d,'UVs')
    c=m.h('float x=uv.x*25.;float s=smoothstep(.0,.12,frac(x/3.6))*smoothstep(.36,.24,frac(x/3.6));float3 a=lerp(float3(.60,.57,.50),float3(.115,.165,.27),s);return a*(.86+.26*d.b)*lerp(.45,1.,k);',uv=uv,d=(d,'RGB'),k=(vc,'G'))
    m.cik(m.n('Constant',r=.93),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.2),'MP_SPECULAR');m.cik(m.n('Constant',r=0.),'MP_METALLIC');isikla(m,c,wp,cam,nw,yan='float fr=pow(1.-saturate(abs(dot(normalize(nw),normalize(cv)))),3.);yan_=am*c*fr*.55;',cv=cv);m.bit();eal.save_loaded_asset(m.m,False);MA['Tisort']=m.m
@adim('Modeller')
def _():
    sm_=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['kutu']={}
    for ad,L in(('SM_BK_OnKol',('Ten',)),('SM_BK_UstKol',('Ten','Tisort')),('SM_BK_Tut_Ince',('El','Ten')),('SM_BK_Tut_Kalin',('El','Ten'))):      # Tut: dondurmayı tutan el (a9_tutan_el.py)
        o=iceri(KF+'Bisiklet/%s.fbx'%ad,KB_,ad);z=o.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);o.set_editor_property('nanite_settings',z)
        for i,q in enumerate(o.get_editor_property('static_materials')): n_=str(q.get_editor_property('imported_material_slot_name'))+str(q.get_editor_property('material_slot_name'));a='Tisort' if 'Tisort' in n_ else 'El' if 'BK_El' in n_ else 'Ten';o.set_material(i,MA[a])
        sm_.remove_collisions(o);eal.save_loaded_asset(o,False);b=o.get_bounding_box();R['kutu'][ad]=[round(v,1) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)]
    unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    for ad in('SK_BK_El_Sag','SK_BK_El_Sol'):
        if eal.does_asset_exist(G+KB_+'/'+ad): eal.delete_asset(G+KB_+'/'+ad)      # üstüne aktarma eski (diske hiç yazılmamış) iskeleti geri getiriyordu: gz3, 05:45
        o=unreal.FbxImportUI();o.import_mesh=True;o.import_as_skeletal=True;o.mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH;o.import_materials=False;o.import_textures=False;o.import_animations=False;o.create_physics_asset=False;o.skeletal_mesh_import_data.normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
        ES=eal.load_asset('/Game/Aether9/Hands/Meshes/'+ad.replace('SK_BK_El','SK_HD_Ic'));o.skeleton=ES.get_editor_property('skeleton')      # aynı kemikler: eldivenli elin iskeleti (kendi iskeleti kaydedilmemişti, gz3 çöktü)
        t=unreal.AssetImportTask();t.filename=KF+'Bisiklet/%s.fbx'%ad;t.destination_path=G+KB_;t.destination_name=ad;t.automated=True;t.replace_existing=True;t.save=True;t.options=o;at.import_asset_tasks([t]);x=eal.load_asset(G+KB_+'/'+ad);L=[]
        for s in x.get_editor_property('materials'): s.set_editor_property('material_interface',MA['El']);L.append(s)
        x.set_editor_property('materials',L);eal.save_loaded_asset(x,False);sk_=x.get_editor_property('skeleton');yo_=sk_.get_path_name().split('.')[0];R.setdefault('iskelet_diskte',{})[ad]=[yo_,bool(eal.save_loaded_asset(sk_,False)) if '/Florida/' in yo_ else 'ortak'];b=x.get_bounds();R.setdefault('iskelet',{})[ad]=str(x.get_editor_property('skeleton'));R['kutu'][ad]=[round(v,1) for v in(b.origin.x,b.origin.y,b.origin.z,b.box_extent.x,b.box_extent.y,b.box_extent.z)]
for a_ in('SK_BK_El_Sag','SK_BK_El_Sol'):
    y_=R.get('iskelet_diskte',{}).get(a_,['?'])[0]
    if '/Florida/' in y_ and not os.path.exists(P+'Content/'+y_[len('/Game/'):]+'.uasset'): R['hata'].append('iskelet diskte yok '+y_)
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
