# Sigorta panosu: modeller Production/Meshes, sesler Moonbase/Audio. Rapor: Saved/A9_SG_Kur.json
import unreal
_p=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());exec(open(_p+'Tools/a9_mars_kur.py',encoding='utf-8').read().split("@adim('Mars dokulari')")[0])
G='/Game/Aether9/Production/'
def kaydet(): json.dump(R,open(P+'Saved/A9_SG_Kur.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
@adim('Modeller')
def _():
    SME=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);U=json.load(open(P+'Kaynak_Varliklar/Paket/Belge/sigorta.json'));R['mesh']=[]
    for f in sorted(os.listdir(P+'Kaynak_Varliklar/Paket/Sigorta')):
        n=f[:-4];x=iceri(P+'Kaynak_Varliklar/Paket/Sigorta/'+f,'Meshes',n)
        if not x: R['hata'].append('mesh '+n);continue
        for i,s in enumerate(x.static_materials):
            b=str(s.material_slot_name).split('.')[0];y=G+'Materials/'+(b.replace('M_','MI_',1)+'_T1' if b=='M_A9_Trim_Metal' else b)
            x.set_material(i,eal.load_asset(y)) if eal.does_asset_exist(y) else R['hata'].append('yuva %s %s'%(n,b))
        z=x.get_editor_property('nanite_settings');z.set_editor_property('enabled',False);x.set_editor_property('nanite_settings',z)
        ku=U.get(n,{}).get('kutu',[])
        if ku:
            bs=x.get_editor_property('body_setup');ag=bs.get_editor_property('agg_geom');L=[]
            for c_,b_ in ku: q=unreal.KBoxElem();q.set_editor_property('center',unreal.Vector(*c_));q.set_editor_property('x',b_[0]);q.set_editor_property('y',b_[1]);q.set_editor_property('z',b_[2]);L.append(q)
            ag.set_editor_property('box_elems',L);bs.set_editor_property('agg_geom',ag);x.set_editor_property('body_setup',bs)
        eal.save_loaded_asset(x,False);b=x.get_bounding_box();R['mesh'].append([n,x.get_num_triangles(0),SME.get_simple_collision_count(x),[round(v,1) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)]])
@adim('Sesler')
def _():
    D='/Game/Aether9/Moonbase/Audio';R['ses']=[]
    for S,f in[(P+'Kaynak_Varliklar/08_Ses/'+k+'/',f)for k in('Sigorta','Dinleme')for f in sorted(os.listdir(P+'Kaynak_Varliklar/08_Ses/'+k))]:
        t=unreal.AssetImportTask()
        for k,v in dict(filename=S+f,destination_path=D,automated=True,replace_existing=True,save=True).items(): t.set_editor_property(k,v)
        at.import_asset_tasks([t]);x=eal.load_asset(D+'/'+f[:-4]);R['ses'].append(f) if x else R['hata'].append('ses '+f)
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
