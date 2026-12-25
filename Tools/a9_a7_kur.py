# Kişisel donanım dolabı (sahibin A7L resmi). Rapor: Saved/A9_A7_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_e=open(_p+'Tools/a9_ex_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dunya malzemeleri')")[0])
def kaydet(): json.dump(R,open(P+'Saved/A9_A7_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
G='/Game/Aether9/Moonbase/';K=P+'Kaynak_Varliklar/Paket/A7L/';M1=unreal.CustomMaterialOutputType.CMOT_FLOAT1
@adim('Dolap malzemeleri')
def _():
    for a in('On','Arka','Dis','Ic'):
        t=iceri(K+'T_A7_%s.png'%a,'Textures','T_A7_'+a)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_DEFAULT,max_texture_size=2048,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP).items(): t.set_editor_property(k,v)
        eal.save_loaded_asset(t);m=Mat('M_A7_'+a,'Materials',two_sided=a=='Ic');s=m.n('TextureSample',texture=t)
        # Resimdeki gölge zaten renkte: taban rengi biraz açılır, oda ışığı üstüne biner. Altın vizör ve çıplak metal renginden bulunur.
        m.cik(m.h('return pow(max(c,0.),.88)*%s;'%('.92' if a=='On' else '.76*float3(1.,.985,.95)' if a=='Ic' else '.88'),c=s),'MP_BASE_COLOR')
        if a=='Ic': m.cik(m.h('return .86;',M1,c=s),'MP_ROUGHNESS');m.bit();continue      # kuru örgü kumaş
        m.cik(m.h('float al=saturate((c.r-c.b*1.9)*5.)*saturate((c.r-.10)*8.)*saturate(1.-(c.r-c.g*2.2)*6.);return %s;'%('al*.9' if a=='On' else '0.'),M1,c=s),'MP_METALLIC')
        m.cik(m.h('float al=saturate((c.r-c.b*1.9)*5.)*saturate((c.r-.10)*8.)*saturate(1.-(c.r-c.g*2.2)*6.);return lerp(%s,.22,al*%s);'%('.82' if a=='On' else '.6','1.' if a=='On' else '0.'),M1,c=s),'MP_ROUGHNESS');m.bit()
@adim('Giysi hortumu')
def _():
    m=Mat('M_A7_Celik','Materials',two_sided=False);m.cik(m.h('return float3(.46,.47,.48);'),'MP_BASE_COLOR');m.cik(m.h('return 1.;',M1),'MP_METALLIC');m.cik(m.h('return .38;',M1),'MP_ROUGHNESS');m.bit()
    m=Mat('M_A7_Hortum','Materials',two_sided=False);m.cik(m.h('return float3(.50,.46,.33);'),'MP_BASE_COLOR');m.cik(m.h('return 0.;',M1),'MP_METALLIC');m.cik(m.h('return .28;',M1),'MP_ROUGHNESS');m.bit()
@adim('Dolap modelleri')
def _():
    sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);R['mesh']=[]
    for a in('Dolap','Giysi','Kask','KapiSag','KapiSol','Ic','Hortum','HortumKivrik'):
        n='SM_A7_'+a;x=iceri(K+n+'.fbx','Meshes',n);z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z)
        [x.set_material(i,eal.load_asset(G+'Materials/'+str(q.material_slot_name).split('.')[0])) for i,q in enumerate(x.static_materials)]
        sms.remove_collisions(x);a=='Dolap' and sms.add_simple_collisions(x,unreal.ScriptCollisionShapeType.BOX);eal.save_loaded_asset(x);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),str(b.min),str(b.max)])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
