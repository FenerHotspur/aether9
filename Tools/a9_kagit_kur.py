# Arşiv kâğıdını içeri alır: /Game/_Project/UI/Menu/T_A9_Kagit
import unreal,os,json,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());o=dict(hata=[],bitti=False)
try:
    for ad in('T_A9_Kagit','T_A9_TabletCerceve','T_A9_TabletCam','T_A9_MenuSimge'):
        t=unreal.AssetImportTask()
        for k,v in dict(filename=P+'Kaynak_Varliklar/Arayuz/%s.png'%ad,destination_path='/Game/_Project/UI/Menu',destination_name=ad,replace_existing=True,automated=True,save=True).items(): t.set_editor_property(k,v)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);a=unreal.load_asset('/Game/_Project/UI/Menu/'+ad)
        for k,v in dict(srgb=True,compression_settings=unreal.TextureCompressionSettings.TC_BC7,lod_group=unreal.TextureGroup.TEXTUREGROUP_UI,never_stream=True,mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS).items(): a.set_editor_property(k,v)
        unreal.EditorAssetLibrary.save_loaded_asset(a);o[ad]=[a.blueprint_get_size_x(),a.blueprint_get_size_y()]
except Exception: o['hata'].append(traceback.format_exc())
o['bitti']=True;json.dump(o,open(P+'Saved/A9_KAGIT_Kur.json','w'),indent=1)
unreal.SystemLibrary.quit_editor()
