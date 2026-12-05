import unreal, json, os
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); out = {}
gw = unreal.EditorLevelLibrary.get_game_world()
pc = unreal.GameplayStatics.get_player_controller(gw, 0); cm = pc.player_camera_manager
for k in ("fade_amount", "fade_color", "enable_fading", "hold_fade", "default_fov", "view_pitch_min"):
    try: out[k] = str(cm.get_editor_property(k))
    except Exception as e: out[k] = "x " + str(e)[:50]
out["pc_sinif"] = pc.get_class().get_name(); out["cm_sinif"] = cm.get_class().get_name()
out["hud"] = pc.get_hud().get_class().get_name() if pc.get_hud() else None
out["gm"] = unreal.GameplayStatics.get_game_mode(gw).get_class().get_name()
pw = pc.get_controlled_pawn(); out["pawn_gizli"] = str(pw.get_editor_property("hidden")) if pw else None
out["widgetlar"] = [w.get_name() for w in unreal.ObjectIterator(unreal.UserWidget)] if hasattr(unreal, "ObjectIterator") else "yok"
json.dump(out, open(os.path.join(PROJ, "Saved", "A9_PIE_Tani2.json"), "w"), indent=1, default=str)
