# Yol tasi ve kulce malzemelerine "instanced static mesh" izni verir (paketli oyunda varsayilan gri malzemeye dusmesin).
import unreal, json, os
out = {"bitti": False, "hata": [], "malzeme": {}}
L = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Saved", "A9_wk_kur.json")
for p in ("/Game/Aether9/Moonbase/Materials/M_MB_Toprak", "/Game/Aether9/Expedition/Materials/M_EX_Alu"):
    try:
        m = unreal.EditorAssetLibrary.load_asset(p)
        need = unreal.MaterialEditingLibrary.set_material_usage(m, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        unreal.MaterialEditingLibrary.recompile_material(m)
        ok = unreal.EditorAssetLibrary.save_loaded_asset(m, False)
        out["malzeme"][p] = [type(m).__name__, str(need), bool(m.get_editor_property("used_with_instanced_static_meshes")), ok]
    except Exception as e:
        out["hata"].append(p + ": " + str(e))
# Pencere cami: ekranin tamamini kaplar ve piksel basina butun isiklari hesapliyordu (1080p, RX 560X: 4.6 ms).
# Ayni malzemenin kopyasi isigi hazir hacimden okur. Asil malzeme M_A9_Cam degismez; geri almak icin: py a9_wk_kur.py geri
import sys
try:
    E = unreal.EditorAssetLibrary; M = unreal.MaterialEditingLibrary
    K = "/Game/_Project/Art/Materials/Kokpit/"; asil = E.load_asset(K + "M_A9_Cam"); mi = E.load_asset("/Game/_Project/Cockpit/v3/Malzeme/MI_A9_Ic_Cam")
    if "geri" in sys.argv: yeni = asil
    else:
        yeni = E.load_asset(K + "M_A9_Cam_Hafif") if E.does_asset_exist(K + "M_A9_Cam_Hafif") else E.duplicate_asset(K + "M_A9_Cam", K + "M_A9_Cam_Hafif")
        yeni.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL)
        yeni.set_editor_property("screen_space_reflections", False)
        M.recompile_material(yeni); E.save_loaded_asset(yeni, False)
    oku = lambda: {str(n): M.get_material_instance_scalar_parameter_value(mi, n) for n in M.get_scalar_parameter_names(mi)}
    once = oku(); eski = mi.get_editor_property("parent").get_path_name()
    M.set_material_instance_parent(mi, yeni); M.update_material_instance(mi); E.save_loaded_asset(mi, False)
    out["cam"] = {"eski": eski, "yeni": mi.get_editor_property("parent").get_path_name(), "once": once, "sonra": oku(), "asil_mod": str(asil.get_editor_property("translucency_lighting_mode"))}
except Exception as e:
    out["hata"].append("cam: " + str(e))
out["bitti"] = True
json.dump(out, open(L, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
