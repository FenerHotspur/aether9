# PADSYNC: IMC_Cockpit_Panel icindeki IA_Interact <- Gamepad_RightTriggerAxis eslemesine "Down" tetigi (esik 0.5) ekler.
# Onceden tetik yoktu: RT'ye en hafif dokunus tusa basiyordu. Artik tetik yariya kadar tusu kismen indirir (PadSync on-izlemesi),
# yaridan sonra tus basilir. Baska hicbir esleme / baglam DEGISMEZ (klavye, fare, A tusu ayni).
# Kullanim: py Tools/a9_padsync_imc.py [yaz]      Cikti: Saved/A9_PadSync_IMC.json      Geri al: py Tools/a9_padsync_imc.py geri
import unreal, os, json, sys, traceback
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); out = {"hata": [], "once": None, "sonra": None}
MOD = sys.argv[1] if len(sys.argv) > 1 else "oku"
def oku(imc):
    try: dk = imc.get_editor_property("default_key_mappings"); return dk, list(dk.get_editor_property("mappings"))
    except Exception: return None, list(imc.get_editor_property("mappings"))
def yaz(imc, dk, maps):
    if dk is not None:
        dk.set_editor_property("mappings", maps); imc.set_editor_property("default_key_mappings", dk)
    else: imc.set_editor_property("mappings", maps)
def ozet(maps):
    r = []
    for m in maps:
        a = m.get_editor_property("action"); k = m.get_editor_property("key").export_text()
        if a and a.get_name() == "IA_Interact":
            r.append([k, [[t.get_class().get_name(), round(t.get_editor_property("actuation_threshold"), 2)] for t in m.get_editor_property("triggers")]])
    return r
try:
    imc = unreal.load_asset("/Game/_Project/Input/IMC_Cockpit_Panel")
    if imc is None:
        ar = unreal.AssetRegistryHelpers.get_asset_registry()
        for ad in ar.get_assets_by_path("/Game/_Project/Input", recursive=True):
            if str(ad.asset_name) == "IMC_Cockpit_Panel": imc = ad.get_asset()
    out["imc"] = imc.get_path_name()
    dk, maps = oku(imc); out["once"] = ozet(maps); n = 0
    if MOD in ("yaz", "geri"):
        for m in maps:
            a = m.get_editor_property("action"); k = m.get_editor_property("key").export_text()
            if a and a.get_name() == "IA_Interact" and "Gamepad_RightTriggerAxis" in k:
                if MOD == "yaz":
                    t = unreal.new_object(unreal.InputTriggerDown, imc); t.set_editor_property("actuation_threshold", 0.5)
                    m.set_editor_property("triggers", [t])
                else: m.set_editor_property("triggers", [])
                n += 1
        yaz(imc, dk, maps); out["degisen"] = n
        dk2, maps2 = oku(imc); out["sonra"] = ozet(maps2)
        hedef = [x for x in out["sonra"] if "Gamepad_RightTriggerAxis" in x[0]]
        tamam = bool(hedef) and (hedef[0][1] == [["InputTriggerDown", 0.5]] if MOD == "yaz" else hedef[0][1] == [])
        out["dogrulandi"] = tamam
        if tamam: out["kayit"] = unreal.EditorAssetLibrary.save_loaded_asset(imc, False)
        else: out["hata"].append("degisiklik dogrulanamadi: varlik KAYDEDILMEDI")
except Exception: out["hata"].append(traceback.format_exc())
json.dump(out, open(os.path.join(PROJ, "Saved", "A9_PadSync_IMC.json"), "w"), indent=1, default=str)
unreal.log("A9_PADSYNC_IMC %s hata=%d" % (MOD, len(out["hata"])))
