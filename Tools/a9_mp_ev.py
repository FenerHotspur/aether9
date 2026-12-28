# Evin önündeki eski kamyonet yerine Motor Pool 08 durur (sahip, 29 Aralık 2026 00:38: "en son ürettiğimiz truck neden orada değil"). Yalnız ride=3 olan eski A9Car aktörleri değişir; yeri ve yönü aynı kalır.
#   py Tools/a9_kos.py a9_mp_ev.py      Rapor: Saved/A9_MP_Ev.json
import unreal,traceback
_q=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());_k=open(_q+'Tools/a9_fl_kur.py',encoding='utf-8').read()
exec(_k[:_k.index("@adim('Zemin malzemesi')")].replace('A9_FL_Kur','A9_MP_Ev'))
def kur():
    if not le.load_level('/Game/Florida/UcKm/Harita/L_A9_Florida_3km'): R['hata'].append('harita acilmadi');return
    for a in list(ea.get_all_level_actors()):
        if a.get_class().get_name()!='A9Car' or a.get_editor_property('ride')!=3: continue
        y,d,ad=a.get_actor_location(),a.get_actor_rotation(),str(a.get_actor_label());ea.destroy_actor(a)
        b=ea.spawn_actor_from_class(unreal.A9MotorPool08,y,d);b.set_editor_property('ride',3);b.set_editor_property('is_spatially_loaded',False);b.set_actor_label(ad);R.setdefault('degisen',[]).append([ad,y.x,y.y,y.z,d.yaw])
    R['kayit']=bool(le.save_current_level());R['kayit2']=bool(unreal.EditorLoadingAndSavingUtils.save_packages([p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() if '/Florida/' in p.get_path_name()],True))
try: kur()
except Exception: R['hata'].append(traceback.format_exc()[-1800:])
R['bitti']=True;kaydet();unreal.SystemLibrary.quit_editor()
