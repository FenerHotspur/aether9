# Ana menu PIE testi: PIE'yi menu acik baslatir (ayri pencere 1600x900) ve 0.25 sn'de bir menu durumunu kaydeder.
# Gezinme/tiklama gercek klavye/fare/gamepad ile yapilir. PIE bitince ya da 240 sn sonra durur. Cikti: Saved/A9_Menu_Test.json
import unreal, os, json, time
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_Menu_Test.json")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
out = {"hata": [], "olay": [], "fps": []}; st = {"f": 0, "t0": time.time(), "son": None, "dts": [], "bitti": False}; G = {}
def dump(): json.dump(out, open(LOG, "w"), indent=1, default=str)
def sub(gw):
    if G.get("gw") is not gw: G.clear(); G["gw"] = gw
    if "sub" not in G:
        gp = gw.get_path_name()
        for o in unreal.ObjectIterator(unreal.A9MenuSubsystem):
            if o.get_path_name().startswith(gp): G["sub"] = o
        for o in unreal.ObjectIterator(unreal.A9StoryLoopSubsystem):
            if o.get_path_name().startswith(gp): G["hik"] = o
    return G.get("sub")
def tick(dt):
    st["f"] += 1
    try:
        t = time.time() - st["t0"]
        gw = unreal.EditorLevelLibrary.get_game_world()
        if not gw:
            if t > 15 and st["son"] is not None: fin(); return
            if t > 60: out["hata"].append("PIE yok"); fin()
            return
        s = sub(gw)
        if not s: return
        st["dts"].append(dt)
        if len(st["dts"]) >= 120: d = st["dts"]; out["fps"].append(round(len(d) / sum(d), 1)); st["dts"] = []
        w = s.get_menu_widget()
        durum = "acik=%d oturum=%d devam_ok=%d | %s | eylem devam/yeni/cikis=%d/%d/%d | hikaye=%s | duraklat=%d" % (
            s.is_menu_open(), s.is_session_active(), s.can_continue(), w.get_debug_state() if w else "-",
            s.get_action_count(0), s.get_action_count(1), s.get_action_count(2), G["hik"].get_phase() if "hik" in G else "?",
            unreal.GameplayStatics.is_game_paused(gw))
        if durum != st["son"]: out["olay"].append([round(t, 2), durum]); st["son"] = durum; dump()
        if t > 240: fin()
    except Exception:
        import traceback; out["hata"].append(traceback.format_exc()); fin()
def fin():
    if st["bitti"]: return
    st["bitti"] = True; dump()
    try: unreal.unregister_slate_post_tick_callback(st["h"])
    except Exception: pass
try:
    ps = unreal.get_default_object(unreal.LevelEditorPlaySettings)
    ps.set_editor_property("new_window_width", 1600); ps.set_editor_property("new_window_height", 900)
    ps.set_editor_property("last_executed_play_mode_type", unreal.PlayModeType.PLAY_MODE_IN_EDITOR_FLOATING)
except Exception as e: out["hata"].append("play ayari: %s" % e)
unreal.SystemLibrary.execute_console_command(None, "a9.Menu 1")
les.editor_request_begin_play()
st["h"] = unreal.register_slate_post_tick_callback(tick)
dump()
