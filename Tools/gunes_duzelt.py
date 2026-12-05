# Açık seviyedeki güneşi doğru yöne çevirir (35° aşağı bakan) ve seviyeyi kaydeder.
import unreal
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sub.get_all_level_actors():
    if isinstance(a, unreal.DirectionalLight):
        a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=-35.0, yaw=40.0), False)
        unreal.log("[A9] Gunes yeni yon: %s" % a.get_actor_rotation())
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
