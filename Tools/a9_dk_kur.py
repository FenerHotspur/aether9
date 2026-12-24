# Dokunulan eşyalar: kahve malzemesi ve sesler. Rapor: Saved/A9_DK_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_DK_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
PE='*ResolvedView.OneOverPreExposure';G='/Game/Aether9/Moonbase/';M1=unreal.CustomMaterialOutputType.CMOT_FLOAT1
@adim('Kahve')
def _():
    m=Mat('M_LN_Kahve','Materials');uv=m.n('TextureCoordinate')
    # Koyu kahve, kenarda daha açık ince film. Işık odada önceden piştiği için küçük bir ortam payı kendinden gelir.
    m.cik(m.h('float r=length(uv-.5)*2.;return lerp(float3(.030,.012,.005),float3(.16,.075,.030),smoothstep(.80,1.,r));',uv=uv),'MP_BASE_COLOR');m.cik(m.h('return .06;',M1),'MP_ROUGHNESS')
    m.cik(m.h('float r=length(uv-.5)*2.;return lerp(float3(.030,.012,.005),float3(.16,.075,.030),smoothstep(.80,1.,r))*Guc*.45'+PE+';',uv=uv,Guc=m.sp('Guc',1)),'MP_EMISSIVE_COLOR');m.bit()
@adim('Dokunma sesleri')
def _():
    S=P+'Kaynak_Varliklar/08_Ses/Dokunma/';R['ses']=[]
    for f in sorted(os.listdir(S)):
        t=unreal.AssetImportTask()
        for k,v in dict(filename=S+f,destination_path=G+'Audio',automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);R['ses'].append([f,bool(eal.load_asset(G+'Audio/'+f[:-4]))])
@adim('Carpisma')
def _():
    # Çarpışması olmayan eşya fizikle yürümez: ele alınır ama yerinden kalkmaz (24 Aralık 2026, fincan).
    SME=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['carpisma']=[]
    L=[a.split('.')[0] for a in eal.list_assets(G+'Meshes',False) if '/SM_LN_Fincan' in a or '/SM_LN_Tas' in a or any('/SM_AL_'+k+'.' in a for k in('Osiloskop','Dozimetre','Telsiz','Kartus','Tup'))]
    for a in sorted(L):
        x=eal.load_asset(a);s0=SME.get_simple_collision_count(x);c0=SME.get_convex_collision_count(x)
        if s0+c0==0: SME.add_simple_collisions(x,unreal.ScriptCollisionShapeType.CYLINDER if 0 else unreal.ScriptCollisionShapeType.NDOP18);eal.save_loaded_asset(x,False)
        R['carpisma'].append([a.split('/')[-1],s0,c0,SME.get_simple_collision_count(x),SME.get_convex_collision_count(x),str(x.get_editor_property('body_setup').get_editor_property('collision_trace_flag'))])
R['bitti']=True;kaydet()
unreal.SystemLibrary.quit_editor()
