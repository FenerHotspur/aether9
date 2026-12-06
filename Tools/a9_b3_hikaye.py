# BATCH 3 - hikaye dongusu + flashback dogrulamasi (A9_Demo_Kokpit, yalniz editor PIE; paket YOK, harita DEGISMEZ).
# Akis: PIE baslat -> hikaye kendiliginden baslar (Uyanis -> Alcalma -> 1202 Kirilma -> Geri donus 1957 -> Toparlanma -> Sonuc -> Yeniden baslatma -> dongu 2).
# Her asama gecisinde kokpit gostergeleri okunur: DSKY (PROG/VERB/NOUN/R1-3, PROG lambasi), uyari bileseni (PROG_ALARM, MASTER_ALARM, CONTACT...),
# 12'li uyari paneli kutucuk verisi, 8 analog gosterge, telemetri, zaman genlesmesi. Pilot gozunden HighResShot alinir.
# Kullanim: py a9_b3_hikaye.py     Cikti: Saved/A9_B3.json + Saved/Screenshots/WindowsEditor/A9B3_*.png     Bitis logu: A9_B3_BITTI
import unreal, os, json, time
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_B3.json")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
out = {"hata": [], "asamalar": [], "anlik": {}, "adim": [], "kontrol": {}}
st = {"f": 0, "t0": None, "son": None, "pt": 0.0, "yapildi": set(), "dt_alcalma": [], "dt_hepsi": [], "dongu": 0, "bitis": None}
G = {}
def dump(): json.dump(out, open(LOG, "w"), indent=1, ensure_ascii=False, default=str)
def T(): return round(time.time() - st["t0"], 2)
def cmd(c): unreal.SystemLibrary.execute_console_command(G["gw"], c, G["pc"]); out["adim"].append([T(), c])
def guv(f, d=None):
    try: return f()
    except Exception as e: return d if d is not None else "?" + str(e)[:70]

def setup(gw):
    GS = unreal.GameplayStatics
    G["gw"] = gw; G["pc"] = GS.get_player_controller(gw, 0); G["pawn"] = G["pc"].get_controlled_pawn()
    acts = GS.get_all_actors_of_class(gw, unreal.Actor); by = {}
    for a in acts:
        try: by[a.get_actor_label()] = a
        except Exception: by[a.get_name()] = a
    G["by"] = by
    G["craft"] = by.get("Aether9_Test") or next((a for a in acts if a.get_class().get_name() == "SpacecraftActor"), None)
    G["gauges"] = [a for a in acts if a.get_class().get_name() == "CockpitGauge"]
    G["panel"] = by.get("K3D_UyariPanel")
    G["keys"] = {}
    for a in acts:
        if a.get_class().get_name() == "CockpitDSKYKey": G["keys"][str(guv(lambda: a.get_editor_property("legend"), ""))] = a
    G["story"] = None   # Python'da dunya alt sistemi alicisi yok: once nesne adindan dene, olmazsa asama LogA9Story satirlarindan okunur
    for i in range(0, 64):
        o = guv(lambda: unreal.find_object(gw, "A9StoryLoopSubsystem_%d" % i), 0)
        if o and not isinstance(o, str): G["story"] = o; break
    c = G["craft"]
    G["cw"] = guv(lambda: c.get_caution_warning_component()); G["gc"] = guv(lambda: c.get_guidance_computer()); G["tel"] = guv(lambda: c.get_telemetry_component())
    out["kurulum"] = {"harita": gw.get_name(), "arac": str(c.get_name()) if c else None, "gosterge": len(G["gauges"]), "panel": bool(G["panel"]),
                      "dsky_tus": sorted(G["keys"].keys()), "hikaye_nesnesi": bool(G["story"])}
    p = G["panel"]
    if p: out["kurulum"]["panel_kutucuk"] = guv(lambda: [[str(t.get_editor_property("warning_id")), t.get_editor_property("material_slot"), bool(t.get_editor_property("flash"))] for t in p.get_editor_property("tiles")])

LOGF = os.path.join(PROJ, "Saved", "Logs", "Aether9.log")
ANAHTAR = [("Uyan", "BOOT"), ("1202", "CRISIS"), ("1957", "FLASHBACK"), ("Toparlanma", "RECOVERY"), ("Sonu", "OUTCOME"), ("Yeniden", "RESTARTING"), ("Kapal", "OFF"), ("alma", "DESCENT")]
LG = {"ofs": os.path.getsize(LOGF) if os.path.exists(LOGF) else 0, "faz": "?", "kalan": ""}
def faz_log():
    try:
        with open(LOGF, "rb") as fh:
            fh.seek(LG["ofs"]); b = fh.read(); LG["ofs"] += len(b)
    except Exception: return LG["faz"]
    txt = LG["kalan"] + b.replace(b"\x00", b"").decode("utf-8", "ignore"); satir = txt.split("\n"); LG["kalan"] = satir.pop()
    for ln in satir:
        if "LogA9Story" in ln and "->" in ln and "[A9] Hik" in ln:
            hedef = ln.split("->")[-1]
            for a, f in ANAHTAR:
                if a in hedef: LG["faz"] = f; break
        if "LogA9Story" in ln: out.setdefault("hikaye_log", []).append(ln.strip().split("LogA9Story:")[-1].strip()[:120])
    return LG["faz"]
def faz():
    if G["story"]: return str(G["story"].get_phase()).split(".")[-1].split(":")[0].strip("<> ")
    return faz_log()
def oku(etiket):
    c = G["craft"]; cw = G["cw"]; gc = G["gc"]; r = {"t": T(), "asama": faz()}
    r["program"] = guv(lambda: gc.get_program()); r["prog_alarm"] = guv(lambda: bool(gc.is_program_alarm_active()))
    r["master_alarm"] = guv(lambda: bool(cw.is_master_alarm_active())); r["uyarilar"] = guv(lambda: sorted(str(x) for x in cw.get_active_warnings()))
    d = guv(lambda: gc.get_display())
    r["dsky"] = guv(lambda: {k: d.get_editor_property(k) for k in ("powered", "prog", "verb", "noun", "r1", "r2", "r3", "program_alarm", "comp_activity", "restart", "alt_flag")})
    t = guv(lambda: G["tel"].get_telemetry())
    r["telemetri"] = guv(lambda: {k: round(float(t.get_editor_property(k)), 2) for k in ("true_altitude", "radar_altitude", "vertical_speed", "main_throttle")})
    r["indi"] = guv(lambda: bool(c.has_landed())); r["zaman_genlesmesi"] = guv(lambda: round(unreal.GameplayStatics.get_global_time_dilation(G["gw"]), 3))
    r["gostergeler"] = {g.get_actor_label(): [guv(lambda: g.get_editor_property("source").name), guv(lambda: round(g.get_displayed_value(), 2))] for g in G["gauges"]}
    p = G["panel"]
    if p:
        pm = guv(lambda: p.get_component_by_class(unreal.StaticMeshComponent))
        r["panel_veri"] = guv(lambda: [round(x, 1) for x in pm.get_editor_property("custom_primitive_data").get_editor_property("data")])
    r["fov"] = guv(lambda: round(G["pc"].player_camera_manager.get_fov_angle(), 1))
    out["anlik"][etiket] = r; dump(); return r
def foto(ad): cmd("HighResShot 1600x900 filename=A9B3_%s" % ad)
def bir_kez(ad, kosul):
    k = "%d_%s_%s" % (st["dongu"], st["son"], ad)
    if kosul and k not in st["yapildi"]: st["yapildi"].add(k); return True
    return False

def tick(dt):
    st["f"] += 1
    try:
        if "gw" not in G:
            gw = unreal.EditorLevelLibrary.get_game_world()
            if not gw:
                if st["f"] > 6000: out["hata"].append("PIE baslamadi"); fin()
                return
            st["t0"] = time.time(); setup(gw)
            if not G["craft"]: out["hata"].append("arac yok"); fin(); return
        if st["bitis"] is not None:
            if time.time() - st["bitis"] > 1.5: fin()
            return
        f = faz(); st["dt_hepsi"].append(dt)
        if G["story"] and st["f"] % 30 == 0: faz_log()   # asama nesneden okunuyor; log satirlari (sonuc, alcalma) rapora eklensin
        if f != st["son"]:
            if f == "BOOT": st["dongu"] += 1
            out["asamalar"].append([T(), st["dongu"], f]); st["son"] = f; st["pt"] = 0.0
            oku("%d_%s_giris" % (st["dongu"], f))
        st["pt"] += dt; pt = st["pt"]; D = st["dongu"]
        if T() > 230: out["hata"].append("zaman asimi, son asama " + f); fin(); return
        if D >= 2:
            if f == "BOOT" and bir_kez("foto_boot", pt > 0.6): foto("7_dongu2_uyanis_siyah")
            if f == "DESCENT":
                if bir_kez("oku", pt > 2.0): oku("2_DESCENT_2sn"); foto("8_dongu2_alcalma")
                if pt > 3.5: st["bitis"] = time.time()
            return
        if f == "BOOT":
            if bir_kez("foto", pt > 3.2): foto("1_uyanis_acilis"); oku("1_BOOT_3sn")
        elif f == "DESCENT":
            if 4.5 < pt < 10.5: st["dt_alcalma"].append(dt)
            if bir_kez("foto", pt > 3.0): foto("2_alcalma_P63"); oku("1_DESCENT_3sn")
            if bir_kez("zorla", pt > 45.0): out["kontrol"]["kirilma_zorlandi"] = True; cmd("a9.Inis 420 -20")
        elif f == "CRISIS":
            if bir_kez("foto", pt > 0.9): foto("3_kirilma_1202"); oku("1_CRISIS_1sn")
        elif f == "FLASHBACK":
            if bir_kez("foto", pt > 4.0): foto("4_geridonus_1957"); oku("1_FLASHBACK_4sn")
        elif f == "RECOVERY":
            if bir_kez("foto", pt > 1.0): foto("5_toparlanma_alarm"); oku("1_RECOVERY_1sn")
            if bir_kez("rset", pt > 2.5):
                k = G["keys"].get("RSET")
                if k: k.on_interact_pressed(G["pawn"]); k.on_interact_released(G["pawn"]); out["kontrol"]["rset"] = "fiziksel tus"
                else: G["gc"].press_key(unreal.DSKYKey.RESET, 0); out["kontrol"]["rset"] = "press_key (RSET tusu etiketi bulunamadi)"
            if bir_kez("fren", pt > 3.2):
                # test pilotu yok: serbest dususu frenlemis bir pilotu taklit et -> 60 m, -3 m/s (program ve alarm durumu KORUNUR; P66 otomatik gaz indirir)
                c = G["craft"]; alt = float(G["tel"].get_telemetry().get_editor_property("true_altitude")); loc = c.get_actor_location()
                c.set_actor_location(unreal.Vector(loc.x, loc.y, loc.z + (60.0 - max(alt, 0.0)) * 100.0), False, True)
                root = c.get_editor_property("root_component"); root.set_physics_linear_velocity(unreal.Vector(0, 0, -300.0)); root.set_physics_angular_velocity_in_degrees(unreal.Vector(0, 0, 0))
                out["kontrol"]["fren"] = "isinlama 60 m / -3 m/s (onceki irtifa %.0f m)" % alt
            if bir_kez("oku2", pt > 5.0): oku("1_RECOVERY_rset_sonrasi"); foto("5b_toparlanma_P66")
            if bir_kez("oku3", pt > 15.0): oku("1_RECOVERY_15sn")
            if bir_kez("zorla2", pt > 75.0): out["hata"].append("temas olmadi (75 sn)"); fin(); return
        elif f == "OUTCOME":
            if bir_kez("foto", pt > 2.0): foto("6_sonuc_temas"); oku("1_OUTCOME_2sn")
        elif f == "RESTARTING":
            if bir_kez("oku", pt > 0.2): oku("1_RESTARTING")
    except Exception:
        import traceback; out["hata"].append(traceback.format_exc()); fin()

def ozet():
    a = out["anlik"]; k = out["kontrol"]
    def g(e, *yol):
        v = a.get(e)
        for y in yol: v = v.get(y) if isinstance(v, dict) else None
        return v
    sira = [x[2] for x in out["asamalar"] if x[2] != "?"]
    k["asama_sirasi"] = sira
    k["sira_tam"] = sira[:8] == ["BOOT", "DESCENT", "CRISIS", "FLASHBACK", "RECOVERY", "OUTCOME", "RESTARTING", "BOOT"]
    k["alcalma_P63"] = g("1_DESCENT_3sn", "program") == 63
    k["kirilma_prog_alarm"] = bool(g("1_CRISIS_1sn", "prog_alarm")) and "PROG_ALARM" in (g("1_CRISIS_1sn", "uyarilar") or [])
    k["kirilma_master_alarm"] = bool(g("1_CRISIS_1sn", "master_alarm"))
    k["geridonus_zaman"] = g("1_FLASHBACK_4sn", "zaman_genlesmesi")
    k["geridonus_fov"] = [g("1_DESCENT_3sn", "fov"), g("1_FLASHBACK_4sn", "fov"), g("1_RECOVERY_1sn", "fov")]
    k["toparlanma_zaman"] = g("1_RECOVERY_1sn", "zaman_genlesmesi")
    k["toparlanma_alarm_suruyor"] = bool(g("1_RECOVERY_1sn", "prog_alarm"))
    k["rset_alarm_sustu"] = g("1_RECOVERY_rset_sonrasi", "prog_alarm") is False
    k["sonuc_indi"] = bool(g("1_OUTCOME_2sn", "indi")); k["sonuc_contact"] = "CONTACT" in (g("1_OUTCOME_2sn", "uyarilar") or [])
    k["sonuc_program"] = g("1_OUTCOME_2sn", "program")
    k["dongu2_temiz"] = g("2_DESCENT_2sn", "program") == 63 and not g("2_DESCENT_2sn", "prog_alarm") and not g("2_DESCENT_2sn", "master_alarm") and not g("2_DESCENT_2sn", "indi")
    y1 = g("1_DESCENT_3sn", "gostergeler", "K3D_Gosterge_3"); y2 = g("2_DESCENT_2sn", "gostergeler", "K3D_Gosterge_3")
    k["dongu2_yakit"] = [y1[1] if y1 else None, y2[1] if y2 else None]; k["dongu2_yakit_sifirlandi"] = bool(y1 and y2 and abs(y1[1] - y2[1]) < 0.011)
    for ad, d in (("fps_alcalma", st["dt_alcalma"]), ("fps_tum_dongu", st["dt_hepsi"])):
        d = sorted(d); n = len(d)
        if n > 20: out[ad] = {"kare": n, "ort_fps": round(n / max(sum(d), 1e-6), 1), "yuzde1_dusuk_fps": round(1.0 / max(d[int(n * 0.99) - 1 if n > 100 else -1], 1e-6), 1),
                              "not": "editor PIE penceresi, gercek zaman; paket olcumu Batch 5'te"}
def fin():
    unreal.SystemLibrary.execute_console_command(None, "a9.Menu 1")
    try: unreal.unregister_slate_post_tick_callback(st["h"])
    except Exception: pass
    try: ozet()
    except Exception as e: out["hata"].append("ozet " + str(e))
    try:
        if unreal.EditorLevelLibrary.get_game_world(): les.editor_request_end_play()
    except Exception: pass
    out["bitti"] = True; dump(); unreal.log("A9_B3_BITTI")

try:
    if [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]: raise RuntimeError("acik harita kirli: durdu")
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": les.load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": raise RuntimeError("demo haritasi acilamadi")
    dump()
    unreal.SystemLibrary.execute_console_command(None, "a9.Menu 0")   # BATCH 6: ana menu bu testte kapali
    les.editor_request_begin_play()
    st["h"] = unreal.register_slate_post_tick_callback(tick)
except Exception:
    import traceback; out["hata"].append(traceback.format_exc()); out["bitti"] = True; dump()
