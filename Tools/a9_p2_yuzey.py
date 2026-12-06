# PART 2/3 - yalniz KOKPIT IC boyali panel + metal cerceve YUZEY KALITESI (A9_Demo_Kokpit, yalniz editor PIE; paket YOK).
# Yontem: ic panel/cerceve ornekleri (MI_A9_Ic_*) kokpit ana malzemesi M_A9_Boya'ya baglanir (asinma / firca cizigi / leke / toz zaten orada);
#   YENI DOKU YOK: zaten yuklu T_A9_LM_Firca_* + T_A9_Asinma kullanilir. Dis govdenin ana malzemesi M_A9_Dis_PBR'e DOKUNULMAZ.
#   Cok dokunulan bolgeler icin 2 yeni ornek: MI_A9_Ic_Panel_Gri_DSKY (K04 DSKY paneli), MI_A9_Ic_Yapi_Alu_Pencere (K02 pencere cercevesi)
#   -> yalniz o iki aktorun malzeme yuvasi ust-yazilir (geometri degismez). Salter korumaliklari + DSKY tuslari: leke artirildi.
# Orijinaller: Tools/a9_p2_onceki.json (ilk calistirmada). Geri al: py Tools/a9_p2_geri.py
# Kullanim: py a9_p2_yuzey.py [doseme=24] [leke=1.0] [yalniz_sonra]
# Cikti: Saved/A9_P2.json + Saved/Screenshots/WindowsEditor/A9P2_{once|sonra}_*.png
import unreal, os, json, time, sys
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_P2.json")
ONCEKI = os.path.join(PROJ, "Tools", "a9_p2_onceki.json")
TIL = float(sys.argv[1]) if len(sys.argv) > 1 else 24.0
LK = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
YALNIZ_SONRA = len(sys.argv) > 3
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); ML = unreal.MathLibrary; MEL = unreal.MaterialEditingLibrary; eal = unreal.EditorAssetLibrary
out = {"hata": [], "adim": [], "doseme": TIL, "leke": LK}
st = {"f": 0, "faz": "pie_bekle", "tur": "sonra" if YALNIZ_SONRA else "once", "t": None, "i": 0, "w": 0, "dt": []}
G = {}
def dump(): json.dump(out, open(LOG, "w"), indent=1, ensure_ascii=False, default=str)
def v(x): return [round(x.x, 1), round(x.y, 1), round(x.z, 1)]

MATP = "/Game/_Project/Cockpit/v3/Malzeme/"; KOK = "/Game/_Project/Art/Materials/Kokpit/"
BOYA = KOK + "M_A9_Boya"
FIRCA = "/Game/_Project/Art/Cockpit/Dokular/LM/T_A9_LM_Firca_"; ASINMA = "/Game/_Project/Art/Cockpit/Dokular/Asinma/T_A9_Asinma"
ORTAK = {"Tiling": TIL, "Variation": 0.3, "Contrast": 2.6, "RustMix": 0.0, "Specular": 0.35, "AOMin": 0.025, "VertexAO": 0.0, "WearTiling": TIL * 1.5}
def S(**k): d = dict(ORTAK); d.update(k); return d
# Not: ilk denemede metal cercevelerde leke/toz 0.15/0.10 benekli (leopar) gorundu -> cerceve metallerinde toz ~0, leke 0.06-0.16.
# Not: doseme 12 / asinma dosemesi 6 ile cizik-asinma deseni buyuk ve tekrarli gorundu -> 24 / 36 (K3D orneklerindeki 22-34 / 30-40 araligi).
# (ornek yolu, skalerler, vektorler)  -- boya: mat, metalik degil; cerceve metali: firca cizigi belirgin, kenar asinmasi hafif
HEDEF_MAT = [
    (MATP + "MI_A9_Ic_Panel_Gri", S(RoughScale=1.0, RoughBias=0.12, MetalScale=0.0, MetalBias=0.04, NormalStrength=0.8, WearAmount=0.10, DustAmount=0.05, BrushAmount=0.08, SmudgeAmount=0.12 * LK, BareRough=0.50),
        {"PaintColor": (0.081, 0.0835, 0.09), "BareMetal": (0.30, 0.30, 0.29)}),
    (MATP + "MI_A9_Ic_Yuz_Siyah", S(RoughScale=0.85, RoughBias=0.0, MetalScale=0.0, MetalBias=0.02, NormalStrength=0.6, WearAmount=0.06, DustAmount=0.08, BrushAmount=0.05, SmudgeAmount=0.15 * LK, BareRough=0.50),
        {"PaintColor": (0.025, 0.025, 0.027), "BareMetal": (0.26, 0.26, 0.25)}),
    (MATP + "MI_A9_Ic_Koyu_Metal", S(Variation=0.15, RoughScale=0.62, RoughBias=0.0, MetalScale=0.0, MetalBias=0.85, NormalStrength=0.6, WearAmount=0.06, DustAmount=0.03, BrushAmount=0.30, SmudgeAmount=0.08 * LK, BareRough=0.42),
        {"PaintColor": (0.07, 0.07, 0.08), "BareMetal": (0.28, 0.28, 0.28)}),
    (MATP + "MI_A9_Ic_Yapi_Alu", S(Variation=0.12, RoughScale=0.66, RoughBias=0.0, MetalScale=0.0, MetalBias=0.80, NormalStrength=0.5, WearAmount=0.0, DustAmount=0.0, BrushAmount=0.35, SmudgeAmount=0.06 * LK, BareRough=0.45),
        {"PaintColor": (0.47, 0.48, 0.49), "BareMetal": (0.52, 0.52, 0.50)}),
    (MATP + "MI_A9_Ic_Korumalik_Kirmizi", S(RoughScale=0.72, RoughBias=0.0, MetalScale=0.0, MetalBias=0.03, NormalStrength=0.5, WearAmount=0.20, DustAmount=0.05, BrushAmount=0.10, SmudgeAmount=0.35 * LK, BareRough=0.45),
        {"PaintColor": (0.42, 0.03, 0.02), "BareMetal": (0.30, 0.30, 0.29)}),
]
# cok dokunulan bolge ornekleri: (yeni ad, kaynak ornek, fark, aktor etiketi)
YENI = [
    ("MI_A9_Ic_Panel_Gri_DSKY", MATP + "MI_A9_Ic_Panel_Gri", {"SmudgeAmount": 0.40 * LK, "WearAmount": 0.18}, "A9_Demo_K_K04_DSKY_Demo"),
    ("MI_A9_Ic_Yapi_Alu_Pencere", MATP + "MI_A9_Ic_Yapi_Alu", {"SmudgeAmount": 0.16 * LK}, "A9_Demo_K_K02_Pencereler"),
]
TUS = KOK + "MI_A9_TusGri"; TUS_YENI = {"SmudgeAmount": 0.30 * LK}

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
    boya = unreal.load_asset(BOYA)
    TX = {"BaseTex": unreal.load_asset(FIRCA + "BaseColor"), "ARMTex": unreal.load_asset(FIRCA + "ARM"), "NormalTex": unreal.load_asset(FIRCA + "Normal"), "WearTex": unreal.load_asset(ASINMA)}
    if not boya or not all(TX.values()): raise RuntimeError("M_A9_Boya / doku yok: %s" % {k: bool(x) for k, x in TX.items()})
    out["doku"] = {k: [t.get_name(), t.blueprint_get_size_x(), t.blueprint_get_size_y()] for k, t in TX.items()}
    if os.path.exists(ONCEKI): once = json.load(open(ONCEKI))
    else:
        once = {"mat": {}}
        for p, sc, vec in HEDEF_MAT: once["mat"][p] = mi_oku(unreal.load_asset(p))
        once["mat"][TUS] = mi_oku(unreal.load_asset(TUS))
        json.dump(once, open(ONCEKI, "w"), indent=1)
    out["orijinal_ebeveyn"] = {p.split("/")[-1]: d["ebeveyn"].split("/")[-1] for p, d in once["mat"].items()}
    for p, sc, vec in HEDEF_MAT:
        m = unreal.load_asset(p)
        if not m: out["hata"].append("malzeme yok " + p); continue
        mi_yaz(m, boya, sc, vec, TX)
    t = unreal.load_asset(TUS)
    for k, x in TUS_YENI.items(): MEL.set_material_instance_scalar_parameter_value(t, k, float(x))
    MEL.update_material_instance(t); eal.save_loaded_asset(t)
    at = unreal.AssetToolsHelpers.get_asset_tools(); acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}; out["yuva"] = {}
    for ad, kaynak, fark, etiket in YENI:
        p = MATP + ad
        m = unreal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(ad, MATP[:-1], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        sc, vec = [(s, w) for (q, s, w) in HEDEF_MAT if q == kaynak][0]; sc = dict(sc); sc.update(fark)
        mi_yaz(m, boya, sc, vec, TX)
        a = acts.get(etiket)
        if not a: out["hata"].append("aktor yok " + etiket); continue
        c = a.get_component_by_class(unreal.StaticMeshComponent); n = 0
        for i, cur in enumerate(c.get_materials()):
            if cur and cur.get_path_name().split(".")[0] in (kaynak, p): c.set_material(i, m); n += 1
        out["yuva"][etiket] = n
        if n == 0: out["hata"].append("yuva bulunamadi " + etiket)
    out["kaydedildi"] = bool(les.save_current_level())

# ------------------------------------------------------------------ PIE olcum + foto
HEDEF = [("pilot", [], 85.0), ("dsky_tus", [(56.2, 39.9, 24.5)], 30.0), ("salter", ["Salter_MainBusB", "K3D_FDAI"], 42.0), ("pencere_cerceve", [(72.0, 28.0, 62.0)], 40.0), ("sol_duvar", [(30.0, -45.0, 50.0)], 60.0)]
KAM = "A9P2_Kamera"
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
            st["faz"] = "foto"; st["i"] = 0; st["w"] = 0; dump(); return
        if fz == "foto":
            if st["i"] >= len(HEDEF):
                G["pc"].set_view_target_with_blend(G["pawn"], 0.0)
                les.editor_request_end_play(); st["faz"] = "kapan"; st["t"] = time.time(); return
            ad, names, fov = HEDEF[st["i"]]
            if st["w"] == 0: look_at(names, fov)
            st["w"] += 1
            if st["w"] == 40: cmd("HighResShot 1600x900 filename=A9P2_%s_%s" % (st["tur"], ad))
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
    out["bitti"] = True; dump(); unreal.log("A9_P2_BITTI")

try:
    if [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]: raise RuntimeError("acik harita kirli: durdu")
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": les.load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": raise RuntimeError("demo haritasi acilamadi")
    if YALNIZ_SONRA: uygula()
    kamera_koy(); dump()
    try:   # editor arka plandayken PIE ~8 FPS'e kisilir: olcum suresince kapatmayi dene (bellekte; fin() geri yazar)
        perf = unreal.load_object(None, "/Script/UnrealEd.Default__EditorPerformanceSettings")
        st["thr"] = perf.get_editor_property("throttle_cpu_when_not_foreground"); st["perf"] = perf
        perf.set_editor_property("throttle_cpu_when_not_foreground", False); out["kisma_kapatildi"] = True
    except Exception as e: out["kisma_kapatildi"] = "olmadi: " + str(e)[:140]
    unreal.SystemLibrary.execute_console_command(None, "a9.Menu 0")
    les.editor_request_begin_play()
    st["h"] = unreal.register_slate_post_tick_callback(tick)
except Exception:
    import traceback; out["hata"].append(traceback.format_exc()); out["bitti"] = True; dump()
