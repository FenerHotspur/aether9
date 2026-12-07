# AYFIX olcumu: ayni yorunge yaklasmasi (NEW GAME -> RT ile fren -> yuzeye gecis), sabit ilerleme noktalarinda goruntu + FPS.
#   Kullanim: py a9_ay_test.py once|sonra    Cikti: Saved/A9_Ay_Test_<etiket>.json, Saved/Screenshots/WindowsEditor/A9AY_<etiket>_*.png
#   Her esikte 0.35 sn arayla 2 kare (ekranda gorunen kare: "Shot"); 0.25 sn'de bir doseme parametreleri kaydedilir.
import unreal, os, sys, json, time, glob, shutil, traceback
ET = sys.argv[1] if len(sys.argv) > 1 else "once"
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Saved", "A9_Ay_Test_%s.json" % ET)
SDIR = os.path.join(PROJ, "Saved", "Screenshots", "WindowsEditor")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
out = {"etiket": ET, "hata": [], "iz": [], "cekim": [], "fps": {}}
st = {"t0": time.time(), "hazir": None, "bitti": False, "faz": "menu", "ft": time.time(), "dt": [], "i": 0, "son": 0.0, "bekleyen": [], "iz_t": 0.0, "fren_kare": None}
G = {}
ESIK = [0.05, 0.20, 0.35, 0.50, 0.65, 0.80, 0.90, 0.97]
def dump(): json.dump(out, open(LOG, "w"), indent=1, default=str)
def cmd(c): unreal.SystemLibrary.execute_console_command(G["gw"], c, G["pc"])
def pad(k, v=1.0, s=0.15): cmd("a9.Pad %s %s %s" % (k, v, s))
def find(cls):
    gp = G["gw"].get_path_name()
    for o in unreal.ObjectIterator(cls):
        if o.get_path_name().startswith(gp): return o
def faz(n): st["faz"] = n; st["ft"] = time.time(); st["i"] = 0; st["son"] = 0.0
def dbg():
    try: return [round(x, 4) for x in G["story"].get_orbit_debug()]
    except Exception: return []
def ay_param():
    r = {}
    try:
        ay = unreal.GameplayStatics.get_all_actors_with_tag(G["gw"], "A9_Ay_Yorunge")
        if ay:
            m = ay[0].static_mesh_component.get_material(0); r["olcek"] = round(ay[0].get_actor_scale3d().x, 1)
            for ad in ("DetailTiling", "DetailTilingB", "DetailBlend"):
                try: r[ad] = round(m.get_scalar_parameter_value(ad), 4)
                except Exception: r[ad] = None
    except Exception: r["hata"] = traceback.format_exc()[-200:]
    return r
def cek(ad):
    onceki = set(glob.glob(os.path.join(SDIR, "*.png")))
    cmd("Shot"); st["bekleyen"].append((ad, onceki, time.time()))
def adlandir():
    kalan = []
    for ad, onceki, t in st["bekleyen"]:
        yeni = sorted(set(glob.glob(os.path.join(SDIR, "*.png"))) - onceki, key=os.path.getmtime)
        yeni = [y for y in yeni if not os.path.basename(y).startswith("A9AY_")]
        if yeni and time.time() - os.path.getmtime(yeni[0]) > 0.4:
            hedef = os.path.join(SDIR, "A9AY_%s_%s.png" % (ET, ad))
            try:
                if os.path.exists(hedef): os.remove(hedef)
                shutil.move(yeni[0], hedef); out["cekim"].append(os.path.basename(hedef))
            except Exception: out["hata"].append(traceback.format_exc()[-300:])
        elif time.time() - t < 8.0: kalan.append((ad, onceki, t))
        else: out["hata"].append("cekim dosyasi cikmadi: " + ad)
    st["bekleyen"] = kalan
def fpsof(d):
    if not d: return None
    s = sorted(d); return {"kare": len(d), "ort_fps": round(len(d) / sum(d), 1), "medyan_fps": round(1.0 / s[len(s) // 2], 1), "yuzde1_dusuk_fps": round(1.0 / s[int(len(s) * 0.99)], 1), "en_uzun_ms": round(s[-1] * 1000, 1)}
def sira(adimlar):
    if st["i"] >= len(adimlar): return True
    if st["son"] == 0.0: st["son"] = time.time() + adimlar[0][0]
    if time.time() >= st["son"]:
        adimlar[st["i"]][1](); st["i"] += 1
        if st["i"] < len(adimlar): st["son"] = time.time() + adimlar[st["i"]][0]
    return st["i"] >= len(adimlar)
MENU = [(0.3, lambda: pad("Gamepad_FaceButton_Bottom")), (0.6, lambda: cmd("a9.Zorluk 0"))]
GOZLEM = [(9.0, lambda: cek("p000_yorunge_a")), (0.35, lambda: cek("p000_yorunge_b")),
          (1.2, lambda: (pad("Gamepad_RightTriggerAxis", 1.0, 3.2), pad("Gamepad_RightTrigger", 1.0, 3.2)))]
def tick(dt):
    try:
        if st["bitti"]: return
        gw = unreal.EditorLevelLibrary.get_game_world()
        if not gw:
            if "story" in G or time.time() - st["t0"] > 120: out["pie_kapandi"] = True; fin(False)
            return
        st["dt"].append(dt)
        if st["hazir"] is None: st["hazir"] = time.time(); return
        if "story" not in G:
            if time.time() - st["hazir"] < 6.0: return
            G["gw"] = gw; G["pc"] = unreal.GameplayStatics.get_player_controller(gw, 0); G["story"] = find(unreal.A9StoryLoopSubsystem)
            try:
                vp = unreal.SystemLibrary.get_console_variable_float_value("r.ScreenPercentage"); out["r_ScreenPercentage"] = vp
                out["r_AntiAliasingMethod"] = unreal.SystemLibrary.get_console_variable_int_value("r.AntiAliasingMethod")
            except Exception: pass
            faz("menu")
        adlandir()
        f = st["faz"]; D = dbg()
        if time.time() - st["t0"] > 420: out["hata"].append("zaman asimi, faz=" + f); fin(True); return
        if f == "menu":
            if sira(MENU): faz("gozlem")
        elif f == "gozlem":
            if sira(GOZLEM): faz("fren"); st["shots"] = {}; st["fren_kare"] = len(st["dt"])
        elif f == "fren":
            p = D[3] if len(D) > 3 else 0.0
            if time.time() - st["iz_t"] >= 0.25:
                st["iz_t"] = time.time(); r = {"t": round(time.time() - st["ft"], 2), "ilerleme": p, "irtifa": D[0] if D else None, "ay_derece": D[4] if len(D) > 4 else None}; r.update(ay_param()); out["iz"].append(r)
            for e in ESIK:
                ad = "p%03d" % int(e * 100)
                if p >= e and ad not in st["shots"]: st["shots"][ad] = time.time(); cek(ad + "_a"); out.setdefault("esik", {})[ad] = {"ilerleme": p, "param": ay_param()}
                elif ad in st["shots"] and st["shots"][ad] and time.time() - st["shots"][ad] >= 0.35: st["shots"][ad] = 0; cek(ad + "_b")
            if not G["story"].is_orbit_active():
                out["fps"]["fren"] = fpsof(st["dt"][st["fren_kare"]:]); out["fren_suresi_sn"] = round(time.time() - st["ft"], 1); dump(); faz("son")
            elif time.time() - st["ft"] > 200: out["hata"].append("fren 200 sn'de bitmedi"); fin(True)
        elif f == "son":
            if sira([(2.0, lambda: cek("p100_gecis_sonrasi_a")), (0.35, lambda: cek("p100_gecis_sonrasi_b")), (3.0, lambda: None)]):
                adlandir(); out["fps"]["tum_kosu"] = fpsof(st["dt"]); fin(True)
    except Exception:
        out["hata"].append(traceback.format_exc()); fin(True)
def kisinti(ac):
    try:
        eps = unreal.load_object(None, "/Script/UnrealEd.Default__EditorPerformanceSettings")
        if not ac:
            for ad in ("throttle_cpu_when_not_foreground", "b_throttle_cpu_when_not_foreground", "bThrottleCPUWhenNotForeground"):
                try: st["thr"] = eps.get_editor_property(ad); eps.set_editor_property(ad, False); st["thr_ad"] = ad; break
                except Exception: pass
            if "thr_ad" not in st: unreal.SystemLibrary.execute_console_command(None, "t.IdleWhenNotForeground 0")
        elif "thr_ad" in st: eps.set_editor_property(st["thr_ad"], st["thr"])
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
    if not unreal.EditorLevelLibrary.get_editor_world().get_path_name().startswith(harita): les.load_level(harita)
except Exception: out["hata"].append(traceback.format_exc())
kisinti(False)
unreal.SystemLibrary.execute_console_command(None, "a9.Menu 1")
les.editor_request_begin_play()
st["h"] = unreal.register_slate_post_tick_callback(tick)
dump()
