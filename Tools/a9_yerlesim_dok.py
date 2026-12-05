# Aether-9: kokpit yerleşim dökümü (araç yereline göre konum/dönüş/sınır). Çıktı: KokpitYerlesim.json
import os, json, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = ea.get_all_level_actors()
craft = [a for a in acts if a.get_actor_label() == "Aether9_Test"][0]
ct = craft.get_actor_transform(); cr = craft.get_actor_rotation()
out = {"craft": {"loc": [ct.translation.x, ct.translation.y, ct.translation.z], "yaw": cr.yaw}, "actors": []}
for a in acts:
    l = a.get_actor_location()
    rel = ct.inverse_transform_location(l)
    if abs(rel.x) > 400 or abs(rel.y) > 400 or abs(rel.z) > 400:
        continue
    o, e = a.get_actor_bounds(False)
    r = a.get_actor_rotation()
    sm = None
    try:
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        if c and c.static_mesh: sm = c.static_mesh.get_name()
    except Exception: pass
    out["actors"].append({"label": a.get_actor_label(), "cls": a.get_class().get_name(), "rel": [round(rel.x, 2), round(rel.y, 2), round(rel.z, 2)],
                          "rot": [round(r.pitch, 2), round(r.yaw - cr.yaw, 2), round(r.roll, 2)], "ext": [round(e.x, 1), round(e.y, 1), round(e.z, 1)], "mesh": sm})
open(os.path.join(PROJ, "KokpitYerlesim.json"), "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=0))
