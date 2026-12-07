# H1 Sal: demo kokpiti salter envanteri + canlilik testi (PIE, SALT OKUMA: her salter test sonrasi eski konumuna doner; harita kaydedilmez).
# Kullanim (editor konsolu): py C:/Users/Fener/Documents/Projelerim/Oyunlarim/Aether9/Tools/a9_h1_salter.py
# Cikti: Saved/A9_H1_Salter.json
import unreal, os, json, re, traceback
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_H1_Salter.json")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
out = {"hata": [], "bitti": False, "salter": [], "dekor_aday": [], "test": []}
st = {"faz": "bekle", "f": 0, "i": 0, "w": 0, "liste": [], "taban": None}
def dump(): json.dump(out, open(LOG, "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
def pie(o): return "UEDPIE" in o.get_path_name()
def ship():
    for c in unreal.ObjectIterator(unreal.ShipSystemsComponent):
        if pie(c): return c
def durum(c):
    t = c.get_state().export_text(); d = {}
    for k, v in re.findall(r"(\w+)=([^,()]+)", t): d[k] = v
    return d
def fark(a, b):
    r = {}
    for k in b:
        if a.get(k) != b.get(k):
            try:
                if abs(float(a[k]) - float(b[k])) < 0.02: continue
            except Exception: pass
            r[k] = [a.get(k), b.get(k)]
    return r
def tick(dt):
    try:
        st["f"] += 1
        if st["faz"] == "bekle":
            if ship() and st["f"] > 240:
                sw = [s for s in unreal.ObjectIterator(unreal.BaseCockpitSwitch) if pie(s)]
                for s in sw:
                    out["salter"].append({"ad": s.get_actor_label() if hasattr(s, "get_actor_label") else s.get_name(), "sinif": s.get_class().get_name(),
                        "id": str(s.get_switch_id()), "konum": s.get_position(), "konum_sayisi": s.get_editor_property("NumPositions")})
                st["liste"] = [s for s in sw if str(s.get_switch_id()) != "None"]
                st["faz"] = "test"; st["w"] = 0; dump()
            elif st["f"] > 1800: out["hata"].append("PIE/ShipSystems bulunamadi"); st["faz"] = "son"
        elif st["faz"] == "test":
            if st["i"] >= len(st["liste"]): st["faz"] = "son"; return
            s = st["liste"][st["i"]]; c = ship(); st["w"] += 1
            if st["w"] == 1: st["taban"] = durum(c); st["eski"] = s.get_position(); s.set_position((st["eski"] + 1) % max(2, s.get_editor_property("NumPositions")), False, False)
            elif st["w"] == 90:
                d = fark(st["taban"], durum(c)); out["test"].append({"id": str(s.get_switch_id()), "eski": st["eski"], "yeni": s.get_position(), "degisen": d, "canli": bool(d)})
                s.set_position(st["eski"], False, False)
            elif st["w"] >= 150: st["i"] += 1; st["w"] = 0; dump()
        elif st["faz"] == "son":
            w = ues.get_editor_world()
            for a in unreal.EditorLevelLibrary.get_all_level_actors():
                n = a.get_actor_label()
                if isinstance(a, unreal.StaticMeshActor) and re.search(r"salter|switch|toggle|kesici|breaker|dugme|buton|button|kol|lever|throttle|abort", n, re.I):
                    out["dekor_aday"].append(n)
            out["bitti"] = True; dump(); les.editor_request_end_play(); unreal.unregister_slate_post_tick_callback(st["h"])
    except Exception:
        out["hata"].append(traceback.format_exc()); out["bitti"] = True; dump()
        try: les.editor_request_end_play(); unreal.unregister_slate_post_tick_callback(st["h"])
        except Exception: pass
try:
    if [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]: raise RuntimeError("acik harita kirli: durdu")
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": les.load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
    unreal.SystemLibrary.execute_console_command(None, "a9.Menu 0"); unreal.SystemLibrary.execute_console_command(None, "a9.Yorunge 0")
    dump(); les.editor_request_begin_play(); st["h"] = unreal.register_slate_post_tick_callback(tick)
except Exception:
    out["hata"].append(traceback.format_exc()); out["bitti"] = True; dump()
