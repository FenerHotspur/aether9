# City Sample insanlarından 1969'a uyan parçalar: gömlek+kravat, yelek, ceket, boğazlı kazak, pantolon, etek, elbise, oxford, yüzler -> FBX + PNG.
# Yalnız bu laptopta kalır (UE-Only lisans, GitHub'a gitmez).   UnrealEditor.exe CitySampleDepo.uproject -ExecutePythonScript=...a9_cs_insan.py  -> Saved/Insan/
import unreal,os,json,traceback
S=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())+'Insan/';os.makedirs(S,exist_ok=True);R=dict(mesh=[],mat={},png=[],hata=[]);yaz=lambda: json.dump(R,open(S+'insan.json','w',encoding='utf-8'),ensure_ascii=False,default=str)
ar=unreal.AssetRegistryHelpers.get_asset_registry();ar.search_all_assets(True);T=set();MEL=unreal.MaterialEditingLibrary
YOK=('jeans','buttonOpen','croppedJacket','longSleevedTee','crewneck')
def cik(o,f,ex,op=None):
    if op:      # malzeme pişirme kapalı: yüzde motoru düşürüyor
        try: op.set_editor_property('bake_material_inputs',unreal.FbxMaterialBakeMode.DISABLED)
        except Exception as e: R['hata'].append(['pisirme',str(e)[:200],str([x for x in dir(op) if 'bake' in x or 'export' in x])]);yaz()
    t=unreal.AssetExportTask()
    for k,v in dict(object=o,filename=f,automated=True,prompt=False,replace_identical=True,exporter=ex,**({'options':op} if op else {})).items(): t.set_editor_property(k,v)
    return unreal.Exporter.run_asset_export_task(t)
def mat(i):
    if not i or i.get_name() in R['mat']: return
    D=dict(yol=i.get_path_name(),ust=None,doku={},vek={},ska={})
    try:
        if isinstance(i,unreal.MaterialInstanceConstant):
            D['ust']=str(i.get_editor_property('parent').get_path_name())
            for k in MEL.get_texture_parameter_names(i):
                v=MEL.get_material_instance_texture_parameter_value(i,k);D['doku'][str(k)]=v.get_path_name() if v else None
            for k in MEL.get_vector_parameter_names(i): v=MEL.get_material_instance_vector_parameter_value(i,k);D['vek'][str(k)]=[round(v.r,3),round(v.g,3),round(v.b,3)]
            for k in MEL.get_scalar_parameter_names(i): D['ska'][str(k)]=round(MEL.get_material_instance_scalar_parameter_value(i,k),3)
    except Exception as e: R['hata'].append([i.get_name(),str(e)[:200]])
    R['mat'][i.get_name()]=D;T.update(v for v in D['doku'].values() if v)
for a in sorted(ar.get_assets_by_path('/Game/CitySampleCrowd',recursive=True),key=lambda a:('FaceMesh' in str(a.asset_name),str(a.package_name))):
    p=str(a.package_name);n=str(a.asset_name);c=str(a.asset_class_path.asset_name)
    try:
        if c=='SkeletalMesh':
            if '/OverWeight/' in p or '/UnderWeight/' in p or any(k in n for k in YOK): continue
            m=unreal.load_asset(p)
            if os.path.exists(S+n+'.fbx'): R['mesh'].append([p,'var',[]]);[mat(q.material_interface) for q in m.materials];continue
            ILK=[(str(q.material_slot_name),q.material_interface) for q in m.materials]
            if 'Face' in n:      # yüzün malzemesi dışa aktarımı düşürüyor: yalnız bellekte düz malzeme takılır, varlık kaydedilmez
                D_=unreal.load_asset('/Engine/EngineMaterials/DefaultMaterial');Q=[]
                for q in m.materials: mat(q.material_interface);q.material_interface=D_;Q.append(q)
                m.set_editor_property('materials',Q)
            o=unreal.FbxExportOption();o.collision=False;o.level_of_detail=True
            for k in('export_morph_targets','export_source_mesh','vertex_color'):
                try: o.set_editor_property(k,k=='vertex_color')
                except Exception: pass
            ok=cik(m,S+n+'.fbx',unreal.SkeletalMeshExporterFBX(),o);M=[a_+'='+(b_.get_name() if b_ else '-') for a_,b_ in ILK]
            for s in m.materials: mat(s.material_interface)
            R['mesh'].append([p,ok,M]);yaz()
        elif c=='StaticMesh' and('CardsMesh' in n and n[-1] in '0123' or '/Helmets/' in p):
            m=unreal.load_asset(p);o=unreal.FbxExportOption();o.collision=False;o.level_of_detail=False;f=S+p.split('/')[5]+'_'+n
            if os.path.exists(f+'.fbx'): R['mesh'].append([p,'var',[s.material_interface.get_name() if s.material_interface else '-' for s in m.static_materials]]);[mat(s.material_interface) for s in m.static_materials];continue
            ok=cik(m,f+'.fbx',unreal.StaticMeshExporterFBX(),o);M=[s.material_interface.get_name() if s.material_interface else '-' for s in m.static_materials]
            for s in m.static_materials: mat(s.material_interface)
            R['mesh'].append([p,ok,M])
        elif c.startswith('MaterialInstance') and any('/%s/Materials/'%k in p for k in('NormalWeight','m_001','m_002','m_003','m_004','m_005','m_006','f_001','f_002','f_003','f_004','f_005','f_006')): mat(unreal.load_asset(p))
        elif c=='Texture2D' and('/Shared/Textures/Atlases/' in p or n=='MH_head_occlusion_map' or('/Shared/Textures/Hair/' in p and('baked' in n or 'Attribute' in n or 'Coverage' in n or 'Opacity' in n))): T.add(p)
    except Exception: R['hata'].append([n,traceback.format_exc()[-300:]])
yaz()
for q in sorted(T):
    if '/Engine/' in q or '_BN' in q or 'BentN' in q or 'bentNormal' in q: continue
    try:
        x=unreal.load_asset(q.split('.')[0]);f=S+x.get_name()+('.exr' if 'HDR' in type(x).__name__ else '.png')
        R['png'].append([q,cik(x,f,unreal.TextureExporterPNG())])
    except Exception as e: R['hata'].append([q,str(e)[:200]])
R['bitti']=True;yaz();unreal.SystemLibrary.quit_editor()
