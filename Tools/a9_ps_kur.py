# Gezegen savunması: şok dalgası sesi ve üç telsiz cümlesi. Rapor: Saved/A9_PS_Kur.json
import unreal,os,json,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());R={'hata':[],'ses':[]}
try:
    at=unreal.AssetToolsHelpers.get_asset_tools();eal=unreal.EditorAssetLibrary
    K=P+'Kaynak_Varliklar/08_Ses/'
    for d,D,f in[(K+'Savunma/','/Game/Aether9/Expedition/Audio','SW_PS_Sok')]+[(K+'Telsiz/','/Game/_Project/Audio/A9/Telsiz','SW_A9_T_PS_'+n)for n in('Flash','Ten','Clear')]:
        t=unreal.AssetImportTask()
        for k,v in dict(filename=d+f+'.wav',destination_path=D,automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);x=eal.load_asset(D+'/'+f);R['ses'].append([f,x.get_editor_property('duration')]) if x else R['hata'].append(f)
except Exception: R['hata'].append(traceback.format_exc())
R['bitti']=True;json.dump(R,open(P+'Saved/A9_PS_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1);unreal.SystemLibrary.quit_editor()
