import unreal, json, os
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); out = {}
gw = unreal.EditorLevelLibrary.get_game_world()
if gw:
    pc = unreal.GameplayStatics.get_player_controller(gw, 0); cm = pc.player_camera_manager
    L = cm.get_camera_location(); R = cm.get_camera_rotation(); vt = pc.get_view_target()
    out["kamera"] = [L.x, L.y, L.z]; out["rot"] = [R.pitch, R.yaw, R.roll]; out["view_target"] = vt.get_name() if vt else None
    out["fov"] = cm.get_fov_angle(); pw = pc.get_controlled_pawn(); out["pawn"] = pw.get_name() if pw else None
    if pw:
        out["pawn_bilesen"] = [[c.get_name(), c.get_class().get_name(), bool(c.is_visible()) if hasattr(c, "is_visible") else None] for c in pw.get_components_by_class(unreal.SceneComponent)]
    fwd = unreal.MathLibrary.get_forward_vector(R)
    for d in (5, 20, 60, 120):
        r = unreal.SystemLibrary.line_trace_single(gw, L, L + fwd * d, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [pw] if pw else [], unreal.DrawDebugTrace.NONE, True)
        h = r[1] if isinstance(r, tuple) else r
        out[f"iz_{d}"] = (h.to_tuple()[9].get_name() if h and h.to_tuple()[9] else None) if h else None
    ppv = [a for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.PostProcessVolume)]
    out["ppv"] = [[a.get_name(), a.settings.auto_exposure_bias, a.settings.override_auto_exposure_bias, str(a.settings.auto_exposure_method), a.unbound] for a in ppv]
json.dump(out, open(os.path.join(PROJ, "Saved", "A9_PIE_Tani.json"), "w"), indent=1, default=str)
unreal.log("A9_PIE_TANI " + json.dumps(out, default=str)[:1500])
