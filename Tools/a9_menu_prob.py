# Ana menu icin kesif: PIE'da pilot goz konumu (arac-yerel), gunes yonu ve pencereye bakan aday kadrajlar. Cikti: Saved/A9_Menu_Prob.json + A9MP_*.png
import unreal, os, json, time
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_Menu_Prob.json")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
out = {"hata": []}; st = {"f": 0, "t0": None, "faz": "bekle", "i": 0, "w": 0}; G = {}
# (ad, yaw, pitch, fov, ileri cm, sag cm, yukari cm) goz konumuna gore
POZ = [("a_on", 0, 5, 70, 0, 0, 0), ("b_sol20", -20, 8, 70, 0, 0, 0), ("c_sol35", -35, 10, 70, 0, 0, 0), ("d_sag30_geri", 25, 6, 75, -30, -25, 5),
       ("e_sol_geri", -30, 4, 80, -40, 25, 0), ("f_on_yukari", -10, 18, 75, -20, 0, 10)]
def dump(): json.dump(out, open(LOG, "w"), indent=1, default=str)
def v3(v): return [round(v.x, 1), round(v.y, 1), round(v.z, 1)]
def tick(dt):
    st["f"] += 1
    try:
        if st["faz"] == "bekle":
            gw = unreal.EditorLevelLibrary.get_game_world()
            if not gw:
                if st["f"] > 3000: out["hata"].append("PIE baslamadi"); fin()
                return
            if st["t0"] is None: st["t0"] = time.time()
            if time.time() - st["t0"] < 6.0: return
            GS = unreal.GameplayStatics; G["gw"] = gw; G["pc"] = GS.get_player_controller(gw, 0)
            by = {a.get_actor_label(): a for a in GS.get_all_actors_of_class(gw, unreal.Actor)}
            G["S"] = by["Aether9_Test"]; G["cam"] = by["A9MP_Kamera"]
            unreal.SystemLibrary.execute_console_command(gw, "a9.Hikaye 0", G["pc"])
            pcm = GS.get_player_camera_manager(gw, 0); loc = pcm.get_camera_location(); rot = pcm.get_camera_rotation()
            T = G["S"].get_actor_transform(); G["eye"] = loc
            out["goz_dunya"] = v3(loc); out["goz_yerel"] = v3(unreal.MathLibrary.inverse_transform_location(T, loc))
            out["goz_rot"] = [rot.pitch, rot.yaw, rot.roll]; r = G["S"].get_actor_rotation(); out["arac_rot"] = [r.pitch, r.yaw, r.roll]; out["arac_konum"] = v3(G["S"].get_actor_location())
            out["isiklar"] = []
            for a in GS.get_all_actors_of_class(gw, unreal.DirectionalLight):
                lc = a.light_component; rr = a.get_actor_rotation()
                out["isiklar"].append([a.get_actor_label(), lc.intensity, [rr.pitch, rr.yaw, rr.roll], lc.cast_shadows])
            st["faz"] = "foto"; st["t1"] = time.time(); return
        if st["faz"] == "foto":
            if time.time() - st["t1"] < 1.0: return
            if st["i"] >= len(POZ): fin(); return
            ad, yw, pt, fov, fw, rt, up = POZ[st["i"]]
            if st["w"] == 0:
                T = G["S"].get_actor_transform(); r = G["S"].get_actor_rotation()
                el = unreal.MathLibrary.inverse_transform_location(T, G["eye"]) + unreal.Vector(fw, rt, up)
                p = unreal.MathLibrary.transform_location(T, el)
                rot = unreal.Rotator(roll=0.0, pitch=float(pt), yaw=float(yw + r.yaw))
                ca = G["cam"]; ca.detach_from_actor(); ca.set_actor_location_and_rotation(p, rot, False, True); ca.camera_component.set_field_of_view(fov)
                ca.attach_to_actor(G["S"], "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
                G["pc"].set_view_target_with_blend(ca, 0.0)
            st["w"] += 1
            if st["w"] == 25: unreal.SystemLibrary.execute_console_command(G["gw"], "HighResShot 1280x720 filename=A9MP_%s" % ad, G["pc"])
            if st["w"] >= 55: st["i"] += 1; st["w"] = 0
    except Exception:
        import traceback; out["hata"].append(traceback.format_exc()); fin()
def fin():
    dump()
    try: unreal.unregister_slate_post_tick_callback(st["h"])
    except Exception: pass
    try: les.editor_request_end_play()
    except Exception: pass
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "A9MP_Kamera": eas.destroy_actor(a)
k = eas.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)); k.set_actor_label("A9MP_Kamera")
les.editor_request_begin_play()
st["h"] = unreal.register_slate_post_tick_callback(tick)
dump()
