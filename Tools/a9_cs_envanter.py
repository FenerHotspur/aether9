# City Sample denetimi: depo projesindeki her modelin üçgeni (Nanite'siz yedek model), LOD sayısı, malzemesi, ölçüsü; her dokunun boyutu. Yalnız okur.
#   UnrealEditor-Cmd CitySampleDepo.uproject -ExecutePythonScript=".../a9_cs_envanter.py" -> Saved/CS_Envanter.json
import unreal,json,os
R=dict(model=[],iskelet=[],doku=[],sinif={},hata=[]);Y=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())+'CS_Envanter.json'
def yaz(): json.dump(R,open(Y,'w',encoding='utf-8'),ensure_ascii=False)
ar=unreal.AssetRegistryHelpers.get_asset_registry();ar.search_all_assets(True);sm=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);n=0
for a in ar.get_assets_by_path('/Game',recursive=True):
    c=str(a.asset_class_path.asset_name);R['sinif'][c]=R['sinif'].get(c,0)+1;p=str(a.package_name)
    try:
        if c=='StaticMesh':
            m=unreal.load_asset(p);b=m.get_bounding_box();k=sm.get_lod_count(m);R['model'].append([p,[m.get_num_triangles(i) for i in range(k)],bool(m.get_editor_property('nanite_settings').enabled),[round(v) for v in(b.max-b.min).to_tuple()],m.get_num_sections(0)])
        elif c=='SkeletalMesh': m=unreal.load_asset(p);R['iskelet'].append([p,len(m.materials)])
        elif c=='Texture2D': R['doku'].append([p,str(a.get_tag_value('Dimensions'))])
    except Exception as e: R['hata'].append([p,str(e)[:120]])
    n+=1
    if n%200==0: yaz();unreal.SystemLibrary.collect_garbage()
R['bitti']=True;yaz()
