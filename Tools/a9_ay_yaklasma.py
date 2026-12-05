# Aether-9: Ay yüzeyine yaklaşma testi.
#  Editörde (Play kapalı) çalışırsa: ışık önceliğini düzeltir (güneş = ileri gölgeleme ana ışığı) ve kaydeder.
#  Play'de çalışırsa: Training zorluğu, a9.Inis 160 -6; pilot gözü pencereye (-24°) sabitlenir,
#  P63/P64'te PI pilot, P66'da güdüm bilgisayarı indirir. 120 / 30 / 10 m ve temas sonrası ekran görüntüsü.
#  Her saniye: gerçek irtifa, radar irtifası, VS, toz yoğunluğu, toz örnek sayısı, kare süresi.
# Çıktı: AyYaklasmaLog.txt
import os, traceback, unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
BASLA, BASLA_VS = int(os.environ.get("A9_BASLA", "160")), int(os.environ.get("A9_VS", "-6"))
if os.path.exists(os.path.join(PROJ, "Tools", "a9_ay_alcak.flag")): BASLA, BASLA_VS = 42, -3
LOG = os.path.join(PROJ, "AyYaklasmaLog.txt" if BASLA > 100 else "AyYaklasmaLog2.txt")
S = {"phase": "setup", "lines": [], "shots": set(), "last": -1.0, "land_t": None, "dts": [], "minr": 1e9, "maxr": -1e9}

def log(m):
    S["lines"].append(m); unreal.log("[A9 AY] " + m)
def flush():
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(S["lines"]) + "\n")
def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
def cmd(c):
    unreal.SystemLibrary.execute_console_command(world(), c)
def shot(tag):
    if tag in S["shots"]: return
    S["shots"].add(tag); cmd("HighResShot 2"); log(">> EKRAN GÖRÜNTÜSÜ: " + tag)

def editor_fix():
    ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if isinstance(a, unreal.DirectionalLight):
            lc = a.light_component
            pri = 1 if lab == "Gunes" else 0
            for k, v in (("forward_shading_priority", pri), ("atmosphere_sun_light", lab == "Gunes")):
                try: lc.set_editor_property(k, v)
                except Exception: log("uyarı: %s.%s" % (lab, k))
            log("%s: ileri gölgeleme önceliği %d" % (lab, pri))
    log("seviye kaydı: %s" % unreal.EditorLevelLibrary.save_current_level())
    log("BITTI"); flush()

def setup():
    w = world()
    craft = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9.SpacecraftActor"))[0]
    S["craft"] = craft; S["gc"] = craft.get_guidance_computer(); S["tel"] = craft.get_telemetry_component()
    dc = unreal.load_class(None, "/Script/Aether9.RegolithDustComponent")
    S["dust"] = (craft.get_components_by_class(dc) or [None])[0]
    S["ism"] = (craft.get_components_by_class(unreal.InstancedStaticMeshComponent) or [None])[0]
    p = unreal.GameplayStatics.get_player_pawn(w, 0)
    p.set_editor_property("min_head_pitch", -8.0); p.set_editor_property("max_head_pitch", -8.0)
    cmd("a9.Zorluk 0"); cmd("a9.Inis %d %d" % (BASLA, BASLA_VS))
    log("KURULUM: Training, a9.Inis %d %d," % (BASLA, BASLA_VS) + " bakış -8°. Toz bileşeni: %s, ISM: %s" % (bool(S["dust"]), bool(S["ism"])))

def pilot(vs, alt, prog):
    craft, gc = S["craft"], S["gc"]
    if gc.is_engine_stop_latched() or gc.has_throttle_authority(): return
    target = -6.0 if alt > 60 else (-3.0 if alt > 15 else -1.6)
    err = target - vs
    S["lev"] = min(1.0, max(0.0, S.get("lev", 0.45) + 0.08 * err * S["dt"]))
    craft.set_throttle_lever(min(1.0, max(0.0, S["lev"] + 0.08 * err)))

def tick(dt):
    try:
        w = world()
        if w is None:
            log("Play kapandı."); stop(); return
        if S["phase"] == "setup":
            setup(); S["phase"] = "wait"; S["t0"] = unreal.GameplayStatics.get_time_seconds(w); return
        t = unreal.GameplayStatics.get_time_seconds(w) - S["t0"]
        if S["phase"] == "wait":
            if t < 0.5: return
            S["phase"] = "run"
        T = S["tel"].get_telemetry()
        alt, ralt, vs = T.true_altitude, T.radar_altitude, T.vertical_speed
        prog = S["gc"].get_program()
        S["dt"] = max(0.0, min(0.1, t - S.get("tp", t))); S["tp"] = t
        S["dts"].append(unreal.GameplayStatics.get_world_delta_seconds(w))
        pilot(vs, alt, prog)
        if alt > 3: S["minr"] = min(S["minr"], ralt - alt); S["maxr"] = max(S["maxr"], ralt - alt)
        inten = S["dust"].get_intensity() if S["dust"] else -1
        n = S["ism"].get_instance_count() if S["ism"] else -1
        if alt < 6 and t - S.get("rlog", -9) >= 0.5:
            S["rlog"] = t; r = S["craft"].get_actor_rotation(); l = S["craft"].get_actor_location()
            log("[%5.1f] YAKLAŞMA konum (%.0f, %.0f, %.0f) cm  pitch %.1f° roll %.1f°" % (t, l.x, l.y, l.z, r.pitch, r.roll))
        if t - S["last"] >= 1.0:
            S["last"] = t
            d = sorted(S["dts"])[len(S["dts"]) // 2] if S["dts"] else 0; S["dts"] = []
            log("[%5.1f] P%02d gerçek %6.1f m radar %6.1f m VS %6.2f gaz %.2f | toz %.2f örnek %4d | kare %.1f ms (~%.0f fps)"
                % (t, prog, alt, ralt, vs, S["craft"].get_throttle_lever(), inten, n, d * 1000, 1.0 / d if d else 0))
        if alt < 125 and alt > 100: shot("yaklasma_120m")
        if alt < 32 and alt > 20: shot("toz_baslangic_30m")
        if alt < 10 and alt > 5:
            if "yogun_toz_8m" not in S["shots"]:
                for c in S["craft"].get_components_by_class(unreal.StaticMeshComponent):
                    if "DustSheet" in c.get_name():
                        mi = c.get_material(0)
                        try: pv = mi.k2_get_scalar_parameter_value("Intensity")
                        except Exception: pv = "?"
                        log("PERDE %s görünür %s konum %s ölçek %s mat %s Intensity %s" % (c.get_name(), c.is_visible(),
                            c.get_world_location(), c.get_world_scale(), mi.get_name() if mi else None, pv))
            shot("yogun_toz_8m")
        if S["craft"].has_landed():
            if S["land_t"] is None:
                S["land_t"] = t; log("[%5.1f] TEMAS: VS %.2f, P%02d" % (t, vs, prog))
            if t > S["land_t"] + 1.5: shot("temas_sonrasi")
            if t - S.get("rlog", -9) >= 0.5:
                S["rlog"] = t; r = S["craft"].get_actor_rotation(); l = S["craft"].get_actor_location()
                log("[%5.1f] DURUŞ konum (%.0f, %.0f, %.0f) cm  pitch %.1f° roll %.1f° yaw %.1f°" % (t, l.x, l.y, l.z, r.pitch, r.roll, r.yaw))
            if t > S["land_t"] + 8.0:
                log("radar - gerçek irtifa farkı (arazi üstünde): %.1f .. %.1f m" % (S["minr"], S["maxr"]))
                log("BITTI"); stop(); return
        if t > 220: log("ZAMAN AŞIMI"); stop(); return
    except Exception:
        log(traceback.format_exc()); stop()

def stop():
    h = getattr(unreal, "_a9_ay_h", None)
    if h is not None:
        unreal.unregister_slate_post_tick_callback(h); unreal._a9_ay_h = None
    flush()

if world() is None:
    editor_fix()
else:
    old = getattr(unreal, "_a9_ay_h", None)
    if old is not None: unreal.unregister_slate_post_tick_callback(old)
    unreal._a9_ay_h = unreal.register_slate_post_tick_callback(tick)
