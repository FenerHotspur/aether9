# Aether-9 adım 11: Ay yüzeyi ve uzay aydınlatması.
#  1. Poly Haven'dan kayalık zemin dokusu (CC0, 2k) -> desatüre, çok ölçekli regolit materyali
#  2. 24 arazi parçası (Kaynak_Varliklar/Ay/*.glb): Nanite kapalı, LOD, tam (complex) çarpışma
#  3. Test zemini, sütunlar, atmosfer ve sis kaldırılır; siyah vakum
#  4. Güneş 12° yükseklikte, keskin gölge (CSM + uzak mesafe alanı gölgesi); soğuk gri yer yansıması
#  5. Regolit tozu bileşenine şerit mesh'i ve materyali bağlanır
# Editörde, Play kapalıyken. Çıktı: Adim11Log.txt
import os, json, glob, traceback, urllib.request, unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Adim11Log.txt")
SRC = os.path.join(PROJ, "Kaynak_Varliklar", "Ay")
TEX_SRC = os.path.join(PROJ, "Kaynak_Varliklar", "07_Dokular", "Regolit")
TEX = "/Game/_Project/Art/Textures/Ay"
MAT = "/Game/_Project/Art/Materials/Ay/"
MESH = "/Game/Meshes/Ay/"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
MP = unreal.MaterialProperty
lines = []
def log(m):
    lines.append(str(m)); unreal.log("[A9] " + str(m))
def step(name, fn):
    try:
        r = fn(); log("OK    " + name); return r
    except Exception:
        log("HATA  " + name + "\n" + traceback.format_exc())
def flush():
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
def find(label):
    for a in actors.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
def LC(r, g, b): return unreal.LinearColor(r=r, g=g, b=b, a=1.0)

# ------------------------------------------------------------------ 1. doku
def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Aether9-AssetFetch/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()

TEXS = {}
def textures():
    os.makedirs(TEX_SRC, exist_ok=True)
    chosen = None
    for slug in ("rocky_terrain_02", "aerial_rocks_02", "rock_ground", "gravel_floor_02", "rocky_trail", "coast_sand_rocks_02", "aerial_ground_rock"):
        try:
            files = json.loads(get("https://api.polyhaven.com/files/" + slug))
            if "Diffuse" in files and "nor_dx" in files:
                chosen = (slug, files); break
        except Exception:
            continue
    if not chosen:
        raise RuntimeError("Poly Haven dokusu bulunamadı")
    slug, files = chosen
    for key, fmt, suffix in (("Diffuse", "jpg", "BaseColor"), ("nor_dx", "png", "Normal")):
        url = files[key]["2k"][fmt]["url"]
        out = os.path.join(TEX_SRC, "%s_%s_2k.%s" % (slug, suffix, fmt))
        if not os.path.exists(out):
            open(out, "wb").write(get(url))
        t = unreal.AssetImportTask()
        for k, v in (("filename", out), ("destination_path", TEX), ("destination_name", "T_A9_Regolit_" + suffix),
                     ("automated", True), ("replace_existing", True), ("save", False)):
            t.set_editor_property(k, v)
        tools.import_asset_tasks([t])
        tex = eal.load_asset(TEX + "/T_A9_Regolit_" + suffix)
        if suffix == "Normal":
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            tex.set_editor_property("srgb", False)
        tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_WORLD)
        tex.set_editor_property("max_texture_size", 2048)
        eal.save_loaded_asset(tex)
        TEXS[suffix] = tex
    log("      doku: %s (Poly Haven, CC0)" % slug)
step("Regolit dokusu", textures)

# ------------------------------------------------------------------ 2. materyaller
def new_material(name):
    full = MAT + name
    if eal.does_asset_exist(full):
        m = eal.load_asset(full); mel.delete_all_material_expressions(m); return m
    return tools.create_asset(name, MAT[:-1], unreal.Material, unreal.MaterialFactoryNew())

class G:
    def __init__(self, m):
        self.m = m; self.x, self.y = -2000, 0
    def e(self, cls, **props):
        self.y += 90
        if self.y > 1500:
            self.y = 0; self.x += 260
        ex = mel.create_material_expression(self.m, cls, self.x, self.y)
        for k, v in props.items():
            ex.set_editor_property(k, v)
        return ex
    def c(self, a, b, pin="", out=""): mel.connect_material_expressions(a, out, b, pin)
    def const(self, v): return self.e(unreal.MaterialExpressionConstant, r=float(v))
    def scalar(self, n, v): return self.e(unreal.MaterialExpressionScalarParameter, parameter_name=n, default_value=float(v))
    def vec(self, n, col): return self.e(unreal.MaterialExpressionVectorParameter, parameter_name=n, default_value=col)
    def op(self, cls, a, b=None, **props):
        ex = self.e(cls, **props)
        if a is not None: self.c(a, ex, "A")
        if b is not None: self.c(b, ex, "B")
        return ex
    def mul(self, a, b): return self.op(unreal.MaterialExpressionMultiply, a, b)
    def add(self, a, b): return self.op(unreal.MaterialExpressionAdd, a, b)
    def mulc(self, a, k): return self.op(unreal.MaterialExpressionMultiply, a, None, const_b=float(k))
    def addc(self, a, k): return self.op(unreal.MaterialExpressionAdd, a, None, const_b=float(k))
    def subc(self, a, k): return self.op(unreal.MaterialExpressionSubtract, a, None, const_b=float(k))
    def one(self, cls, a, pin=""):
        ex = self.e(cls); self.c(a, ex, pin); return ex
    def sat(self, a): return self.one(unreal.MaterialExpressionSaturate, a)
    def absx(self, a): return self.one(unreal.MaterialExpressionAbs, a)
    def inv(self, a): return self.one(unreal.MaterialExpressionOneMinus, a)
    def lerp(self, a, b, alpha):
        ex = self.e(unreal.MaterialExpressionLinearInterpolate); self.c(a, ex, "A"); self.c(b, ex, "B"); self.c(alpha, ex, "Alpha"); return ex
    def mask(self, a, r=False, g=False, b=False):
        ex = self.e(unreal.MaterialExpressionComponentMask, r=r, g=g, b=b, a=False); self.c(a, ex, ""); return ex
    def tex(self, t, uv, normal=False):
        ex = self.e(unreal.MaterialExpressionTextureSample)
        ex.set_editor_property("texture", t)
        ex.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
        self.c(uv, ex, "UVs"); return ex
    def out(self, ex, prop, o=""): mel.connect_material_property(ex, o, prop)
    def done(self):
        mel.recompile_material(self.m); eal.save_loaded_asset(self.m)

def regolit():
    m = new_material("M_A9_Regolit")
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    g = G(m)
    wp = g.e(unreal.MaterialExpressionWorldPosition)
    xy = g.mulc(g.mask(wp, r=True, g=True), 0.01)                  # metre
    uvA = g.mulc(xy, 1.0 / 2.3)
    uvB = g.addc(g.mulc(xy, 1.0 / 9.7), 0.37)
    a = g.tex(TEXS["BaseColor"], uvA); b = g.tex(TEXS["BaseColor"], uvB)
    lum_w = g.e(unreal.MaterialExpressionConstant3Vector, constant=LC(0.3, 0.59, 0.11))
    la = g.op(unreal.MaterialExpressionDotProduct, a, lum_w); lb = g.op(unreal.MaterialExpressionDotProduct, b, lum_w)
    lum = g.mulc(g.add(la, lb), 0.5)
    contrast = g.sat(g.addc(g.mul(g.subc(lum, 0.42), g.scalar("Contrast", 2.4)), 0.5))
    vc = g.mask(g.e(unreal.MaterialExpressionVertexColor), r=True)
    base = g.mul(g.mul(g.mul(g.addc(g.mulc(contrast, 0.9), 0.35), vc), g.scalar("Albedo", 0.16)), g.vec("Tint", LC(1.0, 0.985, 0.96)))
    g.out(base, MP.MP_BASE_COLOR)
    na = g.tex(TEXS["Normal"], uvA, True); nb = g.tex(TEXS["Normal"], uvB, True)
    n = g.lerp(na, nb, g.const(0.45))
    cam = g.e(unreal.MaterialExpressionCameraPositionWS)
    dist = g.mulc(g.op(unreal.MaterialExpressionDistance, wp, cam), 0.01)
    fade = g.sat(g.mulc(dist, 1.0 / 260.0))
    flat = g.e(unreal.MaterialExpressionConstant3Vector, constant=LC(0, 0, 1))
    g.out(g.lerp(n, flat, fade), MP.MP_NORMAL)
    g.out(g.const(0.96), MP.MP_ROUGHNESS)
    g.out(g.const(0.25), MP.MP_SPECULAR)
    g.done()
    return m
REG = step("M_A9_Regolit (desatüre, iki ölçek, uzakta düz normal)", regolit)

def toz():
    m = new_material("M_A9_Toz")
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", True)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception:
        pass
    g = G(m)
    uv = g.e(unreal.MaterialExpressionTextureCoordinate, coordinate_index=0)
    u = g.mask(uv, r=True); v = g.mask(uv, g=True)
    su = g.sat(g.inv(g.absx(g.subc(g.mulc(u, 2.0), 1.0))))
    sv = g.sat(g.inv(g.absx(g.subc(g.mulc(v, 2.0), 1.0))))
    shape = g.mul(g.mul(su, su), sv)
    cd = g.e(unreal.MaterialExpressionPerInstanceCustomData, data_index=0)
    g.out(g.mul(g.mul(shape, cd), g.scalar("MaxOpacity", 0.55)), MP.MP_OPACITY)
    g.out(g.mul(g.vec("DustColor", LC(0.62, 0.6, 0.57)), g.scalar("Brightness", 4200.0)), MP.MP_EMISSIVE_COLOR)
    g.done()
    return m
TOZ = step("M_A9_Toz (yarı saydam şerit, örnek başına solma)", toz)

# ------------------------------------------------------------------ 3. arazi
def mesh_of(n):
    for p in eal.list_assets(MESH + n, recursive=True, include_folder=False):
        a = eal.load_asset(p)
        if isinstance(a, unreal.StaticMesh) and a.get_name() == n:
            return a

def terrain():
    files = sorted(glob.glob(os.path.join(SRC, "SM_A9_Ay_*.glb")))
    for a in actors.get_all_level_actors():
        if a.get_actor_label().startswith("Ay_SM_A9_Ay_"):
            actors.destroy_actor(a)
    tris = 0
    for f in files:
        n = os.path.splitext(os.path.basename(f))[0]
        t = unreal.AssetImportTask()
        for k, v in (("filename", f), ("destination_path", MESH + n), ("automated", True), ("replace_existing", True), ("save", False)):
            t.set_editor_property(k, v)
        tools.import_asset_tasks([t])
        m = mesh_of(n)
        ns = m.get_editor_property("nanite_settings"); ns.set_editor_property("enabled", False)
        sms.set_nanite_settings(m, ns, apply_changes=False)
        sms.remove_collisions(m)
        bs = m.get_editor_property("body_setup")
        bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        far = "_H3_" in n
        if not far:
            opts = unreal.EditorScriptingMeshReductionOptions()
            sets = []
            for pct, scr in ((1.0, 1.0), (0.4, 0.35), (0.15, 0.12)):
                s = unreal.EditorScriptingMeshReductionSettings()
                s.set_editor_property("percent_triangles", pct); s.set_editor_property("screen_size", scr)
                sets.append(s)
            opts.set_editor_property("reduction_settings", sets)
            opts.set_editor_property("auto_compute_lod_screen_size", False)
            sms.set_lods(m, opts)
        m.set_material(0, REG)
        eal.save_loaded_asset(m)
        a = actors.spawn_actor_from_object(m, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
        a.set_actor_label("Ay_" + n)
        c = a.static_mesh_component
        c.set_mobility(unreal.ComponentMobility.STATIC)
        c.set_editor_property("cast_shadow", not far)
        c.set_collision_profile_name("BlockAll")
        tris += m.get_num_triangles(0)
    log("      %d arazi parçası, LOD0 toplam %d üçgen" % (len(files), tris))
step("Arazi parçaları (LOD + tam çarpışma)", terrain)

# ------------------------------------------------------------------ 4. sahne ve ışık
def scene():
    removed = []
    for a in actors.get_all_level_actors():
        lab = a.get_actor_label()
        if lab == "Zemin" or lab.startswith("Sutun_") or isinstance(a, (unreal.SkyAtmosphere, unreal.ExponentialHeightFog)) \
                or a.get_class().get_name() in ("VolumetricCloud", "SkyAtmosphere", "ExponentialHeightFog"):
            removed.append(lab); actors.destroy_actor(a)
    log("      kaldırıldı: " + ", ".join(removed))
    craft = find("Aether9_Test")
    cy = craft.get_actor_rotation().yaw if craft else 0.0
    sun = find("Gunes")
    sun.set_actor_rotation(unreal.Rotator(roll=0, pitch=-12.0, yaw=cy + 35.0), False)
    lc = sun.light_component
    for k, v in (("intensity", 75000.0), ("light_source_angle", 0.25), ("dynamic_shadow_distance_movable_light", 30000.0),
                 ("dynamic_shadow_cascades", 3), ("cascade_distribution_exponent", 3.0), ("shadow_sharpen", 0.6),
                 ("atmosphere_sun_light", False), ("cast_shadows", True)):
        try: lc.set_editor_property(k, v)
        except Exception: log("      uyarı: güneş %s ayarlanamadı" % k)
    for k, v in (("use_ray_traced_distance_field_shadows", True), ("distance_field_shadow_distance", 400000.0)):
        try: lc.set_editor_property(k, v)
        except Exception: log("      uyarı: güneş %s ayarlanamadı" % k)
    sky = find("GokIsigi")
    if sky:
        sc = sky.light_component
        for k, v in (("real_time_capture", False), ("source_type", unreal.SkyLightSourceType.SLS_CAPTURED_SCENE),
                     ("lower_hemisphere_is_black", False), ("lower_hemisphere_color", LC(0.035, 0.036, 0.04)),
                     ("intensity", 1.0), ("cast_shadows", False)):
            try: sc.set_editor_property(k, v)
            except Exception: log("      uyarı: gökyüzü ışığı %s ayarlanamadı" % k)
        sky.set_actor_location(unreal.Vector(0, 0, 800), False, False)
        try: sc.recapture_sky()
        except Exception: pass
    b = find("Ay_Yansima") or actors.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 900))
    b.set_actor_label("Ay_Yansima")
    b.set_actor_rotation(unreal.Rotator(roll=0, pitch=35.0, yaw=cy + 180.0), False)   # yerden yukarı ve kabine doğru
    bc = b.light_component
    bc.set_mobility(unreal.ComponentMobility.MOVABLE)
    for k, v in (("intensity", 1800.0), ("light_color", unreal.Color(r=198, g=208, b=226, a=255)), ("cast_shadows", False),
                 ("specular_scale", 0.3), ("atmosphere_sun_light", False), ("forward_shading_priority", 0)):
        try: bc.set_editor_property(k, v)
        except Exception: log("      uyarı: yansıma %s ayarlanamadı" % k)
    log("      güneş 12° (yaw %.0f), kaynak açısı 0.25°, CSM 300 m + DF gölge 4 km; yansıma 1800 lux soğuk gri" % (cy + 35))
step("Vakum gökyüzü, sert güneş, yer yansıması", scene)

def dust():
    craft = find("Aether9_Test")
    comp = craft.get_component_by_class(unreal.RegolithDustComponent)
    comp.set_editor_property("streak_mesh", eal.load_asset("/Engine/BasicShapes/Plane"))
    comp.set_editor_property("streak_material", TOZ)
    log("      toz bileşeni: Plane + M_A9_Toz")
step("Regolit tozu bağlandı", dust)

def save():
    unreal.EditorAssetLibrary.save_directory("/Game/_Project/Art/Textures/Ay", only_if_is_dirty=True, recursive=True)
    unreal.EditorAssetLibrary.save_directory("/Game/_Project/Art/Materials/Ay", only_if_is_dirty=True, recursive=True)
    unreal.EditorAssetLibrary.save_directory("/Game/Meshes/Ay", only_if_is_dirty=True, recursive=True)
    log("      seviye kaydı: %s" % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
step("Kaydet", save)
log("BITTI")
flush()
