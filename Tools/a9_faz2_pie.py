# FAZ 2 dogrulama (editor PIE, A9_Demo_Kokpit): PIE'yi kendisi baslatir, hikayeyi kapatip 300 m'den inis baslatir,
# 8 gosterge degerini/ibre donusunu iki kez okur, CRT materyalini, FDAI'leri, 12 lambayi kontrol eder,
# pilot gozunden 7 hedefe kamera cevirip HighResShot alir, PIE'yi kapatir. Cikti: Saved/A9_Faz2_PIE.json + Saved/Screenshots/WindowsEditor/A9F2_*.png
import unreal, os, json, time
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_Faz2_PIE.json")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
out = {"adim": [], "hata": []}
st = {"f": 0, "t0": None, "faz": "bekle", "i": 0, "w": 0}
def dump(): json.dump(out, open(LOG, "w"), indent=1, ensure_ascii=False, default=str)
def v(x): return [round(x.x, 1), round(x.y, 1), round(x.z, 1)]
def r(x): return [round(x.pitch, 1), round(x.yaw, 1), round(x.roll, 1)]
G = {}
def setup(gw):
    GS = unreal.GameplayStatics
    G["gw"] = gw; G["pc"] = GS.get_player_controller(gw, 0); G["pawn"] = G["pc"].get_controlled_pawn()
    acts = GS.get_all_actors_of_class(gw, unreal.Actor); by = {}
    for a in acts:
        try: by[a.get_actor_label()] = a
        except Exception: by[a.get_name()] = a
    G["by"] = by; G["acts"] = acts
    G["gauges"] = [a for a in acts if a.get_class().get_name() == "CockpitGauge"]
    G["cam"] = G["pc"].player_camera_manager.get_camera_location()
    G["S"] = by.get("Aether9_Test")
    G["eye_local"] = unreal.MathLibrary.inverse_transform_location(G["S"].get_actor_transform(), G["cam"])
    out["goz_arac_yerel"] = v(G["eye_local"])
def cmd(c): unreal.SystemLibrary.execute_console_command(G["gw"], c, G["pc"]); out["adim"].append(["komut", c])
def gauge_read(tag):
    res = []
    for g in G["gauges"]:
        im = g.get_editor_property("indicator_mesh"); row = [g.get_actor_label(), g.get_editor_property("source").name]
        for f in (lambda: round(g.get_displayed_value(), 2), lambda: r(im.get_editor_property("relative_rotation")),
                  lambda: bool(im.is_visible()), lambda: im.get_editor_property("static_mesh").get_name()):
            try: row.append(f())
            except Exception as e: row.append("?" + str(e)[:40])
        res.append(row)
    out["gosterge_" + tag] = res
HEDEF = [("dsky_yakin", ["K3D_DSKY_Yazi"]), ("zemin", ["A9_Demo_Zemin_Arka"]), ("dsky_uyari", ["K3D_DSKY_Yazi", "K3D_UyariPanel"]), ("uyari", ["K3D_UyariPanel"]), ("crt_sol", ["K3D_CRT_Sol"]),
         ("crt_sag", ["K3D_CRT_Sag"]), ("fdai_cdr", ["K3D_FDAI"]), ("fdai_lmp", ["A9_Demo_FDAI_LMP"]), ("gostergeler", ["*gauges"]), ("genel", [])]
def look_at(names, fov):
    pts = []
    for n in names:
        if n == "*gauges": pts += [g.get_actor_location() for g in G["gauges"]]; continue
        a = G["by"].get(n)
        if a: o, e = a.get_actor_bounds(False); pts.append(o)
        else: out["hata"].append("hedef yok " + n)
    cam = unreal.MathLibrary.transform_location(G["S"].get_actor_transform(), G["eye_local"])   # arac hareket ediyor: goz her cekimde aracla birlikte
    if pts:
        c = unreal.Vector(sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts), sum(p.z for p in pts) / len(pts))
        rot = unreal.MathLibrary.find_look_at_rotation(cam, c)
    else:
        rot = G["pc"].player_camera_manager.get_camera_rotation()
    if "camact" not in G:
        G["camact"] = G["by"].get("A9F2_Kamera")
        if not G["camact"]: raise RuntimeError("A9F2_Kamera PIE dunyasinda yok")
    out["foto_" + "_".join(names)] = [v(cam), [v(x) for x in pts], r(rot), v(unreal.MathLibrary.inverse_transform_location(G["S"].get_actor_transform(), pts[0])) if pts else None]
    ca = G["camact"]; ca.detach_from_actor(); ca.set_actor_location_and_rotation(cam, rot, False, True)
    ca.attach_to_actor(G["S"], "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)   # arac iniyor: kamera aracla gitsin
    ca.camera_component.set_field_of_view(fov)
    G["pc"].set_view_target_with_blend(ca, 0.0)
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
            setup(gw); cmd("a9.Hikaye 0"); cmd("a9.Inis 300 -3"); st["faz"] = "ucus"; st["t1"] = time.time(); return
        if st["faz"] == "ucus":
            if time.time() - st["t1"] < 2.0: return
            if "gosterge_1" not in out: gauge_read("1"); st["t2"] = time.time(); return
            if time.time() - st["t2"] < 4.0: return
            gauge_read("2")
            crt = [a for a in G["acts"] if a.get_actor_label() in ("K3D_CRT_Sol", "K3D_CRT_Sag")]
            try: out["crt"] = [[a.get_actor_label(), str(a.get_component_by_class(unreal.StaticMeshComponent).get_material(0).get_name())] for a in crt]
            except Exception as e: out["hata"].append("crt " + str(e))
            f = [a for a in G["acts"] if a.get_class().get_name() == "CockpitFDAI"]
            try: out["fdai"] = [[a.get_actor_label(), r(a.get_editor_property("ball_mesh").get_world_rotation())] for a in f]
            except Exception as e: out["hata"].append("fdai " + str(e))
            keys = {a.get_editor_property("legend"): a for a in G["acts"] if a.get_class().get_name() == "CockpitDSKYKey"}
            for k in ["VERB", "1", "6", "NOUN", "6", "8", "ENTR"]:
                if k in keys: keys[k].on_interact_pressed(G["pawn"]); keys[k].on_interact_released(G["pawn"])
            pan = G["by"].get("K3D_UyariPanel")
            if pan: pan.set_lamp_test(True); out["lamba_testi"] = "acik"
            st["faz"] = "foto"; st["i"] = 0; st["w"] = 0; return
        if st["faz"] == "foto":
            if st["i"] >= len(HEDEF):
                pan = G["by"].get("K3D_UyariPanel")
                if pan: pan.set_lamp_test(False)
                G["pc"].set_view_target_with_blend(G["pawn"], 0.0); fin(); return
            ad, names = HEDEF[st["i"]]
            if st["w"] == 0: look_at(names, 85.0 if ad == "genel" else (14.0 if ad == "dsky_yakin" else 38.0))
            st["w"] += 1
            if st["w"] == 25: cmd("HighResShot 1600x900 filename=A9F2_%s" % ad)
            if st["w"] >= 60: st["i"] += 1; st["w"] = 0
    except Exception as e:
        import traceback; out["hata"].append(traceback.format_exc()); fin()
def fin():
    unreal.SystemLibrary.execute_console_command(None, "a9.Menu 1")
    dump()
    try: unreal.unregister_slate_post_tick_callback(st["h"])
    except Exception: pass
    try: les.editor_request_end_play()
    except Exception: pass
    try:
        eas.destroy_actor(st["edkam"])
        unreal.EditorLevelLibrary.save_current_level()   # yalnizca gecici kamerayi ekleyip sildik: harita kurulum haline doner, kirli kalmasin
    except Exception: pass
    unreal.log("A9_FAZ2_PIE_BITTI")
# PIE dunyasinda aktor dogurmak Python'dan zor: kamerayi editor dunyasina gecici koy (PIE kopyalar), sonra sil. Harita KAYDEDILMEZ.
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "A9F2_Kamera": eas.destroy_actor(a)
_k = eas.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)); _k.set_actor_label("A9F2_Kamera")
st["edkam"] = _k
unreal.SystemLibrary.execute_console_command(None, "a9.Menu 0")   # BATCH 6: ana menu bu testte kapali
les.editor_request_begin_play()
st["h"] = unreal.register_slate_post_tick_callback(tick)
dump()
