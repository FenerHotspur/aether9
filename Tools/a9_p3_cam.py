# PART 3/3 - yalniz KOKPIT CAM golgelendiricileri: pencere, CRT, FDAI/gosterge cami (A9_Demo_Kokpit, yalniz editor PIE; paket YOK).
# Amac: dusuk opaklikta toz/yansima; derin uzay GRILESMESIN, kontrast yikanmasin, DSKY V16 N68 / CRT izleri / analog gostergeler bulanmasin.
# Yontem (ana malzemelere DOKUNULMAZ, yeni doku yok):
#   MI_A9_Ic_Cam (pencere): M_A9_Ic_Cam (sabit acik gri 0.85-0.95 renk, opaklik 0.10 -> pencerenin ustune gri perde) yerine
#       kokpit cam ana malzemesi M_A9_Cam'a baglanir (koyu ton + T_A9_Asinma tozu), opaklik ve toz dusuk.
#   MI_A9_Ic_Cam_Gosterge (YENI, M_A9_Cam): K05 FDAI/gosterge + K03 on panel cam yuvalari (yalniz malzeme yuvasi ust-yazilir).
#   MI_A9_KadranCam (K3D kadran camlari): toz 0.40 -> 0.15, opaklik 0.07 -> 0.035.   MI_A9_CRT: cam tozu 0.35 -> 0.18, specular 0.9 -> 0.6, cam puruzlulugu 0.08 -> 0.14.
#   DSKY ekrani, uyari lambalari, isiklar, PPV, geometri, dis govde: DOKUNULMADI.
# Orijinaller: Tools/a9_p3_onceki.json (ilk calistirmada). Geri al: py Tools/a9_p3_geri.py
# Kullanim: py a9_p3_cam.py [pencere_opaklik=0.025] [toz=1.0] [yalniz_sonra]
# Cikti: Saved/A9_P3.json + Saved/Screenshots/WindowsEditor/A9P3_{once|sonra}_*.png
import unreal, os, json, time, sys
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_P3.json")
ONCEKI = os.path.join(PROJ, "Tools", "a9_p3_onceki.json")
OP = float(sys.argv[1]) if len(sys.argv) > 1 else 0.025
TZ = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
YALNIZ_SONRA = len(sys.argv) > 3
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); ML = unreal.MathLibrary; MEL = unreal.MaterialEditingLibrary; eal = unreal.EditorAssetLibrary
out = {"hata": [], "adim": [], "pencere_opaklik": OP, "toz": TZ}
st = {"f": 0, "faz": "pie_bekle", "tur": "sonra" if YALNIZ_SONRA else "once", "t": None, "i": 0, "w": 0, "dt": []}
G = {}
def dump(): json.dump(out, open(LOG, "w"), indent=1, ensure_ascii=False, default=str)
def v(x): return [round(x.x, 1), round(x.y, 1), round(x.z, 1)]

MATP = "/Game/_Project/Cockpit/v3/Malzeme/"; KOK = "/Game/_Project/Art/Materials/Kokpit/"
CAM = KOK + "M_A9_Cam"; ASINMA = "/Game/_Project/Art/Cockpit/Dokular/Asinma/T_A9_Asinma"
IC_CAM = MATP + "MI_A9_Ic_Cam"; KADRAN = KOK + "MI_A9_KadranCam"; CRT = KOK + "MI_A9_CRT"; GOST = "MI_A9_Ic_Cam_Gosterge"
PENCERE = ({"BaseOpacity": OP, "GlassDust": 0.12 * TZ}, {"Tint": (0.030, 0.033, 0.036)})
GOSTERGE = ({"BaseOpacity": 0.03, "GlassDust": 0.15 * TZ}, {"Tint": (0.020, 0.022, 0.024)})
KADRAN_YENI = {"GlassDust": 0.15 * TZ, "BaseOpacity": 0.035}
CRT_YENI = {"GlassDust": 0.18 * TZ, "Specular": 0.6, "GlassRoughness": 0.14}
GOST_AKTOR = ["A9_Demo_K_K05_FDAI_Gostergeler", "A9_Demo_K_K03_On_Paneller"]

def mi_oku(m):
    par = m.get_editor_property("parent"); d = {"ebeveyn": par.get_path_name().split(".")[0] if par else None, "skaler": {}, "vektor": {}, "doku": {}}
    for k in MEL.get_scalar_parameter_names(m): d["skaler"][str(k)] = MEL.get_material_instance_scalar_parameter_value(m, k)
    for k in MEL.get_vector_parameter_names(m):
        c = MEL.get_material_instance_vector_parameter_value(m, k); d["vektor"][str(k)] = [c.r, c.g, c.b]
    for k in MEL.get_texture_parameter_names(m):
        t = MEL.get_material_instance_texture_parameter_value(m, k); d["doku"][str(k)] = t.get_path_name().split(".")[0] if t else None
    return d
def mi_yaz(m, parent, sc, vec, tex):
    MEL.clear_all_material_instance_parameters(m); MEL.set_material_instance_parent(m, parent)
    for k, t in tex.items(): MEL.set_material_instance_texture_parameter_value(m, k, t)
    for k, x in sc.items(): MEL.set_material_instance_scalar_parameter_value(m, k, float(x))
    for k, c in vec.items(): MEL.set_material_instance_vector_parameter_value(m, k, unreal.LinearColor(c[0], c[1], c[2], 1.0))
    MEL.update_material_instance(m); eal.save_loaded_asset(m)
def uygula():
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": raise RuntimeError("yanlis harita " + ues.get_editor_world().get_name())
    cam = unreal.load_asset(CAM); TX = {"WearTex": unreal.load_asset(ASINMA)}
    if not cam or not TX["WearTex"]: raise RuntimeError("M_A9_Cam / T_A9_Asinma yok")
    try: out["m_a9_cam"] = {k: str(cam.get_editor_property(k)) for k in ("blend_mode", "shading_model", "translucency_lighting_mode", "two_sided")}
    except Exception as e: out["m_a9_cam"] = str(e)[:150]
    if os.path.exists(ONCEKI): once = json.load(open(ONCEKI))
    else:
        once = {"mat": {p: mi_oku(unreal.load_asset(p)) for p in (IC_CAM, KADRAN, CRT)}}
        json.dump(once, open(ONCEKI, "w"), indent=1)
    out["orijinal"] = once
    mi_yaz(unreal.load_asset(IC_CAM), cam, PENCERE[0], PENCERE[1], TX)
    for p, yeni in ((KADRAN, KADRAN_YENI), (CRT, CRT_YENI)):
        m = unreal.load_asset(p)
        for k, x in yeni.items(): MEL.set_material_instance_scalar_parameter_value(m, k, float(x))
        MEL.update_material_instance(m); eal.save_loaded_asset(m)
    at = unreal.AssetToolsHelpers.get_asset_tools(); acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}; out["yuva"] = {}
    gp = MATP + GOST
    g = unreal.load_asset(gp) if eal.does_asset_exist(gp) else at.create_asset(GOST, MATP[:-1], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi_yaz(g, cam, GOSTERGE[0], GOSTERGE[1], TX)
    for etiket in GOST_AKTOR:
        a = acts.get(etiket)
        if not a: out["hata"].append("aktor yok " + etiket); continue
        c = a.get_component_by_class(unreal.StaticMeshComponent); n = 0
        for i, cur in enumerate(c.get_materials()):
            if cur and cur.get_path_name().split(".")[0] in (IC_CAM, gp): c.set_material(i, g); n += 1
        out["yuva"][etiket] = n
        if n == 0: out["hata"].append("yuva bulunamadi " + etiket)
    out["kaydedildi"] = bool(les.save_current_level())

# ------------------------------------------------------------------ PIE olcum + foto
HEDEF = [("pilot", [], 85.0), ("pencere_uzay", [(140.0, 0.0, 150.0)], 60.0), ("gostergeler", ["K3D_Gosterge_0", "K3D_Gosterge_1", "K3D_Gosterge_6"], 20.0), ("fdai", ["K3D_FDAI"], 26.0), ("gostergeler_lmp", ["K3D_Gosterge_2", "K3D_Gosterge_3", "K3D_Gosterge_4", "K3D_Gosterge_7"], 20.0), ("crt_sol", ["K3D_CRT_Sol"], 22.0), ("dsky_v16n68", ["K3D_DSKY_Yazi"], 16.0)]
KAM = "A9P3_Kamera"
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
            try:   # DSKY: V16 N68 ENTR
                keys = {a.get_editor_property("legend"): a for a in G["acts"] if a.get_class().get_name() == "CockpitDSKYKey"}
                for k in ["VERB", "1", "6", "NOUN", "6", "8", "ENTR"]:
                    if k in keys: keys[k].on_interact_pressed(G["pawn"]); keys[k].on_interact_released(G["pawn"])
            except Exception as e: out["hata"].append("dsky " + str(e)[:120])
            st["faz"] = "foto"; st["i"] = 0; st["w"] = 0; dump(); return
        if fz == "foto":
            if st["i"] >= len(HEDEF):
                G["pc"].set_view_target_with_blend(G["pawn"], 0.0)
                les.editor_request_end_play(); st["faz"] = "kapan"; st["t"] = time.time(); return
            ad, names, fov = HEDEF[st["i"]]
            if st["w"] == 0: look_at(names, fov)
            st["w"] += 1
            if st["w"] == 40: cmd("HighResShot 1600x900 filename=A9P3_%s_%s" % (st["tur"], ad))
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
    try: kamera_sil(); out["son_kayit"] = bool(les.save_current_level())   # gecici kamera haritada kalmasin
    except Exception as e: out["hata"].append("son " + str(e))
    out["bitti"] = True; dump(); unreal.log("A9_P3_BITTI")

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
