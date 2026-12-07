# PADSYNC TESTI (PIE, A9_Demo_Kokpit): Xbox kumandasi girdisi a9.Pad ile Slate girdi yoluna enjekte edilir (gercek kumanda ile ayni yol).
# Her adimda fiziksel parcalarin durumu (A9PadSyncSubsystem.get_debug_state) ve oyun durumu kaydedilir. Paket YOK, harita KAYDEDILMEZ.
# Cikti: Saved/A9_PadSync_Test.json + Saved/Screenshots/WindowsEditor/A9PAD_*.png     Kullanim: py Tools/a9_padsync_test.py
import unreal, os, json, time
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Saved", "A9_PadSync_Test.json")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
out = {"hata": [], "adim": []}; st = {"t0": time.time(), "i": 0, "hazir": None, "bitti": False}; G = {}
def dump(): json.dump(out, open(LOG, "w"), indent=1, default=str)
def cmd(c): unreal.SystemLibrary.execute_console_command(G["gw"], c, G["pc"])
def pad(k, v=1.0, s=0.15): cmd("a9.Pad %s %s %s" % (k, v, s))
def trig(k, v, s): pad("Gamepad_%sTriggerAxis" % k, v, s); pad("Gamepad_%sTrigger" % k, 1.0, s) if v >= 0.5 else None
def find(cls):
    gp = G["gw"].get_path_name()
    for o in unreal.ObjectIterator(cls):
        if o.get_path_name().startswith(gp): return o
def sw(sid):
    for a in unreal.GameplayStatics.get_all_actors_of_class(G["gw"], unreal.BaseCockpitSwitch):
        if str(a.get_switch_id()) == sid: return a
def part(mesh):
    for a in unreal.GameplayStatics.get_all_actors_of_class(G["gw"], unreal.Actor):
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            m = c.static_mesh
            if m and m.get_name() == mesh: return a
def kisinti(ac):
    # Editor arka plandayken CPU kisintisi (3 FPS) testi bozar: test suresince kapatilir, sonunda eski degere doner.
    try:
        eps = unreal.load_object(None, "/Script/UnrealEd.Default__EditorPerformanceSettings")
        if not ac:
            for ad in ("throttle_cpu_when_not_foreground", "b_throttle_cpu_when_not_foreground", "bThrottleCPUWhenNotForeground"):
                try:
                    st["thr"] = eps.get_editor_property(ad); eps.set_editor_property(ad, False); st["thr_ad"] = ad; break
                except Exception: pass
            if "thr_ad" not in st: unreal.SystemLibrary.execute_console_command(None, "t.IdleWhenNotForeground 0")
        elif "thr_ad" in st: eps.set_editor_property(st["thr_ad"], st["thr"])
        out["arka_plan_kisintisi"] = {"ozellik": st.get("thr_ad"), "onceki": st.get("thr")}
    except Exception as e: out["hata"].append("kisinti %s" % e)
def snap(ad, **ek):
    pawn = G["pc"].get_controlled_pawn(); craft = G["craft"]; gc = craft.get_guidance_computer(); cw = craft.get_caution_warning_component()
    f = pawn.get_focused_interactable(); c = unreal.BaseCockpitSwitch.get_debug_sound_counts(); w = G["menu"].get_menu_widget()
    d = {"ad": ad, "t": round(time.time() - st["t0"], 2), "ps": json.loads(G["ps"].get_debug_state()), "mod": str(pawn.get_control_mode()),
         "odak": str(f.get_switch_id()) if f else None, "gaz_kolu": round(craft.get_throttle_lever(), 3),
         "ana_alarm": cw.is_master_alarm_active(), "prog_alarm": gc.is_program_alarm_active(), "noun": gc.get_monitored_noun(),
         "salter_sesleri": [c.x, c.y, c.z], "dt_ms": round(unreal.GameplayStatics.get_world_delta_seconds(G["gw"]) * 1000, 1), "menu_acik": G["menu"].is_menu_open(), "menu": w.get_debug_state() if w else "-"}
    for k, sid in ek.items():
        s = sw(sid); d[k] = [round(s.get_visual_value(), 3), s.get_position()] if s else None
    out["adim"].append(d); dump()
def bak(mesh, dyaw=0.0, dpitch=0.0):
    a = part(mesh); pawn = G["pc"].get_controlled_pawn()
    o, e = a.get_actor_bounds(False); r = pawn.get_head_angles_to(o)
    out.setdefault("bakis", {})[mesh] = [str(o), str(r)]
    pawn.snap_head_to(r[-2] + dyaw, r[-1] + dpitch)
def foto(ad): cmd("HighResShot 1600x900 filename=A9PAD_%s" % ad)
LB = lambda s: pad("Gamepad_LeftShoulder", 1.0, s)
RB = lambda s: pad("Gamepad_RightShoulder", 1.0, s)
ACA, TTCA, ALARM = "SM_A9_KE_ACA_CDR_Tutamak", "SM_A9_KE_TTCA_CDR_T_Kol", "SM_A9_Alarm_Lens"
# (onceki adimdan sonra bekleme sn, eylem)
P = [
 # ---- menu: CONTROLS sayfasi ----
 (0.5, lambda: snap("menu_baslangic")),
 (0.3, lambda: pad("Gamepad_DPad_Down")), (0.5, lambda: pad("Gamepad_DPad_Down")), (0.5, lambda: snap("menu_controls_satiri")),
 (0.2, lambda: pad("Gamepad_FaceButton_Bottom")), (0.7, lambda: (snap("menu_controls_sayfasi"), cmd("Shot showui"))),
 (1.2, lambda: pad("Gamepad_FaceButton_Right")), (0.6, lambda: snap("menu_geri")),
 (0.2, lambda: pad("Gamepad_DPad_Up")), (0.5, lambda: pad("Gamepad_DPad_Up")), (0.5, lambda: snap("menu_new_game_satiri")),
 (0.2, lambda: pad("Gamepad_FaceButton_Bottom")), (3.0, lambda: (cmd("a9.Hikaye 0"), snap("oyun_basi"))),
 # ---- ucus: el kumandasi (ACA) ----
 (2.5, lambda: snap("dinlenme")),
 (0.2, lambda: pad("Gamepad_LeftX", 1.0, 1.2)), (0.8, lambda: snap("solcubuk_sag_tam")), (1.2, lambda: snap("solcubuk_birakildi")),
 (0.2, lambda: pad("Gamepad_LeftX", -0.5, 1.0)), (0.7, lambda: snap("solcubuk_sol_yarim")),
 (0.8, lambda: pad("Gamepad_LeftY", 1.0, 1.0)), (0.7, lambda: snap("solcubuk_ileri_tam")),
 (0.8, lambda: pad("Gamepad_LeftY", -1.0, 1.0)), (0.7, lambda: snap("solcubuk_geri_tam")),
 (0.9, lambda: pad("Gamepad_FaceButton_Right", 1.0, 0.9)), (0.6, lambda: snap("B_yaw_sag")),
 (0.8, lambda: pad("Gamepad_FaceButton_Left", 1.0, 0.9)), (0.6, lambda: snap("X_yaw_sol")), (1.0, lambda: snap("yaw_birakildi")),
 # ---- ucus: gaz kolu (TTCA), analog ----
 (0.2, lambda: trig("Right", 1.0, 1.2)), (0.8, lambda: snap("RT_tam_basili")), (1.0, lambda: snap("RT_birakildi")),
 (0.2, lambda: trig("Right", 0.4, 1.2)), (0.8, lambda: snap("RT_yuzde40_basili")), (1.0, lambda: snap("RT40_birakildi")),
 (0.2, lambda: trig("Left", 1.0, 0.8)), (0.5, lambda: snap("LT_tam_basili")), (1.0, lambda: snap("LT_birakildi")),
 # ---- ucus: MASTER ALARM (A) ----
 (0.2, lambda: cmd("a9.Ariza 1202")), (1.0, lambda: snap("alarm_tetiklendi")),
 (0.2, lambda: pad("Gamepad_FaceButton_Bottom", 1.0, 0.6)), (0.3, lambda: snap("A_basili")), (0.8, lambda: snap("A_birakildi")),
 # ---- ucus: D-pad sol / sag -> DSKY RSET / PRO ----
 (0.2, lambda: pad("Gamepad_DPad_Left", 1.0, 0.5)), (0.3, lambda: snap("dpad_sol_basili", rset="DSKY_RSET")), (0.7, lambda: snap("dpad_sol_birakildi", rset="DSKY_RSET")),
 (0.2, lambda: pad("Gamepad_DPad_Right", 1.0, 0.5)), (0.3, lambda: snap("dpad_sag_basili", pro="DSKY_PRO")), (0.7, lambda: snap("dpad_sag_birakildi", pro="DSKY_PRO")),
 # ---- ucus: View -> DSKY okuma sayfasi makrosu ----
 (0.2, lambda: pad("Gamepad_Special_Left", 1.0, 0.15)), (0.5, lambda: snap("view_makro_suruyor")), (2.2, lambda: snap("view_makro_1_bitti")),
 (0.2, lambda: pad("Gamepad_Special_Left", 1.0, 0.15)), (2.6, lambda: snap("view_makro_2_bitti")),
 (0.2, lambda: pad("Gamepad_Special_Left", 1.0, 0.15)), (2.6, lambda: snap("view_makro_3_bitti")),
 # ---- fotograflar: el kumandasi ve gaz kolu ----
 (0.3, lambda: bak(ACA, 8.0, 6.0)), (0.6, lambda: foto("aca_merkez")),
 (1.0, lambda: (pad("Gamepad_LeftX", 1.0, 1.6), pad("Gamepad_LeftY", 1.0, 1.6))), (0.8, lambda: foto("aca_sag_ileri")),
 (1.6, lambda: bak(TTCA, 0.0, 0.0)), (0.6, lambda: (snap("gaz_foto_once"), foto("gaz_once"))),
 (1.0, lambda: trig("Right", 1.0, 2.2)), (2.6, lambda: (snap("gaz_foto_sonra"), foto("gaz_sonra"))),
 (1.2, lambda: bak(ALARM, 0.0, 0.0)), (0.5, lambda: foto("alarm_once")),
 (0.9, lambda: pad("Gamepad_FaceButton_Bottom", 1.0, 1.4)), (0.6, lambda: foto("alarm_basili")),
 # ---- panel modu: sol cubukla atlama, RT analog on-izleme, X kapak ----
 (1.6, lambda: (unreal.BaseCockpitSwitch.reset_debug_sound_counts(), LB(16.0))),
 (0.4, lambda: RB(9.0)), (2.6, lambda: snap("panel_dsky_odak")),
 (0.2, lambda: pad("Gamepad_LeftX", 1.0, 0.2)), (0.6, lambda: snap("atla_sag")),
 (0.2, lambda: pad("Gamepad_LeftY", -1.0, 0.2)), (0.6, lambda: snap("atla_asagi")),
 (0.2, lambda: pad("Gamepad_LeftX", -1.0, 0.2)), (0.6, lambda: snap("atla_sol")),
 (0.2, lambda: pad("Gamepad_LeftY", 1.0, 0.2)), (0.6, lambda: snap("atla_yukari")),
 (0.2, lambda: pad("Gamepad_RightTriggerAxis", 0.2, 0.9)), (0.5, lambda: snap("RT_yuzde20_onizleme")), (0.8, lambda: snap("RT20_birakildi")),
 (0.2, lambda: trig("Right", 1.0, 0.3)), (0.15, lambda: snap("RT_tam_tus_basili")), (0.7, lambda: snap("RT_tam_birakildi")),
 (0.2, lambda: pad("Gamepad_FaceButton_Left", 1.0, 0.15)), (0.5, lambda: snap("X_kapak")),
 (3.0, lambda: snap("RB_birakildi")),
 (0.3, lambda: pad("Gamepad_LeftY", 1.0, 0.2)), (0.6, lambda: snap("atla_yukari_salterler")),
 (0.3, lambda: pad("Gamepad_LeftX", 1.0, 0.2)), (0.6, lambda: snap("atla_sag_s1")),
 (0.3, lambda: pad("Gamepad_LeftX", 1.0, 0.2)), (0.6, lambda: snap("atla_sag_s2")),
 (0.3, lambda: pad("Gamepad_LeftX", -1.0, 0.2)), (0.6, lambda: (snap("atla_sol_s3"), G.__setitem__("sid", out["adim"][-1]["odak"]))),
 (0.2, lambda: pad("Gamepad_FaceButton_Bottom", 1.0, 0.2)), (0.7, lambda: snap("A_salter_1", s=G.get("sid") or "x")),
 (0.3, lambda: pad("Gamepad_FaceButton_Bottom", 1.0, 0.2)), (0.7, lambda: snap("A_salter_2", s=G.get("sid") or "x")),
 (6.0, lambda: snap("LB_birakildi")),
 # ---- klavye / fare korunuyor mu ----
 (0.3, lambda: pad("W", 1.0, 0.9)), (0.6, lambda: snap("klavye_W")),
 (0.8, lambda: pad("E", 1.0, 0.9)), (0.6, lambda: snap("klavye_E")),
 (0.8, lambda: pad("LeftShift", 1.0, 0.9)), (0.6, lambda: snap("klavye_Shift")), (0.8, lambda: snap("klavye_birakildi")),
 (0.3, lambda: pad("Tab", 1.0, 0.15)), (0.6, lambda: snap("klavye_Tab_panel")),
 (0.3, lambda: pad("Tab", 1.0, 0.15)), (0.6, lambda: snap("klavye_Tab_ucus")),
 # ---- a9.PadSync 0: kapatinca girdi parcayi oynatmaz ----
 (0.2, lambda: cmd("a9.PadSync 0")), (0.3, lambda: pad("Gamepad_LeftX", 1.0, 0.9)), (0.6, lambda: snap("kapali_solcubuk")),
 (0.8, lambda: cmd("a9.PadSync 1")), (0.5, lambda: fin()),
]
import sys
if len(sys.argv) > 1 and sys.argv[1] == "rt":
    # Ayirma testi: RT %30 tusa basiyor mu? Once PadSync KAPALI (eski davranis), sonra ACIK.
    LOG = os.path.join(PROJ, "Saved", "A9_PadSync_RT.json")
    rc = lambda: unreal.BaseCockpitSwitch.reset_debug_sound_counts()
    def nis(sid):
        s = sw(sid); pawn = G["pc"].get_controlled_pawn(); o, e = s.get_actor_bounds(True); r = pawn.get_head_angles_to(o); pawn.snap_head_to(r[-2], r[-1])
    P = [
     (0.5, lambda: pad("Gamepad_FaceButton_Bottom")), (3.0, lambda: cmd("a9.Hikaye 0")),
     (2.0, lambda: cmd("a9.PadSync 0")), (0.2, lambda: LB(30.0)), (0.4, lambda: RB(28.0)), (2.6, lambda: nis("DSKY_CLR")), (0.15, lambda: nis("DSKY_CLR")), (0.15, lambda: nis("DSKY_CLR")), (0.15, lambda: nis("DSKY_CLR")), (0.4, lambda: (rc(), snap("kapali_odak"))),
     (0.2, lambda: pad("Gamepad_RightTriggerAxis", 0.2, 0.9)), (0.5, lambda: snap("kapali_RT20_basili")), (0.8, lambda: snap("kapali_RT20_birakildi")),
     (0.2, lambda: pad("Gamepad_RightTriggerAxis", 0.24, 0.9)), (0.5, lambda: snap("kapali_RT24_basili")), (0.8, lambda: snap("kapali_RT24_birakildi")),
     (0.2, lambda: pad("Gamepad_RightTriggerAxis", 0.7, 0.5)), (0.3, lambda: snap("kapali_RT70_basili")), (0.8, lambda: snap("kapali_RT70_birakildi")),
     (0.2, lambda: (cmd("a9.PadSync 1"), rc())), (0.5, lambda: snap("acik_odak")),
     (0.2, lambda: pad("Gamepad_RightTriggerAxis", 0.2, 0.9)), (0.5, lambda: snap("acik_RT20_basili")), (0.8, lambda: snap("acik_RT20_birakildi")),
     (0.2, lambda: pad("Gamepad_RightTriggerAxis", 0.24, 0.9)), (0.5, lambda: snap("acik_RT24_basili")), (0.8, lambda: snap("acik_RT24_birakildi")),
     (0.2, lambda: pad("Gamepad_RightTriggerAxis", 0.7, 0.5)), (0.3, lambda: snap("acik_RT70_basili")), (0.8, lambda: snap("acik_RT70_birakildi")),
     (0.5, lambda: fin()),
    ]
def tick(dt):
    try:
        if st["bitti"]: return
        gw = unreal.EditorLevelLibrary.get_game_world()
        if not gw:
            if st["i"] > 0 or time.time() - st["t0"] > 90: out["pie_kapandi"] = True; fin()
            return
        if st["hazir"] is None: st["hazir"] = time.time(); return
        if "menu" not in G:
            if time.time() - st["hazir"] < 6.0: return
            G["gw"] = gw; G["pc"] = unreal.GameplayStatics.get_player_controller(gw, 0)
            G["menu"] = find(unreal.A9MenuSubsystem); G["ps"] = find(unreal.A9PadSyncSubsystem)
            G["craft"] = [a for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.Actor) if a.get_actor_label() == "Aether9_Test"][0]
            st["next"] = time.time() + P[0][0]
        if time.time() >= st["next"] and st["i"] < len(P):
            P[st["i"]][1](); st["i"] += 1
            if st["i"] < len(P): st["next"] = time.time() + P[st["i"]][0]
    except Exception:
        import traceback; out["hata"].append(traceback.format_exc()); fin()
def fin():
    if st["bitti"]: return
    st["bitti"] = True; out["bitti"] = True; out["adim_sayisi"] = st["i"]; kisinti(True); dump()
    try: unreal.unregister_slate_post_tick_callback(st["h"])
    except Exception: pass
    try: les.editor_request_end_play()
    except Exception: pass
    unreal.log("A9_PADSYNC_TEST_BITTI hata=%d" % len(out["hata"]))
try:
    if unreal.EditorLevelLibrary.get_game_world(): raise RuntimeError("PIE acik")
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": les.load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
    kisinti(False)
    unreal.SystemLibrary.execute_console_command(None, "a9.Menu 1")
    les.editor_request_begin_play()
    st["h"] = unreal.register_slate_post_tick_callback(tick)
except Exception:
    import traceback; out["hata"].append(traceback.format_exc())
dump()
