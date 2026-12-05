# DSKY grubunu (gövde, ekran, yazı, tuşlar, kaide) yatayda pilottan uzağa (duvara) CM santim kaydırır.
import sys, math, unreal
CM = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
all_ = actors.get_all_level_actors()
craft = [a for a in all_ if a.get_actor_label() == "Aether9_Test"][0]
ct = craft.get_actor_transform()
yaw = math.radians(-70.0)
h = ct.transform_direction(unreal.Vector(-math.cos(yaw), -math.sin(yaw), 0))   # DSKY -> pilot
for a in all_:
    lab = a.get_actor_label()
    if lab.startswith("K3D_DSKY") or lab.startswith("DSKY_"):
        p = a.get_actor_location()
        a.set_actor_location(unreal.Vector(p.x - h.x * CM, p.y - h.y * CM, p.z - h.z * CM), False, True)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log("[A9] DSKY %.1f cm geri çekildi" % CM)
