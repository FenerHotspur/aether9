# Eski şehrin zemini: elimizdeki UE paketlerinin zemin dokularını görmek için PNG olarak dışa yazar -> Saved/zem_tex/*.png (GitHub'a gitmez). Varlıkları değiştirmez.
#   UnrealEditor.exe Aether9.uproject -ExecCmds="py C:/.../Tools/a9_es_bak.py"
import unreal,json,os,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());O=P+'Saved/zem_tex/';os.makedirs(O,exist_ok=True);R=dict(yazilan=[],hata=[])
AD=['CityPark/Textures/Ground/T_Ground0%d_%s'%(i,k) for i in(1,2,3,5) for k in'DN']+['CityPark/Textures/Road/'+a for a in('T_ParkPath01_D','T_LeakDecal01_D','T_RoadDecal_D','T_Asphalt_D','T_Border01_D')]+['CityPark/Textures/Ground/T_DryLeaves_D','Downtown_West/Textures/Ground_Landscape/T_sand_albedo','RuralAustralia/Landscape/Textures/T_Ground_Leaves_01_CA']
try:
    unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game/CityPark/Textures','/Game/Downtown_West/Textures'],True)
    for a in AD:
        t=unreal.load_asset('/Game/'+a)
        if not t: R['hata'].append('yok '+a);continue
        k=unreal.AssetExportTask();n=O+a.split('/')[-1]+'.png'
        for x,y in dict(object=t,filename=n,automated=True,prompt=False,replace_identical=True,exporter=unreal.TextureExporterPNG()).items(): k.set_editor_property(x,y)
        (R['yazilan'] if unreal.Exporter.run_asset_export_task(k) else R['hata']).append(a)
except Exception: R['hata'].append(traceback.format_exc()[-900:])
json.dump(R,open(P+'Saved/A9_ES_Bak.json','w',encoding='utf-8'),ensure_ascii=False,indent=1);unreal.SystemLibrary.quit_editor()
