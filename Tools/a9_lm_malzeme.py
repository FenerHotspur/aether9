# LM MALZEME YENILEME - yalniz KOKPIT IC malzeme ornekleri (A9_Demo_Kokpit, yalniz editor PIE; paket YOK).
# Referans: yaslanmis acik sicak-gri boyali aluminyum, kenar/perçin kirliligi, siyah panel yuzleri siyah kalir, koyu puruzlu kaucuk zemin.
# Yontem: YALNIZ mevcut ornek parametreleri (M_A9_Boya / M_A9_Dis_PBR cocuklari). YENI doku/malzeme/yuva/geometri/isik YOK -> shader maliyeti degismez.
#   Ekranlar (CRT, DSKY EL, FDAI, lamba, cam, etiket) DOKUNULMAZ.
# Orijinaller: Tools/a9_lm_onceki.json (ilk calistirmada). Geri al: py Tools/a9_lm_geri.py
# Kullanim: py a9_lm_malzeme.py [parlaklik=2.0] [yalniz_sonra]   (1.0 ilk deneme: sahne isigi los, panel hala koyu gorundu)
# Cikti: Saved/A9_LM.json + Saved/Screenshots/WindowsEditor/A9LM_{once|sonra}_*.png
import unreal, os, json, time, sys
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_LM.json")
ONCEKI = os.path.join(PROJ, "Tools", "a9_lm_onceki.json")
PK = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
YALNIZ_SONRA = len(sys.argv) > 2
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); ML = unreal.MathLibrary; MEL = unreal.MaterialEditingLibrary; eal = unreal.EditorAssetLibrary
out = {"hata": [], "adim": [], "parlaklik": PK}
st = {"f": 0, "faz": "pie_bekle", "tur": "sonra" if YALNIZ_SONRA else "once", "t": None, "i": 0, "w": 0, "dt": []}
G = {}
def dump(): json.dump(out, open(LOG, "w"), indent=1, ensure_ascii=False, default=str)
def v(x): return [round(x.x, 1), round(x.y, 1), round(x.z, 1)]
MATP = "/Game/_Project/Cockpit/v3/Malzeme/"; KOK = "/Game/_Project/Art/Materials/Kokpit/"
def gri(r, g, b): return (r * PK, g * PK, b * PK)
SICAK_GRI = gri(0.205, 0.198, 0.186)          # desature sicak gri boya (referans ~ sRGB 125-130)
CIP = (0.34, 0.335, 0.32)                       # boya kalkan yerde mat aluminyum
# (ornek, skaler, vektor) -- yalniz yazilan anahtarlar degisir
HEDEF = [
    (MATP + "MI_A9_Ic_Panel_Gri", {"RoughBias": 0.20, "NormalStrength": 0.7, "WearAmount": 0.24, "DustAmount": 0.16, "BrushAmount": 0.05, "SmudgeAmount": 0.22, "BareRough": 0.55, "Variation": 0.38},
        {"PaintColor": SICAK_GRI, "BareMetal": CIP, "DustTint": (0.17, 0.162, 0.15)}),
    (MATP + "MI_A9_Ic_Panel_Gri_DSKY", {"RoughBias": 0.16, "NormalStrength": 0.7, "WearAmount": 0.34, "DustAmount": 0.10, "BrushAmount": 0.05, "SmudgeAmount": 0.42, "BareRough": 0.40, "Variation": 0.38},
        {"PaintColor": SICAK_GRI, "BareMetal": CIP, "DustTint": (0.17, 0.162, 0.15)}),
    (KOK + "M_A9_PaintedAluminum", {"RoughBias": 0.18, "MetalBias": 0.06, "NormalStrength": 0.9, "WearAmount": 0.24, "DustAmount": 0.16, "BrushAmount": 0.06, "SmudgeAmount": 0.20, "BareRough": 0.55},
        {"PaintColor": SICAK_GRI, "BareMetal": CIP, "DustTint": (0.17, 0.162, 0.15)}),
    (MATP + "MI_A9_Ic_Yuz_Siyah", {"WearAmount": 0.14, "DustAmount": 0.12, "SmudgeAmount": 0.20, "BrushAmount": 0.06},
        {"PaintColor": (0.024, 0.024, 0.025), "BareMetal": (0.22, 0.22, 0.21), "DustTint": (0.15, 0.145, 0.14)}),
    (KOK + "M_A9_DarkSteel_Bakelite", {"WearAmount": 0.16, "DustAmount": 0.12, "SmudgeAmount": 0.18},
        {"PaintColor": (0.024, 0.024, 0.026), "BareMetal": (0.22, 0.22, 0.21), "DustTint": (0.15, 0.145, 0.14)}),
    (MATP + "MI_A9_Ic_Koyu_Metal", {"WearAmount": 0.10, "DustAmount": 0.08, "SmudgeAmount": 0.14, "RustMix": 0.04, "RoughScale": 0.72},
        {"PaintColor": (0.075, 0.072, 0.068), "BareMetal": (0.22, 0.215, 0.205), "DustTint": (0.15, 0.145, 0.14)}),
    (MATP + "MI_A9_Ic_Yapi_Alu", {"WearAmount": 0.06, "DustAmount": 0.06, "SmudgeAmount": 0.10, "RoughScale": 0.74},
        {"PaintColor": (0.43, 0.425, 0.41), "BareMetal": (0.48, 0.475, 0.46), "DustTint": (0.17, 0.162, 0.15)}),
    (MATP + "MI_A9_Ic_Yapi_Alu_Pencere", {"WearAmount": 0.08, "DustAmount": 0.05, "SmudgeAmount": 0.18, "RoughScale": 0.74},
        {"PaintColor": (0.43, 0.425, 0.41), "BareMetal": (0.48, 0.475, 0.46), "DustTint": (0.17, 0.162, 0.15)}),
    (KOK + "MI_A9_TusGri", {"RoughBias": 0.24, "SmudgeAmount": 0.34, "WearAmount": 0.10}, {}),       # cok basilan tus: hafif cilali
    (MATP + "MI_A9_Ic_Kaucuk", {"RoughMin": 0.86, "RoughMax": 0.96, "NormalStrength": 0.35, "Cavity": 0.25, "Metallic": 0.0},
        {"ColorA": (0.032, 0.031, 0.030), "ColorB": (0.045, 0.044, 0.042)}),                       # koyu komur kaucuk zemin
]
def mi_oku(m):
    par = m.get_editor_property("parent"); d = {"ebeveyn": par.get_path_name().split(".")[0] if par else None, "skaler": {}, "vektor": {}, "doku": {}}
    for k in MEL.get_scalar_parameter_names(m): d["skaler"][str(k)] = MEL.get_material_instance_scalar_parameter_value(m, k)
    for k in MEL.get_vector_parameter_names(m):
        c = MEL.get_material_instance_vector_parameter_value(m, k); d["vektor"][str(k)] = [c.r, c.g, c.b]
    for k in MEL.get_texture_parameter_names(m):
        t = MEL.get_material_instance_texture_parameter_value(m, k); d["doku"][str(k)] = t.get_path_name().split(".")[0] if t else None
    return d
def uygula():
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": raise RuntimeError("yanlis harita " + ues.get_editor_world().get_name())
    if os.path.exists(ONCEKI): once = json.load(open(ONCEKI))
    else:
        once = {"mat": {}}
        for p, sc, vec in HEDEF:
            m = unreal.load_asset(p)
            if m: once["mat"][p] = mi_oku(m)
        json.dump(once, open(ONCEKI, "w"), indent=1)
    out["degisen"] = {}
    for p, sc, vec in HEDEF:
        m = unreal.load_asset(p)
        if not m: out["hata"].append("malzeme yok " + p); continue
        ad_s = [str(k) for k in MEL.get_scalar_parameter_names(m)]; ad_v = [str(k) for k in MEL.get_vector_parameter_names(m)]
        for k, x in sc.items():
            if k in ad_s: MEL.set_material_instance_scalar_parameter_value(m, k, float(x))
            else: out["hata"].append("skaler yok %s.%s" % (p.split("/")[-1], k))
        for k, c in vec.items():
            if k in ad_v: MEL.set_material_instance_vector_parameter_value(m, k, unreal.LinearColor(c[0], c[1], c[2], 1.0))
            else: out["hata"].append("vektor yok %s.%s" % (p.split("/")[-1], k))
        MEL.update_material_instance(m); eal.save_loaded_asset(m)
        out["degisen"][p.split("/")[-1]] = mi_oku(m)
    out["kaydedildi"] = True

# ------------------------------------------------------------------ PIE olcum + foto
FOTO = [("pilot", [], 85.0), ("dsky_tus", [(56.2, 39.9, 24.5)], 30.0), ("salter", ["Salter_MainBusB", "K3D_FDAI"], 42.0), ("pencere_cerceve", [(72.0, 28.0, 62.0)], 40.0), ("sol_duvar", [(30.0, -45.0, 50.0)], 60.0), ("zemin", [(45.0, 0.0, 8.0)], 75.0), ("sag_duvar", [(30.0, 45.0, 50.0)], 60.0)]
KAM = "A9LM_Kamera"
def kamera_sil():
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == KAM: eas.destroy_actor(a)
def kamera_koy():
    kamera_sil(); k = eas.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)); k.set_actor_label(KAM)
def setup(gw):
    GS = unreal.GameplayStatics; G.clear()
    G["gw"] = gw; G["pc"] = GS.get_player_controller(gw, 0); G["pawn"] = G["pc"].get_controlled_pawn()
    acts = GS.get_all_actors_of_class(gw, unreal.Actor); by = {}
    for a in acts:
        try: by[a.get_actor_label()] = a
        except Exception: by[a.get_name()] = a
    G["by"] = by; G["acts"] = acts; G["S"] = by.get("Aether9_Test"); G["rot0"] = G["pc"].player_camera_manager.get_camera_rotation()
    G["eye_local"] = ML.inverse_transform_location(G["S"].get_actor_transform(), G["pc"].player_camera_manager.get_camera_location())
    out["goz_arac_yerel"] = v(G["eye_local"])
def cmd(c): unreal.SystemLibrary.execute_console_command(G["gw"], c, G["pc"]); out["adim"].append([st["tur"], c])
def look_at(names, fov):
    pts = []; T = G["S"].get_actor_transform()
    for n in names:
        if isinstance(n, tuple): pts.append(ML.transform_location(T, unreal.Vector(*n))); continue
        a = G["by"].get(n)
        if a: o, e = a.get_actor_bounds(False); pts.append(o)
        else: out["hata"].append("hedef yok " + n)
    cam = ML.transform_location(T, G["eye_local"])
    if pts:
        c = unreal.Vector(sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts), sum(p.z for p in pts) / len(pts))
        rot = ML.find_look_at_rotation(cam, c)
    else: rot = G["rot0"]
    ca = G["by"].get(KAM)
    if not ca: raise RuntimeError(KAM + " PIE dunyasinda yok")
    ca.detach_from_actor(); ca.set_actor_location_and_rotation(cam, rot, False, True)
    ca.attach_to_actor(G["S"], "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
    ca.camera_component.set_field_of_view(fov); G["pc"].set_view_target_with_blend(ca, 0.0)
def tick(dt):
    if st.get("mesgul"): return   # kaydetme sirasinda Slate yeniden pompalanir: tick'e yeniden girilmesin (sonsuz ozyineleme olmustu)
    st["f"] += 1
    try:
        fz = st["faz"]
        if fz == "pie_bekle":
            gw = unreal.EditorLevelLibrary.get_game_world()
            if not gw:
                if st["f"] > 20000: out["hata"].append("PIE baslamadi " + st["tur"]); fin()
                return
            if st["t"] is None: st["t"] = time.time()
            if time.time() - st["t"] < 6.0: return
            setup(gw); cmd("a9.Hikaye 0"); cmd("a9.Inis 300 -3"); st["faz"] = "isin"; st["t"] = time.time(); return
        if fz == "isin":
            if time.time() - st["t"] < 5.0: return
            st["faz"] = "olc"; st["t"] = time.time(); st["dt"] = []; return
        if fz == "olc":
            st["dt"].append(dt)
            if time.time() - st["t"] < 10.0: return
            d = sorted(st["dt"]); n = len(d)
            out["fps_" + st["tur"]] = {"kare": n, "ort_fps": round(n / max(sum(d), 1e-6), 1), "yuzde1_dusuk_fps": round(1.0 / max(d[int(n * 0.99) - 1 if n > 100 else -1], 1e-6), 1),
                                       "not": "editor PIE penceresi; ~8 FPS ise editor arka planda kisilmis demektir ve GECERSIZDIR; paket olcumu degil"}
            cmd("rhi.DumpMemory"); cmd("stat none")
            st["faz"] = "foto"; st["i"] = 0; st["w"] = 0; dump(); return
        if fz == "foto":
            if st["i"] >= len(FOTO):
                G["pc"].set_view_target_with_blend(G["pawn"], 0.0)
                les.editor_request_end_play(); st["faz"] = "kapan"; st["t"] = time.time(); return
            ad, names, fov = FOTO[st["i"]]
            if st["w"] == 0: look_at(names, fov)
            st["w"] += 1
            if st["w"] == 40: cmd("HighResShot 1600x900 filename=A9LM_%s_%s" % (st["tur"], ad))
            if st["w"] >= 90: st["i"] += 1; st["w"] = 0
            return
        if fz == "kapan":
            if unreal.EditorLevelLibrary.get_game_world() or time.time() - st["t"] < 4.0:
                if time.time() - st["t"] > 60: out["hata"].append("PIE kapanmadi"); fin()
                return
            if st["tur"] == "once":
                st["mesgul"] = True
                try: kamera_sil(); uygula(); kamera_koy(); dump()
                finally: st["mesgul"] = False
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
    try: unreal.SystemLibrary.execute_console_command(None, "a9.Menu 1")
    except Exception: pass
    try:
        if "thr" in st: st["perf"].set_editor_property("throttle_cpu_when_not_foreground", st["thr"])
    except Exception: pass
    try: kamera_sil(); out["son_kayit"] = bool(les.save_current_level())   # gecici kamera haritada kalmasin
    except Exception as e: out["hata"].append("son " + str(e))
    out["bitti"] = True; dump(); unreal.log("A9_LM_BITTI")

try:
    if [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]: raise RuntimeError("acik harita kirli: durdu")
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": les.load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": raise RuntimeError("demo haritasi acilamadi")
    if YALNIZ_SONRA: uygula()
    kamera_koy(); dump()
    unreal.SystemLibrary.execute_console_command(None, "a9.Menu 0")
    les.editor_request_begin_play()
    st["h"] = unreal.register_slate_post_tick_callback(tick)
except Exception:
    import traceback; out["hata"].append(traceback.format_exc()); out["bitti"] = True; dump()
