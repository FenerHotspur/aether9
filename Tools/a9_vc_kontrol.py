import os, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
eal = unreal.EditorAssetLibrary
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
out = []
for n in ("SM_A9_OnSol", "SM_A9_AnaPanel", "SM_A9_SolDuvar", "SM_A9_CRT_Cerceve"):
    for p in eal.list_assets("/Game/Meshes/Cockpit/" + n, recursive=True, include_folder=False):
        a = eal.load_asset(p)
        if isinstance(a, unreal.StaticMesh) and a.get_name() == n:
            try:
                out.append("%s vertex color: %s" % (n, sms.has_vertex_colors(a)))
            except Exception as e:
                out.append("%s: %s" % (n, e))
            out.append("   malzeme 0: %s" % a.get_material(0).get_name() if a.get_material(0) else "-")
open(os.path.join(PROJ, "TaniLog.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
