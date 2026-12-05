# Play'de kameradan DSKY ekranına yönü (craft'a göre yaw/pitch) DskyYonLog.txt'ye yazar.
import os, math, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
cam = unreal.GameplayStatics.get_player_camera_manager(w, 0)
c = cam.get_camera_location()
craft = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9.SpacecraftActor"))[0]
out = []
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9.CockpitDSKYDisplay")):
    p = a.get_actor_location()
    d = craft.get_actor_transform().inverse_transform_direction(unreal.Vector(p.x - c.x, p.y - c.y, p.z - c.z))
    yaw = math.degrees(math.atan2(d.y, d.x)); pitch = math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
    out.append("%s yaw %.1f pitch %.1f mesafe %.0f cm" % (a.get_name(), yaw, pitch, math.sqrt(d.x**2 + d.y**2 + d.z**2)))
open(os.path.join(PROJ, "DskyYonLog.txt"), "w").write("\n".join(out) + "\n")
