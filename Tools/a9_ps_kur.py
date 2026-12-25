# Gezegen savunması: şok dalgası sesi ve üç telsiz cümlesi. Rapor: Saved/A9_PS_Kur.json
import unreal,os,json,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());R={'hata':[],'ses':[]}
try:
    at=unreal.AssetToolsHelpers.get_asset_tools();eal=unreal.EditorAssetLibrary
    K=P+'Kaynak_Varliklar/08_Ses/'
    for d,D,f in[(K+'Savunma/','/Game/Aether9/Expedition/Audio','SW_PS_Sok'),(K+'Savunma/','/Game/Aether9/Expedition/Audio','SW_PS_Siren')]+[(K+'Telsiz/','/Game/_Project/Audio/A9/Telsiz','SW_A9_T_PS_'+n)for n in('Flash','Ten','Clear','Safe','Late','Hurt','False')]:
        t=unreal.AssetImportTask()
        for k,v in dict(filename=d+f+'.wav',destination_path=D,automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);x=eal.load_asset(D+'/'+f);R['ses'].append([f,x.get_editor_property('duration')]) if x else R['hata'].append(f)
    # alarm kutusu
    for n in('SM_PS_Alarm','SM_PS_AlarmKol'):
        t=unreal.AssetImportTask()
        for k,v in dict(filename=P+'Kaynak_Varliklar/Defense/'+n+'.fbx',destination_path='/Game/Aether9/Expedition/Meshes',automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        o=unreal.FbxImportUI();o.set_editor_property('import_materials',False);o.set_editor_property('import_textures',False);o.set_editor_property('import_as_skeletal',False);o.static_mesh_import_data.set_editor_property('combine_meshes',True);t.set_editor_property('options',o)
        at.import_asset_tasks([t]);x=eal.load_asset('/Game/Aether9/Expedition/Meshes/'+n)
        if not x: R['hata'].append(n);continue
        for i,q in enumerate(x.static_materials):
            y='/Game/Aether9/Expedition/Materials/M_'+str(q.material_slot_name).split('.')[0]
            x.set_material(i,eal.load_asset(y)) if eal.does_asset_exist(y) else R['hata'].append('yuva '+y)
        eal.save_loaded_asset(x);b=x.get_bounding_box();R['ses'].append([n,[round(v) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)]])
except Exception: R['hata'].append(traceback.format_exc())
R['bitti']=True;json.dump(R,open(P+'Saved/A9_PS_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1);unreal.SystemLibrary.quit_editor()
