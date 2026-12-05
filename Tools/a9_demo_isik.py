# A9_Demo_Kokpit: kabin isiklarini dok + yeni kabin icin hareketli dolgu isiklari ekle (golge yok, RX 560X dostu). Kaydeder.
import unreal, os, json, sys
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); out = {"once": [], "yeni": []}
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": raise SystemExit("A9: yanlis harita")
K = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}; S = acts["Aether9_Test"]
for a in list(acts.values()):
    if "A9_Demo_Isik" in [str(t) for t in a.tags]: eas.destroy_actor(a)
for lab, a in acts.items():
    if isinstance(a, unreal.PointLight) and a.get_attach_parent_actor() == S:
        c = a.point_light_component
        out["once"].append([lab, str(c.mobility), c.intensity, str(c.intensity_units), c.attenuation_radius, c.cast_shadows])
        c.set_cast_shadows(False)
OFS = (-46.0, 40.0, -429.0)
L = [((60, -40, 545), 1.0), ((60, 40, 545), 0.8), ((95, 0, 500), 1.0), ((70, -70, 470), 0.6), ((70, 70, 470), 0.6), ((105, -30, 430), 0.5)]
for i, (p, f) in enumerate(L):
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)); a.set_actor_label(f"A9_Demo_Isik_{i}")
    c = a.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS); c.set_intensity(60.0 * f * K)
    c.set_attenuation_radius(260.0); c.set_cast_shadows(False); c.set_light_color(unreal.LinearColor(1.0, 0.93, 0.82, 1))
    a.attach_to_actor(S, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
    a.root_component.set_editor_property("relative_location", unreal.Vector(p[0] + OFS[0], p[1] + OFS[1], p[2] + OFS[2]))
    a.tags = ["A9_Demo_Yeni", "A9_Demo_Isik"]; out["yeni"].append(a.get_actor_label())
les.save_current_level()
json.dump(out, open(os.path.join(PROJ, "Saved", "A9_Demo_Isik.json"), "w"), indent=1, default=str)
