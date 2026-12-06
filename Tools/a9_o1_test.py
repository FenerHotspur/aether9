# O1 (Yorunge yaklasmasi) PIE dogrulamasi: yorunge -> fren -> yuzeye gecis -> inis bolgesi -> temas. Yalniz PIE, paket YOK.
#  1) NEW GAME: P62, Ay kuresi var, yuzey gizli, DSKY V16 N60 (yatay hiz / dusey hiz / irtifa)
#  2) bakis (sag cubuk) + arac yaw (X): Ay etrafinda gezinme; motor kapaliyken irtifa sabit
#  3) RT ile fren: yatay hiz duser, irtifa yumusak iner, Ay buyur, yakit erir (her 8 sn ornek)
#  4) gecis: kure kalkar, yuzey gelir, P63; gecis penceresindeki en uzun kare (akis sicramasi olcusu)
#  5) alcalma (betik gaz kolunu surer), 1202 + geri donus, RSET, P64/P66, V16 N67 (inis bolgesi), temas
# Girdi a9.Pad ile Slate yolundan. Cikti: Saved/A9_O1_Test.json, Ekran_Goruntuleri/A9O1_*.png
import unreal, os, json, time, traceback
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Saved", "A9_O1_Test.json")
SHOT = os.path.join(PROJ, "Ekran_Goruntuleri").replace("\\", "/")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
out = {"hata": [], "adim": [], "fren": [], "alcalma": [], "kare": {}}
st = {"t0": time.time(), "hazir": None, "bitti": False, "faz": "menu", "ft": time.time(), "dt": [], "i": 0, "son": 0.0, "I": 0.0, "kol": 0.3}
G = {}

def dump(): json.dump(out, open(LOG, "w"), indent=1, default=str)
def cmd(c): unreal.SystemLibrary.execute_console_command(G["gw"], c, G["pc"])
def pad(k, v=1.0, s=0.15): cmd("a9.Pad %s %s %s" % (k, v, s))
def shot(ad): cmd('HighResShot 1280x720 filename="%s/A9O1_%s.png"' % (SHOT, ad))
def find(cls):
    gp = G["gw"].get_path_name()
    for o in unreal.ObjectIterator(cls):
        if o.get_path_name().startswith(gp): return o
def faz(n): st["faz"] = n; st["ft"] = time.time(); st["i"] = 0; st["son"] = 0.0
def ft(): return time.time() - st["ft"]
def fps(n=300):
    d = st["dt"][-n:]
    return round(len(d) / sum(d), 1) if d and sum(d) > 0 else None

def dbg():
    try: return [round(x, 3) for x in G["story"].get_orbit_debug()]
    except Exception: return []

def snap(ad, ek=None):
    r = {"ad": ad, "t": round(time.time() - st["t0"], 1), "fps": fps()}
    try:
        craft = G["craft"]; d = craft.get_guidance_computer().get_display(); T = craft.get_telemetry_component().get_telemetry()
        fl = craft.get_flight_component(); D = dbg()
        pcm = unreal.GameplayStatics.get_player_camera_manager(G["gw"], 0); rot = pcm.get_camera_rotation()
        ay = unreal.GameplayStatics.get_all_actors_with_tag(G["gw"], "A9_Ay_Yorunge")
        r.update({
            "asama": str(G["story"].get_phase()), "yorunge_aktif": G["story"].is_orbit_active(),
            "yorunge": {"irtifa_m": D[0], "yatay_ms": D[1], "dusey_ms": D[2], "ilerleme": D[3], "ay_acisal_yaricap_derece": D[4],
                        "gizli_yuzey_aktoru": D[5], "yakit_kg": D[6], "inis_bolgesi": D[7], "egim_derece": D[8], "ay_kuresi": D[10], "lz_ses_sayaci": D[11]} if len(D) > 11 else D,
            "telemetri": {"gercek_irtifa": round(T.true_altitude, 1), "radar": round(T.radar_altitude, 1), "radar_kilit": T.radar_lock,
                          "dusey": round(T.vertical_speed, 2), "yatay": round(T.horizontal_speed, 2), "egiklik": round(T.tilt_deg, 1)},
            "arac_konum_z_m": round(craft.get_actor_location().z / 100.0, 1), "arac_yaw": round(craft.get_actor_rotation().yaw, 1),
            "kamera_yaw_pitch": [round(rot.yaw, 1), round(rot.pitch, 1)],
            "gaz_kolu": round(craft.get_throttle_lever(), 3), "gercek_gaz": round(fl.get_actual_throttle(), 3),
            "dsky": {"prog": d.prog, "verb": d.verb, "noun": d.noun, "r1": d.r1, "r2": d.r2, "r3": d.r3},
            "ay_kuresi_aktor": len(ay), "ay_konum_m": [round(c / 100.0) for c in (ay[0].get_actor_location().x, ay[0].get_actor_location().y, ay[0].get_actor_location().z)] if ay else None,
            "landed": craft.has_landed(),
        })
        if ek: r.update(ek)
    except Exception:
        r["hata"] = traceback.format_exc()
    out["adim"].append(r); dump(); return r

def tani():
    try:
        gw = G["gw"]; r = {"isiklar": [], "dbg": dbg()}
        for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.DirectionalLight):
            lc = a.get_component_by_class(unreal.DirectionalLightComponent); f = a.get_actor_forward_vector()
            r["isiklar"].append({"ad": a.get_actor_label(), "lux": round(lc.intensity, 3), "gorunur": lc.is_visible(), "ileri": [round(f.x, 2), round(f.y, 2), round(f.z, 2)], "hareket": str(lc.mobility)})
        ay = unreal.GameplayStatics.get_all_actors_with_tag(gw, "A9_Ay_Yorunge")
        if ay:
            c = ay[0].static_mesh_component; m = c.get_material(0); o, e = ay[0].get_actor_bounds(False)
            r["ay"] = {"malzeme": m.get_path_name() if m else None, "mesh": c.static_mesh.get_path_name(), "olcek": ay[0].get_actor_scale3d().x, "sinir_yaricap_m": round(e.x / 100.0),
                       "gizli": ay[0].is_hidden_ed() if hasattr(ay[0], "is_hidden_ed") else None, "gorunur": c.is_visible()}
            try: r["ay"]["Brightness"] = m.get_scalar_parameter_value("Brightness"); r["ay"]["Ambient"] = m.get_scalar_parameter_value("Ambient"); v = m.get_vector_parameter_value("SunDir"); r["ay"]["SunDir"] = [round(v.r, 2), round(v.g, 2), round(v.b, 2)]
            except Exception: r["ay"]["param_hata"] = traceback.format_exc()[-300:]
        s = G["craft"].get_systems_component().get_state()
        r["rcs"] = {"yetki": getattr(s, "rcs_authority", "?"), "salterler": {k: v.get_position() for k, v in G["sw"].items() if "RCS" in k.upper()}}
        out["tani"] = r; dump()
    except Exception:
        out["hata"].append(traceback.format_exc())

def duzle():
    # Bakis/donus denemesinden kalan egikligi sifirla: fren ve inis dik eksende yapilsin (test pilotu yatay kayma uretmesin).
    try:
        c = G["craft"]; r = c.get_actor_rotation()
        c.set_actor_rotation(unreal.Rotator(0.0, 0.0, r.yaw), True)
        c.get_editor_property("root_component").set_physics_angular_velocity_in_degrees(unreal.Vector(0, 0, 0))
    except Exception: out["hata"].append(traceback.format_exc())

def parlat(k):
    try: G["story"].set_editor_property("moon_brightness", k)
    except Exception: out["hata"].append(traceback.format_exc())

def bench_oku(ad):
    p = os.path.join(PROJ, "Saved", "A9Bench.txt")
    try:
        out["bench_" + ad] = open(p, encoding="utf-8", errors="replace").read()[-900:] if os.path.getmtime(p) > st["t0"] else "A9Bench.txt bu kosuda yazilmadi"
    except Exception as e: out["bench_" + ad] = "yok: %s" % e

def sira(adimlar):
    """(bekleme_sn, fonksiyon) listesi; True = hepsi bitti."""
    if st["i"] >= len(adimlar): return True
    if st["son"] == 0.0: st["son"] = time.time() + adimlar[0][0]
    if time.time() >= st["son"]:
        adimlar[st["i"]][1](); st["i"] += 1
        if st["i"] < len(adimlar): st["son"] = time.time() + adimlar[st["i"]][0]
    return st["i"] >= len(adimlar)

def gc(): return G["craft"].get_guidance_computer()
def tus(k, digit=0):
    try: gc().press_key(k, digit)
    except Exception: out["hata"].append(traceback.format_exc())
K = unreal.DSKYKey
import sys
PARLAK = float(sys.argv[1]) if len(sys.argv) > 1 else 0.08

MENU = [(0.0, lambda: snap("01_menu")), (0.3, lambda: pad("Gamepad_FaceButton_Bottom")), (0.6, lambda: cmd("a9.Zorluk 0"))]
GOZLEM = [
 (9.0, lambda: (tani(), snap("02_yorunge_basladi"), shot("01_yorunge_ay"))),
 (0.6, lambda: parlat(PARLAK * 8.0)), (0.8, lambda: shot("01b_tani_parlaklik_x8")), (0.6, lambda: parlat(PARLAK)),
 (0.5, lambda: pad("Gamepad_RightX", 0.6, 0.8)), (1.4, lambda: (snap("03_sag_cubuk_bakis"), shot("02_yorunge_bakis_sag"))),
 (0.3, lambda: pad("C")), (1.0, lambda: pad("Gamepad_FaceButton_Left", 1.0, 1.6)),
 (2.6, lambda: (snap("04_X_arac_yaw"), shot("03_yorunge_arac_dondu"))),
 (0.3, lambda: pad("Gamepad_FaceButton_Right", 1.0, 1.6)), (2.6, lambda: snap("05_B_arac_geri")),
 (0.3, lambda: pad("Gamepad_LeftY", 1.0, 1.2)), (2.0, lambda: snap("05b_sol_cubuk_pitch")),
 (0.3, lambda: pad("Gamepad_LeftY", -1.0, 1.2)), (2.0, lambda: snap("05c_sol_cubuk_geri")),
 (0.2, lambda: cmd("a9.Bench 8")), (16.0, lambda: (bench_oku("yorunge"), snap("06_motor_kapali_irtifa_sabit"), duzle())),
 (0.2, lambda: (pad("Gamepad_RightTriggerAxis", 1.0, 3.2), pad("Gamepad_RightTrigger", 1.0, 3.2))),
]

def tick(dt):
    try:
        if st["bitti"]: return
        gw = unreal.EditorLevelLibrary.get_game_world()
        if not gw:
            if "story" in G or time.time() - st["t0"] > 120:
                out["pie_kapandi"] = True; fin(False)
            return
        st["dt"].append(dt)
        if st["hazir"] is None: st["hazir"] = time.time(); return
        if "story" not in G:
            if time.time() - st["hazir"] < 6.0: return
            G["gw"] = gw; G["pc"] = unreal.GameplayStatics.get_player_controller(gw, 0)
            G["story"] = find(unreal.A9StoryLoopSubsystem); G["craft"] = unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.SpacecraftActor)[0]
            G["sw"] = {str(a.get_switch_id()): a for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.BaseCockpitSwitch)}
            parlat(PARLAK)
            out["harita"] = gw.get_name(); faz("menu")
        f = st["faz"]; craft = G["craft"]; D = dbg()
        if time.time() - st["t0"] > 780: out["hata"].append("zaman asimi, faz=" + f); snap("zaman_asimi"); fin(True); return

        if f == "menu":
            if sira(MENU): faz("gozlem")
        elif f == "gozlem":
            if sira(GOZLEM): faz("fren"); st["shots"] = set()
        elif f == "fren":
            p = D[3] if len(D) > 3 else 0.0
            if ft() - len(out["fren"]) * 8.0 > 0.0:
                out["fren"].append({"t": round(ft(), 1), "irtifa": D[0], "yatay": D[1], "dusey": D[2], "ilerleme": D[3], "ay_derece": D[4], "yakit_kg": D[6],
                                    "fps": fps(), "asama": str(G["story"].get_phase())}); dump()
            for esik, ad in ((0.02, "04_fren_basladi"), (0.35, "05_fren_orta"), (0.7, "06_ay_buyudu"), (0.86, "07_gecis_oncesi")):
                if p >= esik and ad not in st["shots"]: st["shots"].add(ad); snap(ad); shot(ad)
            if not G["story"].is_orbit_active():
                st["gecis_kare"] = len(st["dt"]); faz("alcalma"); st["shots"] = set()   # gecis aninda snap yok: kare olcumunu kirletmesin
            elif ft() > 200: out["hata"].append("fren 200 sn'de bitmedi"); snap("fren_zaman_asimi"); fin(True)
        elif f == "alcalma":
            T = craft.get_telemetry_component().get_telemetry(); alt = T.true_altitude; vv = T.vertical_speed; prog = gc().get_program()
            if "gecis_olcum" not in out["kare"] and len(st["dt"]) - st["gecis_kare"] > 120:
                w = st["dt"][st["gecis_kare"] - 120: st["gecis_kare"] + 120]; s = sorted(w)
                out["kare"]["gecis_olcum"] = {"pencere_kare": len(w), "medyan_ms": round(s[len(s) // 2] * 1000, 1), "en_uzun_ms": round(s[-1] * 1000, 1), "ikinci_en_uzun_ms": round(s[-2] * 1000, 1)}
                snap("08_gecis_bitti_P63"); shot("08_yuzey_P63"); cmd("a9.Bench 8"); st["bench_t"] = time.time()
            if st.get("bench_t") and time.time() - st["bench_t"] > 16: bench_oku("alcalma"); st["bench_t"] = None
            # betik pilotu: P63/P64'te dusey hizi hedefe cek (gaz kolu); P66'da bilgisayar gazi alir
            hedef = -32.0 if alt > 700 else (-14.0 if alt > 260 else -6.0)
            if prog != 66 and not craft.has_landed():
                e = hedef - vv; st["I"] = max(-0.4, min(0.4, st["I"] + 0.03 * e * dt))
                st["kol"] = max(0.0, min(1.0, 0.33 + 0.07 * e + st["I"])); craft.set_throttle_lever(st["kol"])
            # test pilotu yatay kaymayi sifirlar (300 m alti): guvenli inis bolgesi tonunun ve dik inisin dogrulanmasi icin
            # (her kare yazmak fizik entegrasyonunu bozuyor ve dusey hizi donduruyordu: 1.5 sn'de bir, tek kare)
            if 0 < alt < 300 and not craft.has_landed() and time.time() - st.get("ys", 0) > 1.5:
                st["ys"] = time.time()
                try:
                    pr = craft.get_editor_property("root_component"); v = pr.get_physics_linear_velocity()
                    pr.set_physics_linear_velocity(unreal.Vector(0.0, 0.0, v.z)); out["betik_yatay_hizi_sifirladi"] = True
                except Exception: out["hata"].append(traceback.format_exc()[-400:])
            if gc().is_program_alarm_active() and str(G["story"].get_phase()).upper().find("RECOVERY") >= 0 and "rset" not in st["shots"]:
                st["shots"].add("rset"); snap("09_1202_geri_donus_sonrasi"); tus(K.RESET); 
            if prog == 66 and "p66" not in st["shots"]:
                st["shots"].add("p66"); snap("10_P66_basladi")
                try: gc().nudge_target_sink_rate(-1.5)      # hedef -2.5 m/s (test suresini kisaltir, guvenli sinirin icinde)
                except Exception: out["hata"].append(traceback.format_exc())
            for esik, ad in ((1500, "08b_alcalma_1500m"), (600, "08c_alcalma_600m"), (200, "08d_alcalma_200m")):
                if 0 < alt < esik and ad not in st["shots"]: st["shots"].add(ad); snap(ad); shot(ad)
            if 0 < alt < 110 and "n67" not in st["shots"]:
                st["shots"].add("n67")
                for k, dg in ((K.VERB, 0), (K.DIGIT, 1), (K.DIGIT, 6), (K.NOUN, 0), (K.DIGIT, 6), (K.DIGIT, 7), (K.ENTER, 0)): tus(k, dg)
            if 0 < alt < 85 and "lz" not in st["shots"]:
                st["shots"].add("lz"); snap("11_inis_bolgesi_V16N67"); shot("09_inis_bolgesi_N67")
            if 0 < alt < 25 and "son" not in st["shots"]:
                st["shots"].add("son"); snap("12_son_metreler")
                for k, dg in ((K.VERB, 0), (K.DIGIT, 1), (K.DIGIT, 6), (K.NOUN, 0), (K.DIGIT, 6), (K.DIGIT, 0), (K.ENTER, 0)): tus(k, dg)
            if ft() - len(out["alcalma"]) * 10.0 > 0.0:
                out["alcalma"].append({"t": round(ft(), 1), "irtifa": round(alt, 1), "dusey": round(vv, 2), "yatay": round(T.horizontal_speed, 2), "prog": prog, "gaz": round(craft.get_throttle_lever(), 2),
                                       "yakit_kg": D[6] if len(D) > 6 else None, "lz": D[7] if len(D) > 7 else None, "egim": D[8] if len(D) > 8 else None, "fps": fps(), "asama": str(G["story"].get_phase())}); dump()
            if craft.has_landed() or str(G["story"].get_phase()).upper().find("OUTCOME") >= 0:
                faz("temas")
            elif ft() > 480: out["hata"].append("alcalma 480 sn'de bitmedi"); snap("alcalma_zaman_asimi"); fin(True)
        elif f == "temas":
            if sira([(1.5, lambda: (snap("13_temas"), shot("10_temas"))), (4.0, lambda: snap("14_sonuc_P68"))]):
                out["pie_fps_tum_kosu"] = round(len(st["dt"]) / sum(st["dt"]), 1); fin(True)
    except Exception:
        out["hata"].append(traceback.format_exc()); fin(True)

def kisinti(ac):
    # Editor arka plandayken CPU kisintisi (3-8 FPS) testi bozuyor: test suresince kapatilir, sonunda eski degere doner.
    try:
        eps = unreal.load_object(None, "/Script/UnrealEd.Default__EditorPerformanceSettings")
        if not ac:
            for ad in ("throttle_cpu_when_not_foreground", "b_throttle_cpu_when_not_foreground", "bThrottleCPUWhenNotForeground"):
                try:
                    st["thr"] = eps.get_editor_property(ad); eps.set_editor_property(ad, False); st["thr_ad"] = ad; break
                except Exception: pass
            if "thr_ad" not in st:
                unreal.SystemLibrary.execute_console_command(None, "t.IdleWhenNotForeground 0")
        elif "thr_ad" in st: eps.set_editor_property(st["thr_ad"], st["thr"])
        out["arka_plan_kisintisi"] = {"ozellik": st.get("thr_ad"), "onceki": st.get("thr"), "test_sirasinda": False}
    except Exception: out["hata"].append(traceback.format_exc())

def fin(pie_kapat):
    if st["bitti"]: return
    st["bitti"] = True; out["bitti"] = True; kisinti(True); dump()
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
kisinti(False)
unreal.SystemLibrary.execute_console_command(None, "a9.Menu 1")
les.editor_request_begin_play()
st["h"] = unreal.register_slate_post_tick_callback(tick)
dump()
