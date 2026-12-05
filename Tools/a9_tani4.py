import os, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
out = []
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() or unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
out.append("dünya: %s" % w.get_name())
for cls in ("CockpitGauge", "CockpitFDAI", "CockpitDSKYDisplay"):
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9." + cls)):
        out.append("%s %s loc=%s hidden=%s parent=%s" % (cls, a.get_name(), a.get_actor_location(), a.is_hidden_ed() if hasattr(a, "is_hidden_ed") else "?", a.get_attach_parent_actor().get_name() if a.get_attach_parent_actor() else None))
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            sm = c.get_editor_property("static_mesh") if isinstance(c, unreal.StaticMeshComponent) else None
            out.append("    %s vis=%s loc=%s mesh=%s scale=%s" % (c.get_name(), c.is_visible(), c.get_world_location(), sm.get_name() if sm else None, c.get_world_scale()))
        break
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
    if a.get_actor_label() in ("K3D_AnaPanel", "K3D_Kadran_0_Govde"):
        c = a.static_mesh_component
        out.append("%s loc=%s mat=%s" % (a.get_actor_label(), a.get_actor_location(), c.get_material(0).get_name()))
open(os.path.join(PROJ, "TaniLog.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
