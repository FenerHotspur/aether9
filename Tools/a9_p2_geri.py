# PART 2/3 geri al: Tools/a9_p2_onceki.json icindeki orijinal ebeveyn + parametreleri geri yazar, K02/K04 yuva ust-yazimlarini eski ornege dondurur, haritayi kaydeder.
# (MI_A9_Ic_Panel_Gri_DSKY / MI_A9_Ic_Yapi_Alu_Pencere varliklari diskte kalir ama hicbir yerde kullanilmaz.)
import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); d = json.load(open(os.path.join(PROJ, "Tools", "a9_p2_onceki.json")))
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); MEL = unreal.MaterialEditingLibrary; eal = unreal.EditorAssetLibrary
if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": les.load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
for p, r in d["mat"].items():
    m = unreal.load_asset(p); MEL.clear_all_material_instance_parameters(m); MEL.set_material_instance_parent(m, unreal.load_asset(r["ebeveyn"]))
    for k, t in r["doku"].items():
        if t: MEL.set_material_instance_texture_parameter_value(m, k, unreal.load_asset(t))
    for k, x in r["skaler"].items(): MEL.set_material_instance_scalar_parameter_value(m, k, x)
    for k, c in r["vektor"].items(): MEL.set_material_instance_vector_parameter_value(m, k, unreal.LinearColor(c[0], c[1], c[2], 1.0))
    MEL.update_material_instance(m); eal.save_loaded_asset(m)
MATP = "/Game/_Project/Cockpit/v3/Malzeme/"
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for etiket, yeni, eski in (("A9_Demo_K_K04_DSKY_Demo", "MI_A9_Ic_Panel_Gri_DSKY", "MI_A9_Ic_Panel_Gri"), ("A9_Demo_K_K02_Pencereler", "MI_A9_Ic_Yapi_Alu_Pencere", "MI_A9_Ic_Yapi_Alu")):
    c = acts[etiket].get_component_by_class(unreal.StaticMeshComponent)
    for i, cur in enumerate(c.get_materials()):
        if cur and cur.get_name() == yeni: c.set_material(i, unreal.load_asset(MATP + eski))
les.save_current_level(); unreal.log("A9_P2_GERI_BITTI")
