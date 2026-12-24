# Sahibin eşyaları (osiloskop, dozimetre, kartuş, telsiz, tablet, numune tüpü). Rapor: Saved/A9_AL_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_AL_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
PE='*ResolvedView.OneOverPreExposure';G='/Game/Aether9/Moonbase/';K=P+'Kaynak_Varliklar/Alet/';M1=unreal.CustomMaterialOutputType.CMOT_FLOAT1;AD=('Osiloskop','Dozimetre','Kartus','Telsiz','Tablet','Tup')
@adim('Esya malzemeleri')
def _():
    for a in AD:
        t=iceri(K+'Doku/T_AL_%s.png'%a,'Textures','T_AL_'+a)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,max_texture_size=1024).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);m=Mat('M_AL_'+a,'Materials',two_sided=False);s=m.n('TextureSample',texture=t);n=m.n('VertexNormalWS')
        c=m.h('return c*.92;',c=(s,'RGB') if 0 else s);m.cik(c,'MP_BASE_COLOR');m.cik(s,'MP_METALLIC','A')
        m.cik(m.h('float l=dot(c,float3(.3,.59,.11));return clamp(.62-.22*l-.18*a,.25,.9);',M1,c=s,a=m.h('return 0.;',M1)),'MP_ROUGHNESS')
        # Seyir odasının pişmiş ışığı bu eşyalara kabaca üstten gelir; başka yerde Guc sıfırdır, yalnız gerçek ışıklar aydınlatır.
        m.cik(m.h('return c*(1.05+.55*n.z)*float3(1.,.965,.91)*Guc*Olcek'+PE+';',c=c,n=n,Guc=m.sp('Guc',0),Olcek=m.sp('Olcek',.40)),'MP_EMISSIVE_COLOR');m.bit()
@adim('Esya modelleri')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['mesh']=[]
    for a in AD:
        n='SM_AL_'+a;x=iceri(K+'Modeller/'+n+'.fbx','Meshes',n);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z);x.set_material(0,eal.load_asset(G+'Materials/M_AL_'+a))
        sms.remove_collisions(x);sms.add_simple_collisions(x,unreal.ScriptCollisionShapeType.BOX);eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),str(b.min),str(b.max)])
R['bitti']=True;kaydet()
