# Aether-9: arazi mesh varlıklarının varsayılan materyalini MI_A9_Regolit yap (eski M_A9_Regolit pakete girmesin).
import os, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
eal = unreal.EditorAssetLibrary
mi = eal.load_asset("/Game/_Project/Art/Materials/Ay/MI_A9_Regolit")
n = 0
for p in eal.list_assets("/Game/Meshes/Ay", recursive=True, include_folder=False):
    a = eal.load_asset(p)
    if isinstance(a, unreal.StaticMesh):
        a.set_material(0, mi); eal.save_loaded_asset(a); n += 1
refs = unreal.EditorAssetLibrary.find_package_referencers_for_asset("/Game/_Project/Art/Materials/Ay/M_A9_Regolit", False)
open(os.path.join(PROJ, "AraziMatLog.txt"), "w", encoding="utf-8").write("%d mesh -> MI_A9_Regolit\nM_A9_Regolit başvuranlar: %s\nBITTI\n" % (n, list(refs)))
