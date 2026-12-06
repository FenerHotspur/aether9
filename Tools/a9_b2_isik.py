# BATCH 2 - sinematik isik + parlama azaltma (A9_Demo_Kokpit, yalniz editor PIE; paket YOK).
# Akis: PIE "once" (FPS + 5 foto) -> PIE kapat -> isik/PPV/panel malzemesi uygula + kaydet -> PIE "sonra" (FPS + 5 foto) -> PIE kapat.
# Geometriye, L_Test'e, Demo_v3/v4'e dokunmaz. Onceki degerler: Tools/a9_b2_onceki.json (geri al: py Tools/a9_b2_geri.py).
# Kullanim: py a9_b2_isik.py [dolgu_carpani=2.0] [pozlama_bias=-0.25] [yalniz_sonra]
# Cikti: Saved/A9_B2.json + Saved/Screenshots/WindowsEditor/A9B2_{once|sonra}_*.png
import unreal, os, json, time, sys
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_B2.json")
ONCEKI = os.path.join(PROJ, "Tools", "a9_b2_onceki.json")
K = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
BIAS = float(sys.argv[2]) if len(sys.argv) > 2 else -0.25
YALNIZ_SONRA = len(sys.argv) > 3
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); MEL = unreal.MaterialEditingLibrary
out = {"hata": [], "adim": [], "K": K, "bias": BIAS}
st = {"f": 0, "faz": "pie_bekle", "tur": "sonra" if YALNIZ_SONRA else "once", "t": None, "i": 0, "w": 0, "dt": []}
G = {}
def dump(): json.dump(out, open(LOG, "w"), indent=1, ensure_ascii=False, default=str)
def v(x): return [round(x.x, 1), round(x.y, 1), round(x.z, 1)]
def LC(r, g, b): return unreal.LinearColor(r, g, b, 1.0)

# ------------------------------------------------------------------ hedef degerler
# (siddet, renk veya None, yaricap veya None). Dolgu grubu K ile carpilir: duz gri gorunumun kaynagi golgesiz dolgu isiklari.
WARM = (1.0, 0.86, 0.70); COOL = (0.80, 0.88, 1.0)
ISIK = {
    "A9_Demo_Isik_0": (600 * 0.32 * K, WARM, 230), "A9_Demo_Isik_1": (480 * 0.32 * K, WARM, 230), "A9_Demo_Isik_2": (600 * 0.28 * K, WARM, 230),
    "A9_Demo_Isik_3": (360 * 0.30 * K, WARM, 220), "A9_Demo_Isik_4": (360 * 0.30 * K, WARM, 220), "A9_Demo_Isik_5": (300 * 0.30 * K, WARM, 200),
    "Kokpit_Yan_Sol": (1600 * 0.34 * K, COOL, None), "Kokpit_Yan_Sag": (1600 * 0.34 * K, COOL, None),
    "Kokpit_Konsol_Sol": (520 * 0.45 * K, None, None), "Kokpit_Konsol_Sag": (520 * 0.45 * K, None, None),
    "Kokpit_Dolgu": (1900 * 0.32 * K, None, None),          # golgesiz yonlu dolgu
    "Ay_Yansima": (9000 * 0.75, None, None),                 # govdeyi alttan delip gecen golgesiz ay yansimasi
    "Kokpit_Isik_Pencere": (700 * 1.15, (0.84, 0.90, 1.0), None),   # anahtar isik: pencereden gelen soguk gun isigi
    "Kokpit_Isik_Panel": (150.0, (1.0, 0.52, 0.14), None),    # pratik isik: kehribar panel aydinlatmasi
    "Kokpit_Isik_CRT": (90.0, None, None),                   # pratik isik: yesil CRT yansimasi
}
PPV = {"auto_exposure_bias": BIAS, "bloom_intensity": 0.20, "bloom_threshold": 1.0, "vignette_intensity": 0.62, "film_grain_intensity": 0.32,
       "scene_fringe_intensity": 0.30, "lens_flare_intensity": 0.10, "film_toe": 0.62, "film_slope": 0.90,
       "color_saturation": (0.86, 0.86, 0.86, 1.0), "color_contrast": (1.07, 1.07, 1.07, 1.0)}
MI_PANEL = "/Game/_Project/Cockpit/v3/Malzeme/MI_A9_Ic_Panel_Gri"   # kilitli karar: ana panel koyu mat antrasit
PANEL = {"vektor": {"ColorA": (0.090, 0.093, 0.100), "ColorB": (0.072, 0.074, 0.080)}, "skaler": {"RoughMin": 0.72, "RoughMax": 0.86}}

def uygula():
    once = {"isik": {}, "ppv": {}, "panel": {"vektor": {}, "skaler": {}}}
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": raise RuntimeError("yanlis harita " + ues.get_editor_world().get_name())
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    for lab, (inten, col, rad) in ISIK.items():
        a = acts.get(lab)
        if not a: out["hata"].append("isik yok " + lab); continue
        c = a.get_component_by_class(unreal.LightComponent)
        oc = c.get_editor_property("light_color"); row = {"siddet": c.get_editor_property("intensity"), "renk": [oc.r, oc.g, oc.b]}
        try: row["yaricap"] = c.get_editor_property("attenuation_radius")
        except Exception: pass
        once["isik"][lab] = row
        c.set_intensity(float(inten))
        if col: c.set_light_color(LC(*col))
        if rad and "yaricap" in row: c.set_attenuation_radius(float(rad))
    for a in acts.values():
        if isinstance(a, unreal.PostProcessVolume) and a.get_actor_label() == "Pozlama":
            s = a.settings
            for p, val in PPV.items():
                try:
                    old = s.get_editor_property(p); once["ppv"][p] = [bool(s.get_editor_property("override_" + p)), [old.x, old.y, old.z, old.w] if isinstance(val, tuple) else old]
                    s.set_editor_property("override_" + p, True)
                    s.set_editor_property(p, unreal.Vector4(*val) if isinstance(val, tuple) else float(val))
                except Exception as e: out["hata"].append("ppv %s: %s" % (p, str(e)[:120]))
            a.set_editor_property("settings", s)
    mi = unreal.load_asset(MI_PANEL)
    if mi:
        for k, val in PANEL["vektor"].items():
            o = MEL.get_material_instance_vector_parameter_value(mi, k); once["panel"]["vektor"][k] = [o.r, o.g, o.b]
            MEL.set_material_instance_vector_parameter_value(mi, k, LC(*val))
        for k, val in PANEL["skaler"].items():
            once["panel"]["skaler"][k] = MEL.get_material_instance_scalar_parameter_value(mi, k)
            MEL.set_material_instance_scalar_parameter_value(mi, k, float(val))
        MEL.update_material_instance(mi); unreal.EditorAssetLibrary.save_loaded_asset(mi)
    else: out["hata"].append("panel MI yok")
    if not os.path.exists(ONCEKI): json.dump(once, open(ONCEKI, "w"), indent=1)   # yalniz ILK calistirmada: gercek orijinal degerler
    out["uygulama_oncesi"] = once
    out["kaydedildi"] = bool(les.save_current_level())

# ------------------------------------------------------------------ PIE olcum + foto
HEDEF = [("genel", [], 85.0), ("dsky_uyari", ["K3D_DSKY_Yazi", "K3D_UyariPanel"], 38.0), ("gostergeler", ["*gauges"], 38.0), ("crt_sol", ["K3D_CRT_Sol"], 38.0), ("fdai_cdr", ["K3D_FDAI"], 38.0)]
def kamera_koy():
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == "A9B2_Kamera": eas.destroy_actor(a)
    k = eas.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)); k.set_actor_label("A9B2_Kamera"); return k
def kamera_sil():
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == "A9B2_Kamera": eas.destroy_actor(a)
def setup(gw):
    GS = unreal.GameplayStatics; G.clear()
    G["gw"] = gw; G["pc"] = GS.get_player_controller(gw, 0); G["pawn"] = G["pc"].get_controlled_pawn()
    acts = GS.get_all_actors_of_class(gw, unreal.Actor); by = {}
    for a in acts:
        try: by[a.get_actor_label()] = a
        except Exception: by[a.get_name()] = a
    G["by"] = by; G["gauges"] = [a for a in acts if a.get_class().get_name() == "CockpitGauge"]
    G["S"] = by.get("Aether9_Test"); G["rot0"] = G["pc"].player_camera_manager.get_camera_rotation()
    G["eye_local"] = unreal.MathLibrary.inverse_transform_location(G["S"].get_actor_transform(), G["pc"].player_camera_manager.get_camera_location())
    out["goz_arac_yerel"] = v(G["eye_local"])
def cmd(c): unreal.SystemLibrary.execute_console_command(G["gw"], c, G["pc"]); out["adim"].append([st["tur"], c])
def look_at(names, fov):
    pts = []
    for n in names:
        if n == "*gauges": pts += [g.get_actor_location() for g in G["gauges"]]; continue
        a = G["by"].get(n)
        if a: o, e = a.get_actor_bounds(False); pts.append(o)
        else: out["hata"].append("hedef yok " + n)
    cam = unreal.MathLibrary.transform_location(G["S"].get_actor_transform(), G["eye_local"])
    if pts:
        c = unreal.Vector(sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts), sum(p.z for p in pts) / len(pts))
        rot = unreal.MathLibrary.find_look_at_rotation(cam, c)
    else: rot = G["rot0"]
    ca = G["by"].get("A9B2_Kamera")
    if not ca: raise RuntimeError("A9B2_Kamera PIE dunyasinda yok")
    ca.detach_from_actor(); ca.set_actor_location_and_rotation(cam, rot, False, True)
    ca.attach_to_actor(G["S"], "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
    ca.camera_component.set_field_of_view(fov); G["pc"].set_view_target_with_blend(ca, 0.0)
def tick(dt):
    st["f"] += 1
    try:
        fz = st["faz"]
        if fz == "pie_bekle":
            gw = unreal.EditorLevelLibrary.get_game_world()
            if not gw:
                if st["f"] > 6000: out["hata"].append("PIE baslamadi " + st["tur"]); fin()
                return
            if st["t"] is None: st["t"] = time.time()
            if time.time() - st["t"] < 6.0: return
            setup(gw); cmd("a9.Hikaye 0"); cmd("a9.Inis 300 -3"); st["faz"] = "isin"; st["t"] = time.time(); return
        if fz == "isin":
            if time.time() - st["t"] < 3.0: return
            st["faz"] = "olc"; st["t"] = time.time(); st["dt"] = []; return
        if fz == "olc":
            st["dt"].append(dt)
            if time.time() - st["t"] < 6.0: return
            d = sorted(st["dt"]); n = len(d)
            out["fps_" + st["tur"]] = {"kare": n, "ort_fps": round(n / max(sum(d), 1e-6), 1), "yuzde1_dusuk_fps": round(1.0 / max(d[int(n * 0.99) - 1 if n > 100 else -1], 1e-6), 1),
                                       "not": "editor PIE penceresi; paket olcumu degil, yalniz once/sonra karsilastirmasi icin"}
            pan = G["by"].get("K3D_UyariPanel")
            if pan: pan.set_lamp_test(True)
            st["faz"] = "foto"; st["i"] = 0; st["w"] = 0; dump(); return
        if fz == "foto":
            if st["i"] >= len(HEDEF):
                pan = G["by"].get("K3D_UyariPanel")
                if pan: pan.set_lamp_test(False)
                G["pc"].set_view_target_with_blend(G["pawn"], 0.0)
                les.editor_request_end_play(); st["faz"] = "kapan"; st["t"] = time.time(); return
            ad, names, fov = HEDEF[st["i"]]
            if st["w"] == 0: look_at(names, fov)
            st["w"] += 1
            if st["w"] == 30: cmd("HighResShot 1600x900 filename=A9B2_%s_%s" % (st["tur"], ad))
            if st["w"] >= 70: st["i"] += 1; st["w"] = 0
            return
        if fz == "kapan":
            if unreal.EditorLevelLibrary.get_game_world() or time.time() - st["t"] < 4.0:
                if time.time() - st["t"] > 60: out["hata"].append("PIE kapanmadi"); fin()
                return
            if st["tur"] == "once":
                kamera_sil(); uygula(); kamera_koy(); dump()
                st["tur"] = "sonra"; st["faz"] = "pie_bekle"; st["t"] = None; st["f"] = 0
                les.editor_request_begin_play(); return
            fin(); return
    except Exception:
        import traceback; out["hata"].append(traceback.format_exc()); fin()
def fin():
    try: unreal.unregister_slate_post_tick_callback(st["h"])
    except Exception: pass
    try:
        if unreal.EditorLevelLibrary.get_game_world(): les.editor_request_end_play()
    except Exception: pass
    try: kamera_sil(); out["son_kayit"] = bool(les.save_current_level())   # gecici kamera haritada kalmasin
    except Exception as e: out["hata"].append("son " + str(e))
    out["bitti"] = True; dump(); unreal.log("A9_B2_BITTI")

try:
    if [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]: raise RuntimeError("acik harita kirli: durdu")
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": les.load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": raise RuntimeError("demo haritasi acilamadi")
    if YALNIZ_SONRA: uygula()
    kamera_koy(); dump()
    les.editor_request_begin_play()
    st["h"] = unreal.register_slate_post_tick_callback(tick)
except Exception:
    import traceback; out["hata"].append(traceback.format_exc()); out["bitti"] = True; dump()
