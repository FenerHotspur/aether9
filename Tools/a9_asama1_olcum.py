# Aether-9 aşama 1: kokpit ölçümü (Play'de). Araç yereli (araç kökü = 0,0,0; X ileri/pencere, Y sağ, Z yukarı), cm.
#  - enstrümanlar: konum, dönüş, sınır kutusu yarı boyutu (araç eksenlerinde)
#  - pilot gözü: kamera konumu, FOV
#  - üçgen bütçesi: araca bağlı her görünür statik mesh bileşeninin LOD0 üçgeni (ISM örnek sayısıyla)
# Çıktı: Asama1Olcum.json
import os, json, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
craft = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9.SpacecraftActor"))[0]
CT = craft.get_actor_transform(); CR = craft.get_actor_rotation()
def rel(v): r = CT.inverse_transform_location(v); return [round(r.x, 2), round(r.y, 2), round(r.z, 2)]
def rrot(r): return [round(r.pitch, 2), round(r.yaw - CR.yaw, 2), round(r.roll, 2)]
out = {"arac_dunya": [CT.translation.x, CT.translation.y, CT.translation.z], "enstruman": {}, "goz": {}, "ucgen": {}}
want = {"DSKY": "K3D_DSKY_Govde", "DSKY_Ekran": "K3D_DSKY_Ekran", "UyariMatrisi": "K3D_UyariPanel", "UyariCerceve": "K3D_UyariMatrisi_Cerceve",
        "FDAI": "K3D_FDAI", "CRT_Sol": "K3D_CRT_Sol", "CRT_Sag": "K3D_CRT_Sag", "CRT_Sol_Cerceve": "K3D_CRT_Sol_Cerceve",
        "CRT_Sag_Cerceve": "K3D_CRT_Sag_Cerceve", "AnaPanel": "K3D_AnaPanel", "AnaAlarm": "K3D_AnaAlarm_Govde", "SalterRafi": "K3D_SalterRafi",
        "SolKonsol": "K3D_SolKonsol", "SagKonsol": "K3D_SagKonsol", "Koltuk": "K3D_KoltukOturak", "PencereCerceve": "K3D_PencereCerceve"}
allact = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
bylab = {}
for a in allact:
    try: bylab[a.get_actor_label()] = a
    except Exception: pass
for k, lab in want.items():
    a = bylab.get(lab)
    if not a: out["enstruman"][k] = None; continue
    o, e = a.get_actor_bounds(False)
    out["enstruman"][k] = {"konum": rel(a.get_actor_location()), "donus": rrot(a.get_actor_rotation()), "sinir_merkez": rel(o), "sinir_yari": [round(e.x, 1), round(e.y, 1), round(e.z, 1)]}
cam = unreal.GameplayStatics.get_player_camera_manager(w, 0)
out["goz"] = {"konum": rel(cam.get_camera_location()), "donus": rrot(cam.get_camera_rotation()), "fov": round(cam.get_fov_angle(), 1)}
tot = 0; per = []
for a in allact:
    try: lab = a.get_actor_label()
    except Exception: continue
    if lab.startswith("Ay_") or a.is_hidden_ed() if hasattr(a, "is_hidden_ed") else False: pass
    if lab.startswith("Ay_"): continue
    r = CT.inverse_transform_location(a.get_actor_location())
    if not (-120 < r.x < 200 and abs(r.y) < 140 and -30 < r.z < 220): continue
    n = 0
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if not c.is_visible() or c.static_mesh is None: continue
        t = c.static_mesh.get_num_triangles(0)
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            t *= max(c.get_instance_count(), 0)
            if "Dust" in c.get_name(): continue
        n += t
    if n: per.append((lab, n)); tot += n
per.sort(key=lambda x: -x[1])
out["ucgen"] = {"toplam_LOD0": tot, "aktor": per}
open(os.path.join(PROJ, "Asama1Olcum.json"), "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1))
