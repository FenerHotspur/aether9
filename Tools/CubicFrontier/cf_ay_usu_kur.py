# AETHER9: CUBIC FRONTIER - Mini Moon Base (prototype 0)
# Imports voxel meshes (surface-only + greedy, seed 1969) and builds an ISOLATED map:
#   /Game/CubicFrontier/Maps/CF_AyUssu_Mini   (no existing asset/map is modified)
# Then: editor screenshot from CF_Kamera, PIE run + dt-based FPS sample.
# Result: Saved/A9_CF_AyUssu.json
import unreal, os, json, sys, traceback, math

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SRC = os.path.join(PROJ, "Kaynak_Varliklar", "CubicFrontier", "glb")
OUTF = os.path.join(PROJ, "Saved", "A9_CF_AyUssu.json")
ROOT = "/Game/CubicFrontier"
MAP = ROOT + "/Maps/CF_AyUssu_Mini"
out = {"adimlar": [], "hata": [], "bitti": False}

def save():
    with open(OUTF, "w", encoding="utf-8") as f:
        json.dump(out, f, default=str, ensure_ascii=False, indent=1)

def step(s):
    out["adimlar"].append(s); unreal.log("CF " + str(s)); save()

EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
MEL = unreal.MaterialEditingLibrary

NAMES = ["SM_CF_Arazi_00", "SM_CF_Arazi_01", "SM_CF_Arazi_10", "SM_CF_Arazi_11", "SM_CF_Habitat",
         "SM_CF_Gunes_Paneli", "SM_CF_Anten", "SM_CF_Tanklar", "SM_CF_Inis_Pisti", "SM_CF_Iniscik", "SM_CF_Dunya"]

def import_meshes():
    tasks = []
    for n in NAMES:
        t = unreal.AssetImportTask()
        t.filename = os.path.join(SRC, n + ".glb")
        t.destination_path = ROOT + "/Meshes/" + n
        t.automated = True; t.replace_existing = True; t.save = True
        tasks.append(t)
    AT.import_asset_tasks(tasks)
    meshes = {}
    for n in NAMES:
        for p in EAL.list_assets(ROOT + "/Meshes/" + n, recursive=True):
            a = EAL.load_asset(p)
            if isinstance(a, unreal.StaticMesh):
                meshes[n] = a
    return meshes

def make_material():
    path = ROOT + "/Materials/M_CF_Voxel"
    if EAL.does_asset_exist(path):
        return EAL.load_asset(path)
    m = AT.create_asset("M_CF_Voxel", ROOT + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    vc = MEL.create_material_expression(m, unreal.MaterialExpressionVertexColor, -700, 0)
    MEL.connect_material_property(vc, "", unreal.MaterialProperty.MP_BASE_COLOR)
    om = MEL.create_material_expression(m, unreal.MaterialExpressionOneMinus, -500, 200)
    MEL.connect_material_expressions(vc, "A", om, "")
    mul = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 150)
    MEL.connect_material_expressions(vc, "", mul, "A")
    MEL.connect_material_expressions(om, "", mul, "B")
    mul2 = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -150, 150)
    mul2.set_editor_property("const_b", 12.0)
    MEL.connect_material_expressions(mul, "", mul2, "A")
    MEL.connect_material_property(mul2, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    r = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 350)
    r.set_editor_property("r", 0.9)
    MEL.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    s = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 450)
    s.set_editor_property("r", 0.3)
    MEL.connect_material_property(s, "", unreal.MaterialProperty.MP_SPECULAR)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m

def bbox(sm):
    b = sm.get_bounding_box()
    return b.min, b.max

def vsub(a, b): return unreal.Vector(a.x - b.x, a.y - b.y, a.z - b.z)
def vnorm(v):
    l = math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z) or 1.0
    return unreal.Vector(v.x / l, v.y / l, v.z / l)

def spawn(cls, loc, rot=unreal.Rotator(0, 0, 0), label=None):
    a = EAS.spawn_actor_from_class(cls, loc, rot)
    if label: a.set_actor_label(label)
    a.set_folder_path("CubicFrontier")
    return a

state = {"faz": 0, "t": 0.0, "dts": [], "h": None}

def main():
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        out["hata"].append("Kaydedilmemis harita var; durdu."); out["bitti"] = True; save(); return False
    meshes = import_meshes()
    step({"ice_aktarilan": {k: v.get_path_name() for k, v in meshes.items()}})
    missing = [n for n in NAMES if n not in meshes]
    if missing:
        out["hata"].append({"eksik_mesh": missing}); out["bitti"] = True; save(); return False
    mat = make_material()
    tris = 0
    for n, sm in meshes.items():
        sm.set_material(0, mat)
        if n.startswith("SM_CF_Arazi"):
            body = sm.get_editor_property("body_setup")
            if body:
                body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        try: tris += unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).get_number_triangles(sm, 0)
        except Exception: pass
        EAL.save_loaded_asset(sm)
    step({"materyal": mat.get_path_name(), "ucgen_toplam": tris,
          "boyutlar_cm": {n: [round(x, 1) for x in (bbox(sm)[1].x - bbox(sm)[0].x, bbox(sm)[1].y - bbox(sm)[0].y, bbox(sm)[1].z - bbox(sm)[0].z)] for n, sm in meshes.items()}})

    # axis mapping: original generator coords (m, Z-up) -> UE (cm), measured from terrain chunk bounds
    def ctr(n):
        a, b = bbox(meshes[n]); return unreal.Vector((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2)
    ex = vnorm(vsub(ctr("SM_CF_Arazi_10"), ctr("SM_CF_Arazi_00"))); ex.z = 0; ex = vnorm(ex)
    ey = vnorm(vsub(ctr("SM_CF_Arazi_01"), ctr("SM_CF_Arazi_00"))); ey.z = 0; ey = vnorm(ey)
    def P(x, y, z):
        return unreal.Vector((ex.x * x + ey.x * y) * 100, (ex.y * x + ey.y * y) * 100, z * 100)
    def D(x, y, z):
        return vnorm(unreal.Vector(ex.x * x + ey.x * y, ex.y * x + ey.y * y, z))
    step({"eksen_x": [ex.x, ex.y], "eksen_y": [ey.x, ey.y]})

    if not LES.new_level(MAP):
        out["hata"].append("new_level basarisiz"); out["bitti"] = True; save(); return False
    for n, sm in meshes.items():
        if n == "SM_CF_Dunya": continue
        a = spawn(unreal.StaticMeshActor, unreal.Vector(0, 0, 0), label=n.replace("SM_", ""))
        a.static_mesh_component.set_static_mesh(sm)
    # Earth: big, far, in the camera's sky
    cam_o = (14.0, -18.0, 2.6); look_o = (-2.0, 3.0, 1.6)
    dn = (look_o[0] - cam_o[0], look_o[1] - cam_o[1]); l = math.hypot(*dn); dn = (dn[0] / l, dn[1] / l)
    earth_o = (cam_o[0] + dn[0] * 880 - 140, cam_o[1] + dn[1] * 880, 215.0)
    e = spawn(unreal.StaticMeshActor, P(*earth_o), label="CF_Dunya")
    e.static_mesh_component.set_static_mesh(meshes["SM_CF_Dunya"]); e.set_actor_scale3d(unreal.Vector(2.6, 2.6, 2.6))
    e.static_mesh_component.set_cast_shadow(False)
    # Sun: low, from the side -> long deep lunar shadows
    sun_dir = D(0.80, 0.30, 0.30)
    sun = spawn(unreal.DirectionalLight, P(0, 0, 20), unreal.MathLibrary.make_rot_from_x(unreal.Vector(-sun_dir.x, -sun_dir.y, -sun_dir.z)), "CF_Gunes")
    lc = sun.light_component
    lc.set_mobility(unreal.ComponentMobility.MOVABLE); lc.set_intensity(3.2)
    lc.set_light_color(unreal.LinearColor(1.0, 0.97, 0.92, 1))
    lc.set_editor_property("dynamic_shadow_distance_movable_light", 9000.0)
    lc.set_editor_property("dynamic_shadow_cascades", 3)
    fd = D(-0.4, -0.7, 0.6)
    fill = spawn(unreal.DirectionalLight, P(0, 0, 25), unreal.MathLibrary.make_rot_from_x(unreal.Vector(-fd.x, -fd.y, -fd.z)), "CF_Dunya_Isigi")
    fc = fill.light_component
    fc.set_mobility(unreal.ComponentMobility.MOVABLE); fc.set_intensity(0.12); fc.set_cast_shadows(False)
    fc.set_light_color(unreal.LinearColor(0.62, 0.72, 1.0, 1))
    try: fc.set_editor_property("atmosphere_sun_light_index", 1)
    except Exception: pass
    # amber lamps (pad posts + airlock), no shadows (cheap)
    for (x, y, z) in ((2.1, -9.9, 1.75), (9.9, -9.9, 1.75), (2.1, -2.1, 1.75), (9.9, -2.1, 1.75), (-1.6, 2.4, 2.65)):
        pl = spawn(unreal.PointLight, P(x, y, z), label="CF_Lamba")
        c = pl.point_light_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_intensity(8.0); c.set_attenuation_radius(650.0)
        c.set_light_color(unreal.LinearColor(1.0, 0.62, 0.25, 1)); c.set_cast_shadows(False)
    # post process: manual exposure, restrained bloom, subtle grain/vignette
    ppv = spawn(unreal.PostProcessVolume, P(0, 0, 0), label="CF_PostProcess")
    ppv.set_editor_property("unbound", True)
    s = ppv.get_editor_property("settings")
    for k, v in (("override_auto_exposure_method", True), ("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL),
                 ("override_auto_exposure_apply_physical_camera_exposure", True), ("auto_exposure_apply_physical_camera_exposure", False),
                 ("override_auto_exposure_bias", True), ("auto_exposure_bias", 0.0),
                 ("override_bloom_intensity", True), ("bloom_intensity", 0.45),
                 ("override_vignette_intensity", True), ("vignette_intensity", 0.35),
                 ("override_film_grain_intensity", True), ("film_grain_intensity", 0.12),
                 ("override_motion_blur_amount", True), ("motion_blur_amount", 0.0)):
        try: s.set_editor_property(k, v)
        except Exception as ex2: out["hata"].append("pp " + k + ": " + str(ex2))
    ppv.set_editor_property("settings", s)
    # world settings: simple flying pawn for the prototype, lunar gravity
    ws = UES.get_editor_world().get_world_settings()
    try: ws.set_editor_property("default_game_mode", unreal.GameModeBase.static_class())
    except Exception as ex2: out["hata"].append("gamemode: " + str(ex2))
    try:
        ws.set_editor_property("global_gravity_set", True); ws.set_editor_property("global_gravity_z", -162.0)
    except Exception as ex2: out["hata"].append("gravity: " + str(ex2))
    cam_l = P(*cam_o); tgt = P(*look_o)
    cam_r = unreal.MathLibrary.find_look_at_rotation(cam_l, tgt)
    spawn(unreal.PlayerStart, cam_l, unreal.Rotator(0, 0, cam_r.yaw), "CF_Baslangic")
    cam = spawn(unreal.CameraActor, cam_l, cam_r, "CF_Kamera")
    cam.camera_component.set_editor_property("field_of_view", 80.0)
    state["cam"] = cam
    UES.set_level_viewport_camera_info(cam_l, cam_r)
    LES.save_current_level()
    step({"harita": MAP, "kaydedildi": True, "kamera": [cam_l, cam_r]})
    return True

def tick(dt):
    try:
        state["t"] += dt
        if state["faz"] == 0 and state["t"] > 25.0:     # let shaders compile
            state["faz"] = 1; state["t"] = 0   # set first: screenshot call can re-enter tick
            unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, "CF_AyUssu_Editor_01.png", state["cam"])
            step("ekran_goruntusu: Saved/Screenshots/WindowsEditor/CF_AyUssu_Editor_01.png")
        elif state["faz"] == 1 and state["t"] > 4.0:
            LES.editor_request_begin_play(); step("PIE basladi"); state["faz"] = 2; state["t"] = 0
        elif state["faz"] == 2 and state["t"] > 6.0:
            state["dts"].append(dt)
            if state["t"] > 16.0:
                d = sorted(state["dts"]); n = len(d)
                fps = n / sum(d); low = 1.0 / d[int(n * 0.99) - 1] if n > 10 else 0
                out["pie_olcum"] = {"ortalama_fps": round(fps, 1), "yuzde1_dusuk_fps": round(low, 1), "kare": n,
                                    "not": "editor PIE (paketli degil); editor arka plandaysa ~8 FPS gorunur ve gecersizdir"}
                LES.editor_request_end_play(); state["faz"] = 3
                out["bitti"] = True; save()
                unreal.unregister_slate_post_tick_callback(state["h"])
    except Exception:
        out["hata"].append(traceback.format_exc()); out["bitti"] = True; save()
        unreal.unregister_slate_post_tick_callback(state["h"])

if __name__ == "__main__":
    try:
        if main():
            state["h"] = unreal.register_slate_post_tick_callback(tick)
    except Exception:
        out["hata"].append(traceback.format_exc()); out["bitti"] = True; save()
