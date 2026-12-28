# POSTA KUTUSU (Unreal): modeller, zarflar, altı mektup, sesler. Haritaya aktör koymaz: kutuları oyun getirir (A9Mailbox.cpp). Çiftliğin eski, çalışmayan kutusu SM_FL_CvBahce'den çıktı: o model ve ışığı da yenilenir.   Rapor: Saved/A9_PK_Kur.json
#   py Tools/a9_kos.py a9_pk_kur.py
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_PK_Kur'))
import glob
@adim('Kutu, zarflar, mektuplar')
def _():
    import glob;TC=unreal.TextureCompressionSettings;MT={}
    for ad in('Kutu','Zarf')+tuple('M%d'%i for i in range(6)):
        t=iceri(KF+'Posta/T_PK_%s.png'%ad,'Posta','T_PK_'+ad)
        for k,v in dict(srgb=True,compression_settings=TC.TC_BC7,max_texture_size=2048).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t,False);sayfa=ad[0]=='M';m=MatF('M_PK_'+ad,'Posta');wp=m.n('WorldPosition');cam=m.n('CameraPositionWS');nw=m.n('PixelNormalWS');s=m.n('TextureSample',texture=t)
        if sayfa:
            lp=m.n('LocalPosition');uv=m.h('return float2(.5-lp.y/100.,.5-lp.z/100.);',unreal.CustomMaterialOutputType.CMOT_FLOAT2,lp=lp);mel.connect_material_expressions(uv,'',s,'UVs');c=m.h('return lp.x>49.?s.rgb*.86:float3(.66,.62,.52);',lp=lp,s=(s,'RGB'))
        else: c=m.h('return max(s.rgb*.92,0.);',s=(s,'RGB'))
        m.cik(m.n('Constant',r=0.),'MP_METALLIC');m.cik(m.n('Constant',r=.5 if ad=='Kutu' else .9),'MP_ROUGHNESS');m.cik(m.n('Constant',r=.45 if ad=='Kutu' else .2),'MP_SPECULAR');isikla(m,c,wp,cam,nw);m.bit();eal.save_loaded_asset(m.m,False);MT[ad]=m.m
    for f in sorted(glob.glob(KF+'Posta/SM_PK_*.fbx')):
        ad=os.path.basename(f)[:-4];x=iceri(f,'Posta',ad);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);x.set_material(0,MT['Zarf' if 'Zarf' in ad else 'Kutu']);eal.save_loaded_asset(x,False);R.setdefault('model',[]).append(ad)
    x=iceri(KF+'Posta/SM_PK_Zarf6.fbx','Kasaba/Ciftlik','SM_CV_E_Mektup');z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);x.set_material(0,MT['Zarf']);sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    sms.remove_collisions(x);sms.add_simple_collisions(x,unreal.ScriptCollisionShapeType.BOX);x.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_DEFAULT);eal.save_loaded_asset(x,False);R['mektup']=sms.get_simple_collision_count(x)
@adim('Çiftliğin bahçesi')
def _():
    TC=unreal.TextureCompressionSettings;TA=unreal.TextureAddress;t=iceri(KF+'Ciftlik/T_FL_Cv.png','Kasaba/Ciftlik','T_FL_Cv')
    for k,v in dict(srgb=True,compression_settings=TC.TC_BC7,compression_no_alpha=False,max_texture_size=4096,address_x=TA.TA_CLAMP,address_y=TA.TA_CLAMP).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t,False);t=iceri(KF+'Ciftlik/T_FL_CvBahce_Isik.png','Kasaba/Ciftlik','T_FL_CvBahce_Isik')
    for k,v in dict(srgb=False,compression_settings=TC.TC_BC7,compression_no_alpha=False,max_texture_size=2048,address_x=TA.TA_CLAMP,address_y=TA.TA_CLAMP).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t,False);x=iceri(KF+'Ciftlik/SM_FL_CvBahce.fbx','Kasaba/Ciftlik','SM_FL_CvBahce');z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);x.set_material(0,unreal.load_asset(G+'Kasaba/Ciftlik/M_FL_CvBahce'));x.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);eal.save_loaded_asset(x,False)
@adim('Evin önündeki sokak')
def _():      # yalnız Florida'nın kendi kopyası (Modeller/SM_KB_FcYol) yenilenir; malzemesi aynı kalır
    y=G+'Modeller/SM_KB_FcYol';x=unreal.load_asset(y);mt=x.get_material(0);x=iceri(KF+'Posta/SM_KB_FcYol.fbx','Modeller','SM_KB_FcYol');z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);x.set_material(0,mt);x.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);eal.save_loaded_asset(x,False);R['sokak']=[mt.get_path_name() if mt else None,x.get_num_triangles(0)]
@adim('Sesler')
def _():
    for f in sorted(glob.glob(KF+'Posta/ses/SW_PK_*.wav')): w=iceri(f,'Posta',os.path.basename(f)[:-4]);eal.save_loaded_asset(w,False);R.setdefault('ses',[]).append(w.get_name())
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
