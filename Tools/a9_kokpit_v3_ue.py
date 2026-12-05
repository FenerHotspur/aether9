# Aether9 KOKPIT v3 -> UE5: import, malzemeler, A9_Kokpit_Test haritasi, etkilesim aktorleri, isiklar, oyuncu baslangici,
# goz konumundan gorunurluk isin testi, 10 kamera goruntusu + PIE birinci sahis testi. L_Test'e DOKUNMAZ.
import unreal, os, json, glob, math

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SRC = os.path.join(PROJ, "Kaynak_Varliklar", "Blender", "Aether9_Kokpit", "UE")
DST = "/Game/_Project/Cockpit/v3"; DSTE = DST + "/Etkilesim"; MATP = DST + "/Malzeme"
EXT_MAT = "/Game/_Project/Exterior/LM/Malzeme"
SRC_MAP, MAP = "/Game/_Project/Maps/A9_Dis_Test", "/Game/_Project/Maps/A9_Kokpit_Ic_Test"
LOG = os.path.join(PROJ, "Saved", "A9_Kokpit_v3_UE.json")
rep = {"hata": [], "statik": {}, "etkilesim_aktor": 0, "gorunurluk": [], "pie": {}}
at = unreal.AssetToolsHelpers.get_asset_tools(); mel = unreal.MaterialEditingLibrary; eal = unreal.EditorAssetLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
import subprocess
def git(*a):
    try: return subprocess.run(["git"] + list(a), cwd=PROJ, capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception as e: return "git hata " + str(e)[:80]
# 0) HARITA ONCE: hicbir sey kirlenmeden A9_Kokpit_Ic_Test'e gec (L_Test asla kaydedilmez)
rep["git_once"] = git("status", "--porcelain", "--", "Content/_Project/Maps")
_dirty0 = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
if _dirty0:
    rep["hata"].append("acik harita kirli, kaydedilmeden durduruldu: " + ",".join(_dirty0)); json.dump(rep, open(LOG, "w"), indent=1, ensure_ascii=False)
    raise SystemExit("A9: kirli harita")
# not: duplicate_asset ile kopyalanan dunya bozuk cikti (load_level'da "World Memory Leaks" cokmesi) ->
# kaynak haritayi ac, "farkli kaydet" ile yeni harita yap; A9_Dis_Test diskte degismez.
_maps = os.path.join(PROJ, "Content", "_Project", "Maps")
for _f in ("A9_Kokpit_Test.umap", "A9_Kokpit_Test_BuiltData.uasset"):   # bu gorevde olusan bozuk kopya
    try:
        if os.path.exists(os.path.join(_maps, _f)): os.remove(os.path.join(_maps, _f)); rep.setdefault("silinen_bozuk", []).append(_f)
    except Exception as e: rep["hata"].append("bozuk kopya silinemedi " + str(e)[:80])
if os.path.exists(os.path.join(_maps, "A9_Kokpit_Ic_Test.umap")):
    les.load_level(MAP)
else:   # yalniz ilk kez: kopya kaydedilir, betik durur; sonraki temiz oturum yeni haritayi acar
    les.load_level(SRC_MAP)
    rep["harita_olusturuldu"] = bool(unreal.EditorLoadingAndSavingUtils.save_map(ues.get_editor_world(), MAP))
    json.dump(rep, open(LOG, "w"), indent=1, ensure_ascii=False); raise SystemExit("A9: harita olusturuldu, editoru yeniden baslat")
if not ues.get_editor_world().get_name() == "A9_Kokpit_Ic_Test":
    rep["hata"].append("yanlis harita acik: " + ues.get_editor_world().get_name()); json.dump(rep, open(LOG, "w"), indent=1, ensure_ascii=False)
    raise SystemExit("A9: yanlis harita")
for _m in ("L_Test", "A9_Dis_Test"):   # onceki calismalarin istemeden kaydettigi haritalari git'teki orijinaline dondur
    if f"Maps/{_m}.umap" in rep["git_once"]:
        rep[f"geri_{_m}"] = git("checkout", "--", f"Content/_Project/Maps/{_m}.umap") or "ok"
rep["git_sonra"] = git("status", "--porcelain", "--", "Content/_Project/Maps")
rep["acik_dunya"] = ues.get_editor_world().get_path_name(); json.dump(rep, open(LOG, "w"), indent=1, ensure_ascii=False)

def fbx_task(f, dest, combine=True, absolute=True):
    ui = unreal.FbxImportUI(); ui.import_mesh = True; ui.import_as_skeletal = False; ui.import_materials = True; ui.import_textures = False
    ui.import_animations = False; ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    sd = ui.static_mesh_import_data; sd.combine_meshes = combine; sd.auto_generate_collision = False; sd.generate_lightmap_u_vs = True
    sd.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    try: sd.transform_vertex_to_absolute = absolute
    except Exception as e: rep["hata"].append("transform_vertex_to_absolute " + str(e)[:60])
    try: sd.build_nanite = False
    except Exception: pass
    t = unreal.AssetImportTask(); t.filename = f; t.destination_path = dest; t.automated = True; t.save = True; t.replace_existing = True; t.options = ui
    return t

# ---------------------------------------------------------------- 1) ana malzemeler (emisif + cam)
def master(name, build):
    p = f"{MATP}/{name}"
    if eal.does_asset_exist(p): return unreal.load_asset(p)
    m = at.create_asset(name, MATP, unreal.Material, unreal.MaterialFactoryNew()); build(m); mel.recompile_material(m); eal.save_loaded_asset(m); return m
def E(m, cls, x, y): return mel.create_material_expression(m, cls, x, y)
def build_isik(m):
    col = E(m, unreal.MaterialExpressionVectorParameter, -600, 0); col.set_editor_property("parameter_name", "Color"); col.set_editor_property("default_value", unreal.LinearColor(1, 0.6, 0.1, 1))
    em = E(m, unreal.MaterialExpressionScalarParameter, -600, 150); em.set_editor_property("parameter_name", "Emissive"); em.set_editor_property("default_value", 2.0)
    mu = E(m, unreal.MaterialExpressionMultiply, -350, 100); mel.connect_material_expressions(col, "", mu, "A"); mel.connect_material_expressions(em, "", mu, "B")
    r = E(m, unreal.MaterialExpressionScalarParameter, -600, 260); r.set_editor_property("parameter_name", "Roughness"); r.set_editor_property("default_value", 0.3)
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR); mel.connect_material_property(mu, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
def build_cam(m):
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    try: m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE)
    except Exception: pass
    op = E(m, unreal.MaterialExpressionScalarParameter, -500, 0); op.set_editor_property("parameter_name", "Opacity"); op.set_editor_property("default_value", 0.10)
    c = E(m, unreal.MaterialExpressionConstant3Vector, -500, -150); c.set_editor_property("constant", unreal.LinearColor(0.85, 0.9, 0.95, 1))
    r = E(m, unreal.MaterialExpressionConstant, -500, 120); r.set_editor_property("r", 0.04)
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR); mel.connect_material_property(op, "", unreal.MaterialProperty.MP_OPACITY)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
M_ISIK = master("M_A9_Ic_Isik", build_isik); M_CAM = master("M_A9_Ic_Cam", build_cam)
M_PBR = unreal.load_asset(f"{EXT_MAT}/M_A9_Dis_PBR")
TX = {n: unreal.load_asset(f"/Game/_Project/Exterior/LM/Dokular/{n}") for n in ("T_A9_MLI_N", "T_A9_MLI_M", "T_A9_Alu_N", "T_A9_Alu_M")}

def mi(name, parent, vec=None, sc=None, tex=None):
    p = f"{MATP}/MI_A9_{name}"
    m = unreal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(f"MI_A9_{name}", MATP, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(m, parent)
    for k, v in (vec or {}).items(): mel.set_material_instance_vector_parameter_value(m, k, unreal.LinearColor(*v, 1))
    for k, v in (sc or {}).items(): mel.set_material_instance_scalar_parameter_value(m, k, v)
    for k, v in (tex or {}).items(): mel.set_material_instance_texture_parameter_value(m, k, TX[v])
    mel.update_material_instance(m); eal.save_loaded_asset(m); return m
def pbr(n, a, b, me, r0, r1, til=3.0, ns=0.3, cav=0.1, t="alu"):
    return mi(n, M_PBR, {"ColorA": a, "ColorB": b}, {"Metallic": me, "RoughMin": r0, "RoughMax": r1, "Tiling": til, "NormalStrength": ns, "Cavity": cav},
              {"NormalTex": "T_A9_MLI_N" if t == "mli" else "T_A9_Alu_N", "MaskTex": "T_A9_MLI_M" if t == "mli" else "T_A9_Alu_M"})
MI = {
 "Ic_Panel_Gri": pbr("Ic_Panel_Gri", (0.30, 0.31, 0.32), (0.27, 0.28, 0.29), 0.0, 0.55, 0.68, 3, 0.25),
 "Ic_Yuz_Siyah": pbr("Ic_Yuz_Siyah", (0.02, 0.02, 0.022), (0.03, 0.03, 0.032), 0.0, 0.50, 0.60, 3, 0.10),
 "Ic_Yazi_Beyaz": pbr("Ic_Yazi_Beyaz", (0.80, 0.80, 0.78), (0.76, 0.76, 0.74), 0.0, 0.45, 0.55, 3, 0.05),
 "Ic_Yapi_Alu": pbr("Ic_Yapi_Alu", (0.50, 0.51, 0.52), (0.44, 0.45, 0.46), 0.8, 0.40, 0.55, 3, 0.5),
 "Ic_Koyu_Metal": pbr("Ic_Koyu_Metal", (0.08, 0.08, 0.09), (0.06, 0.06, 0.07), 0.85, 0.35, 0.50, 3, 0.4),
 "Ic_Krom": pbr("Ic_Krom", (0.86, 0.86, 0.86), (0.80, 0.80, 0.80), 1.0, 0.08, 0.15, 4, 0.15),
 "Ic_Bakelit_Siyah": pbr("Ic_Bakelit_Siyah", (0.02, 0.018, 0.016), (0.035, 0.03, 0.025), 0.0, 0.40, 0.55, 4, 0.1),
 "Ic_Bakelit_Kahve": pbr("Ic_Bakelit_Kahve", (0.08, 0.04, 0.02), (0.05, 0.025, 0.015), 0.0, 0.40, 0.55, 4, 0.1),
 "Ic_Kaucuk": pbr("Ic_Kaucuk", (0.015, 0.015, 0.015), (0.02, 0.02, 0.02), 0.0, 0.75, 0.90, 4, 0.1),
 "Ic_Kumas_Beta": pbr("Ic_Kumas_Beta", (0.78, 0.78, 0.75), (0.70, 0.70, 0.67), 0.0, 0.80, 0.95, 5, 0.2, 0.3, "mli"),
 "Ic_Kablo_Beyaz": pbr("Ic_Kablo_Beyaz", (0.75, 0.74, 0.70), (0.70, 0.69, 0.65), 0.0, 0.45, 0.60, 6, 0.1),
 "Ic_Kablo_Siyah": pbr("Ic_Kablo_Siyah", (0.03, 0.03, 0.03), (0.04, 0.04, 0.04), 0.0, 0.55, 0.65, 6, 0.1),
 "Ic_FDAI_Beyaz": pbr("Ic_FDAI_Beyaz", (0.78, 0.78, 0.76), (0.74, 0.74, 0.72), 0.0, 0.28, 0.35, 3, 0.0),
 "Ic_FDAI_Siyah": pbr("Ic_FDAI_Siyah", (0.03, 0.03, 0.03), (0.035, 0.035, 0.035), 0.0, 0.28, 0.35, 3, 0.0),
 "Ic_Talkback_Cizgi": pbr("Ic_Talkback_Cizgi", (0.85, 0.85, 0.85), (0.80, 0.80, 0.80), 0.0, 0.4, 0.5, 3, 0.0),
 "Ic_Uyari_Sari": pbr("Ic_Uyari_Sari", (0.80, 0.60, 0.05), (0.75, 0.55, 0.05), 0.0, 0.45, 0.55, 3, 0.0),
 "Ic_Korumalik_Kirmizi": pbr("Ic_Korumalik_Kirmizi", (0.45, 0.03, 0.02), (0.40, 0.03, 0.02), 0.0, 0.45, 0.55, 3, 0.0),
 "Ic_EL_Sonuk": pbr("Ic_EL_Sonuk", (0.03, 0.06, 0.035), (0.03, 0.05, 0.03), 0.0, 0.35, 0.45, 3, 0.0),
 "Ic_Lamba_Amber": mi("Ic_Lamba_Amber", M_ISIK, {"Color": (1.0, 0.55, 0.10)}, {"Emissive": 1.5}),
 "Ic_Lamba_Kirmizi": mi("Ic_Lamba_Kirmizi", M_ISIK, {"Color": (1.0, 0.08, 0.04)}, {"Emissive": 1.5}),
 "Ic_Lamba_Beyaz": mi("Ic_Lamba_Beyaz", M_ISIK, {"Color": (1.0, 0.95, 0.85)}, {"Emissive": 0.8}),
 "Ic_EL_Yesil": mi("Ic_EL_Yesil", M_ISIK, {"Color": (0.25, 1.0, 0.35)}, {"Emissive": 6.0}),
 "Ic_CRT_Fosfor": mi("Ic_CRT_Fosfor", M_ISIK, {"Color": (0.15, 0.9, 0.35)}, {"Emissive": 3.0, "Roughness": 0.08}),
 "Ic_Cam": mi("Ic_Cam", M_CAM, None, {"Opacity": 0.10}),
}
MI["Pencere_Cami_Kaplamali"] = mi("Dis_Pencere_Cami", M_CAM, None, {"Opacity": 0.14})
for k in ("Havacilik_Aluminyumu_Mat", "Yapisal_Metal_Koyu", "Krom_Piston_Ic_Silindir", "Bakelit_Kahve", "Kablo_Kilifi", "MLI_Altin_Kapton", "MLI_Gumus_Folyo", "Termal_Boya_Siyah"):
    p = f"{EXT_MAT}/MI_A9_{k}"
    if eal.does_asset_exist(p): MI[k] = unreal.load_asset(p)

def assign(sm):
    """Tum yuvalari tek seferde degistir (her set_material yeniden derleme yapar -> yavas)."""
    mats = list(sm.static_materials); miss = []
    for i, s in enumerate(mats):
        base = str(s.material_slot_name).split(".")[0]
        if base in MI:
            s.set_editor_property("material_interface", MI[base]); mats[i] = s
        else: miss.append(base)
    sm.set_editor_property("static_materials", mats)
    return miss

# ---------------------------------------------------------------- 2) import (statik + etkilesim)
st = [fbx_task(f, DST, True, True) for f in sorted(glob.glob(os.path.join(SRC, "SM_A9_K_*.fbx")))]
et = [fbx_task(os.path.join(SRC, "Etkilesim", "SM_A9_KE_Tumu.fbx"), DSTE, False, False)]
at.import_asset_tasks(st + et)
statics = []
for t in st:
    for p in t.imported_object_paths:
        sm = unreal.load_asset(p)
        if not isinstance(sm, unreal.StaticMesh): continue
        miss = assign(sm)
        try:
            bs = sm.get_editor_property("body_setup"); bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        except Exception as e: rep["hata"].append("carpisma " + str(e)[:60])
        eal.save_loaded_asset(sm); statics.append(sm)
        rep["statik"][sm.get_name()] = {"ucgen": unreal.EditorStaticMeshLibrary.get_number_verts(sm, 0), "eksik_malzeme": miss}
inter = {}
for t in et:
    for p in t.imported_object_paths:
        sm = unreal.load_asset(p)
        if isinstance(sm, unreal.StaticMesh): assign(sm); eal.save_loaded_asset(sm); inter[sm.get_name()] = sm
govde = unreal.load_asset("/Game/_Project/Exterior/LM/SM_A9_LM_Govde")
if govde: assign(govde); eal.save_loaded_asset(govde)   # dis pencere cami artik saydam

# ---------------------------------------------------------------- 3) harita: A9_Dis_Test kopyasi -> kokpit
rep["acik_harita"] = ues.get_editor_world().get_path_name()
world = ues.get_editor_world()
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if lab.startswith(("A9_K_", "A9_KE_", "Kabin_Isik", "Kamera_K", "Oyuncu_Baslangic")): eas.destroy_actor(a)
    elif lab.startswith("A9_A9_LM"): a.set_actor_enable_collision(False)   # dis carpisma kabini kapatmasin
for sm in statics:
    a = eas.spawn_actor_from_object(sm, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)); a.set_actor_label(sm.get_name().replace("SM_A9_K_", "A9_K_"))
data = json.load(open(os.path.join(SRC, "etkilesim_ue.json")))
n = 0
for e in data["parcalar"]:
    sm = inter.get(e["mesh"]) or next((v for k, v in inter.items() if k.endswith(e["id"]) or k.endswith(e["mesh"])), None)
    if not sm: rep["hata"].append("etkilesim mesh yok " + e["mesh"]); continue
    a = eas.spawn_actor_from_object(sm, unreal.Vector(*e["konum_cm"]), unreal.Rotator(0, 0, 0))
    a.set_actor_label("A9_KE_" + e["id"]); a.tags = ["A9_Etkilesim", e["tur"], e["id"]]
    a.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    a.set_actor_scale3d(unreal.Vector(100, 100, 100))   # parca meshleri metre biriminde (dugum olcegi absolute=False ile atiliyor)
    a.set_actor_enable_collision(False); n += 1
rep["etkilesim_aktor"] = n; rep["etkilesim_nokta"] = len(data["noktalar"])
# kabin isiklari (tavan flood + panel dolgu)
for i, (p, it) in enumerate((((55, -25, 548), 220), ((55, 25, 548), 220), ((40, 0, 505), 120))):
    L = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*p), unreal.Rotator(0, 0, 0)); L.set_actor_label(f"Kabin_Isik_{i}")
    lc = L.light_component; lc.set_intensity(it); lc.set_attenuation_radius(260.0); lc.set_light_color(unreal.LinearColor(1.0, 0.92, 0.82, 1))
    lc.set_cast_shadows(i == 0)
# oyuncu baslangici (CDR goz konumu) + oyun modu: GameModeBase (DefaultPawn, ucarak birinci sahis inceleme)
eye = (72.0, -40.0, 522.0)
ps = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(*eye), unreal.Rotator(roll=0, pitch=0, yaw=0)); ps.set_actor_label("Oyuncu_Baslangic_CDR")
try:
    ws = world.get_world_settings(); ws.set_editor_property("default_game_mode", unreal.GameModeBase.static_class())
except Exception as e: rep["hata"].append("oyun modu " + str(e)[:80])
# kameralar (Blender ile ayni bakis noktalari)
CAMS = [("K01_Giris", (0.18, 0.0, 5.10), (1.2, 0.0, 4.65), 100), ("K02_On_Panel", (0.45, 0.0, 4.95), (1.25, 0.0, 4.55), 95),
        ("K03_Sol_Kesici", (0.55, -0.55, 4.75), (0.80, 0.85, 5.15), 85), ("K04_Sag_Kesici", (0.55, 0.55, 4.75), (0.80, -0.85, 5.15), 85),
        ("K05_DSKY", (0.86, 0.0, 4.80), (1.06, 0.0, 4.57), 55), ("K06_FDAI", (0.85, 0.40, 4.80), (1.15, 0.40, 4.56), 58),
        ("K07_CRT", (0.70, 0.62, 4.50), (1.00, 0.61, 4.27), 58), ("K08_Pencere", (0.82, 0.30, 5.05), (1.40, 0.44, 5.03), 70),
        ("K09_Ilk_Sahis_CDR", (0.72, 0.40, 5.22), (1.72, 0.35, 4.97), 85)]
cams = []
for nm, p, tg, fov in CAMS:
    P = unreal.Vector(p[0]*100, -p[1]*100, p[2]*100); T = unreal.Vector(tg[0]*100, -tg[1]*100, tg[2]*100)
    a = eas.spawn_actor_from_class(unreal.CameraActor, P, unreal.MathLibrary.find_look_at_rotation(P, T)); a.set_actor_label("Kamera_" + nm)
    a.camera_component.set_editor_property("field_of_view", float(fov)); a.camera_component.set_editor_property("constrain_aspect_ratio", False); cams.append((nm, a))
if ues.get_editor_world().get_name() == "A9_Kokpit_Ic_Test": les.save_current_level()
else: rep["hata"].append("kayit atlandi: acik harita " + ues.get_editor_world().get_name())

# ---------------------------------------------------------------- 4) gorunurluk isin testi (CDR gozu -> pencereler ve enstrumanlar)
def trace(a, b, ignore):
    r = unreal.SystemLibrary.line_trace_single(world, a, b, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore, unreal.DrawDebugTrace.NONE, True)
    hit = r[1] if isinstance(r, tuple) else r
    if hit is None: return False, -1.0, ""
    try:
        t = hit.to_tuple(); return bool(t[0]), float(t[3]), (t[9].get_actor_label() if t[9] else "")
    except Exception as e: return False, -1.0, "iz hata " + str(e)[:40]
EYE = unreal.Vector(*eye)
ign = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(("A9_K_K02_Pencereler",))]
targets = {"pencere_CDR_merkez": (142, -44, 503), "pencere_CDR_alt": (142, -40, 478), "pencere_LMP_merkez": (142, 44, 503),
           "DSKY": (108, 0, 457), "FDAI_1": (115, -40, 456), "CRT_Sol": (101, -61, 427), "P11_kesici": (80, -85, 528), "P8_yan": (75, -93, 460)}
for k, p in targets.items():
    T = unreal.Vector(*p); ok_, d, who = trace(EYE, T, ign if k.startswith("pencere") else [])
    dist = (T - EYE).length()
    rep["gorunurluk"].append({"hedef": k, "acik": (not ok_) or d >= dist - 4.0, "carpan": who, "mesafe_cm": round(d, 1), "hedef_cm": round(dist, 1)})
json.dump(rep, open(LOG, "w"), indent=1, ensure_ascii=False)

# ---------------------------------------------------------------- 5) sirali ekran goruntusu + PIE birinci sahis testi
st_ = {"i": 0, "f": 0, "faz": "kamera"}
def _tick(dt):
    st_["f"] += 1
    if st_["faz"] == "kamera":
        if st_["f"] < 50: return
        st_["f"] = 0
        if st_["i"] < len(cams):
            nm, a = cams[st_["i"]]; unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, f"A9_Kokpit_UE_{nm}.png", a); st_["i"] += 1; return
        st_["faz"] = "pie_bas"; les.editor_request_begin_play(); return
    if st_["faz"] == "pie_bas":
        if st_["f"] < 420: return
        gw = unreal.EditorLevelLibrary.get_game_world()
        if gw:
            pw = unreal.GameplayStatics.get_player_pawn(gw, 0)
            if pw:
                L = pw.get_actor_location(); rep["pie"] = {"pawn": pw.get_class().get_name(), "konum_cm": [round(L.x, 1), round(L.y, 1), round(L.z, 1)],
                                                           "kokpit_icinde": bool(-80 <= L.x <= 140 and abs(L.y) <= 110 and 366 <= L.z <= 560)}
            unreal.SystemLibrary.execute_console_command(gw, "HighResShot 1920x1080")
        st_["faz"] = "pie_bitir"; st_["f"] = 0; return
    if st_["faz"] == "pie_bitir":
        if st_["f"] < 150: return
        les.editor_request_end_play(); json.dump(rep, open(LOG, "w"), indent=1, ensure_ascii=False)
        unreal.unregister_slate_post_tick_callback(st_["h"]); unreal.log("A9_KOKPIT_TEST_BITTI")
st_["h"] = unreal.register_slate_post_tick_callback(_tick)
unreal.log("A9_KOKPIT_V3 " + json.dumps(rep, ensure_ascii=False)[:2500])
