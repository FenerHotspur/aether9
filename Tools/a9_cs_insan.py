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
# Yüzler: FBX dışa aktarımı motoru düşürüyor (MeshMergeUtilities, 9916). Köşe, üçgen, UV ve kemik ağırlığı GeometryScript ile okunur -> <ad>_LOD<n>.json      (editör -EnablePlugins=GeometryScripting ile açılır)
GSF={}
def gs(ad):
    if ad not in GSF:
        k=ad.replace('_','').lower()
        for c in dir(unreal):
            if c.startswith('GeometryScript_'):
                for f in dir(getattr(unreal,c)):
                    if f.replace('_','').lower()==k: GSF[ad]=getattr(getattr(unreal,c),f);return GSF[ad]
        raise Exception('GeometryScript islevi yok: '+ad)
    return GSF[ad]
def yuz_oku(m,n,lod):
    dm=unreal.DynamicMesh();rl=unreal.GeometryScriptMeshReadLOD();rl.set_editor_property('lod_index',lod);rl.set_editor_property('lod_type',unreal.GeometryScriptLODType.RENDER_DATA)
    r=gs('copy_mesh_from_skeletal_mesh')(m,dm,unreal.GeometryScriptCopyMeshFromAssetOptions(),rl);R.setdefault('gs',[]).append([n,lod,str(r)[:160]]);dm=r[0] if isinstance(r,tuple) else r or dm
    nv=gs('get_vertex_count')(dm);nt=gs('get_num_triangle_i_ds')(dm);D=dict(P=[],T=[],UV=[],mi=[],W=[],B=[]);son=lambda t:t[-1] if isinstance(t,tuple) else t
    for b in son(gs('get_all_bones_info')(dm)): w=b.get_editor_property('world_transform').translation;D['B'].append([str(b.get_editor_property('name')),b.get_editor_property('parent_index'),round(w.x,4),round(w.y,4),round(w.z,4)])
    for i in range(nv):
        q=gs('get_vertex_position')(dm,i);q=next(v for v in(q if isinstance(q,tuple) else(q,)) if isinstance(v,unreal.Vector));D['P'].append([round(q.x,4),round(q.y,4),round(q.z,4)])
        w=gs('get_vertex_bone_weights')(dm,i);w=next((v for v in w if isinstance(v,unreal.Array)),[]);D['W'].append([[b.get_editor_property('bone_index'),round(b.get_editor_property('weight'),4)] for b in w])
    for i in range(nt):
        q=gs('get_triangle_indices')(dm,i);q=next(v for v in(q if isinstance(q,tuple) else(q,)) if isinstance(v,unreal.IntVector));D['T'].append([q.x,q.y,q.z])
        q=gs('get_triangle_u_vs')(dm,0,i);D['UV'].append([[round(v.x,5),round(v.y,5)] for v in q if isinstance(v,unreal.Vector2D)])
        q=gs('get_triangle_material_id')(dm,i);D['mi'].append(next(v for v in(q if isinstance(q,tuple) else(q,)) if isinstance(v,int) and not isinstance(v,bool)))
    json.dump(D,open(S+'%s_LOD%d.json'%(n,lod),'w'));return[nv,nt,len(D['B'])]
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
            if 'Face' in n:
                for q in m.materials: mat(q.material_interface)
                for l in(0,1,2):
                    if not os.path.exists(S+'%s_LOD%d.json'%(n,l)): R['mesh'].append([p,l,yuz_oku(m,n,l),[a_+'='+(b_.get_name() if b_ else '-') for a_,b_ in ILK]]);yaz()
                continue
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
