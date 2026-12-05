# Play'de pilot kamerasını geçici olarak DSKY ekranının tepesine taşıyıp HighResShot alır.
# Kullanım: py ... <yaw_ofset>   |   py ... geri   (kamerayı yerine koyar)
import sys, unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
cam = pawn.get_component_by_class(unreal.CameraComponent)
if sys.argv[1] == "geri":
    cam.set_relative_transform(unreal._a9_camrel, False, unreal.HitResult(), True)
    cam.set_editor_property("field_of_view", unreal._a9_fov)
else:
    if getattr(unreal, "_a9_camrel", None) is None:
        unreal._a9_camrel = cam.get_relative_transform(); unreal._a9_fov = cam.get_editor_property("field_of_view")
    d = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9.CockpitDSKYDisplay"))[0]
    craft = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9.SpacecraftActor"))[0]
    up = craft.get_actor_up_vector(); p = d.get_actor_location()
    h = float(sys.argv[2]) if len(sys.argv) > 2 else 24.0
    cam.set_world_location_and_rotation(unreal.Vector(p.x + up.x * h, p.y + up.y * h, p.z + up.z * h),
        unreal.Rotator(roll=0, pitch=-89.0, yaw=craft.get_actor_rotation().yaw + float(sys.argv[1])), False, True)
    cam.set_editor_property("field_of_view", 55.0)
    unreal.SystemLibrary.execute_console_command(w, "HighResShot 2")
