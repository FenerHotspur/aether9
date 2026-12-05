# Aether-9 arıza senaryosu testi (Play açıkken). Tek inişte sırayla:
#  680 m  P63  sert gaz adımı (0.3 -> 1.0): çalkantı / bozucu tork / burun salınımı ölçülür
#  620 m  P63  radar irtifa kayması (+%25) -> ALT lambası, ΔH reddi
#              pilot: V16 N66 ENTR (ΔH okunur) -> V22 N66 ENTR -ΔH ENTR (radar ofset düzeltmesi)
#  450 m  P64  kısmi itki kaybı (%75) -> ENG_THRUST + MASTER ALARM, pilot gazı artırır
#  300 m  P64  1202 program alarmı -> RSET
#  220 m  P64  Bara B sigortası (motor + RCS gider) -> şalter KAPALI/AÇIK ile sıfırlama
#  P66 otomatik gaz, temas, P68
# Çıktı: ArizaTestLog.txt + HighResShot
import os, traceback, unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "ArizaTestLog.txt")
S = {"phase": "setup", "lines": [], "keys": [], "key_t": 0.0, "last": -9.0, "ev": set(), "prev": None,
     "lev": 0.3, "t": 0.0, "step_until": -1.0, "maxdist": 0.0, "maxslosh": 0.0, "maxrate": 0.0}
unreal._a9_ariza = S
F = unreal.A9Failure

def log(m):
    S["lines"].append(m); unreal.log("[A9 ARIZA] " + m)

def world(): return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()

def press_seq(seq):
    S["keys"] += seq

def press(name):
    sw = S["sw"].get("DSKY_" + name)
    if sw:
        sw.set_position(1, True, True); sw.set_position(0, True, False)

def bus_switch(pos):
    sw = S["sw"].get("MainBusB")
    if sw:
        sw.set_position(pos, True, True)
    else:
        S["sys"].set_main_bus_b(pos > 0)

def shot(tag):
    unreal.SystemLibrary.execute_console_command(world(), "HighResShot 2")
    log(">> EKRAN GÖRÜNTÜSÜ: " + tag)

def once(tag):
    if tag in S["ev"]:
        return False
    S["ev"].add(tag); return True

def setup():
    w = world()
    craft = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9.SpacecraftActor"))[0]
    S.update(craft=craft, gc=craft.get_guidance_computer(), tel=craft.get_telemetry_component(),
             sys=craft.get_systems_component(), cw=craft.get_caution_warning_component(),
             fl=craft.get_flight_component(), fd=craft.get_failure_director(),
             pawn=unreal.GameplayStatics.get_player_pawn(w, 0))
    S["sw"] = {}
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9.BaseCockpitSwitch")):
        S["sw"][str(a.get_switch_id())] = a
    S["fd"].set_difficulty(unreal.A9Difficulty.TRAINING)   # rastgele/koşullu arıza yok: senaryo elle
    S["gc"].set_navigation_errors(0.06, 0.25)              # ama seyir hatası var
    S["gc"].set_editor_property("high_gate_altitude_m", 500.0)
    loc = craft.get_actor_location(); rot = craft.get_actor_rotation()
    craft.set_actor_location_and_rotation(unreal.Vector(loc.x, loc.y, loc.z + 70000.0), unreal.Rotator(roll=0, pitch=0, yaw=rot.yaw), False, True)
    craft.root_component.set_physics_linear_velocity(unreal.Vector(0, 0, -2000.0))
    craft.root_component.set_physics_angular_velocity_in_degrees(unreal.Vector(0, 0, 0))
    log("KURULUM: +700 m, VS -20, %d şalter (MainBusB %s)" % (len(S["sw"]), "var" if "MainBusB" in S["sw"] else "yok"))

def status(t):
    gc, T, fl = S["gc"], S["tel"].get_telemetry(), S["fl"]
    d = gc.get_display()
    flags = [n for n, v in (("ALT", d.alt_flag), ("RESTART", d.restart), ("PROG", d.program_alarm), ("KEYREL", d.key_release),
                            ("OPRERR", d.operator_error), ("LRINH", d.radar_inhibited)) if v]
    warns = sorted(str(x) for x in S["cw"].get_active_warnings())
    gim = fl.get_gimbal_trim_deg()
    return ("[%5.1f] P%02d gerçek %6.1f AGC %6.1f radar %6.1f%s ΔH %+6.1f VS %6.2f gaz %.2f itki %.2f pitch %+5.1f roll %+5.1f | boz %.2f°/s² çalk %.1f cm gimbal %+.2f/%+.2f | DSKY V%s N%s %s %s %s [%s] | %s%s"
            % (t, gc.get_program(), T.true_altitude, gc.get_agc_altitude(), T.radar_altitude, "" if T.radar_lock else "(kilit yok)",
               gc.get_delta_h(), T.vertical_speed, S["craft"].get_throttle_lever(), fl.get_thrust_scale(), T.pitch_deg, T.roll_deg,
               fl.get_disturbance_accel_deg(), fl.get_slosh_amplitude_cm(), gim.x, gim.y, d.verb, d.noun, d.r1, d.r2, d.r3,
               ",".join(flags), ",".join(warns) or "-", " | MASTER ALARM" if S["cw"].is_master_alarm_active() else ""))

def pilot(t, vs, alt, prog):
    gc = S["gc"]
    if gc.is_engine_stop_latched() or gc.has_throttle_authority():
        return
    if t < S["step_until"]:
        S["craft"].set_throttle_lever(1.0); return
    target = -20.0 if prog == 63 else (-12.0 if alt > 140.0 else -5.5)
    err = target - vs
    S["lev"] = min(1.0, max(0.0, S["lev"] + 0.06 * err * S["dt"]))
    S["craft"].set_throttle_lever(min(1.0, max(0.0, S["lev"] + 0.06 * err)))

def tick(dt):
    try:
        w = world()
        if w is None:
            log("Play kapandı."); stop(); return
        if S["phase"] == "setup":
            setup(); S["phase"] = "arm"; return
        if S["phase"] == "arm":
            S["craft"].reset_landing_state(); S["gc"].set_program(63)
            S["phase"] = "run"; S["t0"] = unreal.GameplayStatics.get_time_seconds(w)
            press_seq(["VERB", "2", "1", "NOUN", "6", "9", "ENTR", "MINUS", "0", "0", "0", "2", "5", "ENTR"])  # P66 hedef -2.5 m/s
            log("P63 başladı; V21 N69 -00025 (P66 hedef alçalma -2.5 m/s)"); return
        t = unreal.GameplayStatics.get_time_seconds(w) - S["t0"]
        S["dt"] = max(0.0, min(0.1, t - S.get("tp", t))); S["tp"] = t
        gc, T, fl, fd = S["gc"], S["tel"].get_telemetry(), S["fl"], S["fd"]
        prog = gc.get_program(); alt = T.true_altitude; vs = T.vertical_speed
        S["maxdist"] = max(S["maxdist"], fl.get_disturbance_accel_deg()); S["maxslosh"] = max(S["maxslosh"], fl.get_slosh_amplitude_cm())
        pilot(t, vs, alt, prog)

        # DSKY tuş kuyruğu
        if S["keys"] and t >= S["key_t"]:
            press(S["keys"].pop(0)); S["key_t"] = t + 0.12

        # ---- senaryo ----
        if alt < 690 and once("plan"):
            log("Arıza planı (Training -> boş olmalı): " + S["fd"].describe_plan())
        if alt < 680 and once("adim"):
            log("== Sert gaz adımı: 2 sn tam gaz (çalkantı ve bozucu tork ölçümü)")
            S["step_until"] = t + 2.0; S["mx0"] = (S["maxdist"], S["maxslosh"])
        if alt < 620 and once("bias"):
            log("== ARIZA: radar irtifa kayması +%25"); fd.trigger_failure(F.RADAR_BIAS, 0.25, 0.0, "test")
        if "bias" in S["ev"] and gc.get_display().alt_flag and once("n66"):
            log("== ALT lambası yandı -> pilot V16 N66 ENTR, hızlı odak DSKY'ye")
            press_seq(["VERB", "1", "6", "NOUN", "6", "6", "ENTR"]); S["n66_t"] = t
            S["pawn"].set_quick_focus_held(True)
        if "n66" in S["ev"] and t > S["n66_t"] + 2.5 and once("shot_alt"):
            shot("DSKY_ALT_N66")
        if "n66" in S["ev"] and t > S["n66_t"] + 3.5 and once("v22"):
            dh = int(round(gc.get_delta_h()))
            digits = "%05d" % abs(dh)
            log("== ΔH %+d m okundu -> V22 N66 ENTR %s%s ENTR (radar ofset düzeltmesi)" % (dh, "-" if dh > 0 else "+", digits))
            press_seq(["VERB", "2", "2", "NOUN", "6", "6", "ENTR", "MINUS" if dh > 0 else "PLUS"] + list(digits) + ["ENTR"])
            S["v22_t"] = t
        if "v22" in S["ev"] and t > S["v22_t"] + 4.0 and once("v22_shot"):
            shot("DSKY_N66_duzeltildi"); S["pawn"].set_quick_focus_held(False)
        if prog == 64 and alt < 450 and once("thrust"):
            log("== ARIZA: kısmi itki kaybı -> %75"); fd.trigger_failure(F.PARTIAL_THRUST_LOSS, 0.75, -1.0, "test")
        if prog == 64 and alt < 300 and once("1202"):
            log("== ARIZA: 1202"); fd.trigger_failure(F.PROGRAM_ALARM1202, -1.0, -1.0, "test"); S["t1202"] = t
        if "1202" in S["ev"] and t > S["t1202"] + 2.0 and once("rset"):
            log("== Pilot RSET"); press_seq(["RSET"])
        if prog == 64 and alt < 220 and once("busb"):
            log("== ARIZA: Bara B sigortası"); fd.trigger_failure(F.BUS_B_TRIP, -1.0, -1.0, "test"); S["tb"] = t
        if "busb" in S["ev"] and t > S["tb"] + 1.5 and once("busb_off"):
            log("== Pilot: Bara B şalteri KAPALI"); bus_switch(0)
        if "busb" in S["ev"] and t > S["tb"] + 2.3 and once("busb_on"):
            log("== Pilot: Bara B şalteri AÇIK (sigorta sıfırlandı)"); bus_switch(1)
        if prog == 66 and alt < 40 and once("p66shot"):
            shot("P66_arizali_son_inis")

        # ---- kayıt ----
        st = status(t)
        key = (prog, st.split("|")[-1], gc.get_display().alt_flag, gc.get_display().program_alarm)
        if key != S["prev"] or t - S["last"] >= 2.0:
            S["prev"] = key; S["last"] = t; log(st)
        if t - S.get("ab_t", -1) >= 0.25 and S["step_until"] > 0 and t < S["step_until"] + 6:
            S["ab_t"] = t
            av = S["craft"].root_component.get_physics_angular_velocity_in_degrees()
            S["maxrate"] = max(S["maxrate"], abs(av.x) + abs(av.y))
            S["lines"].append("        [salınım] t %.2f açısal hız %.2f/%.2f°/s boz %.2f°/s² çalk %.1f cm" % (t, av.x, av.y, fl.get_disturbance_accel_deg(), fl.get_slosh_amplitude_cm()))

        if prog == 68:
            if once("land"):
                S["land_t"] = t
                log("İNİŞ. Arıza günlüğü: " + "; ".join("%s(%s) P%d %.0fm t%.0f" % (str(e.type).split(".")[-1], e.cause, e.program, e.altitude, e.time) for e in fd.get_event_log()))
                log("En büyük bozucu ivme %.2f°/s², en büyük çalkantı %.1f cm, adım sırasında en büyük açısal hız %.2f°/s" % (S["maxdist"], S["maxslosh"], S["maxrate"]))
            if t > S["land_t"] + 3.0 and once("p68shot"):
                shot("P68")
            if t > S["land_t"] + 5.0:
                log(status(t)); log("BITTI"); stop(); return
        if t > 200:
            log(status(t)); log("ZAMAN AŞIMI"); stop(); return
    except Exception:
        log(traceback.format_exc()); stop()

def stop():
    h = getattr(unreal, "_a9_ariza_h", None)
    if h is not None:
        unreal.unregister_slate_post_tick_callback(h); unreal._a9_ariza_h = None
    try:
        S["pawn"].set_quick_focus_held(False)
    except Exception:
        pass
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(S["lines"]) + "\n")

old = getattr(unreal, "_a9_ariza_h", None)
if old is not None:
    unreal.unregister_slate_post_tick_callback(old)
unreal._a9_ariza_h = unreal.register_slate_post_tick_callback(tick)
