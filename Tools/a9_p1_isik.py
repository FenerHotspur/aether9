# PART 1/3 - yalniz KOKPIT IC AYDINLATMASI (A9_Demo_Kokpit, yalniz editor PIE; paket YOK).
# Akis: isiklari uygula + kaydet -> PIE (FPS yeni + pilot gozu fotolari + ayni oturumda eski degerlerle FPS) -> PIE kapat.
# "once" fotolari ilk calistirmada alindi (A9P1_once_*.png, degisiklikten ONCEki durum).
# Dokunulan: yalniz kokpit ic isiklari (siddet / renk / yaricap / specular / gorunurluk) + 3 dar kehribar aksan spotu (A9_P1_Aksan_*).
# DOKUNULMAYAN: Gunes, GokIsigi, Ay_Yansima, A9_Dis_Dolgu, PPV, malzemeler, geometri, dis govde, L_Test, Demo_v3/v4.
# Tum degerler Tools/a9_p1_onceki.json icindeki ORIJINAL degerlerden hesaplanir (tekrar calistirmak birikmez). Geri al: py Tools/a9_p1_geri.py
# Kullanim: py a9_p1_isik.py [dolgu=0.75] [aksan_cd=400] [yansima=3.5]
# Cikti: Saved/A9_P1.json + Saved/Screenshots/WindowsEditor/A9P1_{once|sonra}_*.png
import unreal, os, json, time, sys
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_P1.json")
ONCEKI = os.path.join(PROJ, "Tools", "a9_p1_onceki.json")
F = float(sys.argv[1]) if len(sys.argv) > 1 else 0.75      # genel dolgu carpani
AK = float(sys.argv[2]) if len(sys.argv) > 2 else 400.0    # aksan spot siddeti (kandela)
YN = float(sys.argv[3]) if len(sys.argv) > 3 else 3.5      # soguk gri ay yansimasi carpani
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); ML = unreal.MathLibrary
out = {"hata": [], "adim": [], "dolgu": F, "aksan_cd": AK, "yansima": YN}
st = {"f": 0, "faz": "pie_bekle", "tur": "sonra", "t": None, "i": 0, "w": 0, "dt": []}
G = {}
def dump(): json.dump(out, open(LOG, "w"), indent=1, ensure_ascii=False, default=str)
def v(x): return [round(x.x, 1), round(x.y, 1), round(x.z, 1)]
def LC(c): return unreal.LinearColor(c[0], c[1], c[2], 1.0)

# ------------------------------------------------------------------ hedefler (orijinal degerin carpani)
AMBER = (1.0, 0.50, 0.13); AY_GRI = (0.78, 0.82, 0.89)     # ay yansimasi: Ay_Yansima ile ayni soguk gri (198,208,226)
# etiket: (siddet carpani, renk|None, yaricap|None, specular|None, gorunur)
ISIK = {
    # genel dolgu: kisilir; beyaz specular parlamasini kesmek icin specular dusurulur
    "A9_Demo_Isik_0": (F, None, None, 0.35, True), "A9_Demo_Isik_1": (F, None, None, 0.35, True), "A9_Demo_Isik_2": (F, None, None, 0.35, True),
    "A9_Demo_Isik_3": (0.0, None, None, None, False), "A9_Demo_Isik_4": (0.0, None, None, None, False),   # kapali: 3 aksan spotunun butcesi buradan
    "Kokpit_Dolgu": (F * 0.8, None, None, 0.3, True),
    "Kokpit_Yan_Sol": (F, None, None, None, True), "Kokpit_Yan_Sag": (F, None, None, None, True),
    # ay yansimasi: alt paneller okunur kalsin diye alttaki 3 isik soguk griye cekilir
    "Kokpit_Konsol_Sol": (YN, AY_GRI, 150.0, None, True), "Kokpit_Konsol_Sag": (YN, AY_GRI, 150.0, None, True),
    "A9_Demo_Isik_5": (YN, AY_GRI, 180.0, 0.25, True),
    # anahtar isik: pencere (net kalir)
    "Kokpit_Isik_Pencere": (1.0, None, None, 0.7, True),
    # pratikler: genis kehribar yikama daraltilir, CRT yesili cam uzerinde parlamasin
    "Kokpit_Isik_Panel": (0.6, AMBER, 140.0, 0.3, True),
    "Kokpit_Isik_CRT": (1.0, None, 110.0, 0.3, True),
}
# dar kehribar aksan spotlari: hedef = adi verilen aktorlerin GERCEK mesh merkezlerinin ortalamasi (arac-yerel cm, tahmin yok);
# spot hedefin 18 cm gerisinde (pilota dogru) ve 20 cm ustunde durur. Ekranlara degil kumandalara bakar; golgesiz, dusuk specular.
AKSAN = {
    "A9_P1_Aksan_Salter": lambda l, cn: l in ("Salter_MainBusA", "Salter_MainBusB", "Salter_RCSQuad1", "Salter_RCSQuad2", "Salter_LandingRadar", "Salter_CabinO2Recirc", "Salter_DescentEngineArm"),
    "A9_P1_Aksan_DSKY":   lambda l, cn: cn == "CockpitDSKYKey",
    "A9_P1_Aksan_LMP":    lambda l, cn: l.startswith("A9_Demo_KE_P2_Alt_Salter_"),
}
AKSAN_OFS = (-18.0, 0.0, 20.0)
def mesh_merkez(a):
    pts = []
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if c.is_visible() and c.get_editor_property("static_mesh"):
            o, e, r = unreal.SystemLibrary.get_component_bounds(c)
            if max(e.x, e.y, e.z) < 12.0: pts.append(o)
    if not pts: return a.get_actor_location(), 0
    return unreal.Vector(sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts), sum(p.z for p in pts) / len(pts)), len(pts)
AKSAN_ETIKET = "A9_P1_Aksan"

def isik_oku(c, a):
    oc = c.get_editor_property("light_color"); row = {"siddet": c.get_editor_property("intensity"), "renk": [oc.r, oc.g, oc.b], "gorunur": bool(c.is_visible()),
        "spec": c.get_editor_property("specular_scale"), "bilesen_etiket": [str(t) for t in c.component_tags]}
    try: row["yaricap"] = c.get_editor_property("attenuation_radius")
    except Exception: pass
    return row
def uygula():
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": raise RuntimeError("yanlis harita " + ues.get_editor_world().get_name())
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    S = acts.get("Aether9_Test")
    if not S: raise RuntimeError("Aether9_Test yok")
    # orijinaller: yalniz ILK calistirmada diske yazilir
    if os.path.exists(ONCEKI): once = json.load(open(ONCEKI))
    else:
        once = {"isik": {}}
        for lab in ISIK:
            a = acts.get(lab)
            if a: once["isik"][lab] = isik_oku(a.get_component_by_class(unreal.LightComponent), a)
        json.dump(once, open(ONCEKI, "w"), indent=1)
    out["orijinal"] = once; yeni = {}
    for lab, (k, col, rad, spec, vis) in ISIK.items():
        a = acts.get(lab); o = once["isik"].get(lab)
        if not a or not o: out["hata"].append("isik yok " + lab); continue
        c = a.get_component_by_class(unreal.LightComponent)
        c.set_intensity(float(o["siddet"]) * k)
        if col: c.set_light_color(LC(col))
        if rad and "yaricap" in o: c.set_attenuation_radius(float(rad))
        if spec is not None: c.set_editor_property("specular_scale", float(spec))
        c.set_visibility(bool(vis)); c.set_editor_property("visible", bool(vis))
        yeni[lab] = isik_oku(c, a)
    # aksan spotlari: eskileri sil, yeniden kur (Kokpit_Isik_Panel ile ayni bilesen etiketleri -> ayni bara mantigi)
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(AKSAN_ETIKET): eas.destroy_actor(a)
    T = S.get_actor_transform()
    ref = acts.get("Kokpit_Isik_Panel"); ref_tags = list(ref.get_component_by_class(unreal.LightComponent).component_tags) if ref else []
    tum = [(a.get_actor_label(), a.get_class().get_name(), a) for a in eas.get_all_level_actors()]
    for lab, sec in AKSAN.items():
        ms = [mesh_merkez(a) for (l, cn, a) in tum if sec(l, cn)]
        if not ms: out["hata"].append("aksan hedefi yok " + lab); continue
        wh = unreal.Vector(sum(m[0].x for m in ms) / len(ms), sum(m[0].y for m in ms) / len(ms), sum(m[0].z for m in ms) / len(ms))
        h = ML.inverse_transform_location(T, wh); pl = unreal.Vector(h.x + AKSAN_OFS[0], h.y + AKSAN_OFS[1], h.z + AKSAN_OFS[2])
        wp = ML.transform_location(T, pl); p = v(pl); h = v(h)
        out.setdefault("aksan_hedef", {})[lab] = {"aktor": len(ms), "mesh": sum(m[1] for m in ms), "hedef": h, "konum": p}
        a = eas.spawn_actor_from_class(unreal.SpotLight, wp, ML.find_look_at_rotation(wp, wh)); a.set_actor_label(lab)
        a.set_editor_property("tags", [unreal.Name(AKSAN_ETIKET)])
        c = a.get_component_by_class(unreal.SpotLightComponent); c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS); c.set_intensity(AK); c.set_light_color(LC(AMBER))
        c.set_inner_cone_angle(14.0); c.set_outer_cone_angle(27.0); c.set_attenuation_radius(60.0); c.set_source_radius(1.5)
        c.set_cast_shadows(False); c.set_editor_property("specular_scale", 0.12); c.set_editor_property("component_tags", ref_tags)
        a.attach_to_actor(S, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
        r = isik_oku(c, a); r["yerel"] = list(p); r["hedef"] = list(h); yeni[lab] = r
    out["yeni"] = yeni
    out["kaydedildi"] = bool(les.save_current_level())

# ------------------------------------------------------------------ PIE olcum + foto
HEDEF = [("pilot", [], 85.0), ("dsky_tus", ["*dsky"], 30.0), ("salter", ["Salter_MainBusB", "K3D_FDAI"], 42.0), ("dsky_uyari", ["K3D_DSKY_Yazi", "K3D_UyariPanel"], 38.0), ("alt_panel", ["K3D_SalterRafi"], 60.0)]
KAM = "A9P1_Kamera"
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
    pts = []
    for n in names:
        if n == "*dsky": pts += [ML.transform_location(G["S"].get_actor_transform(), unreal.Vector(*out["aksan_hedef"]["A9_P1_Aksan_DSKY"]["hedef"]))]; continue
        a = G["by"].get(n)
        if a: o, e = a.get_actor_bounds(False); pts.append(o)
        else: out["hata"].append("hedef yok " + n)
    cam = ML.transform_location(G["S"].get_actor_transform(), G["eye_local"])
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
    st["f"] += 1
    try:
        fz = st["faz"]
        if fz == "pie_bekle":
            gw = unreal.EditorLevelLibrary.get_game_world()
            if not gw:
                if st["f"] > 9000: out["hata"].append("PIE baslamadi " + st["tur"]); fin()
                return
            if st["t"] is None: st["t"] = time.time()
            if time.time() - st["t"] < 6.0: return
            setup(gw); cmd("a9.Hikaye 0"); cmd("a9.Inis 300 -3"); st["faz"] = "isin"; st["t"] = time.time(); return
        if fz == "isin":
            if time.time() - st["t"] < 4.0: return
            st["faz"] = "olc"; st["t"] = time.time(); st["dt"] = []; return
        if fz == "olc":
            st["dt"].append(dt)
            if time.time() - st["t"] < 8.0: return
            d = sorted(st["dt"]); n = len(d)
            out["fps_" + G.get("fps_ad", "yeni")] = {"kare": n, "ort_fps": round(n / max(sum(d), 1e-6), 1), "yuzde1_dusuk_fps": round(1.0 / max(d[int(n * 0.99) - 1 if n > 100 else -1], 1e-6), 1),
                                       "not": "editor PIE penceresi; editor arka plandaysa ~8 FPS'e kisilir ve GECERSIZDIR; paket olcumu degil"}
            if G.get("fps_ad") == "eski_ayni_oturum":
                G["pc"].set_view_target_with_blend(G["pawn"], 0.0); les.editor_request_end_play(); st["faz"] = "kapan"; st["t"] = time.time(); dump(); return
            try:   # DSKY rakamlari gorunsun: V16 N68 ENTR; uyari lambalari: lamba testi
                keys = {a.get_editor_property("legend"): a for a in G["acts"] if a.get_class().get_name() == "CockpitDSKYKey"}
                for k in ["VERB", "1", "6", "NOUN", "6", "8", "ENTR"]:
                    if k in keys: keys[k].on_interact_pressed(G["pawn"]); keys[k].on_interact_released(G["pawn"])
            except Exception as e: out["hata"].append("dsky " + str(e)[:120])
            pan = G["by"].get("K3D_UyariPanel")
            if pan: pan.set_lamp_test(True)
            st["faz"] = "foto"; st["i"] = 0; st["w"] = 0; dump(); return
        if fz == "foto":
            if st["i"] >= len(HEDEF):
                pan = G["by"].get("K3D_UyariPanel")
                if pan: pan.set_lamp_test(False)
                G["pc"].set_view_target_with_blend(G["pawn"], 0.0)
                # ayni PIE oturumunda ESKI isik degerleri (yalniz PIE dunyasinda, kaydedilmez) -> FPS karsilastirmasi
                for lab, o in out["orijinal"]["isik"].items():
                    a = G["by"].get(lab)
                    if a:
                        c = a.get_component_by_class(unreal.LightComponent); c.set_visibility(bool(o["gorunur"])); c.set_intensity(float(o["siddet"]))
                        if "yaricap" in o: c.set_attenuation_radius(float(o["yaricap"]))
                for lab, a in G["by"].items():
                    if lab.startswith(AKSAN_ETIKET): a.get_component_by_class(unreal.LightComponent).set_visibility(False)
                G["fps_ad"] = "eski_ayni_oturum"; st["faz"] = "isin"; st["t"] = time.time(); return
            ad, names, fov = HEDEF[st["i"]]
            if st["w"] == 0: look_at(names, fov)
            st["w"] += 1
            if st["w"] == 40: cmd("HighResShot 1600x900 filename=A9P1_%s_%s" % (st["tur"], ad))
            if st["w"] >= 90: st["i"] += 1; st["w"] = 0
            return
        if fz == "kapan":
            if unreal.EditorLevelLibrary.get_game_world() or time.time() - st["t"] < 4.0:
                if time.time() - st["t"] > 60: out["hata"].append("PIE kapanmadi"); fin()
                return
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
    out["bitti"] = True; dump(); unreal.log("A9_P1_BITTI")

try:
    if [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]: raise RuntimeError("acik harita kirli: durdu")
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": les.load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": raise RuntimeError("demo haritasi acilamadi")
    uygula()
    kamera_koy(); dump()
    unreal.SystemLibrary.execute_console_command(None, "a9.Menu 0")   # ana menu bu testte kapali
    les.editor_request_begin_play()
    st["h"] = unreal.register_slate_post_tick_callback(tick)
except Exception:
    import traceback; out["hata"].append(traceback.format_exc()); out["bitti"] = True; dump()
