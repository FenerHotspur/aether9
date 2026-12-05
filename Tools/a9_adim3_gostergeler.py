# Aether-9 adım 3: panel mat antrasit + dekor göstergeleri canlı C++ cihazlarıyla değiştirir.
#  - 8 kadran  -> ACockpitGauge (telemetri / sistem verisi, yay-sönüm ibre)
#  - 8-Ball    -> ACockpitFDAI (küre uzayda sabit: pitch, roll, yaw)
#  - DSKY      -> ACockpitDSKYDisplay (güdüm bilgisayarı; açılışta V16 N60 izleme)
# Editörde (Play kapalıyken) çalıştırın. Tekrar çalıştırılabilir. Çıktı: Adim3Log.txt
import os, traceback, unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Adim3Log.txt")
MAT = "/Game/_Project/Art/Materials/Kokpit/"
MESH = "/Game/Meshes/Cockpit/"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lines = []
def log(m):
    lines.append(str(m)); unreal.log("[A9] " + str(m))
def step(name, fn):
    try:
        r = fn(); log("OK    " + name); return r
    except Exception:
        log("HATA  " + name + "\n" + traceback.format_exc())
def LC(r, g, b): return unreal.LinearColor(r=r, g=g, b=b, a=1.0)
_MESH_CACHE = {}
def mesh(n):
    """Interchange meshleri <ad>/<ad>/StaticMeshes/ altına koyuyor: klasörü tarayıp bul."""
    if n not in _MESH_CACHE:
        for p in eal.list_assets(MESH + n, recursive=True, include_folder=False):
            if p.split(".")[-1] == n or p.endswith("/" + n):
                a = eal.load_asset(p)
                if isinstance(a, unreal.StaticMesh):
                    _MESH_CACHE[n] = a; break
        if n not in _MESH_CACHE:
            raise RuntimeError("mesh bulunamadı: " + n)
    return _MESH_CACHE[n]
def mat(n): return eal.load_asset(MAT + n)
def find(label):
    for a in actors.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
def kill(prefix):
    n = 0
    for a in actors.get_all_level_actors():
        if a.get_actor_label().startswith(prefix):
            actors.destroy_actor(a); n += 1
    return n
def attach(a):
    a.attach_to_actor(find("Aether9_Test"), "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD,
                      unreal.AttachmentRule.KEEP_WORLD, False)
def set_mi(name, scalars=None, vectors=None, parent=None):
    full = MAT + name
    if eal.does_asset_exist(full):
        mi = eal.load_asset(full)
    else:
        mi = tools.create_asset(name, MAT[:-1], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mi.set_editor_property("parent", parent)
    for k, v in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    for k, v in (vectors or {}).items():
        mel.set_material_instance_vector_parameter_value(mi, k, LC(*v))
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi)
    return mi

# ------------------------------------------------------------------ 1. panel: mat antrasit
def specular_param():
    """Boya master'ına Specular parametresi: koyu boyalı sac gökyüzünü mavi yansıtmasın."""
    m = mat("M_A9_Boya")
    MP = unreal.MaterialProperty
    if mel.get_material_property_input_node(m, MP.MP_SPECULAR) is None:
        sp = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -300, 900)
        sp.set_editor_property("parameter_name", "Specular")
        sp.set_editor_property("default_value", 0.5)
        mel.connect_material_property(sp, "", MP.MP_SPECULAR)
        mel.recompile_material(m)
        eal.save_loaded_asset(m)
step("Boya master: Specular parametresi", specular_param)

def panel():
    # Dönemin buruşuk/mat siyah gösterge paneli: koyu antrasit, yüksek pürüz, metal yok, pas yok.
    set_mi("MI_A9_Panel", {"Variation": 0.35, "RustMix": 0.0, "RoughScale": 0.3, "RoughBias": 0.62,
                           "MetalScale": 0.0, "MetalBias": 0.0, "NormalStrength": 0.45, "Contrast": 2.0, "Specular": 0.12},
           {"PaintColor": (0.016, 0.017, 0.018)})
    set_mi("MI_A9_Ibre", {"Variation": 0.1, "RustMix": 0.0, "RoughBias": 0.4, "MetalBias": 0.0, "Tiling": 6.0},
           {"PaintColor": (0.85, 0.84, 0.8)}, parent=mat("M_A9_Boya"))
    set_mi("MI_A9_DSKYZemin", {"Strength": 0.0}, None, parent=mat("M_A9_DSKYEkran"))
step("Panel mat antrasit + ibre/DSKY zemin materyalleri", panel)

# ------------------------------------------------------------------ 2. DSKY yazı materyali
def text_material():
    dst = MAT + "M_A9_DSKYYazi"
    if eal.does_asset_exist(dst):
        return eal.load_asset(dst)
    m = eal.duplicate_asset("/Engine/EngineMaterials/DefaultTextMaterialOpaque", dst)
    MP = unreal.MaterialProperty
    src = mel.get_material_property_input_node(m, MP.MP_EMISSIVE_COLOR)
    prop = MP.MP_EMISSIVE_COLOR
    if src is None:
        src = mel.get_material_property_input_node(m, MP.MP_BASE_COLOR)
        log("      yazı materyalinde emissive yok; temel renkten türetiliyor")
    out_name = ""
    try:
        out_name = mel.get_material_property_input_node_output_name(m, prop if src else MP.MP_BASE_COLOR)
    except Exception:
        pass
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 300)
    sp = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -400, 400)
    sp.set_editor_property("parameter_name", "Strength")
    sp.set_editor_property("default_value", 700.0)
    mel.connect_material_expressions(src, out_name or "", mul, "A")
    mel.connect_material_expressions(sp, "", mul, "B")
    mel.connect_material_property(mul, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    return m
TEXTMAT = step("DSKY yazı materyali (M_A9_DSKYYazi)", text_material)

# ------------------------------------------------------------------ 3. kadranlar
S = None
def gauges():
    cls = unreal.load_class(None, "/Script/Aether9.CockpitGauge")
    GS = unreal.CockpitGaugeSource
    def P(i, o):
        return unreal.GaugeScalePoint(input=float(i), output=float(o))
    # (kaynak, min, max, kademeli ölçek) — konum sırası adım 2 ile aynı
    spec = [
        (GS.VERTICAL_SPEED, -30, 30, [P(-30, -135), P(-10, -70), P(0, 0), P(10, 70), P(30, 135)]),
        (GS.HORIZONTAL_SPEED, 0, 60, None),
        (GS.RADAR_ALTITUDE, 0, 3000, [P(0, -135), P(50, -90), P(200, -30), P(800, 40), P(3000, 135)]),
        (GS.MAIN_FUEL, 0, 1, None),
        (GS.PITCH_DEG, -90, 90, None),
        (GS.ROLL_DEG, -90, 90, None),
        (GS.ENGINE_THROTTLE, 0, 1, None),
        (GS.RCS_FUEL, 0, 1, None),
    ]
    kill("K3D_Gosterge_")
    face, needle = mesh("SM_A9_Kadran_Yuz"), mesh("SM_A9_Kadran_Ibre")
    face_mi, needle_mi = mat("MI_A9_KadranYuz"), mat("MI_A9_Ibre")
    made = 0
    for i, (src, lo, hi, pts) in enumerate(spec):
        body = find("K3D_Kadran_%d_Govde" % i)
        ref = body or find("K3D_Gosterge_%d" % i)
        if body is None:
            log("      UYARI kadran %d gövdesi yok" % i); continue
        loc, rot = body.get_actor_location(), body.get_actor_rotation()
        for suf in ("_Yuz", "_Ibre"):
            old = find("K3D_Kadran_%d%s" % (i, suf))
            if old:
                actors.destroy_actor(old)
        g = actors.spawn_actor_from_class(cls, loc, rot)
        g.set_actor_label("K3D_Gosterge_%d" % i)
        fm = g.get_editor_property("face_mesh"); fm.set_editor_property("static_mesh", face); fm.set_material(0, face_mi)
        im = g.get_editor_property("indicator_mesh"); im.set_editor_property("static_mesh", needle); im.set_material(0, needle_mi)
        im.set_editor_property("relative_location", unreal.Vector(-0.3, 0, 0))
        g.set_editor_property("source", src)
        g.set_editor_property("input_min", float(lo)); g.set_editor_property("input_max", float(hi))
        g.set_editor_property("output_min", -135.0); g.set_editor_property("output_max", 135.0)
        if pts:
            g.set_editor_property("scale_points", pts)
        g.set_editor_property("axis", unreal.Vector(1, 0, 0))
        if src == GS.MAIN_FUEL:
            g.set_editor_property("jitter_below_threshold", True)
        attach(g); made += 1
    log("      %d kadran canlı (dikey hız, yatay hız, radar irtifa, ana yakıt, pitch, roll, gaz, RCS yakıt)" % made)
step("Kadranlar -> ACockpitGauge", gauges)

# ------------------------------------------------------------------ 4. 8-Ball
def fdai():
    old_frame = find("K3D_FDAI_Cerceve")
    old_ball = find("K3D_FDAI_Top")
    prev = find("K3D_FDAI")
    src = old_frame or prev
    if src is None:
        raise RuntimeError("FDAI konumu bulunamadı")
    loc, rot = src.get_actor_location(), src.get_actor_rotation()
    for a in (old_frame, old_ball, prev):
        if a:
            actors.destroy_actor(a)
    f = actors.spawn_actor_from_class(unreal.load_class(None, "/Script/Aether9.CockpitFDAI"), loc, rot)
    f.set_actor_label("K3D_FDAI")
    hm = f.get_editor_property("housing_mesh"); hm.set_editor_property("static_mesh", mesh("SM_A9_FDAI_Cerceve")); hm.set_material(0, mat("MI_A9_Panel"))
    bm = f.get_editor_property("ball_mesh"); bm.set_editor_property("static_mesh", mesh("SM_A9_FDAI_Top")); bm.set_material(0, mat("MI_A9_FDAI"))
    bm.set_editor_property("relative_location", unreal.Vector(4.5, 0, 0))
    # Küre yüzü panel eğimine (40°) dönük; yaw aracın başlangıç yönünden alınır (C++).
    f.set_editor_property("reference_rotation", unreal.Rotator(roll=0, pitch=-40, yaw=0))
    try:
        f.set_editor_property("reference_follows_craft_yaw", True)
    except Exception as e:
        log("      UYARI reference_follows_craft_yaw: %s" % e)
    attach(f)
step("8-Ball -> ACockpitFDAI", fdai)

# ------------------------------------------------------------------ 5. DSKY
def dsky():
    scr = find("K3D_DSKY_Ekran")
    if scr is None:
        raise RuntimeError("DSKY ekranı bulunamadı")
    scr.static_mesh_component.set_material(0, mat("MI_A9_DSKYZemin"))
    kill("K3D_DSKY_Yazi")
    d = actors.spawn_actor_from_class(unreal.load_class(None, "/Script/Aether9.CockpitDSKYDisplay"),
                                      scr.get_actor_location(), scr.get_actor_rotation())
    d.set_actor_label("K3D_DSKY_Yazi")
    if TEXTMAT:
        d.set_editor_property("text_material", TEXTMAT)
    tp = d.get_editor_property("text_plane")
    # Ekran düzlemi DSKY yerelinde (-4.6, 0, 2.55), +Z'ye bakıyor. TextRender yerel YZ düzleminde yazar.
    tp.set_editor_property("relative_location", unreal.Vector(-4.6, 0, 2.62))
    tp.set_editor_property("relative_rotation", unreal.Rotator(roll=0, pitch=-90, yaw=0))
    attach(d)
    try:
        d.rerun_construction_scripts()
    except Exception:
        pass
step("DSKY -> ACockpitDSKYDisplay", dsky)

# ------------------------------------------------------------------ 6. gerçek ışıklar (Bara A'ya bağlı)
def lights():
    kill("K3D_Isik_")
    def light(label, src_label, local, cd, rgb, radius, tags):
        src = find(src_label)
        if src is None:
            log("      UYARI %s yok" % src_label); return
        t = src.get_actor_transform()
        a = actors.spawn_actor_from_class(unreal.PointLight, t.transform_location(unreal.Vector(*local)), src.get_actor_rotation())
        a.set_actor_label(label)
        lc = a.get_component_by_class(unreal.LocalLightComponent)
        lc.set_mobility(unreal.ComponentMobility.MOVABLE)
        lc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        lc.set_editor_property("intensity", float(cd))
        lc.set_editor_property("light_color", unreal.Color(r=int(rgb[0] * 255), g=int(rgb[1] * 255), b=int(rgb[2] * 255), a=255))
        lc.set_editor_property("attenuation_radius", float(radius))
        lc.set_editor_property("source_radius", 4.0)
        lc.set_editor_property("cast_shadows", False)
        lc.set_editor_property("component_tags", [unreal.Name(x) for x in tags])
        attach(a)
    # Uyarı matrisi: camın 3 cm önünde amber dolgu ışığı; Bara A enerjiliyken yanar.
    light("K3D_Isik_UyariMatrisi", "K3D_UyariMatrisi", (-3, 0, 0), 10.0, (1.0, 0.55, 0.12), 45.0, ["Light.BusA", "Light.Essential"])
    # Ana alarm: kırmızı; Bara A düşünce (acil durum grubu) yanar.
    light("K3D_Isik_AnaAlarm", "K3D_AnaAlarm", (-3, 0, 0), 8.0, (1.0, 0.05, 0.03), 40.0, ["Light.Emergency", "Light.Essential"])
    log("      2 gölgesiz nokta ışık (uyarı matrisi: Bara A, ana alarm: Bara A kaybında)")
step("Uyarı/alarm ışıkları", lights)

# ------------------------------------------------------------------ 7. yaşanmışlık: daha mat, ince normal
def weathering():
    set_mi("MI_A9_Konsol", {"RoughBias": 0.25, "NormalStrength": 0.65, "MetalScale": 0.0, "Specular": 0.3})
    set_mi("MI_A9_Duvar", {"RoughBias": 0.3, "NormalStrength": 0.55})
    set_mi("MI_A9_Bakalit", {"RoughBias": 0.15})
step("Aşınma: konsol/duvar daha mat, ince normal", weathering)

def save():
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    log("      seviye kaydı: %s" % les.save_current_level())
step("Kaydet", save)
log("BITTI")
with open(LOG, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
