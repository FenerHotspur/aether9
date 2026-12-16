# Cubic Frontier mini moon base - FIX pass 1 (run with CF_AyUssu_Mini open):
# re-import updated voxel meshes in place, relight (sun azimuth/intensity), reframe camera, screenshot, PIE FPS.
# Result: Saved/A9_CF_AyUssu_G1.json
import unreal, os, json, math, traceback, runpy

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
OUTF = os.path.join(PROJ, "Saved", "A9_CF_AyUssu_G1.json")
out = {"adimlar": [], "hata": [], "bitti": False}
def save():
    with open(OUTF, "w", encoding="utf-8") as f: json.dump(out, f, default=str, ensure_ascii=False, indent=1)
def step(s): out["adimlar"].append(s); save()

base = runpy.run_path(os.path.join(PROJ, "Tools", "CubicFrontier", "cf_ay_usu_kur.py"), run_name="cf_lib")
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
state = {"faz": 0, "t": 0.0, "dts": [], "h": None}

def actors():
    return {a.get_actor_label(): a for a in EAS.get_all_level_actors()}

def main():
    w = UES.get_editor_world()
    if "CF_AyUssu_Mini" not in w.get_path_name():
        out["hata"].append("CF_AyUssu_Mini acik degil: " + w.get_path_name()); out["bitti"] = True; save(); return False
    meshes = base["import_meshes"]()
    mat = base["make_material"]()
    for n, sm in meshes.items():
        sm.set_material(0, mat)
        if n.startswith("SM_CF_Arazi"):
            b = sm.get_editor_property("body_setup")
            if b: b.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        unreal.EditorAssetLibrary.save_loaded_asset(sm)
    step({"yeniden_ice_aktarildi": len(meshes)})
    A = actors()
    # original coords: x -> UE +X, y -> UE -Y (measured in kur run)
    P = lambda x, y, z: unreal.Vector(x * 100, -y * 100, z * 100)
    D = lambda x, y, z: (lambda v: unreal.Vector(v[0] / math.sqrt(sum(c * c for c in v)), v[1] / math.sqrt(sum(c * c for c in v)), v[2] / math.sqrt(sum(c * c for c in v))))((x, -y, z))
    sd = D(0.85, -0.35, 0.42)
    sun = A["CF_Gunes"]; sun.set_actor_rotation(unreal.MathLibrary.make_rot_from_x(unreal.Vector(-sd.x, -sd.y, -sd.z)), False)
    sun.light_component.set_intensity(5.0)
    sun.light_component.set_editor_property("forward_shading_priority", 1)
    A["CF_Dunya_Isigi"].light_component.set_editor_property("forward_shading_priority", 0)
    A["CF_Dunya_Isigi"].light_component.set_intensity(0.2)
    cam_o = (19.0, -23.0, 3.6); look_o = (-1.5, 1.0, 1.4)
    dn = (look_o[0] - cam_o[0], look_o[1] - cam_o[1]); l = math.hypot(*dn); dn = (dn[0] / l, dn[1] / l)
    A["CF_Dunya"].set_actor_location(P(cam_o[0] + dn[0] * 880 - 260, cam_o[1] + dn[1] * 880, 175.0), False, False)
    A["CF_Dunya"].set_actor_scale3d(unreal.Vector(2.2, 2.2, 2.2))
    cl = P(*cam_o); cr = unreal.MathLibrary.find_look_at_rotation(cl, P(*look_o))
    cam = A["CF_Kamera"]; cam.set_actor_location_and_rotation(cl, cr, False, False)
    cam.camera_component.set_editor_property("field_of_view", 70.0)
    A["CF_Baslangic"].set_actor_location_and_rotation(cl, unreal.Rotator(0, 0, cr.yaw), False, False)
    state["cam"] = cam
    UES.set_level_viewport_camera_info(cl, cr)
    LES.save_current_level()
    step({"isik_kamera_guncellendi": True})
    return True

def tick(dt):
    try:
        state["t"] += dt
        if state["faz"] == 0 and state["t"] > 20.0:
            state["faz"] = 1; state["t"] = 0
            unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, "CF_AyUssu_Editor_02.png", state["cam"])
            step("ekran: Saved/Screenshots/WindowsEditor/CF_AyUssu_Editor_02.png")
        elif state["faz"] == 1 and state["t"] > 4.0:
            state["faz"] = 2; state["t"] = 0; LES.editor_request_begin_play(); step("PIE")
        elif state["faz"] == 2 and state["t"] > 6.0:
            state["dts"].append(dt)
            if state["t"] > 16.0:
                state["faz"] = 3
                d = sorted(state["dts"]); n = len(d)
                out["pie_olcum"] = {"ortalama_fps": round(n / sum(d), 1), "yuzde1_dusuk_fps": round(1.0 / d[int(n * 0.99) - 1], 1), "kare": n, "not": "editor PIE"}
                LES.editor_request_end_play(); out["bitti"] = True; save()
                unreal.unregister_slate_post_tick_callback(state["h"])
    except Exception:
        out["hata"].append(traceback.format_exc()); out["bitti"] = True; save()
        unreal.unregister_slate_post_tick_callback(state["h"])

try:
    if main(): state["h"] = unreal.register_slate_post_tick_callback(tick)
except Exception:
    out["hata"].append(traceback.format_exc()); out["bitti"] = True; save()
