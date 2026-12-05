# PIE: ayak bilesenlerinin carpisma olaylarini dinle (kaynakli govdede hangi bilesen olay uretiyor?)
import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_Ayak_Hit.json")
gw = unreal.EditorLevelLibrary.get_game_world(); GS = unreal.GameplayStatics
S = [a for a in GS.get_all_actors_of_class(gw, unreal.Actor) if a.get_class().get_name().startswith("BP_Aether9")][0]
global A9_HIT
A9_HIT = {"olay": [], "bagli": []}
def mk(name):
    def cb(hit_comp, other_actor, other_comp, impulse, hit):
        if len(A9_HIT["olay"]) < 20:
            A9_HIT["olay"].append([name, other_actor.get_name() if other_actor else None]); json.dump(A9_HIT, open(LOG, "w"), indent=1)
    return cb
for a in GS.get_all_actors_of_class(gw, unreal.Actor):
    if a.get_attach_parent_actor() == S and "Bacak" in a.get_actor_label():
        c = a.static_mesh_component; c.set_notify_rigid_body_collision(True)
        c.on_component_hit.add_callable(mk(a.get_actor_label())); A9_HIT["bagli"].append(a.get_actor_label())
hm = S.get_editor_property("hull_mesh"); hm.on_component_hit.add_callable(mk("HullMesh")); A9_HIT["bagli"].append("HullMesh")
json.dump(A9_HIT, open(LOG, "w"), indent=1)
