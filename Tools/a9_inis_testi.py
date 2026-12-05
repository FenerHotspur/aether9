# Aether-9 iniş testi: Play'de P63 -> P64 -> P66 -> temas -> P68.
# Aracı ~700 m'ye, -20 m/s alçalmaya ışınlar; P63/P64'te "pilot" gaz kolunu düşey hız hedefiyle
# sürer, P66'da güdüm bilgisayarı gazı devralır. DSKY tuşlarına gerçek şalter yolundan basar:
#   V25 N69  - 00025 ENTR  + 00060 ENTR  - 00050 ENTR   (hedef -2.5 m/s, P66 kapısı 60 m, sınır -5 m/s)
# P64'te ekranı program ister -> KEY REL lambası -> KEY REL'e basılır.
# Çıktı: InisTestLog.txt + HighResShot ekran görüntüleri.
import os, traceback, unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "InisTestLog.txt")
S = {"phase": "setup", "t0": None, "lines": [], "keys": [], "last_log": -1.0, "prev": None, "shots": set(),
     "land_t": None, "keyrel_done": False, "entry_done": False, "maxsink": 0.0}
unreal._a9_inis = S

def log(m):
    S["lines"].append(m); unreal.log("[A9 INIS] " + m)

def flush():
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(S["lines"]) + "\n")

def world(): return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()

def g(o, *names):
    for n in names:
        try:
            return o.get_editor_property(n)
        except Exception:
            pass
    return None

def press(name):
    sw = S["switches"].get("DSKY_" + name)
    if sw:
        sw.set_position(1, True, True); sw.set_position(0, True, False)
    else:
        gc = S["gc"]; K = unreal.DSKYKey
        m = {"VERB": K.VERB, "NOUN": K.NOUN, "ENTR": K.ENTER, "PLUS": K.PLUS, "MINUS": K.MINUS, "KEYREL": K.KEY_RELEASE}
        if name.isdigit(): gc.press_key(K.DIGIT, int(name))
        else: gc.press_key(m[name], 0)
        log("   (şalter yok, PressKey: %s)" % name)

def shot(tag):
    if tag in S["shots"]:
        return
    S["shots"].add(tag)
    unreal.SystemLibrary.execute_console_command(world(), "HighResShot 2")
    log(">> EKRAN GÖRÜNTÜSÜ: %s" % tag)

def disp():
    d = S["gc"].get_display()
    kr = g(d, "key_release", "b_key_release")
    return "PROG %s V%s N%s R1 %s R2 %s R3 %s%s" % (d.prog, d.verb, d.noun, d.r1, d.r2, d.r3, "  [KEY REL]" if kr else ""), kr

def setup():
    w = world()
    craft = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9.SpacecraftActor"))[0]
    S["craft"] = craft; S["gc"] = craft.get_guidance_computer(); S["tel"] = craft.get_telemetry_component()
    S["sys"] = craft.get_systems_component(); S["cw"] = craft.get_caution_warning_component(); S["fl"] = craft.get_flight_component()
    S["switches"] = {str(a.get_switch_id()): a for a in unreal.GameplayStatics.get_all_actors_of_class(
        w, unreal.load_class(None, "/Script/Aether9.CockpitDSKYKey"))}
    S["gc"].set_editor_property("high_gate_altitude_m", 500.0)
    loc = craft.get_actor_location(); rot = craft.get_actor_rotation()
    craft.set_actor_location_and_rotation(unreal.Vector(loc.x, loc.y, loc.z + 70000.0), unreal.Rotator(roll=0, pitch=0, yaw=rot.yaw), False, True)
    root = craft.root_component
    root.set_physics_linear_velocity(unreal.Vector(0, 0, -2000.0))
    root.set_physics_angular_velocity_in_degrees(unreal.Vector(0, 0, 0))
    st = S["sys"].get_state()
    reserve = max(5.0, st.fuel_seconds_remaining - 30.0)
    S["sys"].set_editor_property("low_fuel_reserve_seconds", reserve)
    log("KURULUM: araç +700 m'ye ışınlandı, VS -20 m/s, P63. Yakıt %.0f kg (%.0f sn), LOW FUEL eşiği %.0f sn'ye çekildi. %d DSKY şalteri."
        % (st.main_fuel_kg, st.fuel_seconds_remaining, reserve, len(S["switches"])))
    S["keys"] = ["VERB", "2", "5", "NOUN", "6", "9", "ENTR",
                 "MINUS", "0", "0", "0", "2", "5", "ENTR",
                 "PLUS", "0", "0", "0", "6", "0", "ENTR",
                 "MINUS", "0", "0", "0", "5", "0", "ENTR"]
    S["key_delay"] = 2.0

def pilot(t, vs, alt, prog):
    craft, gc, fl = S["craft"], S["gc"], S["fl"]
    if gc.is_engine_stop_latched() or gc.has_throttle_authority():
        return
    target = -20.0 if prog == 63 else (-12.0 if alt > 140.0 else -5.5)
    err = target - vs
    S["lev"] = min(1.0, max(0.0, S.get("lev", 0.3) + 0.06 * err * S["dt"]))   # PI pilot
    craft.set_throttle_lever(min(1.0, max(0.0, S["lev"] + 0.06 * err)))

def tick(dt):
    try:
        w = world()
        if w is None:
            log("Play kapandı, test durdu."); stop(); return
        if S["phase"] == "setup":
            setup(); S["phase"] = "arm"; return
        if S["phase"] == "arm":
            # Işınlandıktan bir kare sonra: araç havada, iniş durumu temiz başlar.
            S["craft"].reset_landing_state(); S["gc"].set_program(63)
            S["phase"] = "run"; S["t0"] = unreal.GameplayStatics.get_time_seconds(w); return
        t = unreal.GameplayStatics.get_time_seconds(w) - S["t0"]
        T = S["tel"].get_telemetry()
        vs, alt = T.vertical_speed, T.radar_altitude
        gc, cw = S["gc"], S["cw"]
        prog = gc.get_program()
        S["maxsink"] = min(S["maxsink"], vs)
        S["dt"] = max(0.0, min(0.1, t - S.get("tprev", t))); S["tprev"] = t
        pilot(t, vs, alt, prog)

        # Tuş girişi: P63'te, 1 sn sonra, 0.12 sn arayla
        if S["keys"] and t > 1.0 and t >= S["key_delay"]:
            k = S["keys"].pop(0); press(k); S["key_delay"] = t + 0.12
            if not S["keys"]:
                d, _ = disp(); log("[%5.1f] V25 N69 girişi bitti -> %s" % (t, d)); S["entry_done"] = True

        d, kr = disp()
        warns = sorted(str(x) for x in cw.get_active_warnings())
        ma = cw.is_master_alarm_active()
        state = (prog, tuple(warns), ma, bool(kr), gc.is_engine_stop_latched(), S["craft"].has_landed(), gc.has_throttle_authority())
        if state != S["prev"]:
            log("[%5.1f] OLAY  alt %6.1f m  VS %6.2f  gaz %.2f | %s | uyarılar: %s | MASTER ALARM %s | motor kesik %s | yerde %s | otomatik gaz %s"
                % (t, alt, vs, S["craft"].get_throttle_lever(), d, ",".join(warns) or "-", "YANIK" if ma else "sönük",
                   state[4], state[5], state[6]))
            S["prev"] = state
        if t - S["last_log"] >= 2.0:
            S["last_log"] = t
            log("[%5.1f]       alt %6.1f m  VS %6.2f  gaz %.2f  %s" % (t, alt, vs, S["craft"].get_throttle_lever(), d))

        if kr and not S["keyrel_done"] and t > S.get("kr_seen", 1e9) + 2.5:
            press("KEYREL"); S["keyrel_done"] = True
            log("[%5.1f] KEY REL'e basıldı" % t)
        if kr and "kr_seen" not in S:
            S["kr_seen"] = t
        if prog == 64 and "SINK_RATE" in warns and ma and kr:
            shot("P64_sink_keyrel")
        if prog == 66 and alt < 30:
            shot("P66_son_inis")
        if prog == 68:
            if S["land_t"] is None:
                S["land_t"] = t
                log("[%5.1f] İNİŞ: en yüksek alçalma hızı %.2f m/s" % (t, S["maxsink"]))
            if t > S["land_t"] + 3.0:
                shot("P68_ozet")
            if t > S["land_t"] + 5.0:
                log("[%5.1f] SON: %s | motor kesik %s | gaz %.2f | uyarılar %s" % (t, d, gc.is_engine_stop_latched(),
                    S["craft"].get_throttle_lever(), ",".join(warns)))
                log("BITTI"); stop(); return
        if t > 150:
            log("ZAMAN AŞIMI"); stop(); return
    except Exception:
        log(traceback.format_exc()); stop()

def stop():
    h = getattr(unreal, "_a9_inis_h", None)
    if h is not None:
        unreal.unregister_slate_post_tick_callback(h); unreal._a9_inis_h = None
    flush()

old = getattr(unreal, "_a9_inis_h", None)
if old is not None:
    unreal.unregister_slate_post_tick_callback(old)
unreal._a9_inis_h = unreal.register_slate_post_tick_callback(tick)
