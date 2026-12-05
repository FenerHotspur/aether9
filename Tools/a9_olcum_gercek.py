# Aether-9: kokpitin GERÇEK ölçümü (Play'de çalışır). Çıktı: cockpit_real_measurements.json (proje kökü)
# Uzay: araç yereli (araç kökü = 0,0,0; X ileri, Y sağ, Z yukarı; cm). Her bileşen için:
#   konum, dönüş (pitch/yaw/roll), birim eksenler (x/y/z), ölçek, yerel mesh sınırı (min/max) ve araç uzayında
#   8 köşe (yönlü sınır kutusu, OBB) + eksen hizalı sınır (AABB). Metin bileşenleri için dünya sınırı.
# Pilot gözü: baş merkezlenip 1.5 sn beklendikten sonra kamera bileşeninin konumu, bakış yönü ve FOV.
import os, json, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
OUT = os.path.join(PROJ, "cockpit_real_measurements.json")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
craft = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9.SpacecraftActor"))[0]
CT = craft.get_actor_transform()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
GROUPS = {
    "DSKY": ["K3D_DSKY_Govde", "K3D_DSKY_Ekran", "K3D_DSKY_Yazi", "K3D_DSKY_Kaide", "DSKY_*"],
    "UyariMatrisi": ["K3D_UyariPanel", "K3D_UyariMatrisi_Cerceve", "K3D_UyariYazi_*"],
    "FDAI": ["K3D_FDAI"],
    "CRT_Sol": ["K3D_CRT_Sol", "K3D_CRT_Sol_Cerceve"],
    "CRT_Sag": ["K3D_CRT_Sag", "K3D_CRT_Sag_Cerceve"],
    # enstrümanların taşıyıcıları ve engeller (kabuk bunlara göre hesaplanır, taşınmaz)
    "AnaPanel": ["K3D_AnaPanel"], "AnaAlarm": ["K3D_AnaAlarm_Govde", "K3D_AnaAlarmPanel", "K3D_AlarmYazi"],
    "Kadranlar": ["K3D_Kadran_*_Govde", "K3D_Gosterge_*", "K3D_Detay_Kadran_*"],
    "SalterRafi": ["K3D_SalterRafi", "Salter_*", "K3D_Detay_Salter_*"],
    "SolKonsol": ["K3D_SolKonsol"], "SagKonsol": ["K3D_SagKonsol"],
    "Koltuk": ["K3D_KoltukOturak", "K3D_KoltukSirt"],
}
def match(lab, pat):
    if pat.endswith("*") and pat.count("*") == 1: return lab.startswith(pat[:-1])
    if "*" in pat:
        a, b = pat.split("*", 1); return lab.startswith(a) and lab.endswith(b)
    return lab == pat
def v3(v): return [round(v.x, 3), round(v.y, 3), round(v.z, 3)]
def comp_rec(c):
    rel = c.get_world_transform().make_relative(CT)
    r = rel.rotation.rotator()
    rec = {"bilesen": c.get_name(), "konum": v3(rel.translation), "donus_pyr": [round(r.pitch, 3), round(r.yaw, 3), round(r.roll, 3)],
           "olcek": v3(rel.scale3d),
           "eksen_x": v3(rel.transform_direction(unreal.Vector(1, 0, 0))), "eksen_y": v3(rel.transform_direction(unreal.Vector(0, 1, 0))), "eksen_z": v3(rel.transform_direction(unreal.Vector(0, 0, 1)))}
    sm = getattr(c, "static_mesh", None) if isinstance(c, unreal.StaticMeshComponent) else None
    if sm is not None:
        b = sm.get_bounding_box(); rec["mesh"] = sm.get_name(); rec["yerel_min"] = v3(b.min); rec["yerel_max"] = v3(b.max)
        corners = []
        for x in (b.min.x, b.max.x):
            for y in (b.min.y, b.max.y):
                for z in (b.min.z, b.max.z):
                    corners.append(v3(rel.transform_location(unreal.Vector(x, y, z))))
        rec["obb_kose"] = corners
    else:
        o, e = c.get_owner().get_actor_bounds(False, True)   # metin vb.: sahibinin dünya sınırı -> 8 köşe araç uzayına
        rec["obb_kose"] = [v3(CT.inverse_transform_location(unreal.Vector(o.x + sx * e.x, o.y + sy * e.y, o.z + sz * e.z)))
                           for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    xs = [p[0] for p in rec["obb_kose"]]; ys = [p[1] for p in rec["obb_kose"]]; zs = [p[2] for p in rec["obb_kose"]]
    rec["aabb"] = [[round(min(xs), 3), round(min(ys), 3), round(min(zs), 3)], [round(max(xs), 3), round(max(ys), 3), round(max(zs), 3)]]
    return rec
S = {"t": 0.0, "done": False}
def measure():
    out = {"aciklama": "Aether9 kokpit gerçek ölçüm; uzay = araç yereli, cm, X ileri Y sağ Z yukarı (UE)",
           "arac_dunya": {"konum": v3(CT.translation), "donus_pyr": [CT.rotation.rotator().pitch, CT.rotation.rotator().yaw, CT.rotation.rotator().roll]},
           "goz": {}, "gruplar": {}}
    cam = pawn.get_component_by_class(unreal.CameraComponent)
    ct = cam.get_world_transform().make_relative(CT)
    out["goz"] = {"konum": v3(ct.translation), "bakis": v3(ct.transform_direction(unreal.Vector(1, 0, 0))), "yukari": v3(ct.transform_direction(unreal.Vector(0, 0, 1))),
                  "fov": round(cam.get_editor_property("field_of_view"), 2),
                  "dinlenme_egimi": round(pawn.get_editor_property("rest_head_pitch"), 2)}
    acts = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
    for g, pats in GROUPS.items():
        recs = []
        for a in acts:
            try: lab = a.get_actor_label()
            except Exception: continue
            if not any(match(lab, p) for p in pats): continue
            for c in a.get_components_by_class(unreal.PrimitiveComponent):
                if not c.is_visible(): continue
                if isinstance(c, unreal.InstancedStaticMeshComponent): continue
                if isinstance(c, unreal.TextRenderComponent): continue   # yüzey etiketleri: gövde sınırının içinde, ayrı ölçülmez
                r = comp_rec(c); r["aktor"] = lab; recs.append(r)
        if recs:
            allc = [p for r in recs for p in r["obb_kose"]]
            out["gruplar"][g] = {"aabb": [[round(min(p[i] for p in allc), 3) for i in range(3)], [round(max(p[i] for p in allc), 3) for i in range(3)]],
                                 "bilesenler": recs}
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def tick(dt):
    S["t"] += dt
    if S["t"] < 0.2: return
    if S["t"] < 0.3 and not S.get("rc"):
        S["rc"] = True; pawn.recenter_head(); return
    if S["t"] > 1.8 and not S["done"]:
        S["done"] = True
        unreal.unregister_slate_post_tick_callback(unreal._a9_olc)
        measure()
unreal._a9_olc = unreal.register_slate_post_tick_callback(tick)
