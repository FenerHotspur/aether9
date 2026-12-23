# Dünya radyosu sesleri: Kaynak_Varliklar/08_Ses/Radyo -> /Game/Aether9/Radio. Tekrar çalıştırılabilir. Rapor: Saved/A9_RD_Kur.json
import unreal, os, json, traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); S=P+'Kaynak_Varliklar/08_Ses/Radyo/'; D='/Game/Aether9/Radio'
eal=unreal.EditorAssetLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); R=dict(ses=[],hata=[])
for f in sorted(os.listdir(S)):
    if f.rsplit('.',1)[-1] not in('ogg','wav'): continue
    try:
        t=unreal.AssetImportTask()
        for k,v in dict(filename=S+f,destination_path=D,automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]); a=eal.load_asset(D+'/'+f.rsplit('.',1)[0])
        if not a: R['hata'].append(f); continue
        # Parça parça okunur: uzun müzik bellekte açılmaz.
        for k,v in(('looping','Parazit' in f),('sound_asset_compression_type',unreal.SoundAssetCompressionType.BINK_AUDIO),('loading_behavior',unreal.SoundWaveLoadingBehavior.LOAD_ON_DEMAND)):
            try: a.set_editor_property(k,v)
            except Exception as e: R['hata'].append(f+' '+k+' '+str(e)[:90])
        eal.save_loaded_asset(a,False); R['ses'].append([f,round(a.get_editor_property('duration'),1)])
    except Exception: R['hata'].append(f+' '+traceback.format_exc()[-200:])
R['bitti']=True; json.dump(R,open(P+'Saved/A9_RD_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
