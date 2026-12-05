import unreal, sys
on = (sys.argv[1] if len(sys.argv) > 1 else "1") == "1"
gw = unreal.EditorLevelLibrary.get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.Actor):
    if a.get_class().get_name() == "CockpitAnnunciatorPanel": a.set_lamp_test(on)
