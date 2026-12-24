# Sahibin salt okunur varlık denetimi (Tools/aether9_asset_audit.py), belleği boşaltarak. Hiçbir varlığı değiştirmez, kaydetmez.
import unreal,sys,json,csv,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());sys.path.insert(0,P+'Tools');import aether9_asset_audit as A
o=dict(ozet={},hata=[],bulgu=[])
F={'Texture2D':A.audit_texture,'StaticMesh':A.audit_static_mesh,'Material':A.audit_material}
for i,d in enumerate(unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game',recursive=True)):
    c=str(d.asset_class_path.asset_name)
    if c not in F: continue
    try: v=F[c](d,d.get_asset())
    except Exception as e: o['hata'].append([str(d.package_name),str(e)[:160]]);continue
    o['ozet'][c]=o['ozet'].get(c,0)+1
    for k in v['flags']: k=k.split('(')[0];o['ozet'][k]=o['ozet'].get(k,0)+1
    if v['flags']: v.pop('recommendation');o['bulgu'].append(v)
    if i%150==0: unreal.SystemLibrary.collect_garbage()
json.dump(o,open(P+'Saved/A9_Denetim.json','w'),indent=0,default=str);unreal.SystemLibrary.quit_editor()
