# Yaşam alanı paketi (sahibin 25 Aralık resimleri): çarklı basınç kapısı. Rapor: Saved/A9_HP_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_HP_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Moonbase/';K=P+'Kaynak_Varliklar/Paket/Habitat/';M1=unreal.CustomMaterialOutputType.CMOT_FLOAT1
@adim('Malzemeler')
def _():
    t=iceri(K+'T_HP_Kapi.png','Textures','T_HP_Kapi')
    for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_DEFAULT,max_texture_size=1024,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
    eal.save_loaded_asset(t);m=Mat('M_HP_Kapi','Materials',two_sided=False);s=m.n('TextureSample',texture=t)
    m.cik(m.h('return pow(max(c,0.),.92)*.88;',c=s),'MP_BASE_COLOR');m.cik(m.h('return .15;',M1),'MP_METALLIC')
    m.cik(m.h('return lerp(.72,.46,saturate(dot(c,float3(.3,.6,.1))*1.4));',M1,c=s),'MP_ROUGHNESS');m.bit()
    m=Mat('M_HP_Celik','Materials',two_sided=False);m.cik(m.h('return float3(.42,.43,.44);'),'MP_BASE_COLOR');m.cik(m.h('return 1.;',M1),'MP_METALLIC');m.cik(m.h('return .36;',M1),'MP_ROUGHNESS');m.bit()
@adim('Modeller')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['mesh']=[]
    for n in('SM_HP_Kapi','SM_HP_Cark'):
        x=iceri(K+n+'.fbx','Meshes',n);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z)
        [x.set_material(i,eal.load_asset(G+'Materials/M_'+str(q.material_slot_name).split('.')[0])) for i,q in enumerate(x.static_materials)]
        sms.remove_collisions(x);n=='SM_HP_Kapi' and sms.add_simple_collisions(x,unreal.ScriptCollisionShapeType.BOX);eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),str(b.min),str(b.max)])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
