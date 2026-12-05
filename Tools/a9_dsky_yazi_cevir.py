# DSKY ekran yazısı ve tuş etiketleri: ön yüz +Z (yukarı), yazının üstü +X (pilottan uzağa).
import unreal
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
R = unreal.MathLibrary.make_rot_from_xz(unreal.Vector(0, 0, 1), unreal.Vector(1, 0, 0))
n = 0
for a in actors.get_all_level_actors():
    lab = a.get_actor_label()
    if lab == "K3D_DSKY_Yazi":
        a.get_editor_property("text_plane").set_editor_property("relative_rotation", R); n += 1
    elif lab.startswith("DSKY_"):
        a.get_editor_property("legend_text").set_editor_property("relative_rotation", R); n += 1
    try:
        a.rerun_construction_scripts()
    except Exception:
        pass
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log("[A9] DSKY yazi: %d bilesen, rot=%s" % (n, R))
