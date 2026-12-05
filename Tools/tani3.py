import os, unreal
out=[]
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
out.append("game world: %s" % w)
if w:
    pc=unreal.GameplayStatics.get_player_controller(w,0)
    pawn=unreal.GameplayStatics.get_player_pawn(w,0)
    out.append("pc=%s pawn=%s" % (pc, pawn))
    if pawn:
        out.append("pawn class=%s loc=%s parent=%s" % (pawn.get_class().get_name(), pawn.get_actor_location(), pawn.get_attach_parent_actor()))
    if pc:
        out.append("view target=%s" % pc.get_view_target())
        cm=pc.get_editor_property("player_camera_manager")
        out.append("cam loc=%s rot=%s" % (cm.get_camera_location(), cm.get_camera_rotation()))
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None,"/Script/Aether9.SpacecraftActor")):
        out.append("craft %s loc=%s" % (a.get_name(), a.get_actor_location()))
open(os.path.join(unreal.Paths.project_dir(),"TaniLog.txt"),"w",encoding="utf-8").write("\n".join(str(x) for x in out)+"\n")
