import unreal, json, os
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); out = {}
for n in ("SM_A9_KE_FDAI_1_CDR_Top", "SM_A9_KE_DSKY_Tus_VERB", "SM_A9_K_K04_DSKY"):
    p = ("/Game/_Project/Cockpit/v3/Etkilesim/" if "_KE_" in n else "/Game/_Project/Cockpit/v3/") + n
    sm = unreal.load_asset(p)
    if sm:
        b = sm.get_bounds(); out[n] = {"orijin": [b.origin.x, b.origin.y, b.origin.z], "kutu": [b.box_extent.x, b.box_extent.y, b.box_extent.z]}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    l = a.get_actor_label()
    if l in ("A9_KE_FDAI_1_CDR_Top", "A9_KE_DSKY_Tus_VERB"):
        o, e = a.get_actor_bounds(False); out[l] = {"konum": [a.get_actor_location().x, a.get_actor_location().y, a.get_actor_location().z], "olcek": [a.get_actor_scale3d().x], "sinir_orijin": [o.x, o.y, o.z], "sinir": [e.x, e.y, e.z], "gizli": a.is_hidden_ed()}
g = unreal.load_asset("/Game/_Project/Exterior/LM/SM_A9_LM_Govde")
out["govde_yuvalar"] = [(str(s.material_slot_name), s.material_interface.get_name() if s.material_interface else None) for s in g.static_materials] if g else None
json.dump(out, open(os.path.join(PROJ, "Saved", "A9_Kokpit_Tani.json"), "w"), indent=1)
unreal.log("A9_TANI " + json.dumps(out)[:1500])
