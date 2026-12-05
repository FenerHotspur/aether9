# DSKY ekran yazı düzlemini çerçeve dudağının üstüne kaldırır (eğik bakışta R3 kırpılmasın). Kullanım: py ... <cm>
import sys, unreal
dz = float(sys.argv[1]) if len(sys.argv) > 1 else 0.6
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in actors.get_all_level_actors():
    if a.get_actor_label() == "K3D_DSKY_Yazi":
        tp = a.get_editor_property("text_plane")
        r = tp.get_editor_property("relative_location")
        tp.set_editor_property("relative_location", unreal.Vector(r.x, r.y, r.z + dz))
        unreal.log("[A9] DSKY yazı düzlemi z %.2f -> %.2f" % (r.z, r.z + dz))
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
