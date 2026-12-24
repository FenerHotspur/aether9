# Görev tableti dokuları. Rapor: Saved/A9_TAB_Kur.json
import unreal,json
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());R={}
try:
    for ad in ('T_A9_Tablet','T_A9_Tablet_Cam','T_A9_Tablet_Yansi','T_A9_Tablet_Lamba','T_A9_Tablet_Ay'):
        t=unreal.AssetImportTask()
        for k,v in dict(filename=P+'Kaynak_Varliklar/Menu/'+ad+'.png',destination_path='/Game/_Project/UI/Menu',automated=True,replace_existing=True,save=False).items(): t.set_editor_property(k,v)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);x=unreal.EditorAssetLibrary.load_asset('/Game/_Project/UI/Menu/'+ad)
        for k,v in dict(compression_settings=unreal.TextureCompressionSettings.TC_BC7,mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,lod_group=unreal.TextureGroup.TEXTUREGROUP_UI,never_stream=True,srgb=True).items(): x.set_editor_property(k,v)
        R[ad]=[x.blueprint_get_size_x(),x.blueprint_get_size_y(),unreal.EditorAssetLibrary.save_loaded_asset(x)]
    R['bitti']=True
except Exception as e: R['hata']=str(e)
json.dump(R,open(P+'Saved/A9_TAB_Kur.json','w'))
