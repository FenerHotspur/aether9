import unreal
gw = unreal.EditorLevelLibrary.get_game_world()
pw = unreal.GameplayStatics.get_player_pawn(gw, 0)
for c in pw.get_components_by_class(unreal.StaticMeshComponent): c.set_visibility(False); c.set_hidden_in_game(True)
unreal.log("A9_PIE_GIZLE ok")
