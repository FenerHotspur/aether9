import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); out = {}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
d = acts["K3D_DSKY_Yazi"]
def v(x): return [round(x.x, 2), round(x.y, 2), round(x.z, 2)]
out["aktor"] = [v(d.get_actor_location()), str(d.get_actor_rotation()), v(d.get_actor_scale3d()), d.is_hidden_ed()]
for c in d.get_components_by_class(unreal.SceneComponent):
    e = [c.get_name(), v(c.get_world_location()), v(c.get_forward_vector()), v(c.get_world_scale()), bool(c.is_visible())]
    if isinstance(c, unreal.TextRenderComponent): e += [str(c.get_editor_property("text")), c.get_editor_property("world_size"), str(c.get_editor_property("horizontal_alignment"))]
    out[c.get_name()] = e
e = acts["K3D_DSKY_Ekran"]; o, x = e.get_actor_bounds(False); out["eski_ekran"] = [v(e.get_actor_location()), v(o), v(x), v(e.get_actor_forward_vector())]
json.dump(out, open(os.path.join(PROJ, "Saved", "A9_Demo_DSKY_Tani.json"), "w"), indent=1)
