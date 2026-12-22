# INIS REHBERI PIE TESTI. SIMULE girdi (a9.Pad) - gercek kumanda testi DEGILDIR. Harita kaydedilmez.
# Test pilotu yalnizca mesaj unitesindeki talimata uyar: ekranda ne yaziyorsa o tusa basar.
#   py Tools/a9_rehber_test.py            tam tur: yorunge -> inis -> basari -> PRO ile tekrar
#   py Tools/a9_rehber_test.py kaza       hizli dusus -> MISSION FAILED (hiz)
#   py Tools/a9_rehber_test.py yakit      ana tank bosaltilir -> MISSION FAILED (yakit)
# Cikti: Saved/A9_Rehber_Test_<kip>.json + Saved/Screenshots/WindowsEditor/A9R_<kip>_*.png
import unreal, os, json, time, sys, traceback
KIP = sys.argv[1] if len(sys.argv) > 1 else "tam"
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_Rehber_Test_%s.json" % KIP)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
out = {"kip": KIP, "not": "simule girdi; gercek kumanda degil", "hata": [], "olay": [], "ornek": [], "ekran": []}
st = {"t0": time.time(), "bitti": False, "faz": "menu", "pad": 0.0, "son": 0.0, "dt": [], "foto": set(), "satir2": None}; G = {}
def dump(): json.dump(out, open(LOG, "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
def T0(): return round(time.time() - st["t0"], 1)
def cmd(c): unreal.SystemLibrary.execute_console_command(G["gw"], c, G["pc"])
def pad(k, v=1.0, s=0.15): cmd("a9.Pad %s %s %s" % (k, v, s))
def trig(y, s): pad("Gamepad_%sTriggerAxis" % y, 1.0, s); pad("Gamepad_%sTrigger" % y, 1.0, s)
def foto(ad):
    if ad not in st["foto"]: st["foto"].add(ad); cmd("HighResShot 1280x720 filename=A9R_%s_%s" % (KIP, ad))
def find(cls):
    gp = G["gw"].get_path_name()
    for o in unreal.ObjectIterator(cls):
        if o.get_path_name().startswith(gp): return o
def olay(ad, **k): out["olay"].append(dict({"t": T0(), "ad": ad}, **k)); dump()
def kisinti(ac):
    try:
        eps = unreal.load_object(None, "/Script/UnrealEd.Default__EditorPerformanceSettings")
        for ad in ("throttle_cpu_when_not_foreground", "b_throttle_cpu_when_not_foreground", "bThrottleCPUWhenNotForeground"):
            try:
                if not ac: st["thr"] = eps.get_editor_property(ad)
                eps.set_editor_property(ad, st.get("thr", True) if ac else False); return
            except Exception: pass
    except Exception as e: out["hata"].append("kisinti %s" % e)
def fin():
    if st["bitti"]: return
    st["bitti"] = True; out["bitti"] = True
    if st["dt"]: out["fps_ort"] = round(len(st["dt"]) / sum(st["dt"]), 1)
    kisinti(True); dump()
    try: unreal.unregister_slate_post_tick_callback(st["h"])
    except Exception: pass
    les.editor_request_end_play()
def pilot(s2, T):
    """Ekrandaki talimati tusa cevirir (0.35 sn'de bir karar)."""
    if time.time() - st["pad"] < 0.35: return
    st["pad"] = time.time()
    if "FULL THROTTLE" in s2: trig("Right", 0.4)
    elif "THROTTLE UP" in s2: trig("Right", 0.12)
    elif "THROTTLE DOWN" in s2: trig("Left", 0.10)
    elif "PRESS RSET" in s2: pad("Gamepad_DPad_Left", 1.0, 0.2); st["pad"] += 0.8
    elif "STICK LEFT" in s2: pad("Gamepad_LeftX", -0.35, 0.3)
    elif "STICK RIGHT" in s2: pad("Gamepad_LeftX", 0.35, 0.3)
    elif "STICK FORWARD" in s2: pad("Gamepad_LeftY", 0.35, 0.3)
    elif "STICK BACK" in s2: pad("Gamepad_LeftY", -0.35, 0.3)
def tick(dt):
    try:
        if st["bitti"]: return
        gw = unreal.EditorLevelLibrary.get_game_world()
        if time.time() - st["t0"] > 720: out["hata"].append("zaman asimi"); fin(); return
        if not gw: return
        if "gw" not in G:
            st.setdefault("hazir", time.time())
            if time.time() - st["hazir"] < 6: return
            G["gw"] = gw; G["pc"] = unreal.GameplayStatics.get_player_controller(gw, 0)
            G["story"] = find(unreal.A9StoryLoopSubsystem); G["r"] = find(unreal.A9LandingGuideSubsystem)
            G["craft"] = unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.SpacecraftActor)[0]
            olay("menu", rehber=G["r"].get_debug_state()); pad("Gamepad_FaceButton_Bottom"); st["ft"] = time.time(); return
        st["dt"].append(dt)
        d = json.loads(G["r"].get_debug_state()); T = G["craft"].get_telemetry_component().get_telemetry(); C = G["craft"]
        ph = str(G["story"].get_phase()); s2 = d["satir"][1]; ys = C.get_systems_component().get_state()
        if (d["satir"][0], s2) != st["satir2"]:
            st["satir2"] = (d["satir"][0], s2); out["ekran"].append([T0(), round(T.true_altitude, 1), d["satir"], d["hedef"], d["parlayan"]]); dump()
        if time.time() - st["son"] > 5:
            st["son"] = time.time()
            out["ornek"].append([T0(), ph, round(T.true_altitude, 1), round(T.vertical_speed, 2), round(T.horizontal_speed, 2), round(T.tilt_deg, 1), round(C.get_throttle_lever(), 2), round(ys.main_fuel_kg), round(len(st["dt"][-200:]) / max(sum(st["dt"][-200:]), 1e-6), 1)]); dump()
        cwa = C.get_caution_warning_component().is_master_alarm_active()
        if cwa and time.time() - st.get("alarm", 0) > 2.5 and "PRESS RSET" not in s2 and "MISSION" not in s2: st["alarm"] = time.time(); pad("Gamepad_FaceButton_Bottom", 1.0, 0.2)
        adim = d["adim"]
        if adim == 1: foto("1_yorunge") if T0() - out["olay"][0]["t"] > 9 else None
        if adim == 1 and KIP != "tam" and "atla" not in st: st["atla"] = 1; cmd("a9.Yorunge atla"); return
        if adim == 2: foto("2_frenleme") if T.true_altitude < 1800 or KIP != "tam" else None
        if adim == 3 and d["parlayan"]: foto("3_alarm")
        if adim == 4: foto("4_yaklasma")
        if adim == 5: foto("5_son_inis") if T.true_altitude < 60 else None
        if adim == 6: foto("6_yakit_bitti")
        if KIP == "yakit" and adim == 2 and "bos" not in st:
            st["bos"] = 1; C.get_systems_component().set_resource_levels(0.0, -1.0, -1.0, -1.0); olay("tank_bosaltildi", irtifa=T.true_altitude)
        if KIP != "kaza" or "PRESS RSET" in s2: pilot(s2, T)
        if adim == 7:
            if "sonuc" not in st:
                st["sonuc"] = time.time()
                olay("sonuc", karar=str(G["story"].get_verdict()), sebep=str(G["story"].get_verdict_reason()), rapor=[round(x, 2) for x in G["story"].get_touchdown_report()], yakit_kg=ys.main_fuel_kg)
            if time.time() - st["sonuc"] > 5 and "sf" not in st: st["sf"] = 1; foto("7_sonuc"); olay("sonuc_ekrani", satir=d["satir"], parlayan=d["parlayan"])
            if time.time() - st["sonuc"] > 9 and "pro" not in st: st["pro"] = time.time(); pad("Gamepad_DPad_Right", 1.0, 0.2)
        if "pro" in st and (ph.upper().find("RESTART") >= 0 or ph.upper().find("BOOT") >= 0) and "tekrar" not in st:
            st["tekrar"] = 1; olay("PRO_ile_yeniden_basladi", sn=round(time.time() - st["pro"], 1)); out["telsiz"] = d["telsiz"]; fin(); return
        if "pro" in st and time.time() - st["pro"] > 8: out["hata"].append("PRO yeniden baslatmadi"); out["telsiz"] = d["telsiz"]; fin()
    except Exception:
        out["hata"].append(traceback.format_exc()); fin()
if not unreal.EditorLevelLibrary.get_editor_world().get_path_name().startswith("/Game/_Project/Maps/A9_Demo_Kokpit"): les.load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
kisinti(False); unreal.SystemLibrary.execute_console_command(None, "a9.Menu 1")
les.editor_request_begin_play(); st["h"] = unreal.register_slate_post_tick_callback(tick); dump()
