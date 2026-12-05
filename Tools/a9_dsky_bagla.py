# Sahnedeki DSKY tuşlarında çift iletimi kapatır (güdüm bilgisayarı DSKY_ kimliklerini zaten dinliyor).
import unreal
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n = 0
for a in actors.get_all_level_actors():
    if a.get_actor_label().startswith("DSKY_"):
        a.set_editor_property("binding", unreal.DSKYKeyBinding.UNASSIGNED); n += 1
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log("[A9] DSKY tuslari: %d" % n)
