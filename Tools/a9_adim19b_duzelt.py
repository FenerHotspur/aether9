# Adim 19b: test sonucu duzeltmeler
#  - UE 5.8 importer FBX icindeki UCX'leri okumadi -> konveks ayristirma ile carpisma uret
#  - bacak mesh'leri mutlak koordinatla geldi -> aktorleri orijine al
#  - gunes yonu kamera tarafina, yeni ekran goruntusu
import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
DST = "/Game/_Project/Exterior/LM"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
rep = {"carpisma": {}}
HULL = {"SM_A9_LM_Govde": 8}
for n in ["SM_A9_LM_Govde", "SM_A9_LM_Bacak_On", "SM_A9_LM_Bacak_Sol", "SM_A9_LM_Bacak_Arka", "SM_A9_LM_Bacak_Sag"]:
    sm = unreal.load_asset(f"{DST}/{n}")
    if not sm: rep["carpisma"][n] = "yok"; continue
    unreal.EditorStaticMeshLibrary.remove_collisions(sm)
    ok = unreal.EditorStaticMeshLibrary.set_convex_decomposition_collisions(sm, HULL.get(n, 6), 16, 100000)
    try:
        bs = sm.get_editor_property("body_setup")
        bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX if False else unreal.CollisionTraceFlag.CTF_USE_DEFAULT)
    except Exception: pass
    unreal.EditorAssetLibrary.save_loaded_asset(sm)
    rep["carpisma"][n] = {"ok": bool(ok), "konveks": unreal.EditorStaticMeshLibrary.get_convex_collision_count(sm)}
cam = None
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if lab.startswith("A9_A9_LM_Bacak"): a.set_actor_location(unreal.Vector(0, 0, 0), False, False)
    if lab == "Test_Gunes": a.set_actor_rotation(unreal.Rotator(roll=0, pitch=-24, yaw=118), False)
    if lab == "Test_Kamera_Hero": cam = a
les.save_current_level()
if cam: unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "A9_Dis_UE_Test2.png", cam)
json.dump(rep, open(os.path.join(PROJ, "Saved", "A9_Dis_UE_Test2.json"), "w"), indent=1)
unreal.log("A9_DIS_UE_2 " + json.dumps(rep))
