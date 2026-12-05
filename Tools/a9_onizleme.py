# Play'de önizleme: bazı uyarıları yakar (diğerleri sönük kalır), DSKY'ye P63 ekranını getirir, önden HighResShot.
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
craft = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9.SpacecraftActor"))[0]
cw = craft.get_caution_warning_component()
for wid in ("LOW_FUEL", "CONTACT", "PROG_ALARM"):
    cw.set_warning(wid, True)
craft.get_guidance_computer().set_program(63)
p = unreal.GameplayStatics.get_player_pawn(w, 0)
p.set_editor_property("min_head_pitch", -16.0); p.set_editor_property("max_head_pitch", -12.0)
unreal.SystemLibrary.execute_console_command(w, "HighResShot 2")
