# K2: girdi baglamlarindaki eslemeleri ve olu bolgeleri okur; "yaz" ile IA_Look sag cubuk olu bolgesini 0.20 -> 0.12 yapar.
import unreal, os, json, sys
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); out = {"imc": [], "degisen": []}
YAZ = len(sys.argv) > 1 and sys.argv[1] == "yaz"
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for ad in ar.get_assets_by_path("/Game/_Project/Input", recursive=True):
    if str(ad.asset_class_path.asset_name) != "InputMappingContext": continue
    imc = ad.get_asset(); kayit = {"imc": imc.get_name(), "eslemeler": []}; kirli = False
    try: maps = imc.get_editor_property("default_key_mappings").get_editor_property("mappings")
    except Exception: maps = imc.get_editor_property("mappings")
    for m in maps:
        key = m.get_editor_property("key").export_text(); act = m.get_editor_property("action"); act = act.get_name() if act else None
        mods = []
        for mod in m.get_editor_property("modifiers"):
            d = {"tur": mod.get_class().get_name()}
            if isinstance(mod, unreal.InputModifierDeadZone):
                d["alt"] = round(mod.get_editor_property("lower_threshold"), 3); d["ust"] = round(mod.get_editor_property("upper_threshold"), 3)
                if YAZ and act == "IA_Look" and "Right2D" in key and d["alt"] > 0.125:
                    mod.set_editor_property("lower_threshold", 0.12); kirli = True; out["degisen"].append([imc.get_name(), key, d["alt"], 0.12])
            mods.append(d)
        kayit["eslemeler"].append([act, key, mods])
    if kirli:
        out["kayit"] = unreal.EditorAssetLibrary.save_loaded_asset(imc, False)
    out["imc"].append(kayit)
json.dump(out, open(os.path.join(PROJ, "Saved", "A9_K2_IMC.json"), "w"), indent=1, default=str)
