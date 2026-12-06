# DIS GOVDE BATCH: (1) DPS itki tuyu (AA9EnginePlume + M_A9_Plume), (2) dis govde icin golgesiz dolgu isigi (yalnizca isik kanali 1:
# kokpit ici ve arazi etkilenmez) + gunes parlama (specular) dengesi. Idempotent. Onceki degerler Saved/A9_Dis_Kur.json'a yazilir.
import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_Dis_Kur.json")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
mel = unreal.MaterialEditingLibrary; eal = unreal.EditorAssetLibrary
out = {"hata": [], "once": {}}
def dump(): json.dump(out, open(LOG, "w"), indent=1, ensure_ascii=False, default=str)
if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": out["hata"].append("yanlis harita"); dump(); raise SystemExit("A9")

# ---- 1a) malzeme
MP = "/Game/_Project/FX/M_A9_Plume"
if not eal.does_asset_exist(MP):
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_A9_Plume", "/Game/_Project/FX", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_ADDITIVE)
    m.set_editor_property("two_sided", True)
    E = lambda cls, x, y: mel.create_material_expression(m, cls, x, y)
    y = E(unreal.MaterialExpressionScalarParameter, -700, 0); y.set_editor_property("parameter_name", "Yogunluk"); y.set_editor_property("default_value", 1.0)
    c = E(unreal.MaterialExpressionVectorParameter, -700, -220); c.set_editor_property("parameter_name", "Renk"); c.set_editor_property("default_value", unreal.LinearColor(1.0, 0.60, 0.30, 1.0))
    fr = E(unreal.MaterialExpressionFresnel, -700, 220); fr.set_editor_property("exponent", 2.2)
    om = E(unreal.MaterialExpressionOneMinus, -500, 220); mel.connect_material_expressions(fr, "", om, "")
    df = E(unreal.MaterialExpressionDepthFade, -500, 400); df.set_editor_property("fade_distance_default", 80.0)
    m1 = E(unreal.MaterialExpressionMultiply, -350, -100); mel.connect_material_expressions(c, "", m1, "A"); mel.connect_material_expressions(y, "", m1, "B")
    m2 = E(unreal.MaterialExpressionMultiply, -200, 0); mel.connect_material_expressions(m1, "", m2, "A"); mel.connect_material_expressions(om, "", m2, "B")
    m3 = E(unreal.MaterialExpressionMultiply, -60, 100); mel.connect_material_expressions(m2, "", m3, "A"); mel.connect_material_expressions(df, "", m3, "B")
    mel.connect_material_property(m3, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m); eal.save_asset(MP)
    out["malzeme"] = "olusturuldu"
mat = unreal.load_asset(MP)

acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
S = acts.get("Aether9_Test")
OFS = unreal.Vector(-46.0, 40.0, -429.0)        # yeni govde/kokpit -> arac yerel (cm)
NOZUL_CIKIS_Z = 48.3                            # build_exterior: motor_etegi_zemin = 19 in, zemin = ayak tabani

# ---- 1b) itki tuyu aktoru
for a in list(acts.values()):
    if a.get_actor_label() in ("A9_Demo_Itki_Tuyu", "A9_Dis_Dolgu"): eas.destroy_actor(a)
cls = unreal.load_class(None, "/Script/Aether9.A9EnginePlume")
p = eas.spawn_actor_from_class(cls, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)); p.set_actor_label("A9_Demo_Itki_Tuyu")
p.attach_to_actor(S, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
p.root_component.set_editor_property("relative_location", unreal.Vector(OFS.x, OFS.y, OFS.z + NOZUL_CIKIS_Z))
p.root_component.set_editor_property("relative_rotation", unreal.Rotator(0, 0, 0))
p.get_editor_property("plume_mesh").set_material(0, mat)
p.tags = ["A9_Plume"]
out["tuy_yerel_cm"] = [OFS.x, OFS.y, OFS.z + NOZUL_CIKIS_Z]

# ---- 2) isik: gunes + dis govde dolgusu (isik kanali 1)
dirs = [a for a in acts.values() if isinstance(a, unreal.DirectionalLight)]
sun = None
for a in dirs:
    c = a.get_component_by_class(unreal.DirectionalLightComponent)
    row = {"siddet": c.get_editor_property("intensity"), "golge": c.get_editor_property("cast_shadows"), "spekuler": c.get_editor_property("specular_scale"), "rot": str(a.get_actor_rotation())}
    out["once"][a.get_actor_label()] = row
    if row["golge"] and (sun is None or row["siddet"] > sun[1]): sun = (a, row["siddet"])
if not sun: out["hata"].append("gunes yok"); dump(); raise SystemExit("A9")
sa, si = sun; sc = sa.get_component_by_class(unreal.DirectionalLightComponent)
out["gunes"] = sa.get_actor_label()
sc.set_editor_property("specular_scale", 0.70)               # folyo/krom parlamasi patlamasin
r = sa.get_actor_rotation()
f = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 0), unreal.Rotator(roll=0.0, pitch=-22.0, yaw=r.yaw + 180.0)); f.set_actor_label("A9_Dis_Dolgu")
fc = f.get_component_by_class(unreal.DirectionalLightComponent)
fc.set_mobility(unreal.ComponentMobility.MOVABLE)
fc.set_intensity(si * 0.10); fc.set_editor_property("cast_shadows", False); fc.set_editor_property("specular_scale", 0.0)
fc.set_light_color(unreal.LinearColor(0.78, 0.84, 1.0, 1.0))  # soguk, dunya isigi tonu
fc.set_editor_property("lighting_channels", unreal.LightingChannels(channel0=False, channel1=True, channel2=False))
try: fc.set_editor_property("atmosphere_sun_light", False)
except Exception: pass
out["dolgu"] = {"siddet": si * 0.10, "yaw": r.yaw + 180.0}
n = 0; mats = {}
for lab, a in acts.items():
    if not lab.startswith("A9_Demo_Dis_"): continue
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        c.set_editor_property("lighting_channels", unreal.LightingChannels(channel0=True, channel1=True, channel2=False)); n += 1
        for i in range(c.get_num_materials()):
            mi = c.get_material(i)
            if mi and mi.get_name() not in mats:
                try: mats[mi.get_name()] = [str(x) for x in unreal.MaterialEditingLibrary.get_scalar_parameter_names(mi)]
                except Exception: mats[mi.get_name()] = []
out["dis_bilesen"] = n; out["dis_malzemeler"] = mats
unreal.EditorLevelLibrary.save_current_level()
out["kaydedildi"] = True
dump()
