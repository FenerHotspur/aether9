# Dis govde (Blender LM) PIE fotograflari: hikaye kapali, arac yuzeyde; 6 aci, arac etrafinda. Cikti: Saved/Screenshots/WindowsEditor/A9DIS_*.png
import unreal, os, sys, json, time, math
# "py a9_dis_foto.py hover": hikaye kapali, ~15 m'de gazla asili (itki tuyu + regolit tozu gorunsun) ve ayni 6 aci; dosyalar A9DISH_*.
HOVER = len(sys.argv) > 1 and sys.argv[1] == "hover"
PFX = "A9DISH_" if HOVER else "A9DIS_"
HEDEF_IRTIFA_M = 15.0
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_Dis_Foto.json")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
out = {"hata": []}; st = {"f": 0, "t0": None, "faz": "bekle", "i": 0, "w": 0}; G = {}
# (ad, azimut derece [0 = aracin onu +X], yukseklik derece, mesafe cm, fov)
ACI = [("on", 0, 8, 1900, 45), ("on_sag_kahraman", 35, 12, 1700, 45), ("yan", 90, 5, 1900, 45), ("arka_sol", 215, 15, 1800, 45),
       ("alcak_kahraman", 325, -4, 1250, 55), ("ust", 30, 55, 2000, 45)]
def dump(): json.dump(out, open(LOG, "w"), indent=1, default=str)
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
            G["S"] = by["Aether9_Test"]; G["cam"] = by["A9DIS_Kamera"]
            unreal.SystemLibrary.execute_console_command(gw, "a9.Hikaye 0", G["pc"])
            G["fl"] = G["S"].get_component_by_class(unreal.SpacecraftFlightComponent)
            G["tel"] = G["S"].get_component_by_class(unreal.SpacecraftTelemetryComponent)
            G["toz"] = G["S"].get_component_by_class(unreal.RegolithDustComponent)
            G["tuy"] = by.get("A9_Demo_Itki_Tuyu")
            if HOVER: unreal.SystemLibrary.execute_console_command(gw, "a9.Inis 60 -3", G["pc"])
            # govde merkezi: araca bagli gorunur parcalarin sinir kutusu
            pts = []
            for a in G["S"].get_attached_actors():
                try:
                    if a.get_editor_property("hidden") or "A9_Demo_EskiGizli" in [str(t) for t in a.tags]: continue
                    o, e = a.get_actor_bounds(True)
                except Exception: continue
                if e.length() > 1: pts += [o - e, o + e]
            mn = unreal.Vector(min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))
            mx = unreal.Vector(max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))
            G["c"] = (mn + mx) * 0.5; G["c_local"] = unreal.MathLibrary.inverse_transform_location(G["S"].get_actor_transform(), G["c"]); out["govde_kutu_cm"] = [[mn.x, mn.y, mn.z], [mx.x, mx.y, mx.z]]
            st["faz"] = "foto"; st["t1"] = time.time(); return
        if HOVER and "fl" in G: asili_tut(dt)
        if st["faz"] == "foto":
            if time.time() - st["t1"] < (14.0 if HOVER else 2.0): return
            if st["i"] >= len(ACI): fin(); return
            ad, az, el, d, fov = ACI[st["i"]]
            if st["w"] == 0:
                fwd = G["S"].get_actor_forward_vector(); yaw0 = math.degrees(math.atan2(fwd.y, fwd.x))
                # arac hikaye kapaninca havada suzuluyor/iniyor: merkez her cekimde aracla birlikte
                c = unreal.MathLibrary.transform_location(G["S"].get_actor_transform(), G["c_local"]) + unreal.Vector(0, 0, 230)   # kalkis kati da kadrajda
                a = math.radians(yaw0 + az); e = math.radians(el)
                p = unreal.Vector(c.x + d * math.cos(e) * math.cos(a), c.y + d * math.cos(e) * math.sin(a), c.z + d * math.sin(e))
                rot = unreal.MathLibrary.find_look_at_rotation(p, c)
                ca = G["cam"]; ca.detach_from_actor(); ca.set_actor_location_and_rotation(p, rot, False, True); ca.camera_component.set_field_of_view(fov)
                ca.attach_to_actor(G["S"], "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
                G["pc"].set_view_target_with_blend(ca, 0.0)
            st["w"] += 1
            if st["w"] == 30:
                unreal.SystemLibrary.execute_console_command(G["gw"], "HighResShot 1920x1080 filename=%s%s" % (PFX, ad), G["pc"])
                out.setdefault("cekim", []).append([ad] + durum())
            if st["w"] >= 70: st["i"] += 1; st["w"] = 0
    except Exception:
        import traceback; out["hata"].append(traceback.format_exc()); fin()
def durum():
    t = G["tel"].get_telemetry() if G.get("tel") else None
    return [round(t.true_altitude, 1) if t else None, round(t.vertical_speed, 2) if t else None,
            round(G["fl"].get_actual_throttle(), 3) if G.get("fl") else None,
            round(G["toz"].get_intensity(), 3) if G.get("toz") else None,
            round(G["tuy"].get_plume_level(), 3) if G.get("tuy") else None]
def asili_tut(dt):
    # basit irtifa tutucu: hedef dikey hiz = (hedef - irtifa) * 0.6 (+-3 m/s), gaz = asili gaz * (1 + 0.25 * hiz hatasi)
    t = G["tel"].get_telemetry(); fl = G["fl"]
    if "asili" not in G:
        m = G["S"].root_component.get_mass(); G["asili"] = min(1.0, m * 1.62 / max(1.0, fl.get_max_main_thrust_n() * max(0.05, fl.get_thrust_scale())))
        out["asili_gaz"] = G["asili"]; out["kutle_kg"] = m
    vz_hedef = max(-3.0, min(3.0, (HEDEF_IRTIFA_M - t.true_altitude) * 0.6))
    fl.set_main_throttle(max(0.0, min(1.0, G["asili"] * (1.0 + 0.25 * (vz_hedef - t.vertical_speed)))))
def fin():
    unreal.SystemLibrary.execute_console_command(None, "a9.Menu 1")
    dump()
    try: unreal.unregister_slate_post_tick_callback(st["h"])
    except Exception: pass
    try: les.editor_request_end_play()
    except Exception: pass
    unreal.log("A9_DIS_FOTO_BITTI")
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "A9DIS_Kamera": eas.destroy_actor(a)
k = eas.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)); k.set_actor_label("A9DIS_Kamera")
unreal.SystemLibrary.execute_console_command(None, "a9.Menu 0")   # BATCH 6: ana menu bu testte kapali
les.editor_request_begin_play()
st["h"] = unreal.register_slate_post_tick_callback(tick)
dump()
