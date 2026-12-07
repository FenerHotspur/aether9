# BATCH 5: Xbox kumandasi dogrulamasi (PIE, A9_Demo_Kokpit, ana menu acik). Girdi a9.Pad ile Slate girdi yoluna
# enjekte edilir (gercek kumanda ile ayni yol). Her adimda durum kaydedilir. Cikti: Saved/A9_Pad_Test.json
import unreal, os, json, time
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); import sys
MOD = sys.argv[1] if len(sys.argv) > 1 else "tam"
LOG = os.path.join(PROJ, "Saved", "A9_Pad_Test%s.json" % ("" if MOD == "tam" else "_" + MOD))
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
out = {"hata": [], "adim": []}; st = {"t0": time.time(), "i": 0, "hazir": None, "bitti": False}; G = {}
def dump(): json.dump(out, open(LOG, "w"), indent=1, default=str)
def cmd(c):
    unreal.SystemLibrary.execute_console_command(G["gw"], c, G["pc"])
def pad(k, v=1.0, s=0.15): cmd("a9.Pad %s %s %s" % (k, v, s))
def find(cls):
    gp = G["gw"].get_path_name()
    for o in unreal.ObjectIterator(cls):
        if o.get_path_name().startswith(gp): return o
def snap(ad):
    s = G["menu"]; w = s.get_menu_widget(); pc = G["pc"]; pcm = unreal.GameplayStatics.get_player_camera_manager(G["gw"], 0)
    r = pcm.get_camera_rotation(); pawn = pc.get_controlled_pawn(); foc = None; mode = None
    try: mode = str(pawn.get_control_mode()); f = pawn.get_focused_interactable(); foc = f.get_actor_label() if f else None
    except Exception as e: mode = "?%s" % e
    c = unreal.BaseCockpitSwitch.get_debug_sound_counts()
    out["adim"].append({"ad": ad, "t": round(time.time() - st["t0"], 2), "menu_acik": s.is_menu_open(), "oturum": s.is_session_active(),
        "duraklat": unreal.GameplayStatics.is_game_paused(G["gw"]), "menu": w.get_debug_state() if w else "-",
        "eylem_devam_yeni_cikis": [s.get_action_count(0), s.get_action_count(1), s.get_action_count(2)],
        "gaz_kolu": round(G["craft"].get_throttle_lever(), 3), "kamera_yaw_pitch": [round(r.yaw, 1), round(r.pitch, 1)],
        "kontrol_modu": mode, "odak": foc, "salter_sesleri": [c.x, c.y, c.z], "hikaye": str(G["hik"].get_phase())})
    dump()
# (bekleme_sn, eylem)
P = [
 (0.0, lambda: snap("baslangic_menu")),
 (0.6, lambda: pad("Gamepad_DPad_Down")), (0.6, lambda: snap("dpad_asagi")),
 (0.2, lambda: pad("Gamepad_FaceButton_Bottom")), (0.6, lambda: snap("A_ayarlar")),
 (0.2, lambda: pad("Gamepad_LeftStick_Down")), (0.6, lambda: snap("solcubuk_asagi")),
 (0.2, lambda: pad("Gamepad_DPad_Right")), (0.6, lambda: snap("dpad_sag_deger")),
 (0.2, lambda: pad("Gamepad_DPad_Left")), (0.6, lambda: snap("dpad_sol_geri_al")),
 (0.2, lambda: pad("Gamepad_FaceButton_Right")), (0.6, lambda: snap("B_geri")),
 (0.2, lambda: pad("Gamepad_DPad_Up")), (0.6, lambda: snap("dpad_yukari")),
 (0.2, lambda: pad("Gamepad_FaceButton_Bottom")), (1.0, lambda: snap("A_yeni_oyun")),
 (9.0, lambda: snap("oyun_basi")),
 (0.2, lambda: pad("Gamepad_RightX", 1.0, 1.0)), (1.5, lambda: snap("sag_cubuk_X")),
 (0.2, lambda: pad("Gamepad_RightY", 1.0, 0.6)), (1.0, lambda: snap("sag_cubuk_Y")),
 (0.2, lambda: (pad("Gamepad_RightTriggerAxis", 1.0, 1.5), pad("Gamepad_RightTrigger", 1.0, 1.5))), (2.0, lambda: snap("RT_gaz_artir")),
 (0.2, lambda: (pad("Gamepad_LeftTriggerAxis", 1.0, 0.8), pad("Gamepad_LeftTrigger", 1.0, 0.8))), (1.3, lambda: snap("LT_gaz_azalt")),
 (0.2, lambda: (unreal.BaseCockpitSwitch.reset_debug_sound_counts(), pad("Gamepad_LeftShoulder", 1.0, 4.0))),
 (0.4, lambda: pad("Gamepad_RightShoulder", 1.0, 3.2)), (2.4, lambda: snap("LB_RB_panel_dsky_odak")),
 (0.1, lambda: (pad("Gamepad_RightTriggerAxis", 1.0, 0.25), pad("Gamepad_RightTrigger", 1.0, 0.25))), (0.8, lambda: snap("RT_dsky_tusu")),
 (1.5, lambda: snap("LB_birakildi")),
 (0.3, lambda: pad("Gamepad_Special_Right")), (0.8, lambda: snap("Start_duraklat")),
 (0.2, lambda: pad("Gamepad_FaceButton_Right")), (0.8, lambda: snap("B_devam")),
 (0.5, lambda: pad("Gamepad_Special_Right")), (0.8, lambda: snap("Start_tekrar")),
 (0.2, lambda: pad("Gamepad_DPad_Up")), (0.6, lambda: snap("dpad_yukari_QUIT")),
 (0.2, lambda: pad("Gamepad_FaceButton_Bottom")), (3.0, lambda: fin()),
]
# Panel/DSKY etkilesimi: hikaye kapali (geri donusun zaman yavaslamasi bas donusunu bozmasin)
P2 = [
 (0.0, lambda: snap("baslangic_menu")),
 (0.2, lambda: pad("Gamepad_FaceButton_Bottom")), (3.0, lambda: (cmd("a9.Hikaye 0"), snap("yeni_oyun_hikaye_kapali"))),
 (2.0, lambda: (unreal.BaseCockpitSwitch.reset_debug_sound_counts(), pad("Gamepad_LeftShoulder", 1.0, 6.0))),
 (0.3, lambda: pad("Gamepad_RightShoulder", 1.0, 5.0)), (1.0, lambda: snap("LB_RB_1sn")), (1.5, lambda: snap("LB_RB_2_5sn")),
 (0.1, lambda: (pad("Gamepad_RightTriggerAxis", 1.0, 0.25), pad("Gamepad_RightTrigger", 1.0, 0.25))), (0.8, lambda: snap("RT_basildi")),
 (0.3, lambda: pad("Gamepad_RightX", 0.35, 0.3)), (0.6, lambda: snap("ince_bakis")),
 (0.1, lambda: (pad("Gamepad_RightTriggerAxis", 1.0, 0.25), pad("Gamepad_RightTrigger", 1.0, 0.25))), (0.8, lambda: snap("RT_basildi_2")),
 (2.5, lambda: snap("LB_birakildi")),
 (0.3, lambda: pad("Gamepad_Special_Right")), (0.8, lambda: pad("Gamepad_DPad_Up")), (0.6, lambda: pad("Gamepad_FaceButton_Bottom")), (3.0, lambda: fin()),
]
# Kapali dongu nisan: sag cubukla hedef salterine (DSKY ENTR) bak, sonra RT ile bas (gercek oyuncu gibi)
import math
def nisan():
    if "hedef" not in G:
        hs = [a for a in unreal.GameplayStatics.get_all_actors_of_class(G["gw"], unreal.BaseCockpitSwitch) if str(a.get_switch_id()) == "DSKY_ENTR"]
        G["hedef"] = hs[0]; G["nisan_t0"] = time.time(); out["hedef"] = hs[0].get_actor_label()
    pcm = unreal.GameplayStatics.get_player_camera_manager(G["gw"], 0)
    d = G["hedef"].get_actor_location() - pcm.get_camera_location()
    l = unreal.MathLibrary.less_less_vector_rotator(d, pcm.get_camera_rotation())
    ye = math.degrees(math.atan2(l.y, l.x)); pe = math.degrees(math.atan2(l.z, math.hypot(l.x, l.y)))
    f = G["pc"].get_controlled_pawn().get_focused_interactable()
    G["nisan_son"] = [round(ye, 2), round(pe, 2), f.get_actor_label() if f else None]
    if (abs(ye) < 0.6 and abs(pe) < 0.6) or time.time() - G["nisan_t0"] > 10: return True
    k = lambda e: max(-0.6, min(0.6, e * 0.06)) if abs(e) > 0.3 else 0.0
    if k(ye): pad("Gamepad_RightX", round(k(ye), 3), 0.08)
    if k(pe): pad("Gamepad_RightY", round(-k(pe), 3), 0.08)
    return False
P3 = [
 (0.0, lambda: snap("baslangic_menu")),
 (0.2, lambda: pad("Gamepad_FaceButton_Bottom")), (3.0, lambda: (cmd("a9.Hikaye 0"), snap("yeni_oyun_hikaye_kapali"))),
 (2.0, lambda: (unreal.BaseCockpitSwitch.reset_debug_sound_counts(), pad("Gamepad_LeftShoulder", 1.0, 16.0))),
 (0.8, lambda: snap("LB_panel_modu")),
 (0.1, "NISAN"),
 (0.2, lambda: (out.__setitem__("nisan_sonuc", G.get("nisan_son")), snap("nisan_bitti"))),
 (0.1, lambda: (pad("Gamepad_RightTriggerAxis", 1.0, 0.25), pad("Gamepad_RightTrigger", 1.0, 0.25))), (0.8, lambda: snap("RT_salter_bas")),
 (3.5, lambda: snap("sonra")),
 (0.3, lambda: pad("Gamepad_Special_Right")), (0.8, lambda: pad("Gamepad_DPad_Up")), (0.6, lambda: pad("Gamepad_FaceButton_Bottom")), (3.0, lambda: fin()),
]
# K2: RB hizli odak + sag cubukla ENTR'e ince nisan (yeni olu bolge 0.12 + ussel egri), sonra RT
def nisan2():
    if "hedef" not in G:
        hs = [a for a in unreal.GameplayStatics.get_all_actors_of_class(G["gw"], unreal.BaseCockpitSwitch) if str(a.get_switch_id()) == "DSKY_ENTR"]
        G["hedef"] = hs[0]; G["nisan_t0"] = time.time(); out["hedef"] = "DSKY_ENTR"; out["odak_gecmisi"] = []
    pcm = unreal.GameplayStatics.get_player_camera_manager(G["gw"], 0)
    d = G["hedef"].get_actor_location() - pcm.get_camera_location()
    l = unreal.MathLibrary.less_less_vector_rotator(d, pcm.get_camera_rotation())
    ye = math.degrees(math.atan2(l.y, l.x)); pe = math.degrees(math.atan2(l.z, math.hypot(l.x, l.y)))
    f = G["pc"].get_controlled_pawn().get_focused_interactable()
    fid = str(f.get_switch_id()) if f else None
    if not out["odak_gecmisi"] or out["odak_gecmisi"][-1][1] != fid: out["odak_gecmisi"].append([round(time.time() - G["nisan_t0"], 2), fid, round(ye, 2), round(pe, 2)])
    G["nisan_son"] = [round(ye, 2), round(pe, 2), fid, round(time.time() - G["nisan_t0"], 2)]
    if (abs(ye) < 0.35 and abs(pe) < 0.35) or time.time() - G["nisan_t0"] > 15: return True
    u = lambda e: (math.copysign(min(0.75, 0.30 + 0.05 * abs(e)), e) if abs(e) > 0.35 else 0.0)
    if u(ye): pad("Gamepad_RightX", round(u(ye), 3), 0.08)
    if u(pe): pad("Gamepad_RightY", round(-u(pe), 3), 0.08)
    return False
def odak_id():
    f = G["pc"].get_controlled_pawn().get_focused_interactable(); return str(f.get_switch_id()) if f else None
P4 = [
 (0.0, lambda: snap("baslangic_menu")),
 (0.2, lambda: pad("Gamepad_FaceButton_Bottom")), (3.0, lambda: (cmd("a9.Hikaye 0"), snap("oyun_hikaye_kapali"))),
 (2.0, lambda: (unreal.BaseCockpitSwitch.reset_debug_sound_counts(), pad("Gamepad_LeftShoulder", 1.0, 25.0))),
 (0.4, lambda: pad("Gamepad_RightShoulder", 1.0, 23.0)), (2.5, lambda: snap("LB_RB_dsky")),
 (0.1, "NISAN2"),
 (0.3, lambda: (out.__setitem__("nisan_sonuc", G.get("nisan_son")), out.__setitem__("basmadan_once_odak", odak_id()), snap("nisan_bitti"))),
 (0.1, lambda: (pad("Gamepad_RightTriggerAxis", 1.0, 0.25), pad("Gamepad_RightTrigger", 1.0, 0.25))), (0.9, lambda: snap("RT_bas")),
 (0.2, lambda: out.__setitem__("ses_sayac_salter_role_bip", list(out["adim"][-1]["salter_sesleri"]))),
 (4.0, lambda: snap("sonra")),
 (0.3, lambda: pad("Gamepad_Special_Right")), (0.8, lambda: pad("Gamepad_DPad_Up")), (0.6, lambda: pad("Gamepad_FaceButton_Bottom")), (3.0, lambda: fin()),
]
if MOD == "dsky": P = P2
if MOD == "entr": P = P4
if MOD == "salter": P = P3
def tick(dt):
    try:
        if st["bitti"]: return
        gw = unreal.EditorLevelLibrary.get_game_world()
        if not gw:
            if st["i"] > 0 or time.time() - st["t0"] > 60:
                out["pie_kapandi"] = True; fin()
            return
        if st["hazir"] is None:
            st["hazir"] = time.time(); return
        if "menu" not in G:
            if time.time() - st["hazir"] < 5.0: return
            G["gw"] = gw; G["pc"] = unreal.GameplayStatics.get_player_controller(gw, 0)
            G["menu"] = find(unreal.A9MenuSubsystem); G["hik"] = find(unreal.A9StoryLoopSubsystem)
            G["craft"] = [a for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.Actor) if a.get_actor_label() == "Aether9_Test"][0]
            st["next"] = time.time()
        if time.time() >= st["next"] and st["i"] < len(P):
            d, f = P[st["i"]]
            if f in ("NISAN", "NISAN2"):
                if st.get("nt", 0) > time.time(): return
                st["nt"] = time.time() + (0.12 if f == "NISAN" else 0.15)
                if not (nisan() if f == "NISAN" else nisan2()): return
            else: f()
            st["i"] += 1
            if st["i"] < len(P): st["next"] = time.time() + P[st["i"]][0]
    except Exception:
        import traceback; out["hata"].append(traceback.format_exc()); fin()
def fin():
    if st["bitti"]: return
    st["bitti"] = True; dump()
    try: unreal.unregister_slate_post_tick_callback(st["h"])
    except Exception: pass
unreal.SystemLibrary.execute_console_command(None, "a9.Menu 1")
les.editor_request_begin_play()
st["h"] = unreal.register_slate_post_tick_callback(tick)
dump()
