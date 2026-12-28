# Ana ekranın Dünya ve Mars levhaları: Kaynak_Varliklar/AnaMenu -> /Game/_Project/UI/Menu (iki YENİ varlık; var olanlara dokunulmaz)      Rapor: Saved/A9_MenuDunya.json
import unreal,os,json,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());O=dict(hata=[],doku=[]);eal=unreal.EditorAssetLibrary;D='/Game/_Project/UI/Menu'
try:
    for ad in('T_A9_Menu_Dunya','T_A9_Menu_Mars'):
        t=unreal.AssetImportTask()
        for k,v in dict(filename=P+'Kaynak_Varliklar/AnaMenu/%s.png'%ad,destination_path=D,destination_name=ad,automated=True,replace_existing=True,save=False).items(): t.set_editor_property(k,v)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);x=eal.load_asset(D+'/'+ad)
        for k,v in dict(compression_settings=unreal.TextureCompressionSettings.TC_BC7,mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,lod_group=unreal.TextureGroup.TEXTUREGROUP_UI,never_stream=True,srgb=True).items(): x.set_editor_property(k,v)
        eal.save_loaded_asset(x,False);O['doku'].append([ad,x.blueprint_get_size_x(),x.blueprint_get_size_y()])
except Exception: O['hata'].append(traceback.format_exc())
O['bitti']=True;json.dump(O,open(P+'Saved/A9_MenuDunya.json','w'),indent=1);unreal.SystemLibrary.quit_editor()
