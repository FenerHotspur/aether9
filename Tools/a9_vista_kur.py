# İstasyondan görünen gerçek Dünya: şerit dokuları ve gök kubbesi malzemesi (Tools/a9_er_kur.py'nin aynı adımı). Rapor: Saved/A9_VISTA_Kur.json
import unreal,json,traceback
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_V={'hata':[],'doku':[]}
try:
    T=unreal.TextureCompressionSettings
    for ad,ek,c,srgb,mx in [('T_A9_Vista_%d'%i,'.jpg',T.TC_DEFAULT,True,8192) for i in range(4)]+[('T_A9_VistaGece','.png',T.TC_GRAYSCALE,False,8192),('T_A9_VistaIz','.png',T.TC_MASKS,False,2048)]:
        t=unreal.AssetImportTask()
        for k,v in dict(filename=_p+'Kaynak_Varliklar/Dunya/Vista/'+ad+ek,destination_path='/Game/Aether9/Expedition/Vista',destination_name=ad,automated=True,replace_existing=True,save=False).items(): t.set_editor_property(k,v)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);x=unreal.EditorAssetLibrary.load_asset('/Game/Aether9/Expedition/Vista/'+ad)
        for k,v in dict(srgb=srgb,compression_settings=c,max_texture_size=mx,never_stream=True,lod_group=unreal.TextureGroup.TEXTUREGROUP_CINEMATIC,address_x=unreal.TextureAddress.TA_CLAMP if 'Vista_' in ad else unreal.TextureAddress.TA_WRAP,address_y=unreal.TextureAddress.TA_WRAP if 'Iz' in ad else unreal.TextureAddress.TA_CLAMP).items():
            try: x.set_editor_property(k,v)
            except Exception as e: _V['hata'].append('%s %s %s'%(ad,k,e))
        unreal.EditorAssetLibrary.save_loaded_asset(x);_V['doku'].append([ad,x.blueprint_get_size_x(),x.blueprint_get_size_y()])
except Exception: _V['hata'].append(traceback.format_exc())
json.dump(_V,open(_p+'Saved/A9_VISTA_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
_e=open(_p+'Tools/a9_er_kur.py',encoding='utf-8').read()
exec(_e.split("@adim('Dokular')")[0])
def kaydet(): json.dump(dict(_V,kubbe=R),open(_p+'Saved/A9_VISTA_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
exec('def tx('+_e.split('\ndef tx(')[1].split('\n# ------------------------------------------------ okyanus')[0])
kaydet()
