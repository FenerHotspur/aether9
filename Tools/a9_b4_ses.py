# BATCH 4 ses/atmosfer PIE testi: hikaye kapali, arac 15 m'de asili; motor/gumbur/kabin/dis akustik
# degerleri, salter/role/DSKY bip sayaclari ve ortalama FPS. Cikti: Saved/A9_B4_Ses.json
import unreal, os, json, time
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_B4_Ses.json")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
out = {"hata": [], "olcum": {}}; st = {"f": 0, "t0": None, "faz": "bekle", "dts": [], "thr": 0.3}; G = {}
ADLAR = ["motor_ses", "gumbur", "rcs", "kabin_ses", "motor_kesim_hz", "kabin_kesim_hz", "itki", "dis"]
def dump(): json.dump(out, open(LOG, "w"), indent=1, default=str)
def cmd(c): unreal.SystemLibrary.execute_console_command(G["gw"], c, G["pc"])
def sub():
    if "sub" not in G:
        gwp = G["gw"].get_path_name()
        for o in unreal.ObjectIterator(unreal.A9StoryLoopSubsystem):
            out.setdefault("alt_yollar", []).append(o.get_path_name())
            if o.get_path_name().startswith(gwp): G["sub"] = o; break
    return G["sub"]
def kayit(ad):
    v = list(sub().get_audio_debug()); t = G["tel"].get_telemetry()
    out["olcum"][ad] = dict(zip(ADLAR, [round(x, 3) for x in v]), irtifa=round(t.true_altitude, 1), vz=round(t.vertical_speed, 2), gaz=round(st["thr"], 3))
def hover(dt, hedef=15.0):
    t = G["tel"].get_telemetry(); vzt = max(-3.0, min(3.0, (hedef - t.true_altitude) * 0.6))
    st["thr"] = max(0.0, min(1.0, st["thr"] + 0.25 * (vzt - t.vertical_speed) * dt)); G["fl"].set_main_throttle(st["thr"])
def tick(dt):
    st["f"] += 1
    try:
        if st["faz"] == "bekle":
            gw = unreal.EditorLevelLibrary.get_game_world()
            if not gw:
                if st["f"] > 3000: out["hata"].append("PIE baslamadi"); fin()
                return
            if st["t0"] is None: st["t0"] = time.time()
            if time.time() - st["t0"] < 6.0: return
            GS = unreal.GameplayStatics; G["gw"] = gw; G["pc"] = GS.get_player_controller(gw, 0)
            G["S"] = [a for a in GS.get_all_actors_of_class(gw, unreal.Actor) if a.get_actor_label() == "Aether9_Test"][0]
            G["fl"] = G["S"].get_component_by_class(unreal.SpacecraftFlightComponent); G["tel"] = G["S"].get_component_by_class(unreal.SpacecraftTelemetryComponent)
            cmd("a9.Hikaye 0"); cmd("a9.Inis 40 -3")
            sw = list(GS.get_all_actors_of_class(gw, unreal.BaseCockpitSwitch)); G["sw"] = sw
            def has(a, p):
                try: return a.get_editor_property(p) is not None
                except Exception: return False
            out["salter"] = {"toplam": len(sw), "actuate": sum(has(a, "actuate_sound") for a in sw), "role": sum(has(a, "relay_sound") for a in sw),
                             "dsky_bip": [str(a.get_switch_id()) for a in sw if has(a, "confirm_beep_sound")]}
            sub().set_external_override(0)
            st["faz"] = "uc"; st["t1"] = time.time(); return
        t = time.time() - st["t1"]
        if 2.0 < t < 22.0: st["dts"].append(dt)
        if st["faz"] == "uc":
            if 13.0 <= t < 15.0: G["fl"].set_main_throttle(0.85); st["thr"] = 0.85
            else: hover(dt)
            if t >= 10.0 and "kokpit_asili" not in out["olcum"]: kayit("kokpit_asili"); sub().set_external_override(1)
            if t >= 12.5 and "dis_asili" not in out["olcum"]: kayit("dis_asili"); sub().set_external_override(0)
            if t >= 14.8 and "kokpit_yuksek_gaz" not in out["olcum"]: kayit("kokpit_yuksek_gaz")
            if t >= 17.0: st["faz"] = "salter"; st["s0"] = time.time()
            return
        if st["faz"] == "salter":
            hover(dt); s = time.time() - st["s0"]; B = unreal.BaseCockpitSwitch
            if "s_basla" not in st:
                st["s_basla"] = 1; B.reset_debug_sound_counts()
                tog = [a for a in G["sw"] if a.get_editor_property("switch_type").name == "TOGGLE_SWITCH" and not a.is_locked()
                       and not str(a.get_switch_id()).upper().startswith(("MAIN", "BUS", "ABORT", "STAGE", "DESC", "ENG"))][:4]
                dsk = [a for a in G["sw"] if str(a.get_switch_id()).upper().replace(" ", "") in ("DSKY_ENTR", "DSKY_ENTER")][:1]
                G["tog"] = tog; G["dsk"] = dsk; out["test_salter"] = [str(a.get_switch_id()) for a in tog + dsk]
                for a in tog: a.set_position(1 - a.get_position(), True, True)
                for a in dsk: a.set_position(1, True, True)
            elif s > 0.6 and "s_geri" not in st:
                st["s_geri"] = 1
                for a in G["tog"]: a.set_position(1 - a.get_position(), True, True)
                for a in G["dsk"]: a.set_position(0, True, True)
            elif s > 1.6:
                c = unreal.BaseCockpitSwitch.get_debug_sound_counts(); out["ses_sayac"] = {"salter": c.x, "role": c.y, "dsky_bip": c.z}
                d = st["dts"]; out["fps_ort"] = round(len(d) / max(sum(d), 1e-6), 1); out["fps_dusuk_1"] = round(1.0 / sorted(d)[int(len(d) * 0.99)], 1) if d else 0
                fin()
    except Exception:
        import traceback; out["hata"].append(traceback.format_exc()); fin()
def fin():
    unreal.SystemLibrary.execute_console_command(None, "a9.Menu 1")
    dump()
    try: unreal.unregister_slate_post_tick_callback(st["h"])
    except Exception: pass
    try: les.editor_request_end_play()
    except Exception: pass
    unreal.log("A9_B4_SES_BITTI")
unreal.SystemLibrary.execute_console_command(None, "a9.Menu 0")   # BATCH 6: ana menu bu testte kapali
les.editor_request_begin_play()
st["h"] = unreal.register_slate_post_tick_callback(tick)
dump()
