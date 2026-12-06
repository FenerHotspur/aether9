# PART 1/3 geri al: Tools/a9_p1_onceki.json icindeki orijinal kokpit isik degerlerini geri yazar, A9_P1_Aksan_* spotlarini siler, haritayi kaydeder.
import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); d = json.load(open(os.path.join(PROJ, "Tools", "a9_p1_onceki.json")))
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": les.load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("A9_P1_Aksan"): eas.destroy_actor(a)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lab, r in d["isik"].items():
    c = acts[lab].get_component_by_class(unreal.LightComponent); c.set_intensity(r["siddet"])
    c.set_editor_property("light_color", unreal.Color(r=int(r["renk"][0]), g=int(r["renk"][1]), b=int(r["renk"][2]), a=255))
    if "yaricap" in r: c.set_attenuation_radius(r["yaricap"])
    c.set_editor_property("specular_scale", r["spec"]); c.set_visibility(r["gorunur"]); c.set_editor_property("visible", r["gorunur"])
les.save_current_level(); unreal.log("A9_P1_GERI_BITTI")
