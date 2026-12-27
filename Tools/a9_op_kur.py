# SON YAYIN ve FUTURE CITY'nin evi: sesler (SW_OP_*), 8 Kasim 1968'in Ay'i (M_OP_Ay) ve ornek evin ici (SM_FI_Oda, M_FI_Esya; isik haritasi a9_oda_pisir.py fi).  Rapor: Saved/A9_OP_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_TN=open(_p+'Tools/a9_tn_kur.py',encoding='utf-8').read()
exec(_TN[:_TN.index("@adim('Malzemeler')")]);R['hata']=[]
def kaydet(): json.dump(R,open(P+'Saved/A9_OP_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
@adim('Acilis sesleri')
def _():
    for f in('Ugultu','Zil','Kahve','Vur','Kol'):
        f='SW_OP_'+f;t=unreal.AssetImportTask()
        for k,v in dict(filename=P+'Kaynak_Varliklar/08_Ses/Expedition/%s.wav'%f,destination_path='/Game/Aether9/Expedition/Audio',automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);w=eal.load_asset('/Game/Aether9/Expedition/Audio/'+f)
        if not w: R['hata'].append('ses '+f);continue
        if f in('SW_OP_Ugultu','SW_OP_Kol'): w.set_editor_property('looping',True);eal.save_loaded_asset(w)
@adim('Ay')
def _():
    t=iceri(P+'Kaynak_Varliklar/Yuzey/T_OP_Ay.png','Textures','T_OP_Ay')
    for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,compression_no_alpha=False,max_texture_size=1024,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);m=Mat('M_OP_Ay','Materials',shading_model=unreal.MaterialShadingModel.MSM_UNLIT,blend_mode=unreal.BlendMode.BLEND_ADDITIVE,two_sided=True);s=m.n('TextureSample',texture=t)
    b=m.n('ScalarParameter',parameter_name='Isik',default_value=1.,use_custom_primitive_data=True,primitive_data_index=0);k=m.n('ScalarParameter',parameter_name='Alcak',default_value=0.,use_custom_primitive_data=True,primitive_data_index=1)
    m.cik(m.h('return s.rgb*s.a*b*lerp(float3(1.,.98,.93),float3(1.,.62,.30),k)*lerp(.55,1.9,Safak.x)*Nit.x;',s=(s,'RGBA'),b=b,k=k,mp=('Nit','Safak')),'MP_EMISSIVE_COLOR');m.cik(m.h('return s.a;',M1,s=(s,'RGBA')),'MP_OPACITY');m.bit()
@adim('Ornek evin ici')
def _():
    TC=unreal.TextureCompressionSettings;LIN=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR;i=_TN.index("    for kod,kls,yon,met in(('AO','Atesleme'");j=_TN.index('    # OS',i);b=_TN[i:j];h=b.index('\n');exec("if 1:\n    for kod,kls,yon,met in(('FI','FutureIc',-10.,0.),('MG','MayGaraj',170.,0.)):"+b[h:].replace('EU=2.0)','EU=2.0,FI=2.1,MG=1.3)'),dict(globals(),TC=TC,LIN=LIN))
    for kls,kod in(('FutureIc','FI'),('MayGaraj','MG')):
        x=iceri(P+'Kaynak_Varliklar/Paket/%s/SM_%s_Oda.fbx'%(kls,kod),'Meshes','SM_%s_Oda'%kod);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);x.set_material(0,eal.load_asset(G+'Materials/M_%s_Esya'%kod));sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);sms.remove_collisions(x);eal.save_loaded_asset(x);b=x.get_bounding_box();R[kod]=[x.get_num_triangles(0),str(b.min),str(b.max),x.get_num_uv_channels(0) if hasattr(x,'get_num_uv_channels') else '']
@adim('MAY sirketinin garaji')
def _():
    # Tools/a9_my_depo.py + a9_oda_pisir.py (gunes bu yonde); doku MAY'in garajinin aynisidir, ikinci kez yuklenmez
    if not os.path.exists(P+'Kaynak_Varliklar/Paket/MayDepo/T_MY_Isik.png'): raise Exception('MayDepo pismedi')
    TC=unreal.TextureCompressionSettings;LIN=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR;i=_TN.index("    for kod,kls,yon,met in(('AO','Atesleme'");j=_TN.index('    # OS',i);b=_TN[i:j];h=b.index('\n');a="t=iceri(P+'Kaynak_Varliklar/Paket/%s/T_%s_%s.png'%(kls,kod,ad),'Textures','T_%s_%s'%(kod,ad))";assert b.count(a)==1
    exec("if 1:\n    for kod,kls,yon,met in(('MY','MayDepo',80.,0.),):"+b[h:].replace('EU=2.0)','EU=2.0,MY=1.3)').replace(a,"t=eal.load_asset(G+'Textures/T_MG_Esya') if ad=='Esya' else "+a[2:]),dict(globals(),TC=TC,LIN=LIN))
    x=iceri(P+'Kaynak_Varliklar/Paket/MayDepo/SM_MY_Oda.fbx','Meshes','SM_MY_Oda');z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);x.set_material(0,eal.load_asset(G+'Materials/M_MY_Esya'));sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);sms.remove_collisions(x);eal.save_loaded_asset(x);b=x.get_bounding_box();R['MY']=[x.get_num_triangles(0),str(b.min),str(b.max)]
R['bitti']=True;kaydet()
