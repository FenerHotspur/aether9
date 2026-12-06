# BATCH 2 geri al: Tools/a9_b2_onceki.json icindeki orijinal isik / PPV / panel malzemesi degerlerini A9_Demo_Kokpit'e geri yazar ve kaydeder.
import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); d = json.load(open(os.path.join(PROJ, "Tools", "a9_b2_onceki.json")))
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); MEL = unreal.MaterialEditingLibrary
if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": les.load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lab, r in d["isik"].items():
    c = acts[lab].get_component_by_class(unreal.LightComponent); c.set_intensity(r["siddet"])
    c.set_editor_property("light_color", unreal.Color(r=int(r["renk"][0]), g=int(r["renk"][1]), b=int(r["renk"][2]), a=255))
    if "yaricap" in r: c.set_attenuation_radius(r["yaricap"])
a = acts["Pozlama"]; s = a.settings
for p, (ov, val) in d["ppv"].items():
    s.set_editor_property(p, unreal.Vector4(*val) if isinstance(val, list) else val); s.set_editor_property("override_" + p, ov)
a.set_editor_property("settings", s)
mi = unreal.load_asset("/Game/_Project/Cockpit/v3/Malzeme/MI_A9_Ic_Panel_Gri")
for k, c in d["panel"]["vektor"].items(): MEL.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(c[0], c[1], c[2], 1.0))
for k, x in d["panel"]["skaler"].items(): MEL.set_material_instance_scalar_parameter_value(mi, k, x)
MEL.update_material_instance(mi); unreal.EditorAssetLibrary.save_loaded_asset(mi); les.save_current_level(); unreal.log("A9_B2_GERI_BITTI")
