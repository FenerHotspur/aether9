# MAY evin önünden kalkar, garajına döner (sahibin isteği, 27 Aralık 2026 23:59). Yalnız Florida haritasındaki Arac_8 aktörü silinir; haritanın geri kalanı ve varlıklar değişmez.  Rapor: Saved/A9_FL_May.json
import unreal,json,traceback
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());R=dict(hata=[],silinen=[]);D=dict(f=0,t=0.)
ea=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);le=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);EL=unreal.EditorLoadingAndSavingUtils
def tik(dt):
    try:
        D['t']-=min(dt,.1)
        if D['t']>0: return
        f=D['f'];D['f']+=1;D['t']=5.
        if f==0: le.load_level('/Game/Florida/Maps/L_A9_Florida')
        elif f==1:
            for a in ea.get_all_level_actors():
                if isinstance(a,unreal.A9Car) and a.get_editor_property('ride')==8: R['silinen'].append([a.get_actor_label(),str(a.get_actor_location())]);ea.destroy_actor(a)
            K=[x for x in list(EL.get_dirty_map_packages())+list(EL.get_dirty_content_packages()) if '/Florida/Maps/' in str(x.get_path_name())];R['paket']=[str(x.get_path_name()) for x in K][:20];R['kayit']=bool(EL.save_packages(K,True)) if K else None
        elif f==2: R['kalan']=[a.get_actor_label() for a in ea.get_all_level_actors() if isinstance(a,unreal.A9Car)];R['bitti']=True;json.dump(R,open(P+'Saved/A9_FL_May.json','w',encoding='utf-8'),ensure_ascii=False,indent=1);unreal.unregister_slate_post_tick_callback(H);unreal.SystemLibrary.quit_editor()
    except Exception: R['hata'].append(traceback.format_exc()[-900:]);json.dump(R,open(P+'Saved/A9_FL_May.json','w'));unreal.unregister_slate_post_tick_callback(H);unreal.SystemLibrary.quit_editor()
H=unreal.register_slate_post_tick_callback(tik)
