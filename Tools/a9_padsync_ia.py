# PADSYNC tani (salt okunur): IA_Interact eyleminin kendi tetikleri ve tum baglamlardaki eslemeleri. Cikti: Saved/A9_PadSync_IA.json
import unreal, os, json, traceback
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); out = {"hata": [], "eylem": None, "eslemeler": []}
def tr(ts):
    r = []
    for t in ts:
        d = {"tur": t.get_class().get_name()}
        for p in ("actuation_threshold", "hold_time_threshold", "tap_release_time_threshold"):
            try: d[p] = round(t.get_editor_property(p), 3)
            except Exception: pass
        r.append(d)
    return r
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for ad in ar.get_assets_by_path("/Game/_Project/Input", recursive=True):
        cls = str(ad.asset_class_path.asset_name); o = ad.get_asset()
        if cls == "InputAction" and o.get_name() == "IA_Interact":
            out["eylem"] = {"yol": o.get_path_name(), "deger_turu": str(o.get_editor_property("value_type")), "tetikler": tr(o.get_editor_property("triggers")),
                            "degistiriciler": [m.get_class().get_name() for m in o.get_editor_property("modifiers")]}
        if cls == "InputMappingContext":
            try: maps = o.get_editor_property("default_key_mappings").get_editor_property("mappings")
            except Exception: maps = o.get_editor_property("mappings")
            for m in maps:
                a = m.get_editor_property("action")
                if a and a.get_name() == "IA_Interact":
                    out["eslemeler"].append([o.get_name(), m.get_editor_property("key").export_text(), tr(m.get_editor_property("triggers")), [x.get_class().get_name() for x in m.get_editor_property("modifiers")]])
except Exception: out["hata"].append(traceback.format_exc())
json.dump(out, open(os.path.join(PROJ, "Saved", "A9_PadSync_IA.json"), "w"), indent=1, default=str)
unreal.log("A9_PADSYNC_IA bitti")
