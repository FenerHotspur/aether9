# Ay ortamı envanteri: harita aktörleri, güneş, arazi parçaları, malzemeler. Yalnız okur. Çıktı: Saved/A9_ay_dok.json
import unreal, json, os, traceback
P = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); R = {"hata": []}
try:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    for a in acts:
        n = a.get_actor_label(); c = a.get_class().get_name(); loc = a.get_actor_location(); rot = a.get_actor_rotation()
        if "Light" in c or "PostProcess" in c or n.startswith("Ay_") or "Ay" in n or "Gok" in n or "Dunya" in n or "Yildiz" in n:
            d = {"sinif": c, "konum": [loc.x, loc.y, loc.z], "donus_pyr": [rot.pitch, rot.yaw, rot.roll], "olcek": a.get_actor_scale3d().x}
            for comp in a.get_components_by_class(unreal.LightComponent):
                for k in ("intensity", "light_source_angle", "dynamic_shadow_distance_movable_light", "dynamic_shadow_cascades", "mobility", "distance_field_shadow_distance", "use_ray_traced_distance_field_shadows", "shadow_sharpen", "cast_shadows"):
                    try: d[k] = str(comp.get_editor_property(k))
                    except Exception: pass
            for comp in a.get_components_by_class(unreal.StaticMeshComponent):
                m = comp.static_mesh
                if m: d["mesh"] = m.get_path_name(); d["ucgen"] = [m.get_num_triangles(i) for i in range(m.get_num_lods())]; d["mat"] = [x.get_path_name() if x else None for x in comp.get_materials()]; d["carpisma"] = str(comp.get_collision_profile_name()); d["golge"] = comp.get_editor_property("cast_shadow"); d["mobilite"] = str(comp.get_editor_property("mobility"))
            R.setdefault("aktor", {})[n] = d
    MEL = unreal.MaterialEditingLibrary
    for mp in ("/Game/_Project/Art/Materials/Ay/MI_A9_Regolit",):
        mi = unreal.load_asset(mp); b = mi.get_editor_property("parent"); R["mi"] = {"ebeveyn": b.get_path_name()}
        for k in MEL.get_scalar_parameter_names(mi): R["mi"][str(k)] = MEL.get_material_instance_scalar_parameter_value(mi, k)
        for k in MEL.get_vector_parameter_names(mi): v = MEL.get_material_instance_vector_parameter_value(mi, k); R["mi"][str(k)] = [v.r, v.g, v.b, v.a]
        for k in MEL.get_texture_parameter_names(mi): t = MEL.get_material_instance_texture_parameter_value(mi, k); R["mi"][str(k)] = t.get_path_name() if t else None
        mat = mi.get_base_material(); R["dugum"] = MEL.get_num_material_expressions(mat)
        R["doku"] = [str(t.get_path_name()) for t in MEL.get_used_textures(mat)] if hasattr(MEL, "get_used_textures") else []
except Exception: R["hata"].append(traceback.format_exc())
json.dump(R, open(os.path.join(P, "Saved", "A9_ay_dok.json"), "w"), indent=1, default=str)
