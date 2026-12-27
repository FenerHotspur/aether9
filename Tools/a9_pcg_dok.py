# PCG denemesinin döktüğü bitkilerin gerçek yerleri (yalnız okur) -> Saved/A9_PCG_Yer.json
import unreal,json,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());R={};S=dict(n=0)
def yaz(): json.dump(R,open(P+'Saved/A9_PCG_Yer.json','w'))
def tik(dt):
    S['n']+=1
    try:
        if S['n']==5: unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Florida/Deneme/Harita/L_A9_FL_Pcg')
        if S['n']<120: return
        for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
            if not a.get_class().get_name()=='PCGVolume': continue
            for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
                n=c.get_instance_count();m=c.get_editor_property('static_mesh').get_name();ad=max(1,n//700);L=[]
                for i in range(0,n,ad): t=c.get_instance_transform(i,True);t=t[1] if isinstance(t,tuple) else t;v=t.translation;L.append([round(v.x/100,1),round(v.y/100,1),round(v.z/100,1),round(t.scale3d.x,2)])
                R.setdefault(m,[]).append(dict(n=n,gorunur=str(c.get_editor_property('visible')),kes=[c.get_editor_property('instance_start_cull_distance'),c.get_editor_property('instance_end_cull_distance')],yer=L))
        R['bitti']=1
    except Exception: R['hata']=traceback.format_exc()
    yaz();unreal.unregister_slate_post_tick_callback(H);unreal.SystemLibrary.quit_editor()
H=unreal.register_slate_post_tick_callback(tik)
