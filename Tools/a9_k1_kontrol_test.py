# KONTROL BATCH (K1): etkilesimli kokpit kontrolleri PIE dogrulamasi (A9_Demo_Kokpit, yalniz PIE, paket yok).
# Girdi a9.Pad ile Slate girdi yoluna enjekte edilir (gercek klavye/kumanda ile ayni yol).
#  1) menu -> oyun: bakis (sag cubuk + fare ekseni) menuden sonra calisiyor mu
#  2) gaz kolu: RT/LT ve Shift/Ctrl -> gaz kolu -> gercek itki -> tuy (plume)
#  3) salter: DescentEngineArm (bakis + RT) -> motor kesilir / geri gelir
#  4) DSKY: klavye (V 1 6 N 6 8 Enter, CLR), fare (sol tik), kumanda (RT); tus hareketi + ses sayaci
#  5) duraklatma menusu ac/kapat -> girdi geri geliyor mu
# Cikti: Saved/A9_K1_Test.json, Ekran_Goruntuleri/A9K1_*.png
import unreal, os, json, time, math, traceback
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Saved", "A9_K1_Test.json")
SHOT = os.path.join(PROJ, "Ekran_Goruntuleri").replace("\\", "/")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
out = {"hata": [], "adim": [], "nisan": {}}
st = {"t0": time.time(), "i": 0, "hazir": None, "bitti": False, "dt": []}
G = {}

def dump(): json.dump(out, open(LOG, "w"), indent=1, default=str)
def cmd(c): unreal.SystemLibrary.execute_console_command(G["gw"], c, G["pc"])
def pad(k, v=1.0, s=0.15): cmd("a9.Pad %s %s %s" % (k, v, s))
def rt(s=0.25): pad("Gamepad_RightTriggerAxis", 1.0, s); pad("Gamepad_RightTrigger", 1.0, s)
def lt(s=0.25): pad("Gamepad_LeftTriggerAxis", 1.0, s); pad("Gamepad_LeftTrigger", 1.0, s)
def shot(ad): cmd('HighResShot 1280x720 filename="%s/A9K1_%s.png"' % (SHOT, ad))
def find(cls):
    gp = G["gw"].get_path_name()
    for o in unreal.ObjectIterator(cls):
        if o.get_path_name().startswith(gp): return o
def sw(i): return G["sw"].get(i)
def pos(i):
    s = sw(i)
    return s.get_position() if s else None

def gp(o, n):
    for k in (n, "b_" + n):
        try: return o.get_editor_property(k)
        except Exception: pass
    return "?"

def snap(ad, ek=None):
    r = {"ad": ad, "t": round(time.time() - st["t0"], 2)}
    try:
        s = G["menu"]; pc = G["pc"]; craft = G["craft"]; pawn = pc.get_controlled_pawn()
        pcm = unreal.GameplayStatics.get_player_camera_manager(G["gw"], 0); rot = pcm.get_camera_rotation()
        fl = craft.get_flight_component(); d = craft.get_guidance_computer().get_display(); f = None
        try: f = pawn.get_focused_interactable()
        except Exception: pass
        c = unreal.BaseCockpitSwitch.get_debug_sound_counts()
        r.update({
            "menu_acik": s.is_menu_open(), "duraklat": unreal.GameplayStatics.is_game_paused(G["gw"]),
            "kontrol_modu": str(pawn.get_control_mode()), "panel_kilit": pawn.is_panel_locked(),
            "odak": (str(f.get_switch_id()) if hasattr(f, "get_switch_id") else f.get_actor_label()) if f else None,
            "kamera_yaw_pitch": [round(rot.yaw, 1), round(rot.pitch, 1)], "kokpit_gorusu": craft.is_cockpit_view_active(),
            "gaz_kolu": round(craft.get_throttle_lever(), 3), "gercek_gaz": round(fl.get_actual_throttle(), 3),
            "tuy": round(G["tuy"].get_plume_level(), 3) if G.get("tuy") else None,
            "toz": round(G["toz"].get_intensity(), 3) if G.get("toz") else None,
            "salter": {k: pos(k) for k in ("MainBusA", "MainBusB", "DescentEngineArm")},
            "bara_A_B": [craft.get_systems_component().is_bus_a_powered(), craft.get_systems_component().is_bus_b_powered()],
            "dsky": {"prog": d.prog, "verb": d.verb, "noun": d.noun, "r1": d.r1, "r2": d.r2, "r3": d.r3,
                     "opr_err": gp(d, "operator_error"), "giris_bekliyor": gp(d, "awaiting_input")},
            "sesler_salter_role_bip": [c.x, c.y, c.z],
        })
        if ek: r.update(ek() if callable(ek) else ek)
    except Exception:
        r["hata"] = traceback.format_exc()
    out["adim"].append(r); dump()

def nisan(hedef_id):
    """Kapali dongu: sag cubukla hedef saltere bak (gercek oyuncu gibi). True = bitti."""
    n = G.setdefault("n_" + hedef_id, {"t0": time.time()})
    h = sw(hedef_id)
    if h is None:
        out["nisan"][hedef_id] = "salter yok"; return True
    pcm = unreal.GameplayStatics.get_player_camera_manager(G["gw"], 0)
    o, _e = h.get_actor_bounds(True)
    d = o - pcm.get_camera_location()
    l = unreal.MathLibrary.less_less_vector_rotator(d, pcm.get_camera_rotation())
    ye = math.degrees(math.atan2(l.y, l.x)); pe = math.degrees(math.atan2(l.z, math.hypot(l.x, l.y)))
    f = None
    try: f = G["pc"].get_controlled_pawn().get_focused_interactable()
    except Exception: pass
    tam = f is not None and f == h
    out["nisan"][hedef_id] = {"yaw_hata": round(ye, 2), "pitch_hata": round(pe, 2), "odak_hedefte": tam, "odak": (str(f.get_switch_id()) if f is not None and hasattr(f, "get_switch_id") else None), "sure": round(time.time() - n["t0"], 1)}
    if tam and abs(ye) < 1.5 and abs(pe) < 1.5: return True
    if (abs(ye) < 0.5 and abs(pe) < 0.5) or time.time() - n["t0"] > 12: return True
    k = lambda e: max(-0.6, min(0.6, e * 0.06)) if abs(e) > 0.25 else 0.0
    if k(ye): pad("Gamepad_RightX", round(k(ye), 3), 0.08)
    if k(pe): pad("Gamepad_RightY", round(-k(pe), 3), 0.08)
    return False

def arm_bas():
    # Koruma kapagi varsa ilk basis kapagi acar; ikinci basis salteri cevirir.
    s = sw("DescentEngineArm")
    odak = out["nisan"].get("DescentEngineArm", {})
    if isinstance(odak, dict) and odak.get("odak_hedefte"):
        G["arm_yol"] = "bakis+RT"; rt(0.25)
    elif s:
        G["arm_yol"] = "betik (bakisla ulasilamadi)"; s.set_position(0 if s.get_position() else 1, True, True)

def bench_oku():
    p = os.path.join(PROJ, "Saved", "A9Bench.txt")
    try:
        if os.path.getmtime(p) > st["t0"]: out["bench"] = open(p, encoding="utf-8", errors="replace").read()[-1500:]
        else: out["bench"] = "A9Bench.txt bu kosuda yazilmadi"
    except Exception as e: out["bench"] = "yok: %s" % e
    dt = st["dt"][-600:]
    if dt: out["pie_fps_son_600_kare"] = round(len(dt) / sum(dt), 1)

P = [
 # ---- 1) menu -> oyun, bakis ----
 (0.0, lambda: snap("01_menu_acik")),
 (0.3, lambda: pad("Gamepad_FaceButton_Bottom")),
 (3.0, lambda: (cmd("a9.Hikaye 0"), cmd("a9.Zorluk 0"), cmd("a9.Inis 2500 -4"))),
 (2.5, lambda: snap("02_oyun_basladi")),
 (0.2, lambda: pad("Gamepad_RightX", 1.0, 0.6)), (1.0, lambda: snap("03_sag_cubuk_bakis")),
 (0.2, lambda: pad("MouseX", 12.0, 0.4)), (0.8, lambda: snap("04_fare_ekseni_bakis")),
 (0.2, lambda: pad("C")), (1.2, lambda: snap("05_C_basi_ortala")),
 # ---- 2) gaz kolu ----
 (0.2, lambda: rt(1.5)), (2.2, lambda: snap("06_RT_gaz_artir")),
 (0.2, lambda: lt(0.6)), (1.2, lambda: snap("07_LT_gaz_azalt")),
 (0.2, lambda: pad("LeftShift", 1.0, 1.0)), (1.6, lambda: snap("08_Shift_gaz_artir")),
 (0.2, lambda: pad("LeftControl", 1.0, 0.4)), (1.0, lambda: snap("09_Ctrl_gaz_azalt")),
 # ---- 3) salter: motor silahlandirma ----
 (0.2, lambda: pad("Gamepad_FaceButton_Top")), (0.8, lambda: snap("10_Y_panel_kilit")),
 (0.1, ("NISAN", "DescentEngineArm")),
 (0.3, lambda: snap("11_arm_nisan")),
 (0.1, arm_bas), (0.9, lambda: snap("12_arm_basis_1", lambda: {"yol": G.get("arm_yol")})),
 (0.1, lambda: arm_bas() if pos("DescentEngineArm") != 0 and G.get("arm_yol") == "bakis+RT" else None),
 (1.8, lambda: snap("13_arm_KAPALI_motor_kesik")),
 (0.1, arm_bas), (2.0, lambda: snap("14_arm_ACIK_motor_geri")),
 # ---- 4) DSKY ----
 (0.1, ("NISAN", "DSKY_5")),                                        # panel kilitli: sag cubukla DSKY'ye bak
 (0.4, lambda: (unreal.BaseCockpitSwitch.reset_debug_sound_counts(), snap("15_DSKY_odak"))),
 (0.2, lambda: pad("V")), (0.35, lambda: pad("One")), (0.35, lambda: pad("Six")),
 (0.35, lambda: pad("N")), (0.35, lambda: pad("Six")), (0.35, lambda: pad("Eight")),
 (0.35, lambda: snap("16_klavye_V16N68_girildi")),
 (0.2, lambda: pad("Enter")), (0.9, lambda: (snap("17_klavye_ENTR"), shot("dsky_V16N68"))),
 (0.6, lambda: pad("V")), (0.35, lambda: pad("Nine", 1.0, 0.9)),
 (0.35, lambda: (snap("18_tus_9_basili", lambda: {"DSKY_9_konum": pos("DSKY_9")}), shot("dsky_tus9_basili"))),
 (1.0, lambda: snap("19_tus_9_birakildi", lambda: {"DSKY_9_konum": pos("DSKY_9")})),
 (0.2, lambda: pad("BackSpace")), (0.6, lambda: snap("20_klavye_CLR")),
 (0.2, lambda: pad("V")), (0.35, lambda: pad("One")), (0.35, lambda: pad("Six")),
 (0.35, lambda: pad("N")), (0.35, lambda: pad("Six")), (0.35, lambda: pad("Zero")), (0.35, lambda: pad("Enter")),
 (0.9, lambda: snap("21_klavye_V16N60")),
 (0.1, ("NISAN", "DSKY_RSET")),
 (0.3, lambda: (unreal.BaseCockpitSwitch.reset_debug_sound_counts(), snap("22_RSET_nisan"), shot("dsky_RSET_odak"))),
 (0.3, lambda: pad("LeftMouseButton", 1.0, 0.25)), (0.8, lambda: snap("23_fare_sol_tik_RSET")),
 (0.2, lambda: rt(0.25)), (0.8, lambda: snap("24_kumanda_RT_RSET")),
 (0.1, ("NISAN", "DSKY_7")),
 (0.3, lambda: rt(0.25)), (0.8, lambda: snap("25_kumanda_RT_7_(OPR_ERR_beklenir)")),
 (0.2, lambda: pad("R")), (0.8, lambda: snap("26_klavye_R_RSET")),
 (0.5, lambda: pad("Gamepad_FaceButton_Top")), (1.0, lambda: snap("27_Y_panel_kilit_acik")),
 # ---- 5) duraklatma menusu -> geri ----
 (0.3, lambda: pad("Gamepad_Special_Right")), (0.9, lambda: snap("28_Start_duraklat")),
 (0.2, lambda: pad("Gamepad_FaceButton_Right")), (0.9, lambda: snap("29_B_devam")),
 (0.2, lambda: pad("Gamepad_RightX", -1.0, 0.6)), (1.0, lambda: snap("30_menuden_sonra_bakis")),
 (0.2, lambda: pad("M")), (0.9, lambda: snap("31_M_duraklat")),
 (0.2, lambda: pad("Gamepad_FaceButton_Right")), (0.9, lambda: snap("32_B_devam_2")),
 (0.2, lambda: rt(0.8)), (1.4, lambda: snap("33_menuden_sonra_gaz")),
 (0.2, lambda: pad("SpaceBar", 1.0, 1.0)), (0.5, lambda: snap("34_Space_panel_tut")),
 (1.0, lambda: snap("35_Space_birakildi")),
 (0.2, lambda: cmd("a9.Bench 12")),
 (22.0, lambda: (bench_oku(), snap("36_son"), fin(True))),
]

def tick(dt):
    try:
        if st["bitti"]: return
        gw = unreal.EditorLevelLibrary.get_game_world()
        if not gw:
            if st["i"] > 0 or time.time() - st["t0"] > 90:
                out["pie_kapandi"] = True; fin(False)
            return
        st["dt"].append(dt)
        if st["hazir"] is None:
            st["hazir"] = time.time(); return
        if "menu" not in G:
            if time.time() - st["hazir"] < 6.0: return
            G["gw"] = gw; G["pc"] = unreal.GameplayStatics.get_player_controller(gw, 0)
            G["menu"] = find(unreal.A9MenuSubsystem)
            crafts = unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.SpacecraftActor)
            G["craft"] = crafts[0]
            G["sw"] = {str(a.get_switch_id()): a for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.BaseCockpitSwitch)}
            tl = unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.A9EnginePlume); G["tuy"] = tl[0] if tl else None
            G["toz"] = G["craft"].get_component_by_class(unreal.RegolithDustComponent)
            out["harita"] = gw.get_name(); out["salter_sayisi"] = len(G["sw"])
            out["dsky_tuslari"] = sorted(k for k in G["sw"] if k.startswith("DSKY_"))
            st["next"] = time.time()
        if time.time() >= st["next"] and st["i"] < len(P):
            d, f = P[st["i"]]
            if isinstance(f, tuple):
                if st.get("nt", 0) > time.time(): return
                st["nt"] = time.time() + 0.12
                if not nisan(f[1]): return
            else: f()
            st["i"] += 1
            if st["i"] < len(P): st["next"] = time.time() + P[st["i"]][0]
    except Exception:
        out["hata"].append(traceback.format_exc()); fin(True)

def fin(pie_kapat):
    if st["bitti"]: return
    st["bitti"] = True; out["bitti"] = True; dump()
    try: unreal.unregister_slate_post_tick_callback(st["h"])
    except Exception: pass
    if pie_kapat:
        try: les.editor_request_end_play()
        except Exception: pass

harita = "/Game/_Project/Maps/A9_Demo_Kokpit"
try:
    if not unreal.EditorLevelLibrary.get_editor_world().get_path_name().startswith(harita):
        les.load_level(harita)
except Exception:
    out["hata"].append(traceback.format_exc())
unreal.SystemLibrary.execute_console_command(None, "a9.Menu 1")
les.editor_request_begin_play()
st["h"] = unreal.register_slate_post_tick_callback(tick)
dump()
