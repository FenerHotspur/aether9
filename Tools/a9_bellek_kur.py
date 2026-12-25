# İstasyon belleği: Ay dokuları akışa alınır (Ay sahnesinde A9MoonMaps::Hold tam tutar). Gök ışığı küp dokusunu kimin kullandığını raporlar.
# Rapor: Saved/A9_Bellek_Kur.json     Geri alma: never_stream eski değerleri raporda "once".
import unreal,json,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());eal=unreal.EditorAssetLibrary;R={'hata':[],'once':{},'sonra':{}}
def kaydet(): json.dump(R,open(P+'Saved/A9_Bellek_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
try:
    for y in('/Game/_Project/Orbit/T_A9_Ay_Albedo','/Game/_Project/Orbit/T_A9_Ay_Normal','/Game/_Project/Orbit/T_A9_Ay_Egim','/Game/_Project/Art/Textures/Ay/T_A9_Bolge_Normal','/Game/_Project/Art/Textures/Ay/T_A9_Bolge_Renk'):
        t=eal.load_asset(y)
        if not t: R['hata'].append('yok '+y);continue
        g=t.get_editor_property;R['once'][y]=[g('never_stream'),str(g('mip_gen_settings')),t.blueprint_get_size_x(),t.blueprint_get_size_y()]
        t.set_editor_property('never_stream',False);eal.save_loaded_asset(t);R['sonra'][y]=g('never_stream')
    ar=unreal.AssetRegistryHelpers.get_asset_registry();o=unreal.AssetRegistryDependencyOptions(True,True,False,False,False)
    ar.search_all_assets(True)
    for y in('/Engine/MapTemplates/Sky/DaylightAmbientCubemap','/Engine/EngineResources/DaylightAmbientCubemap'):
        R['kullanan '+y]=[str(x) for x in (ar.get_referencers(y,o) or [])]
except Exception: R['hata'].append(traceback.format_exc())
R['bitti']=True;kaydet()
