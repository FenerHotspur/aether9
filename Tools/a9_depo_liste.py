# Depo projesinin yükleme yapmadan çıkarılan listesi: her modelin üçgeni, LOD sayısı, boyu, Nanite bayrağı ve bağlı malzeme/dokuları varlık kaydından okunur (saniyeler sürer).
#   UnrealEditor-Cmd.exe <depo>.uproject -run=pythonscript -script="...a9_depo_liste.py"  ->  Saved/Katalog/liste.json
import unreal,json,os
S=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())+'Katalog/';os.makedirs(S,exist_ok=True)
ar=unreal.AssetRegistryHelpers.get_asset_registry();ar.search_all_assets(True);R=dict(model=[],diger={},hata=[])
op=unreal.AssetRegistryDependencyOptions(include_soft_package_references=False,include_hard_package_references=True)
def bag(p):
    try: return [str(x) for x in (ar.get_dependencies(p,op) or []) if str(x).startswith('/Game')]
    except Exception as e: R['hata'].append(str(e)[:120]);return []
for a in ar.get_assets_by_path('/Game',recursive=True):
    s=str(a.asset_class_path.asset_name);p=str(a.package_name)
    if s in('StaticMesh','SkeletalMesh'):
        t={k:str(a.get_tag_value(k)) for k in('Triangles','LODs','ApproxSize','NaniteEnabled','Vertices') if a.get_tag_value(k) is not None};R['model'].append([p,s,t,bag(p)])
    elif s in('Texture2D','Material','MaterialInstanceConstant','AnimSequence','Blueprint'): R['diger'].setdefault(s,[]).append([p,str(a.get_tag_value('Dimensions') or ''),bag(p) if s in('Material','MaterialInstanceConstant') else []])
    else: R['diger'].setdefault(s,[]).append([p])
json.dump(R,open(S+'liste.json','w',encoding='utf-8'),ensure_ascii=False);print('LISTE',len(R['model']))
