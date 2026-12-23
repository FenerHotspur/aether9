# İşaret dilinin yeni sesi: "olmaz" (kilitli ya da kullanılamaz). Rapor: Saved/A9_SEM_Kur.json
import unreal,json,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());R={'hata':[]}
try:
    t=unreal.AssetImportTask()
    for k,v in dict(filename=P+'Kaynak_Varliklar/08_Ses/SW_A9_Olmaz.wav',destination_path='/Game/_Project/Audio/A9',automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);R['ses']=[str(x) for x in t.imported_object_paths]
except Exception: R['hata'].append(traceback.format_exc())
R['bitti']=True;json.dump(R,open(P+'Saved/A9_SEM_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
