# Aether-9 adım 12: fotorealistik kokpit + C aydınlatması. Editörde, Play kapalıyken. Çıktı: Adim12Log.txt
#  1. T_A9_Asinma (döşenebilir maske: fırça çizgisi / leke-parmak izi / kopma / toz zerresi)
#  2. Detay meshleri (Kaynak_Varliklar/Uretilen_Detay): devre kesici panelleri, şalter koruma barları,
#     kablo demetleri + kelepçeler, derin kadran bilezikleri + camları, konsol perçinleri
#  3. M_A9_Boya'ya aşınma katmanı: pah/kenar maskesi (yerel normalin eksenden sapması) x kopma gürültüsü ->
#     çıplak alüminyum; fırça çizgisi ve leke ile pürüzlülük oynaması; yukarı bakan yüzeylerde toz zerresi
#  4. Ekran camlarına (CRT, uyarı matrisi, DSKY, alarm) hafif toz/leke: pürüzlülük ve ince gri tabaka
#  5. M_A9_Cam: kadran camı (yarı saydam, yüzey ileri gölgeleme)
#  6. C aydınlatması: yalnızca kokpiti (ışık kanalı 1) aydınlatan loş sıcak dolgu; pencere yansıması artırıldı;
#     kabin yansıma yakalayıcısı. Dış pozlama ve arazi aydınlatması değişmez.
import os, glob, traceback, unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Adim12Log.txt")
GEN = os.path.join(PROJ, "Kaynak_Varliklar", "Uretilen_Detay")
TEXF = os.path.join(PROJ, "Kaynak_Varliklar", "07_Dokular", "Asinma", "T_A9_Asinma.png")
MESH = "/Game/Meshes/Cockpit/"
MAT = "/Game/_Project/Art/Materials/Kokpit/"
TEXD = "/Game/_Project/Art/Cockpit/Dokular/Asinma"
eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MP = unreal.MaterialProperty
L = []
def log(m): L.append(str(m)); unreal.log("[A9] " + str(m))
def step(name, fn):
    try:
        r = fn(); log("OK    " + name); return r
    except Exception:
        log("HATA  " + name + "\n" + traceback.format_exc())
def flush():
    with open(LOG, "w", encoding="utf-8") as f: f.write("\n".join(L) + "\n")
def find(label):
    for a in actors.get_all_level_actors():
        if a.get_actor_label() == label: return a
def LC(r, g, b, a=1.0): return unreal.LinearColor(r=r, g=g, b=b, a=a)
CRAFT = find("Aether9_Test")
CT = CRAFT.get_actor_transform()
CR = CRAFT.get_actor_rotation()

# ------------------------------------------------------------------ 1. doku
TEX = {}
def texture():
    t = unreal.AssetImportTask()
    for k, v in (("filename", TEXF), ("destination_path", TEXD), ("destination_name", "T_A9_Asinma"),
                 ("automated", True), ("replace_existing", True), ("save", False)):
        t.set_editor_property(k, v)
    tools.import_asset_tasks([t])
    tex = eal.load_asset(TEXD + "/T_A9_Asinma")
    tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
    tex.set_editor_property("srgb", False)
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_WORLD)
    tex.set_editor_property("max_texture_size", 1024)
    eal.save_loaded_asset(tex)
    TEX["w"] = tex
step("T_A9_Asinma (1024², maske, sRGB kapalı)", texture)

# ------------------------------------------------------------------ 2. meshler
MS = {}
def meshes():
    tris = 0
    for f in sorted(glob.glob(os.path.join(GEN, "SM_A9_*.glb"))):
        n = os.path.splitext(os.path.basename(f))[0]
        t = unreal.AssetImportTask()
        for k, v in (("filename", f), ("destination_path", MESH + n), ("automated", True), ("replace_existing", True), ("save", False)):
            t.set_editor_property(k, v)
        tools.import_asset_tasks([t])
        m = None
        for p in eal.list_assets(MESH + n, recursive=True, include_folder=False):
            a = eal.load_asset(p)
            if isinstance(a, unreal.StaticMesh) and a.get_name() == n: m = a; break
        if m is None:
            log("      UYARI içe aktarılamadı: " + n); continue
        ns = m.get_editor_property("nanite_settings"); ns.set_editor_property("enabled", False)
        sms.set_nanite_settings(m, ns, apply_changes=True)
        sms.remove_collisions(m)
        if n == "SM_A9_KabloDemeti":
            o = unreal.EditorScriptingMeshReductionOptions()
            o.set_editor_property("auto_compute_lod_screen_size", False)
            S = unreal.EditorScriptingMeshReductionSettings
            o.set_editor_property("reduction_settings", [S(percent_triangles=1.0, screen_size=1.0), S(percent_triangles=0.35, screen_size=0.3)])
            sms.set_lods(m, o)
        eal.save_loaded_asset(m)
        MS[n] = m; tris += m.get_num_triangles(0)
    log("      %d detay mesh, LOD0 %d üçgen" % (len(MS), tris))
step("Detay meshleri", meshes)

# ------------------------------------------------------------------ materyal yardımcıları
class G:
    def __init__(self, m, x=-3600, y=2400): self.m = m; self.x, self.y = x, y
    def e(self, cls, **p):
        self.y += 90
        if self.y > 4200: self.y = 2400; self.x += 260
        ex = mel.create_material_expression(self.m, cls, self.x, self.y)
        for k, v in p.items(): ex.set_editor_property(k, v)
        return ex
    def c(self, a, b, pin="", out=""): mel.connect_material_expressions(a, out, b, pin)
    def const(self, v): return self.e(unreal.MaterialExpressionConstant, r=float(v))
    def scalar(self, n, v): return self.e(unreal.MaterialExpressionScalarParameter, parameter_name=n, default_value=float(v))
    def vec(self, n, col): return self.e(unreal.MaterialExpressionVectorParameter, parameter_name=n, default_value=col)
    def op(self, cls, a, b=None, ao="", bo="", **p):
        ex = self.e(cls, **p)
        if a is not None: self.c(a, ex, "A", ao)
        if b is not None: self.c(b, ex, "B", bo)
        return ex
    def mul(self, a, b, ao="", bo=""): return self.op(unreal.MaterialExpressionMultiply, a, b, ao, bo)
    def add(self, a, b, ao="", bo=""): return self.op(unreal.MaterialExpressionAdd, a, b, ao, bo)
    def sub(self, a, b, ao="", bo=""): return self.op(unreal.MaterialExpressionSubtract, a, b, ao, bo)
    def mx(self, a, b): return self.op(unreal.MaterialExpressionMax, a, b)
    def mulc(self, a, k, ao=""): return self.op(unreal.MaterialExpressionMultiply, a, None, ao, const_b=float(k))
    def addc(self, a, k, ao=""): return self.op(unreal.MaterialExpressionAdd, a, None, ao, const_b=float(k))
    def one(self, cls, a, ao="", **p):
        ex = self.e(cls, **p); self.c(a, ex, "", ao); return ex
    def sat(self, a, ao=""): return self.one(unreal.MaterialExpressionSaturate, a, ao)
    def absx(self, a, ao=""): return self.one(unreal.MaterialExpressionAbs, a, ao)
    def mask(self, a, r=False, g=False, b=False, ao=""):
        ex = self.e(unreal.MaterialExpressionComponentMask, r=r, g=g, b=b, a=False); self.c(a, ex, "", ao); return ex
    def lerp(self, a, b, alpha, ao="", bo=""):
        ex = self.e(unreal.MaterialExpressionLinearInterpolate)
        if a is not None: self.c(a, ex, "A", ao)
        if b is not None: self.c(b, ex, "B", bo)
        self.c(alpha, ex, "Alpha"); return ex
    def wear_tex(self, uv, pname="WearTex"):
        t = self.e(unreal.MaterialExpressionTextureSampleParameter2D, parameter_name=pname, texture=TEX["w"],
                   sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
        self.c(uv, t, "UVs"); return t

def input_of(m, prop):
    node = mel.get_material_property_input_node(m, prop)
    out = ""
    if node is not None:
        try: out = mel.get_material_property_input_node_output_name(m, prop) or ""
        except Exception: out = ""
    return node, out

def mat(n): return eal.load_asset(MAT + n) if eal.does_asset_exist(MAT + n) else None

# ------------------------------------------------------------------ 3. M_A9_Boya aşınma katmanı
def boya():
    m = mat("M_A9_Boya")
    if "WearAmount" in [str(x) for x in mel.get_scalar_parameter_names(m)]:
        log("      M_A9_Boya: aşınma katmanı zaten var"); return
    bc, bco = input_of(m, MP.MP_BASE_COLOR)
    rg, rgo = input_of(m, MP.MP_ROUGHNESS)
    mt, mto = input_of(m, MP.MP_METALLIC)
    g = G(m)
    uv = g.mul(g.e(unreal.MaterialExpressionTextureCoordinate, coordinate_index=0), g.scalar("WearTiling", 0.7))
    w = g.wear_tex(uv)
    nws = g.e(unreal.MaterialExpressionVertexNormalWS)
    nl = g.e(unreal.MaterialExpressionTransform, transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD,
             transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_LOCAL)
    g.c(nws, nl, "")
    ax = g.mx(g.mx(g.absx(g.mask(nl, r=True)), g.absx(g.mask(nl, g=True))), g.absx(g.mask(nl, b=True)))
    edge = g.sat(g.mulc(g.addc(g.mulc(ax, -1.0), 1.0 - 0.06), 5.0))                      # pah/köşe = 1
    wa = g.scalar("WearAmount", 0.0)
    chip = g.sat(g.mulc(g.add(g.add(g.mulc(edge, 1.15), g.mulc(g.addc(w, -0.55, "B"), 0.8)), g.addc(g.mulc(wa, 1.6), -1.4)), 8.0))
    chip = g.mul(chip, g.sat(g.mulc(wa, 20.0)))
    bare = g.vec("BareMetal", LC(0.52, 0.52, 0.5))
    # yukarı bakan yüzeylerde ince toz zerresi
    up = g.sat(g.mask(nws, b=True))
    dust = g.mul(g.mul(g.mulc(w, 1.0, "A"), up), g.scalar("DustAmount", 0.0))
    bc1 = g.lerp(bc, bare, chip, bco)
    bc2 = g.add(bc1, g.mul(dust, g.vec("DustTint", LC(0.16, 0.155, 0.15))))
    mel.connect_material_property(bc2, "", MP.MP_BASE_COLOR)
    extra = g.add(g.mul(g.addc(w, -0.5, "R"), g.scalar("BrushAmount", 0.0)), g.mul(g.addc(w, -0.5, "G"), g.scalar("SmudgeAmount", 0.0)))
    r0 = g.sat(g.add(g.add(rg, extra, rgo), g.mulc(dust, 0.4))) if rg is not None else g.sat(g.addc(extra, 0.6))
    rbare = g.add(g.scalar("BareRough", 0.3), g.mulc(g.addc(w, -0.5, "R"), 0.25))
    mel.connect_material_property(g.lerp(r0, rbare, chip), "", MP.MP_ROUGHNESS)
    if mt is not None:
        mel.connect_material_property(g.lerp(mt, g.const(1.0), chip, mto), "", MP.MP_METALLIC)
    else:
        mel.connect_material_property(chip, "", MP.MP_METALLIC)
    mel.recompile_material(m); eal.save_loaded_asset(m)
    log("      M_A9_Boya: WearAmount, BrushAmount, SmudgeAmount, DustAmount, BareMetal, BareRough, WearTiling")
step("Boya aşınma katmanı", boya)

# ------------------------------------------------------------------ 4. ekran camlarına toz/leke
def glass_dust(name, uvscale=1.3):
    m = mat(name)
    if m is None:
        log("      UYARI yok: " + name); return
    if "GlassDust" in [str(x) for x in mel.get_scalar_parameter_names(m)]:
        return
    rg, rgo = input_of(m, MP.MP_ROUGHNESS)
    bc, bco = input_of(m, MP.MP_BASE_COLOR)
    g = G(m)
    uv = g.mulc(g.e(unreal.MaterialExpressionTextureCoordinate, coordinate_index=0), uvscale)
    w = g.wear_tex(uv)
    gd = g.scalar("GlassDust", 0.35)
    d = g.mul(g.sat(g.add(g.mulc(g.mulc(w, 1.0, "G"), 0.45),
                          g.mulc(g.mulc(w, 1.0, "A"), 0.9))), gd)
    r_new = g.lerp(rg if rg is not None else g.const(0.1), g.const(0.5), d, rgo)
    mel.connect_material_property(r_new, "", MP.MP_ROUGHNESS)
    if bc is not None:
        mel.connect_material_property(g.add(bc, g.mulc(d, 0.035), bco), "", MP.MP_BASE_COLOR)
    mel.recompile_material(m); eal.save_loaded_asset(m)
def glass_all():
    for n, s in (("M_A9_CRT", 1.1), ("M_A9_Uyari", 0.35), ("M_A9_DSKYEkran", 0.8), ("M_A9_Lamba", 0.8)):
        glass_dust(n, s)
    log("      CRT, uyarı matrisi, DSKY, alarm camı: GlassDust 0.35")
step("Ekran camı toz/leke", glass_all)

# ------------------------------------------------------------------ 5. kadran camı
def cam():
    full = MAT + "M_A9_Cam"
    if eal.does_asset_exist(full):
        m = eal.load_asset(full); mel.delete_all_material_expressions(m)
    else:
        m = tools.create_asset("M_A9_Cam", MAT[:-1], unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    try: m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    except Exception: log("      uyarı: cam aydınlatma kipi")
    g = G(m, -1400, 0)
    w = g.wear_tex(g.mulc(g.e(unreal.MaterialExpressionTextureCoordinate, coordinate_index=0), 1.0))
    d = g.mul(g.sat(g.add(g.mulc(g.mulc(w, 1.0, "G"), 0.5),
                          g.mulc(g.mulc(w, 1.0, "A"), 0.9))), g.scalar("GlassDust", 0.4))
    mel.connect_material_property(g.vec("Tint", LC(0.02, 0.022, 0.024)), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(g.lerp(g.const(0.035), g.const(0.5), d), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(g.const(0.7), "", MP.MP_SPECULAR)
    mel.connect_material_property(g.add(g.scalar("BaseOpacity", 0.07), g.mulc(d, 0.18)), "", MP.MP_OPACITY)
    mel.recompile_material(m); eal.save_loaded_asset(m)
    return m
step("M_A9_Cam", cam)

# ------------------------------------------------------------------ 6. materyal örnekleri
def set_mi(name, parent=None, scalars=None, vectors=None):
    full = MAT + name
    if eal.does_asset_exist(full):
        mi = eal.load_asset(full)
    else:
        mi = tools.create_asset(name, MAT[:-1], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    if parent is not None:
        mi.set_editor_property("parent", parent)
    for k, v in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    for k, v in (vectors or {}).items():
        mel.set_material_instance_vector_parameter_value(mi, k, LC(*v))
    mel.update_material_instance(mi); eal.save_loaded_asset(mi)
    return mi
MI = {}
def instances():
    boya_m = mat("M_A9_Boya")
    # Ana panel: koyu fırçalanmış alüminyum (yarı metalik), kenarlarda aşınma, parmak izi lekeleri
    MI["panel"] = set_mi("MI_A9_Panel", None, {"WearAmount": 0.28, "BrushAmount": 0.32, "SmudgeAmount": 0.3, "MetalBias": 0.55,
                                               "RoughBias": 0.0, "DustAmount": 0.15}, {"PaintColor": (0.07, 0.073, 0.077)})
    set_mi("MI_A9_Konsol", None, {"WearAmount": 0.42, "SmudgeAmount": 0.3, "BrushAmount": 0.1, "DustAmount": 0.45})
    set_mi("MI_A9_Duvar", None, {"WearAmount": 0.22, "SmudgeAmount": 0.2, "DustAmount": 0.25})
    set_mi("MI_A9_Zemin", None, {"WearAmount": 0.55, "SmudgeAmount": 0.25, "DustAmount": 0.7})
    MI["metal"] = set_mi("MI_A9_MetalCiplak", None, {"BrushAmount": 0.5, "SmudgeAmount": 0.35})
    MI["bakalit"] = set_mi("MI_A9_Bakalit", None, {"SmudgeAmount": 0.4})
    set_mi("MI_A9_KapakKirmizi", None, {"WearAmount": 0.45, "SmudgeAmount": 0.3})
    set_mi("MI_A9_Koltuk", None, {"SmudgeAmount": 0.25, "DustAmount": 0.2})
    MI["kablo"] = set_mi("MI_A9_Kablo", boya_m, {"Tiling": 6.0, "Variation": 0.4, "RustMix": 0.0, "RoughBias": 0.35, "NormalStrength": 0.6,
                                                 "SmudgeAmount": 0.2, "DustAmount": 0.3}, {"PaintColor": (0.038, 0.04, 0.032)})
    MI["halka"] = set_mi("MI_A9_SigortaHalka", boya_m, {"Tiling": 4.0, "Variation": 0.2, "RustMix": 0.0, "RoughBias": 0.2, "SmudgeAmount": 0.3},
                         {"PaintColor": (0.72, 0.71, 0.67)})
    MI["sigpanel"] = set_mi("MI_A9_SigortaPanel", boya_m, {"Tiling": 1.6, "Variation": 0.6, "RustMix": 0.03, "WearAmount": 0.35, "SmudgeAmount": 0.35,
                                                           "BrushAmount": 0.25, "MetalBias": 0.4, "DustAmount": 0.35}, {"PaintColor": (0.11, 0.115, 0.11)})
    MI["cam"] = set_mi("MI_A9_KadranCam", mat("M_A9_Cam"), {"GlassDust": 0.4})
    MI["konsol"] = mat("MI_A9_Konsol")
    log("      aşınma değerleri MI'lara yazıldı; yeni: MI_A9_Kablo, MI_A9_SigortaHalka, MI_A9_SigortaPanel, MI_A9_KadranCam")
step("Materyal örnekleri", instances)

# ------------------------------------------------------------------ 7. yerleşim
def clear_detail():
    for a in actors.get_all_level_actors():
        if a.get_actor_label().startswith("K3D_Detay_"):
            actors.destroy_actor(a)
def place(label, mesh, mi, loc_world, rot_world, shadow=True):
    a = actors.spawn_actor_from_object(MS[mesh], loc_world, rot_world)
    a.set_actor_label("K3D_Detay_" + label)
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_material(0, mi)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    c.set_editor_property("cast_shadow", shadow)
    a.attach_to_actor(CRAFT, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
    return a
def crot(p=0.0, y=0.0, r=0.0):
    return unreal.MathLibrary.compose_rotators(unreal.Rotator(roll=r, pitch=p, yaw=y), CR)
def layout():
    clear_detail()
    n = 0
    for side, xs in (("SagKonsol", (-27.0, 20.0)), ("SolKonsol", (-30.0,))):
        k = find("K3D_" + side)
        kt = k.get_actor_transform(); kr = k.get_actor_rotation()
        for i, x in enumerate(xs):
            loc = kt.transform_location(unreal.Vector(x, 0, 28.6))
            place("%s_Sigorta_%d" % (side, i), "SM_A9_SigortaPaneli", MI["sigpanel"], loc, kr)
            place("%s_SigortaBas_%d" % (side, i), "SM_A9_Sigorta_Bas", MI["bakalit"], loc, kr)
            place("%s_SigortaHalka_%d" % (side, i), "SM_A9_Sigorta_Halka", MI["halka"], loc, kr, False)
            n += 3
        place(side + "_Percin", "SM_A9_KonsolPercin", MI["metal"], k.get_actor_location(), kr, False); n += 1
    for a in actors.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith("Salter_") and lab != "Salter_DescentEngineArm":
            place(lab + "_Koruma", "SM_A9_SalterKoruma", MI["metal"], a.get_actor_location(), a.get_actor_rotation()); n += 1
    for side, y, yaw in (("Sol", -107.0, 0.0), ("Sag", 107.0, 180.0)):
        loc = CT.transform_location(unreal.Vector(40.0, y, 95.0))
        place("Kablo_" + side, "SM_A9_KabloDemeti", MI["kablo"], loc, crot(0, yaw, 0))
        place("Kelepce_" + side, "SM_A9_KabloKelepce", MI["metal"], loc, crot(0, yaw, 0), False); n += 2
    for i in range(8):
        k = find("K3D_Kadran_%d_Govde" % i)
        if k is None: continue
        place("Kadran_%d_Bilezik" % i, "SM_A9_Kadran_Bilezik", MI["panel"], k.get_actor_location(), k.get_actor_rotation())
        place("Kadran_%d_Cam" % i, "SM_A9_Kadran_Cam", MI["cam"], k.get_actor_location(), k.get_actor_rotation(), False); n += 2
    log("      %d detay aktörü yerleştirildi (araca bağlı)" % n)
step("Yerleşim", layout)

# ------------------------------------------------------------------ 8. C aydınlatması
def channels(c0, c1):
    lc = unreal.LightingChannels()
    for k, v in (("channel0", c0), ("channel1", c1)):
        try: lc.set_editor_property(k, v)
        except Exception: lc.set_editor_property("b_" + k, v)
    return lc
def lighting():
    # Kabin primitifleri: kanal 0 + 1
    n = 0
    for a in actors.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith("Ay_"): continue
        rel = CT.inverse_transform_location(a.get_actor_location())
        if not (-110 < rel.x < 180 and abs(rel.y) < 125 and -20 < rel.z < 200): continue
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            try:
                c.set_editor_property("lighting_channels", channels(True, True)); n += 1
            except Exception:
                pass
    log("      %d kabin bileşeni ışık kanalı 1'e eklendi" % n)
    # Loş sıcak dolgu (enstrüman/flood): pilot arkasından-üstünden panele, yalnızca kanal 1, gölgesiz
    d = find("Kokpit_Dolgu")
    if d is None:
        d = actors.spawn_actor_from_class(unreal.DirectionalLight, CT.transform_location(unreal.Vector(0, 0, 160)), crot(-30, 6, 0))
        d.set_actor_label("Kokpit_Dolgu")
        d.attach_to_actor(CRAFT, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
    d.set_actor_rotation(crot(-30, 6, 0), False)
    lc = d.light_component
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    for k, v in (("intensity", 650.0), ("light_color", unreal.Color(r=255, g=232, b=204, a=255)), ("cast_shadows", False),
                 ("atmosphere_sun_light", False), ("forward_shading_priority", 0), ("specular_scale", 0.6)):
        try: lc.set_editor_property(k, v)
        except Exception: log("      uyarı dolgu %s" % k)
    lc.set_editor_property("lighting_channels", channels(False, True))
    # Pencereden giren soğuk gri yansıma: daha geniş ve güçlü
    p = find("Kokpit_Isik_Pencere")
    if p:
        pl = p.get_component_by_class(unreal.LocalLightComponent)
        pl.set_editor_property("intensity", 320.0); pl.set_editor_property("attenuation_radius", 340.0)
        pl.set_editor_property("source_radius", 45.0)
        pl.set_editor_property("lighting_channels", channels(False, True))
    # Kabin yansıma yakalayıcısı (camlar ve fırçalı metal için)
    rc = find("Kokpit_Yansima")
    if rc is None:
        rc = actors.spawn_actor_from_class(unreal.SphereReflectionCapture, CT.transform_location(unreal.Vector(40, 0, 85)), unreal.Rotator(0, 0, 0))
        rc.set_actor_label("Kokpit_Yansima")
        rc.attach_to_actor(CRAFT, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
    try: rc.capture_component.set_editor_property("influence_radius", 260.0)
    except Exception: log("      uyarı yansıma yarıçapı")
    log("      Kokpit_Dolgu 650 lux sıcak (yalnız kanal 1), pencere yansıması 320 cd, Kokpit_Yansima 260 cm")
step("C aydınlatması", lighting)

def save():
    log("      seviye kaydı: %s" % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
    for d in (MESH, MAT, TEXD):
        eal.save_directory(d.rstrip("/"), only_if_is_dirty=True, recursive=True)
step("Kaydet", save)
log("BITTI")
flush()
