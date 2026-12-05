# M_A9_Dis_PBR derleme hatasi: maske dokulari Linear Color ornekleyiciyle uyumlu olsun (TC_DEFAULT + sRGB kapali)
import unreal
eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary
for n in ("T_A9_MLI_M", "T_A9_Alu_M"):
    t = unreal.load_asset(f"/Game/_Project/Exterior/LM/Dokular/{n}")
    t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_DEFAULT)
    t.set_editor_property("srgb", False); eal.save_loaded_asset(t)
m = unreal.load_asset("/Game/_Project/Exterior/LM/Malzeme/M_A9_Dis_PBR")
mel.recompile_material(m); eal.save_loaded_asset(m)
for a in eal.list_assets("/Game/_Project/Exterior/LM/Malzeme", recursive=False):
    o = unreal.load_asset(a)
    if isinstance(o, unreal.MaterialInstanceConstant): mel.update_material_instance(o); eal.save_loaded_asset(o)
unreal.log("A9_MALZEME_DUZELT_TAMAM")
