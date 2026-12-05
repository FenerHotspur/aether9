# Aether-9 adım 14: Blender'da üretilen tek parça LM kokpiti. Editörde, Play kapalıyken. Çıktı: Adim14Log.txt
#  1. Sahne temizliği: eski kabuk kutuları (ön bölme, pencere çerçevesi, yan duvarlar, tavan, tavan paneli, zemin, arka duvar),
#     adım 12 deneme detayları (kablo/kelepçe/konsol sigortaları/perçin) ve tüm K3D_LM_* kopyaları SİLİNİR.
#     Dokunulmaz: DSKY, uyarı matrisi, FDAI, CRT'ler, kadranlar (+bilezik/cam), ana panel, şalter rafı ve koruma barları,
#     konsollar, koltuk, ışıklar, Ay yüzeyi.
#  2. blender --background --factory-startup --python Tools/blender/build_cockpit.py -> Kaynak_Varliklar/Blender/SM_A9_LM_Cockpit.fbx
#  3. CC0 PBR dokular + 3 materyal (M_A9_PaintedAluminum, M_A9_DarkSteel_Bakelite, M_A9_Cables_Fabrics)
#  4. FBX içe aktarma, eksen/ölçek denetimi, araç köküne yerleştirme, yuva materyalleri, gölge, ışık kanalı 1
#  5. Kalan parçalar yeni materyallerde; C aydınlatması; kaydet
import os, json, glob, subprocess, traceback, urllib.request, unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Adim14Log.txt")
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
BUILD = os.path.join(PROJ, "Tools", "blender", "build_cockpit.py")
FBX = os.path.join(PROJ, "Kaynak_Varliklar", "Blender", "SM_A9_LM_Cockpit.fbx")
REP = os.path.join(PROJ, "Kaynak_Varliklar", "Blender", "SM_A9_LM_Cockpit_rapor.json")
TSRC = os.path.join(PROJ, "Kaynak_Varliklar", "07_Dokular", "LM")
TEXD = "/Game/_Project/Art/Cockpit/Dokular/LM"
MESHD = "/Game/Meshes/Cockpit/LM_Blender"
MAT = "/Game/_Project/Art/Materials/Kokpit/"
eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
L = []
def log(m): L.append(str(m)); unreal.log("[A9] " + str(m))
def step(name, fn):
    try:
        r = fn(); log("OK    " + name); return r
    except Exception:
        log("HATA  " + name + "\n" + traceback.format_exc())
def flush():
    with open(LOG, "w", encoding="utf-8") as f: f.write("\n".join(L) + "\n")
def LC(r, g, b, a=1.0): return unreal.LinearColor(r=r, g=g, b=b, a=a)
def find(label):
    for a in actors.get_all_level_actors():
        if a.get_actor_label() == label: return a
CRAFT = find("Aether9_Test")
CT = CRAFT.get_actor_transform()

# ------------------------------------------------------------------ 1. temizlik
OLD = {"K3D_OnUst", "K3D_OnSol", "K3D_OnSag", "K3D_OnAlt", "K3D_PencereCerceve", "K3D_SolDuvar", "K3D_SagDuvar",
       "K3D_Tavan", "K3D_TavanPaneli", "K3D_Zemin", "K3D_ArkaDuvar"}
def cleanup():
    gone = []
    for a in actors.get_all_level_actors():
        lab = a.get_actor_label()
        drop = lab in OLD or lab.startswith("K3D_LM_")
        if lab.startswith("K3D_Detay_") and not (lab.endswith("_Koruma") or lab.startswith("K3D_Detay_Kadran_")):
            drop = True
        if drop:
            gone.append(lab); actors.destroy_actor(a)
    log("      silindi (%d): %s" % (len(gone), ", ".join(sorted(gone))))
step("Sahne temizliği", cleanup)

# ------------------------------------------------------------------ 2. Blender
def blender():
    os.makedirs(os.path.dirname(FBX), exist_ok=True)
    cmd = [BLENDER, "--background", "--factory-startup", "--python", BUILD, "--", FBX, REP]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    open(os.path.join(PROJ, "BlenderLog.txt"), "w", encoding="utf-8").write(r.stdout + "\n---stderr---\n" + r.stderr)
    if r.returncode != 0 or not os.path.exists(FBX):
        raise RuntimeError("Blender hata kodu %s (BlenderLog.txt)" % r.returncode)
    rep = json.load(open(REP, encoding="utf-8"))
    log("      %s  |  %d üçgen  |  yuvalar %s  |  Blender %s" % (rep["fbx"], rep["ucgen"], rep["yuva_ucgen"], rep["blender"]))
step("Blender: build_cockpit.py -> SM_A9_LM_Cockpit.fbx", blender)

# ------------------------------------------------------------------ 2. CC0 dokular
def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Aether9-AssetFetch/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()
CANDS = {"Alu": ("painted_metal_shutter", "metal_plate_02", "metal_plate", "blue_metal_plate", "green_metal_rust"),
         "Celik": ("metal_plate", "rusty_metal_02", "metal_plate_02", "corrugated_iron_02"),
         "Kumas": ("fabric_pattern_07", "fabric_pattern_05", "denim_fabric", "rough_linen", "fabric_leather_02")}
TEX = {}
def textures():
    os.makedirs(TSRC, exist_ok=True)
    used = set()
    for key, slugs in CANDS.items():
        chosen = None
        for slug in slugs:
            if slug in used: continue
            try:
                files = json.loads(get("https://api.polyhaven.com/files/" + slug))
                if all(k in files for k in ("Diffuse", "nor_dx", "arm")):
                    chosen = (slug, files); break
            except Exception:
                continue
        if not chosen:
            log("      UYARI %s: Poly Haven dokusu alınamadı, eski kokpit dokusu kullanılacak" % key); continue
        slug, files = chosen; used.add(slug)
        for fk, suffix in (("Diffuse", "BaseColor"), ("nor_dx", "Normal"), ("arm", "ARM")):
            fmt = "jpg" if "jpg" in files[fk]["2k"] else "png"
            out = os.path.join(TSRC, "%s_%s_2k.%s" % (slug, suffix, fmt))
            if not os.path.exists(out):
                open(out, "wb").write(get(files[fk]["2k"][fmt]["url"]))
            name = "T_A9_LM_%s_%s" % (key, suffix)
            t = unreal.AssetImportTask()
            for k, v in (("filename", out), ("destination_path", TEXD), ("destination_name", name),
                         ("automated", True), ("replace_existing", True), ("save", False)):
                t.set_editor_property(k, v)
            tools.import_asset_tasks([t])
            tex = eal.load_asset(TEXD + "/" + name)
            TCS = unreal.TextureCompressionSettings
            if suffix == "Normal":
                tex.set_editor_property("compression_settings", TCS.TC_NORMALMAP); tex.set_editor_property("srgb", False)
                tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP)
            elif suffix == "ARM":
                tex.set_editor_property("compression_settings", TCS.TC_MASKS); tex.set_editor_property("srgb", False)
            else:
                tex.set_editor_property("srgb", True)
            tex.set_editor_property("max_texture_size", 2048)
            eal.save_loaded_asset(tex)
            TEX[(key, suffix)] = tex
        log("      %s: %s (Poly Haven, CC0, 2K)" % (key, slug))
step("CC0 dokular", textures)

# ------------------------------------------------------------------ 3. materyaller (M_A9_Boya örnekleri: tek gölgelendirici)
MI = {}
def set_mi(name, scalars, vectors, texkey):
    full = MAT + name
    mi = eal.load_asset(full) if eal.does_asset_exist(full) else tools.create_asset(name, MAT[:-1], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", eal.load_asset(MAT + "M_A9_Boya"))
    for k, v in scalars.items(): mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    for k, v in vectors.items(): mel.set_material_instance_vector_parameter_value(mi, k, LC(*v))
    for p, suf in (("BaseTex", "BaseColor"), ("NormalTex", "Normal"), ("ARMTex", "ARM")):
        if (texkey, suf) in TEX: mel.set_material_instance_texture_parameter_value(mi, p, TEX[(texkey, suf)])
    mel.update_material_instance(mi); eal.save_loaded_asset(mi)
    return mi
def materials():
    MI["alu"] = set_mi("M_A9_PaintedAluminum",
        {"Tiling": 16.0, "Variation": 0.75, "RustMix": 0.28, "MetalBias": 0.45, "RoughBias": 0.02, "NormalStrength": 0.9,
         "WearAmount": 0.32, "BrushAmount": 0.3, "SmudgeAmount": 0.3, "DustAmount": 0.25, "WearTiling": 30.0},
        {"PaintColor": (0.075, 0.078, 0.083), "BareMetal": (0.55, 0.55, 0.53)}, "Alu")
    MI["steel"] = set_mi("M_A9_DarkSteel_Bakelite",
        {"Tiling": 34.0, "Variation": 0.4, "RustMix": 0.12, "MetalBias": 0.35, "RoughBias": -0.08, "NormalStrength": 0.5,
         "WearAmount": 0.25, "BrushAmount": 0.45, "SmudgeAmount": 0.35, "DustAmount": 0.1, "BareRough": 0.28, "WearTiling": 40.0},
        {"PaintColor": (0.022, 0.022, 0.024), "BareMetal": (0.42, 0.42, 0.42)}, "Celik")
    MI["fab"] = set_mi("M_A9_Cables_Fabrics",
        {"Tiling": 40.0, "Variation": 0.5, "RustMix": 0.55, "MetalBias": 0.0, "RoughBias": 0.3, "NormalStrength": 1.0,
         "WearAmount": 0.0, "SmudgeAmount": 0.2, "DustAmount": 0.35, "WearTiling": 40.0},
        {"PaintColor": (0.05, 0.052, 0.045)}, "Kumas")
    log("      M_A9_PaintedAluminum, M_A9_DarkSteel_Bakelite, M_A9_Cables_Fabrics (BaseColor + Normal + ARM, aşınma katmanı)")
step("PBR materyaller", materials)

# ------------------------------------------------------------------ 4. FBX içe aktarma ve yerleşim
SLOTMAP = {"M_A9_PaintedAluminum": "alu", "M_A9_DarkSteel_Bakelite": "steel", "M_A9_Cables_Fabrics": "fab"}
def chan(c0, c1):
    lc = unreal.LightingChannels()
    for k, v in (("channel0", c0), ("channel1", c1)):
        try: lc.set_editor_property(k, v)
        except Exception: lc.set_editor_property("b_" + k, v)
    return lc
MESH = {}
def importfbx():
    t = unreal.AssetImportTask()
    for k, v in (("filename", FBX), ("destination_path", MESHD), ("automated", True), ("replace_existing", True), ("save", False)):
        t.set_editor_property(k, v)
    tools.import_asset_tasks([t])
    m = None
    for p in eal.list_assets(MESHD, recursive=True, include_folder=False):
        a = eal.load_asset(p)
        if isinstance(a, unreal.StaticMesh): m = a; break
    if m is None: raise RuntimeError("FBX içe aktarılamadı")
    ns = m.get_editor_property("nanite_settings"); ns.set_editor_property("enabled", False)
    sms.set_nanite_settings(m, ns, apply_changes=True)
    sms.remove_collisions(m)
    names = []
    for i, sm in enumerate(m.get_editor_property("static_materials")):
        sn = str(sm.get_editor_property("material_slot_name")); mi_ = sm.get_editor_property("material_interface")
        key = next((v for k, v in SLOTMAP.items() if k in sn or (mi_ and k in mi_.get_name())), "alu")
        m.set_material(i, MI[key]); names.append("%d:%s->%s" % (i, sn, key))
    eal.save_loaded_asset(m)
    b = m.get_bounding_box()
    log("      mesh %s: %d üçgen, sınır min (%.0f, %.0f, %.0f) max (%.0f, %.0f, %.0f), yuvalar %s" % (
        m.get_name(), m.get_num_triangles(0), b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z, names))
    MESH["m"] = m; MESH["b"] = b
step("FBX içe aktarma", importfbx)

def place():
    m, b = MESH["m"], MESH["b"]
    # beklenen sınır (cm): x -102..172, y -119..119, z -14..187. Eksen/ölçek denetimi:
    ex = (b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z)
    yaw, sc = 0.0, 1.0
    if ex[2] < 50: sc = 100.0                       # metre olarak geldiyse
    if abs(ex[0] * sc - 274) > 40 and abs(ex[1] * sc - 274) < 40: yaw = 90.0
    if yaw == 0.0 and (b.min.x * sc) < -150: yaw = 180.0
    rot = unreal.MathLibrary.compose_rotators(unreal.Rotator(roll=0, pitch=0, yaw=yaw), CRAFT.get_actor_rotation())
    a = actors.spawn_actor_from_object(m, CT.translation, rot)
    a.set_actor_label("K3D_LM_Kokpit")
    a.set_actor_scale3d(unreal.Vector(sc, sc, sc))
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    c.set_editor_property("cast_shadow", True)
    c.set_editor_property("lighting_channels", chan(True, True))
    a.attach_to_actor(CRAFT, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
    o, e = a.get_actor_bounds(False)
    r = CT.inverse_transform_location(o)
    log("      K3D_LM_Kokpit: düzeltme yaw %.0f, ölçek %.0f; sahne sınırı merkez (%.0f, %.0f, %.0f) yarı (%.0f, %.0f, %.0f)" % (yaw, sc, r.x, r.y, r.z, e.x, e.y, e.z))
step("Yerleştir", place)

REMAT = {"K3D_AnaPanel": "alu", "K3D_SalterRafi": "alu", "K3D_SolKonsol": "alu", "K3D_SagKonsol": "alu",
         "K3D_CRT_Sol_Cerceve": "steel", "K3D_CRT_Sag_Cerceve": "steel", "K3D_UyariMatrisi_Cerceve": "steel",
         "K3D_AnaAlarm_Govde": "steel", "K3D_DSKY_Govde": "alu", "K3D_DSKY_Kaide": "alu"}
def remat():
    n = 0
    for a in actors.get_all_level_actors():
        lab = a.get_actor_label(); key = REMAT.get(lab)
        if lab.startswith("K3D_Kadran_") and lab.endswith("_Govde"): key = "steel"
        if lab.startswith("K3D_Detay_Kadran_") and lab.endswith("_Bilezik"): key = "alu"
        if lab.startswith("K3D_Detay_") and lab.endswith("_Koruma"): key = "steel"
        if lab == "K3D_FDAI":
            for c in a.get_components_by_class(unreal.StaticMeshComponent):
                if c.static_mesh and "Cerceve" in c.static_mesh.get_name(): c.set_material(0, MI["steel"]); n += 1
            continue
        if not key: continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if c.static_mesh is None: continue
            for i in range(c.get_num_materials()): c.set_material(i, MI[key])
            n += 1
    log("      %d bileşen PBR materyallerde" % n)
step("Kalan parçaları giydir", remat)

def lighting():
    n = 0
    for a in actors.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith("Ay_"): continue
        r = CT.inverse_transform_location(a.get_actor_location())
        if not (-120 < r.x < 200 and abs(r.y) < 140 and -30 < r.z < 210): continue
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            try: c.set_editor_property("lighting_channels", chan(True, True)); n += 1
            except Exception: pass
    d = find("Kokpit_Dolgu"); p = find("Kokpit_Isik_Pencere")
    log("      C: %d kabin bileşeni kanal 0+1; Kokpit_Dolgu %s lux (sıcak, yalnız kabin), pencere dolgusu %s cd (soğuk gri)" % (
        n, d.light_component.get_editor_property("intensity") if d else "?",
        p.get_component_by_class(unreal.LocalLightComponent).get_editor_property("intensity") if p else "?"))
step("C aydınlatması", lighting)

def save():
    log("      seviye kaydı: %s" % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
    for d in (MESHD, MAT, TEXD):
        eal.save_directory(d.rstrip("/"), only_if_is_dirty=True, recursive=True)
step("Kaydet", save)
log("BITTI"); flush()
