# PART 2/3 on-inceleme (yalniz OKUR, kaydetmez): A9_Demo_Kokpit ic kokpit aktorlerinin malzeme yuvalari + malzeme/ebeveyn parametreleri + kullanilan dokular.
# Cikti: Saved/A9_P2_Dok.json
import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_P2_Dok.json")
out = {"hata": [], "aktor": [], "mat": {}}
def dump(): json.dump(out, open(LOG, "w"), indent=1, ensure_ascii=False, default=str)
dump()
try:
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); MEL = unreal.MaterialEditingLibrary; ML = unreal.MathLibrary
    out["kirli_harita"] = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit" and not out["kirli_harita"]: les.load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
    out["harita"] = ues.get_editor_world().get_name()
    acts = eas.get_all_level_actors(); S = [a for a in acts if a.get_actor_label() == "Aether9_Test"][0]; T = S.get_actor_transform()
    def v(x): return [round(x.x, 1), round(x.y, 1), round(x.z, 1)]
    mats = {}
    for a in acts:
        rows = []
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = c.get_editor_property("static_mesh")
            if not sm or not c.is_visible(): continue
            o, e, r = unreal.SystemLibrary.get_component_bounds(c); l = ML.inverse_transform_location(T, o)
            ms = [m.get_path_name().split(".")[0] if m else None for m in c.get_materials()]
            for m in ms:
                if m: mats[m] = mats.get(m, 0) + 1
            rows.append({"mesh": sm.get_path_name().split(".")[0], "yerel": v(l), "yari": v(e), "mat": ms, "ust_yazim": [bool(x) for x in c.get_editor_property("override_materials")]})
        if rows: out["aktor"].append({"ad": a.get_actor_label(), "sinif": a.get_class().get_name(), "ebeveyn": a.get_attach_parent_actor().get_actor_label() if a.get_attach_parent_actor() else None, "bilesen": rows})
    def mat_dok(p, derin=0):
        if p in out["mat"] or derin > 4: return
        m = unreal.load_asset(p)
        if not m: out["mat"][p] = {"hata": "yuklenemedi"}; return
        d = {"sinif": m.get_class().get_name(), "adet": mats.get(p, 0)}; out["mat"][p] = d
        try:
            d["skaler_ad"] = [str(k) for k in MEL.get_scalar_parameter_names(m)]; d["vektor_ad"] = [str(k) for k in MEL.get_vector_parameter_names(m)]
            d["doku_ad"] = [str(k) for k in MEL.get_texture_parameter_names(m)]; d["anahtar_ad"] = [str(k) for k in MEL.get_static_switch_parameter_names(m)]
        except Exception as e: d["ad_hata"] = str(e)[:150]
        if isinstance(m, unreal.MaterialInstanceConstant):
            par = m.get_editor_property("parent"); d["ebeveyn"] = par.get_path_name().split(".")[0] if par else None
            try:
                d["skaler"] = {k: round(MEL.get_material_instance_scalar_parameter_value(m, k), 4) for k in d["skaler_ad"]}
                d["vektor"] = {}
                for k in d["vektor_ad"]:
                    c = MEL.get_material_instance_vector_parameter_value(m, k); d["vektor"][k] = [round(c.r, 4), round(c.g, 4), round(c.b, 4)]
                d["doku"] = {}
                for k in d["doku_ad"]:
                    t = MEL.get_material_instance_texture_parameter_value(m, k); d["doku"][k] = t.get_path_name().split(".")[0] if t else None
                d["ustyazilan_skaler"] = [str(x.parameter_info.name) for x in m.get_editor_property("scalar_parameter_values")]
                d["ustyazilan_vektor"] = [str(x.parameter_info.name) for x in m.get_editor_property("vector_parameter_values")]
            except Exception as e: d["deger_hata"] = str(e)[:150]
            if d.get("ebeveyn"): mat_dok(d["ebeveyn"], derin + 1)
        else:
            try:
                d["skaler"] = {k: round(MEL.get_material_default_scalar_parameter_value(m, k), 4) for k in d["skaler_ad"]}
                d["ifade_sayisi"] = MEL.get_num_material_expressions(m)
                d["doku"] = {k: (lambda t: t.get_path_name().split(".")[0] if t else None)(MEL.get_material_default_texture_parameter_value(m, k)) for k in d["doku_ad"]}
                d["golgeleme"] = str(m.get_editor_property("shading_model")); d["karisim"] = str(m.get_editor_property("blend_mode"))
            except Exception as e: d["deger_hata"] = str(e)[:150]
        try:
            tx = MEL.get_used_textures(m) if hasattr(MEL, "get_used_textures") else []
            d["kullanilan_doku"] = [[t.get_path_name().split(".")[0], t.blueprint_get_size_x(), t.blueprint_get_size_y(), str(t.get_editor_property("compression_settings")), bool(t.get_editor_property("srgb"))] for t in tx]
        except Exception as e: d["doku_hata"] = str(e)[:150]
    for p in sorted(mats, key=lambda k: -mats[k]): mat_dok(p)
    out["bitti"] = True
except Exception:
    import traceback; out["hata"].append(traceback.format_exc())
dump(); unreal.log("A9_P2_DOK_BITTI")
