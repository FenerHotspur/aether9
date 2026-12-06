# PART 1/3 on-inceleme (yalniz OKUR, kaydetmez): A9_Demo_Kokpit'teki tum isiklarin GUNCEL durumu + kokpit aktorlerinin arac-yerel konumlari.
# Cikti: Saved/A9_P1_Dok.json
import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_P1_Dok.json")
out = {"hata": [], "isik": [], "aktor": [], "ppv": []}
def dump(): json.dump(out, open(LOG, "w"), indent=1, ensure_ascii=False, default=str)
dump()
try:
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    out["pie_acik"] = bool(unreal.EditorLevelLibrary.get_game_world())
    out["kirli_harita"] = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    out["kirli_icerik"] = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
    out["harita_once"] = ues.get_editor_world().get_name()
    if out["harita_once"] != "A9_Demo_Kokpit" and not out["kirli_harita"] and not out["pie_acik"]: les.load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
    out["harita"] = ues.get_editor_world().get_name()
    acts = eas.get_all_level_actors(); S = None
    for a in acts:
        if a.get_actor_label() == "Aether9_Test": S = a
    T = S.get_actor_transform() if S else None
    def v(x): return [round(x.x, 1), round(x.y, 1), round(x.z, 1)]
    def g(o, p):
        try: return o.get_editor_property(p)
        except Exception: return "?"
    def loc(p): return v(unreal.MathLibrary.inverse_transform_location(T, p)) if T else v(p)
    for a in acts:
        for c in a.get_components_by_class(unreal.LightComponentBase):
            col = g(c, "light_color"); r = c.get_world_rotation()
            out["isik"].append({"aktor": a.get_actor_label(), "sinif": c.get_class().get_name(), "mob": str(g(c, "mobility")), "siddet": g(c, "intensity"),
                "birim": str(g(c, "intensity_units")), "yaricap": g(c, "attenuation_radius"), "renk": [col.r, col.g, col.b] if col != "?" else "?", "golge": g(c, "cast_shadows"),
                "gorunur": c.is_visible(), "yerel": loc(c.get_world_location()), "rot": [round(r.pitch, 1), round(r.yaw, 1), round(r.roll, 1)],
                "ebeveyn": a.get_attach_parent_actor().get_actor_label() if a.get_attach_parent_actor() else None,
                "koni": [g(c, "inner_cone_angle"), g(c, "outer_cone_angle")], "kaynak_yaricap": g(c, "source_radius"), "spec": g(c, "specular_scale"),
                "gizli": a.is_hidden_ed(), "etiket": [str(t) for t in a.tags]})
        if isinstance(a, unreal.PostProcessVolume):
            s = a.settings; d = {"aktor": a.get_actor_label()}
            for p in ("auto_exposure_bias", "auto_exposure_min_brightness", "auto_exposure_max_brightness", "bloom_intensity", "bloom_threshold", "vignette_intensity", "film_toe", "film_slope"):
                d[p] = [g(s, "override_" + p), str(g(s, p))]
            out["ppv"].append(d)
        if T:
            o, e = a.get_actor_bounds(False); l = unreal.MathLibrary.inverse_transform_location(T, o)
            if abs(l.x) < 260 and abs(l.y) < 260 and abs(l.z) < 260 and max(e.x, e.y, e.z) < 400:
                out["aktor"].append([a.get_actor_label(), a.get_class().get_name(), v(l), v(e)])
    out["arac"] = [v(S.get_actor_location()), str(S.get_actor_rotation())] if S else None
    out["bitti"] = True
except Exception:
    import traceback; out["hata"].append(traceback.format_exc())
dump(); unreal.log("A9_P1_DOK_BITTI")
