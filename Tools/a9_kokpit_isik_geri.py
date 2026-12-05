# A9_Kokpit_Ic_Test: isiklari Movable yap (on-hesap aydinlatma olmadan PIE'de karanlik kalmasin), kaydet.
import unreal, json, os
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if ues.get_editor_world().get_name() != "A9_Kokpit_Ic_Test": raise SystemExit("A9: yanlis harita")
deg = []
for a in eas.get_all_level_actors():
    if isinstance(a, (unreal.Light, unreal.SkyLight)):
        for c in a.get_components_by_class(unreal.LightComponentBase):
            deg.append([a.get_actor_label(), str(c.mobility)]); c.set_mobility(unreal.ComponentMobility.STATIONARY)
        if isinstance(a, unreal.SkyLight): a.light_component.recapture_sky()
les.save_current_level()
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
json.dump(deg, open(os.path.join(PROJ, "Saved", "A9_Kokpit_Isik_Geri.json"), "w"), indent=1)
unreal.log("A9_ISIK " + json.dumps(deg))
