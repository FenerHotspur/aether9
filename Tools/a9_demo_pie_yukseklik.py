# PIE: goz ve ayak tabani yerden ne kadar yuksekte, arac indi mi, telemetri irtifasi
import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
gw = unreal.EditorLevelLibrary.get_game_world(); GS = unreal.GameplayStatics
pc = GS.get_player_controller(gw, 0); cm = pc.player_camera_manager; out = {}
S = [a for a in GS.get_all_actors_of_class(gw, unreal.Actor) if a.get_class().get_name().startswith("BP_Aether9")][0]
def down(p):
    r = unreal.SystemLibrary.line_trace_single(gw, p, p - unreal.Vector(0, 0, 3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [S] + [a for a in GS.get_all_actors_of_class(gw, unreal.Actor) if a.get_attach_parent_actor() == S], unreal.DrawDebugTrace.NONE, True)
    h = r[1] if isinstance(r, tuple) else r
    return round(h.to_tuple()[3], 1) if h and h.to_tuple()[0] else None
out["goz_yer_cm"] = down(cm.get_camera_location()); out["arac_orijin_yer_cm"] = down(S.get_actor_location())
out["indi"] = S.has_landed() if hasattr(S, "has_landed") else None
out["hiz"] = str(S.get_velocity()); out["rot"] = str(S.get_actor_rotation())
json.dump(out, open(os.path.join(PROJ, "Saved", "A9_Demo_Yukseklik.json"), "w"), indent=1)
