# Arşiv kâğıdını içeri alır: /Game/_Project/UI/Menu/T_A9_Kagit
import unreal,os,json,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());o=dict(hata=[],bitti=False)
try:
    t=unreal.AssetImportTask()
    for k,v in dict(filename=P+'Kaynak_Varliklar/Arayuz/T_A9_Kagit.png',destination_path='/Game/_Project/UI/Menu',destination_name='T_A9_Kagit',replace_existing=True,automated=True,save=True).items(): t.set_editor_property(k,v)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);a=unreal.load_asset('/Game/_Project/UI/Menu/T_A9_Kagit')
    for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,lod_group=unreal.TextureGroup.TEXTUREGROUP_UI,never_stream=True).items(): a.set_editor_property(k,v)
    unreal.EditorAssetLibrary.save_loaded_asset(a);o['boy']=[a.blueprint_get_size_x(),a.blueprint_get_size_y()]
except Exception: o['hata'].append(traceback.format_exc())
o['bitti']=True;json.dump(o,open(P+'Saved/A9_KAGIT_Kur.json','w'),indent=1)
unreal.SystemLibrary.quit_editor()
