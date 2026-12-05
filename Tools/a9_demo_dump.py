# Acik haritayi (baslangicta L_Test) salt okunur dok: aktorler, siniflar, baglanti, donusum, salter kimlikleri, bilesen meshleri.
import unreal, json, os
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = ues.get_editor_world(); out = {"harita": w.get_name(), "aktorler": []}
def v(x): return [round(x.x, 2), round(x.y, 2), round(x.z, 2)]
def r(x): return [round(x.pitch, 2), round(x.yaw, 2), round(x.roll, 2)]
ws = w.get_world_settings()
try: out["gm_override"] = str(ws.get_editor_property("default_game_mode"))
except Exception as e: out["gm_override"] = str(e)[:60]
for a in eas.get_all_level_actors():
    par = a.get_attach_parent_actor()
    d = {"ad": a.get_actor_label(), "sinif": a.get_class().get_name(), "ust": par.get_actor_label() if par else None,
         "konum": v(a.get_actor_location()), "rot": r(a.get_actor_rotation()), "olcek": v(a.get_actor_scale3d()), "tag": [str(t) for t in a.tags]}
    if a.root_component and par:
        d["rel_konum"] = v(a.root_component.get_editor_property("relative_location")); d["rel_rot"] = r(a.root_component.get_editor_property("relative_rotation"))
    for k in ("switch_id", "switch_type", "motion_axis", "key", "digit", "legend", "binding"):
        try:
            val = a.get_editor_property(k); d[k] = v(val) if isinstance(val, unreal.Vector) else str(val)
        except Exception: pass
    comps = []
    for c in a.get_components_by_class(unreal.SceneComponent):
        e = {"ad": c.get_name(), "sinif": c.get_class().get_name()}
        if isinstance(c, unreal.StaticMeshComponent) and c.static_mesh: e["mesh"] = c.static_mesh.get_path_name(); e["gorunur"] = bool(c.is_visible())
        if a.get_class().get_name().startswith(("BP_", "Spacecraft")) or "Pawn" in a.get_class().get_name():
            e["rel"] = v(c.get_editor_property("relative_location"))
        comps.append(e)
    if len(comps) < 40: d["bilesen"] = comps
    else: d["bilesen_say"] = len(comps)
    out["aktorler"].append(d)
json.dump(out, open(os.path.join(PROJ, "Saved", f"A9_Dok_{w.get_name()}.json"), "w"), indent=1, ensure_ascii=False)
unreal.log(f"A9_DOK {w.get_name()} {len(out['aktorler'])}")
