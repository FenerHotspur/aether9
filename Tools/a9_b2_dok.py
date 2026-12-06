# BATCH 2 on-inceleme (yalniz OKUR, kaydetmez): A9_Demo_Kokpit isik / post-process / gok durumunu doker. Cikti: Saved/A9_B2_Dok.json
import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_B2_Dok.json")
out = {"hata": [], "isik": [], "ppv": [], "diger": [], "mat": {}}
def dump(): json.dump(out, open(LOG, "w"), indent=1, ensure_ascii=False, default=str)
dump()
try:
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": les.load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
    w = ues.get_editor_world(); out["harita"] = w.get_name()
    acts = eas.get_all_level_actors(); S = None
    for a in acts:
        if a.get_actor_label() == "Aether9_Test": S = a
    def v(x): return [round(x.x, 1), round(x.y, 1), round(x.z, 1)]
    def g(o, p):
        try: return o.get_editor_property(p)
        except Exception as e: return "?"
    for a in acts:
        for c in a.get_components_by_class(unreal.LightComponentBase):
            loc = c.get_world_location()
            row = {"aktor": a.get_actor_label(), "sinif": c.get_class().get_name(), "etiket": [str(t) for t in a.tags], "mob": str(g(c, "mobility")), "siddet": g(c, "intensity"),
                   "birim": str(g(c, "intensity_units")), "yaricap": g(c, "attenuation_radius"), "renk": str(g(c, "light_color")), "golge": g(c, "cast_shadows"),
                   "gorunur": c.is_visible(), "sicaklik": [g(c, "use_temperature"), g(c, "temperature")], "dunya": v(loc), "rot": str(c.get_world_rotation()),
                   "ebeveyn": a.get_attach_parent_actor().get_actor_label() if a.get_attach_parent_actor() else None,
                   "ic_dis_koni": [g(c, "inner_cone_angle"), g(c, "outer_cone_angle")], "kaynak_yaricap": g(c, "source_radius"), "spec": g(c, "specular_scale"),
                   "gizli": a.is_hidden_ed()}
            if S: row["arac_yerel"] = v(unreal.MathLibrary.inverse_transform_location(S.get_actor_transform(), loc))
            out["isik"].append(row)
        if isinstance(a, unreal.PostProcessVolume):
            s = a.settings; d = {"aktor": a.get_actor_label(), "sinirsiz": g(a, "unbound"), "oncelik": g(a, "priority"), "agirlik": g(a, "blend_weight"), "etkin": g(a, "enabled")}
            for p in ("auto_exposure_method", "auto_exposure_bias", "auto_exposure_min_brightness", "auto_exposure_max_brightness", "auto_exposure_apply_physical_camera_exposure",
                      "bloom_intensity", "bloom_threshold", "bloom_method", "vignette_intensity", "film_grain_intensity", "lens_flare_intensity", "scene_fringe_intensity",
                      "film_slope", "film_toe", "film_shoulder", "film_black_clip", "film_white_clip", "color_saturation", "color_contrast", "color_gamma", "color_gain",
                      "white_temp", "white_tint", "ambient_occlusion_intensity", "ambient_occlusion_radius", "camera_iso", "camera_shutter_speed", "depth_of_field_fstop",
                      "sharpen", "tone_curve_amount", "color_grading_intensity"):
                d[p] = [g(s, "override_" + p), str(g(s, p))]
            d["blendables"] = str(g(s, "weighted_blendables"))
            out["ppv"].append(d)
        cn = a.get_class().get_name()
        if cn in ("SkyAtmosphere", "ExponentialHeightFog", "SkyLight", "DirectionalLight", "VolumetricCloud", "CameraActor", "CineCameraActor", "LightmassImportanceVolume", "SphereReflectionCapture", "BoxReflectionCapture"):
            out["diger"].append([a.get_actor_label(), cn, v(a.get_actor_location()), str(a.get_actor_rotation()), a.is_hidden_ed()])
    # kokpit kabugu ve panel malzemeleri (parlama kaynagi): ad + skaler/vektor parametreler
    mats = {}
    for a in acts:
        lab = a.get_actor_label()
        if not ("A9_Demo" in lab or "Kokpit" in lab or "K3D" in lab): continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible(): continue
            for m in c.get_materials():
                if m: mats.setdefault(m.get_path_name(), 0); mats[m.get_path_name()] += 1
    MEL = unreal.MaterialEditingLibrary
    for p, n in sorted(mats.items(), key=lambda kv: -kv[1])[:40]:
        m = unreal.load_asset(p.split(".")[0]); d = {"adet": n, "sinif": m.get_class().get_name()}
        if isinstance(m, unreal.MaterialInstanceConstant):
            d["ebeveyn"] = str(m.get_editor_property("parent").get_name()) if m.get_editor_property("parent") else None
            try:
                d["skaler"] = {str(k): round(MEL.get_material_instance_scalar_parameter_value(m, k), 3) for k in MEL.get_scalar_parameter_names(m)}
                d["vektor"] = {str(k): str(MEL.get_material_instance_vector_parameter_value(m, k)) for k in MEL.get_vector_parameter_names(m)}
            except Exception as e: d["hata"] = str(e)
        out["mat"][p] = d
    for cv in ("r.DefaultFeature.AutoExposure.Method", "r.DefaultFeature.Bloom", "r.EyeAdaptation.ExponentialTransitionDistance", "r.Tonemapper.Sharpen", "r.DynamicGlobalIlluminationMethod", "r.ReflectionMethod", "r.AllowStaticLighting"):
        try: out.setdefault("cvar", {})[cv] = unreal.SystemLibrary.get_console_variable_string_value(cv)
        except Exception as e: out.setdefault("cvar", {})[cv] = "?" + str(e)[:50]
    out["bitti"] = True
except Exception:
    import traceback; out["hata"].append(traceback.format_exc())
dump(); unreal.log("A9_B2_DOK_BITTI")
