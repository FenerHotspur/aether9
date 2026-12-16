# H1 Car (12-09, 12-10'da yapildi): KUMANDA ESLEME CAKISMA DENETIMI. SALT OKUMA: varlik / harita degismez, PIE yok.
# IMC_Cockpit_Base her zaman etkin; Flight ve Panel birbirini dislar (AstronautPawn::ApplyModeContext).
# Etkin cift (Base+Flight, Base+Panel) icinde ayni tusa bagli birden fazla eylem + PadSync'in ham tus okumalari listelenir.
# Kullanim (editor konsolu): py C:/Users/Fener/Documents/Projelerim/Oyunlarim/Aether9/Tools/a9_h1_kumanda.py
# Cikti: Saved/A9_H1_Kumanda.json
import unreal, os, json, traceback
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Saved", "A9_H1_Kumanda.json")
out = {"hata": [], "bitti": False, "imc": {}, "cakisma": [], "padsync_ham": [], "bilgi": []}
def dump(): json.dump(out, open(LOG, "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
# A9PadSyncSubsystem.cpp icindeki ham tus okumalari (IsInputKeyDown / WasInputKeyJustPressed / GetInputAnalogKeyState)
PADSYNC = {
    "Flight": {"Gamepad_FaceButton_Bottom": "MASTER ALARM butonu", "Gamepad_DPad_Left": "DSKY RSET", "Gamepad_DPad_Right": "DSKY PRO",
               "Gamepad_Special_Left": "DSKY V16 N60>N61>N67 makro", "Gamepad_LeftX": "ACA egim (goruntu)", "Gamepad_LeftY": "ACA egim (goruntu)",
               "Gamepad_RightTriggerAxis": "TTCA gaz kolu (goruntu)", "Gamepad_LeftTriggerAxis": "TTCA gaz kolu (goruntu)"},
    "Panel": {"Gamepad_LeftX": "komsu kontrole atla (>=0.6)", "Gamepad_LeftY": "komsu kontrole atla (>=0.6)",
              "Gamepad_FaceButton_Left": "emniyet kapagi", "Gamepad_RightTriggerAxis": "tus on-izleme (analog)"},
}
# Ayni fiziksel kontrolun goruntusu olan (girdiyi TUKETMEYEN) PadSync okumalari cakisma sayilmaz.
GORUNTU = {"ACA egim (goruntu)", "TTCA gaz kolu (goruntu)", "tus on-izleme (analog)"}
def kisa(k):
    k = k.replace("(KeyName=", "").replace(")", "").replace('"', "")
    return k
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for ad in ar.get_assets_by_path("/Game/_Project/Input", recursive=True):
        if str(ad.asset_class_path.asset_name) != "InputMappingContext": continue
        imc = ad.get_asset()
        try: maps = imc.get_editor_property("default_key_mappings").get_editor_property("mappings")
        except Exception: maps = imc.get_editor_property("mappings")
        L = []
        for m in maps:
            act = m.get_editor_property("action")
            L.append({"eylem": act.get_name() if act else None, "tus": kisa(m.get_editor_property("key").export_text()),
                      "mod": [x.get_class().get_name() for x in m.get_editor_property("modifiers")],
                      "tetik": [x.get_class().get_name() for x in m.get_editor_property("triggers")]})
        out["imc"][imc.get_name()] = L
    dump()
    base = out["imc"].get("IMC_Cockpit_Base", [])
    for mod, ad in (("Flight", "IMC_Cockpit_Flight"), ("Panel", "IMC_Cockpit_Panel")):
        tuslar = {}
        for e in base + out["imc"].get(ad, []):
            tuslar.setdefault(e["tus"], set()).add(e["eylem"])
        for t, ps in PADSYNC[mod].items():
            if ps not in GORUNTU: tuslar.setdefault(t, set()).add("PadSync:" + ps)
            out["padsync_ham"].append([mod, t, ps])
        for t, ey in sorted(tuslar.items()):
            if len(ey) > 1: out["cakisma"].append({"mod": mod, "tus": t, "eylemler": sorted(ey)})
    if "IMC_Cockpit_Base" not in out["imc"]: out["hata"].append("IMC_Cockpit_Base bulunamadi")
except Exception:
    out["hata"].append(traceback.format_exc())
out["bitti"] = True
dump()
unreal.log("A9_H1_KUMANDA_BITTI cakisma=%d hata=%d" % (len(out["cakisma"]), len(out["hata"])))
