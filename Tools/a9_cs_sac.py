# City Sample insanlarının gerçek saç kartları -> FBX + PNG (yalnız bu laptopta kalır; UE-Only lisans, GitHub'a gitmez).   UnrealEditor.exe CitySampleDepo.uproject -ExecutePythonScript=...a9_cs_sac.py  -> Saved/Sac/
import unreal,os,json,traceback
S=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())+'Sac/';os.makedirs(S,exist_ok=True);R=dict(mesh=[],doku={},hata=[]);yaz=lambda: json.dump(R,open(S+'sac.json','w',encoding='utf-8'),ensure_ascii=False)
ar=unreal.AssetRegistryHelpers.get_asset_registry();ar.search_all_assets(True);gor=set();T=set()
def cik(o,f,ex):
    t=unreal.AssetExportTask()
    for k,v in dict(object=o,filename=f,automated=True,prompt=False,replace_identical=True,exporter=ex).items(): t.set_editor_property(k,v)
    return unreal.Exporter.run_asset_export_task(t)
for a in ar.get_assets_by_path('/Game/CitySampleCrowd',recursive=True):
    p=str(a.package_name);n=str(a.asset_name);c=str(a.asset_class_path.asset_name)
    try:
        if c=='StaticMesh' and 'CardsMesh' in n and n[-1] in '123' and n not in gor:
            gor.add(n);m=unreal.load_asset(p);o=unreal.FbxExportOption();o.collision=False;o.level_of_detail=False;ex=unreal.StaticMeshExporterFBX();t=unreal.AssetExportTask()
            for k,v in dict(object=m,filename=S+n+'.fbx',automated=True,prompt=False,replace_identical=True,exporter=ex,options=o).items(): t.set_editor_property(k,v)
            ok=unreal.Exporter.run_asset_export_task(t);b=m.get_bounding_box();M=[]
            for s in m.static_materials:
                i=s.material_interface
                if i: M.append(i.get_name());D={str(k):v.get_path_name() if v else None for k in unreal.MaterialEditingLibrary.get_texture_parameter_names(i) for v in[unreal.MaterialEditingLibrary.get_material_instance_texture_parameter_value(i,k) if isinstance(i,unreal.MaterialInstanceConstant) else None]};R['doku'][i.get_name()]=D;T|={v for v in D.values() if v}
            R['mesh'].append([p,ok,m.get_num_triangles(0),[round(v,2) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)],M])
    except Exception: R['hata'].append([n,traceback.format_exc()[-300:]])
yaz()
for q in sorted(T):
    if '/Engine/' in q: continue
    try: x=unreal.load_asset(q.split('.')[0]);R.setdefault('png',[]).append([q,cik(x,S+x.get_name()+'.png',unreal.TextureExporterPNG()),str(x.blueprint_get_size_x()) if hasattr(x,'blueprint_get_size_x') else ''])
    except Exception as e: R['hata'].append([q,str(e)[:200]])
R['bitti']=True;yaz();unreal.SystemLibrary.quit_editor()
