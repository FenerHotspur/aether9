# Aether-9 adım 2: üretilen kokpit meshlerini ve Poly Haven dokularını içe aktarır, RX 560X
# kurallarına göre ayarlar, materyalleri kurar ve L_Test'teki greybox kutuları değiştirir.
# Tekrar çalıştırılabilir (greybox yoksa önceki K3D_ aktörlerinin konumlarını kullanır).
# Çıktı: Adim2Log.txt
import os, glob, math, traceback
import unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
GEN = os.path.join(PROJ, "Kaynak_Varliklar", "Uretilen")
TEXSRC = os.path.join(PROJ, "Kaynak_Varliklar", "07_Dokular")
MESH_DIR = "/Game/Meshes/Cockpit"
TEX_DIR = "/Game/_Project/Art/Cockpit/Dokular"
MAT_DIR = "/Game/_Project/Art/Materials/Kokpit"
MPC_PATH = "/Game/_Project/Art/Materials/MPC_Cockpit"
LOG = os.path.join(PROJ, "Adim2Log.txt")

eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

lines = []
def log(m):
    lines.append(str(m)); unreal.log("[A9] " + str(m))
def flush():
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
def step(name, fn):
    try:
        r = fn(); log("OK    " + name); return r
    except Exception:
        log("HATA  " + name + "\n" + traceback.format_exc()); return None

def import_task(path, dest, name=None):
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", path)
    t.set_editor_property("destination_path", dest)
    if name:
        t.set_editor_property("destination_name", name)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", True)
    tools.import_asset_tasks([t])
    return list(t.get_editor_property("imported_object_paths") or [])

# ================================================================== 1. meshler
MESH = {}
SWITCH_PARTS = ("SM_A9_Salter_Govde", "SM_A9_Salter_Kol", "SM_A9_Salter_Kapak")

def import_meshes():
    for f in sorted(glob.glob(os.path.join(GEN, "SM_A9_*.glb"))):
        name = os.path.splitext(os.path.basename(f))[0]
        if name == "SM_A9_Kalibrasyon":
            continue
        existing = "%s/%s/StaticMeshes/%s" % (MESH_DIR, name, name)
        if eal.does_asset_exist(existing):
            MESH[name] = eal.load_asset(existing); continue
        for p in import_task(f, "%s/%s" % (MESH_DIR, name)):
            a = unreal.load_asset(p)
            if isinstance(a, unreal.StaticMesh):
                MESH[name] = a
    log("      %d mesh içe aktarıldı" % len(MESH))

def tri_count(mesh):
    for fn in (lambda: mesh.get_num_triangles(0), lambda: sms.get_number_triangles(mesh, 0)):
        try:
            return int(fn())
        except Exception:
            pass
    return -1

def fix_meshes():
    total = 0
    for name, mesh in MESH.items():
        try:
            ns = mesh.get_editor_property("nanite_settings")
            ns.set_editor_property("enabled", False)
            try:
                sms.set_nanite_settings(mesh, ns, apply_changes=True)
            except Exception:
                mesh.set_editor_property("nanite_settings", ns)
        except Exception as e:
            log("      UYARI %s nanite: %s" % (name, e))
        try:
            bs = sms.get_lod_build_settings(mesh, 0)
            bs.set_editor_property("generate_lightmap_u_vs", True)
            bs.set_editor_property("src_lightmap_index", 0)
            bs.set_editor_property("dst_lightmap_index", 1)
            sms.set_lod_build_settings(mesh, 0, bs)
            mesh.set_editor_property("light_map_coordinate_index", 1)
        except Exception as e:
            log("      UYARI %s lightmap: %s" % (name, e))
        tris = tri_count(mesh)
        try:
            mesh.set_editor_property("light_map_resolution", 128 if tris > 800 else 64)
        except Exception:
            pass
        if tris > 2000:
            try:
                o = unreal.EditorScriptingMeshReductionOptions()
                o.set_editor_property("auto_compute_lod_screen_size", False)
                S = unreal.EditorScriptingMeshReductionSettings
                o.set_editor_property("reduction_settings", [S(percent_triangles=1.0, screen_size=1.0),
                                                             S(percent_triangles=0.4, screen_size=0.35),
                                                             S(percent_triangles=0.25, screen_size=0.15)])
                log("      %s LOD sayısı: %s" % (name, sms.set_lods(mesh, o)))
            except Exception as e:
                log("      UYARI %s LOD: %s" % (name, e))
        try:
            sms.remove_collisions(mesh)
            if name in SWITCH_PARTS:
                sms.add_simple_collisions(mesh, unreal.ScriptCollisionShapeType.BOX)
        except Exception as e:
            log("      UYARI %s çarpışma: %s" % (name, e))
        total += max(tris, 0)
        eal.save_loaded_asset(mesh)
    log("      toplam %d üçgen (LOD0), Nanite kapalı" % total)

# ================================================================== 2. dokular
TEX = {}
def import_textures():
    for setdir in sorted(glob.glob(os.path.join(TEXSRC, "*"))):
        setname = os.path.basename(setdir)
        for f in sorted(glob.glob(os.path.join(setdir, "*.*"))):
            low = f.lower()
            kind = "BaseColor" if "_basecolor" in low else "Normal" if "_normal" in low else "ARM" if "_arm" in low else None
            if not kind:
                continue
            name = "T_%s_%s" % (setname, kind)
            existing = "%s/%s/%s" % (TEX_DIR, setname, name)
            if eal.does_asset_exist(existing):
                TEX[(setname, kind)] = eal.load_asset(existing); continue
            for p in import_task(f, "%s/%s" % (TEX_DIR, setname), name):
                t = unreal.load_asset(p)
                if isinstance(t, unreal.Texture2D):
                    TCS = unreal.TextureCompressionSettings
                    if kind == "Normal":
                        t.set_editor_property("compression_settings", TCS.TC_NORMALMAP)
                        t.set_editor_property("srgb", False)
                        t.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP)
                    elif kind == "ARM":
                        t.set_editor_property("compression_settings", TCS.TC_MASKS)
                        t.set_editor_property("srgb", False)
                    else:
                        t.set_editor_property("srgb", True)
                    t.set_editor_property("max_texture_size", 2048 if setname in ("Panel", "Konsol") else 1024)
                    eal.save_loaded_asset(t)
                    TEX[(setname, kind)] = t
    log("      %d doku (Normal: TC_Normalmap, ARM: TC_Masks sRGB kapalı, en fazla 2048)" % len(TEX))

# ================================================================== 3. materyaller
def LC(r, g, b, a=1.0):
    return unreal.LinearColor(r=r, g=g, b=b, a=a)

class G:
    """Küçük materyal grafiği yardımcısı."""
    def __init__(self, name, shading=None):
        full = MAT_DIR + "/" + name
        if eal.does_asset_exist(full):
            self.m = eal.load_asset(full)
            mel.delete_all_material_expressions(self.m)
        else:
            self.m = tools.create_asset(name, MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
        if shading:
            self.m.set_editor_property("shading_model", shading)
        self.x = -1600; self.y = 0
    def e(self, cls, **props):
        self.y += 90
        if self.y > 1400:
            self.y = 0; self.x += 260
        ex = mel.create_material_expression(self.m, cls, self.x, self.y)
        for k, v in props.items():
            ex.set_editor_property(k, v)
        return ex
    def c(self, a, b, pin="", out=""):
        mel.connect_material_expressions(a, out, b, pin)
    # kısa yollar
    def const(self, v):
        return self.e(unreal.MaterialExpressionConstant, r=float(v))
    def scalar(self, n, v):
        return self.e(unreal.MaterialExpressionScalarParameter, parameter_name=n, default_value=float(v))
    def vec(self, n, col):
        return self.e(unreal.MaterialExpressionVectorParameter, parameter_name=n, default_value=col)
    def op(self, cls, a, b=None, **props):
        ex = self.e(cls, **props)
        if a is not None:
            self.c(a, ex, "A")
        if b is not None:
            self.c(b, ex, "B")
        return ex
    def mul(self, a, b): return self.op(unreal.MaterialExpressionMultiply, a, b)
    def add(self, a, b): return self.op(unreal.MaterialExpressionAdd, a, b)
    def sub(self, a, b): return self.op(unreal.MaterialExpressionSubtract, a, b)
    def mulc(self, a, k): return self.op(unreal.MaterialExpressionMultiply, a, None, const_b=float(k))
    def addc(self, a, k): return self.op(unreal.MaterialExpressionAdd, a, None, const_b=float(k))
    def subc(self, a, k): return self.op(unreal.MaterialExpressionSubtract, a, None, const_b=float(k))
    def maxx(self, a, b): return self.op(unreal.MaterialExpressionMax, a, b)
    def minn(self, a, b): return self.op(unreal.MaterialExpressionMin, a, b)
    def one(self, cls, a, **props):
        ex = self.e(cls, **props); self.c(a, ex, ""); return ex
    def sat(self, a): return self.one(unreal.MaterialExpressionSaturate, a)
    def frac(self, a): return self.one(unreal.MaterialExpressionFrac, a)
    def absx(self, a): return self.one(unreal.MaterialExpressionAbs, a)
    def inv(self, a): return self.one(unreal.MaterialExpressionOneMinus, a)
    def floor(self, a): return self.one(unreal.MaterialExpressionFloor, a)
    def sine(self, a): return self.one(unreal.MaterialExpressionSine, a)
    def sqrt(self, a): return self.one(unreal.MaterialExpressionSquareRoot, a)
    def lerp(self, a, b, alpha, ca=None, cb=None):
        ex = self.e(unreal.MaterialExpressionLinearInterpolate)
        if a is not None: self.c(a, ex, "A")
        else: ex.set_editor_property("const_a", float(ca))
        if b is not None: self.c(b, ex, "B")
        else: ex.set_editor_property("const_b", float(cb))
        self.c(alpha, ex, "Alpha")
        return ex
    def mask(self, a, r=False, g=False, b=False):
        ex = self.e(unreal.MaterialExpressionComponentMask, r=r, g=g, b=b, a=False); self.c(a, ex, ""); return ex
    def uv(self):
        return self.e(unreal.MaterialExpressionTextureCoordinate, coordinate_index=0)
    def line(self, x, center, width_k):
        """saturate(1 - |x - center| * k): ince parlak çizgi"""
        return self.sat(self.inv(self.mulc(self.absx(self.subc(x, center)), width_k)))
    def grid_line(self, x, count, k):
        return self.line(self.frac(self.addc(self.mulc(x, count), 0.5)), 0.5, k)
    def mpc(self, pname):
        ex = self.e(unreal.MaterialExpressionCollectionParameter)
        ex.set_editor_property("collection", unreal.load_asset(MPC_PATH))
        ex.set_editor_property("parameter_name", pname)
        return ex
    def power_gate(self, pname, use_default):
        """lerp(1, MPC[pname], UsePower) — UsePower=0 ise her zaman açık."""
        return self.lerp(None, self.mpc(pname), self.scalar("UsePower", use_default), ca=1.0)
    def out(self, ex, prop, pin=""):
        mel.connect_material_property(ex, pin, prop)
    def done(self):
        mel.recompile_material(self.m)
        eal.save_loaded_asset(self.m)
        return self.m

MP = unreal.MaterialProperty
MATS = {}

def m_boya():
    g = G("M_A9_Boya")
    uvt = g.mul(g.uv(), g.scalar("Tiling", 1.0))
    ST = unreal.MaterialSamplerType
    base = g.e(unreal.MaterialExpressionTextureSampleParameter2D, parameter_name="BaseTex", texture=TEX[("Panel", "BaseColor")], sampler_type=ST.SAMPLERTYPE_COLOR)
    nrm = g.e(unreal.MaterialExpressionTextureSampleParameter2D, parameter_name="NormalTex", texture=TEX[("Panel", "Normal")], sampler_type=ST.SAMPLERTYPE_NORMAL)
    arm = g.e(unreal.MaterialExpressionTextureSampleParameter2D, parameter_name="ARMTex", texture=TEX[("Panel", "ARM")], sampler_type=ST.SAMPLERTYPE_MASKS)
    for t in (base, nrm, arm):
        g.c(uvt, t, "UVs")
    lum = g.op(unreal.MaterialExpressionDotProduct, None, None)
    g.c(base, lum, "A", "RGB")
    g.c(g.e(unreal.MaterialExpressionConstant3Vector, constant=LC(0.3, 0.59, 0.11)), lum, "B")
    mod = g.sat(g.mul(lum, g.scalar("Contrast", 2.6)))
    var = g.lerp(None, mod, g.scalar("Variation", 0.7), ca=1.0)
    painted = g.mul(g.vec("PaintColor", LC(0.2, 0.2, 0.2)), var)
    bc = g.e(unreal.MaterialExpressionLinearInterpolate)
    g.c(painted, bc, "A"); g.c(base, bc, "B", "RGB"); g.c(g.scalar("RustMix", 0.12), bc, "Alpha")
    g.out(bc, MP.MP_BASE_COLOR)
    rough = g.sat(g.add(g.mul(g.mask(arm, g=True), g.scalar("RoughScale", 1.0)), g.scalar("RoughBias", 0.0)))
    g.out(rough, MP.MP_ROUGHNESS)
    metal = g.mul(g.mask(arm, b=True), g.scalar("MetalScale", 0.0))
    g.out(g.add(metal, g.scalar("MetalBias", 0.0)), MP.MP_METALLIC)
    g.out(arm, MP.MP_AMBIENT_OCCLUSION, "R")
    nl = g.e(unreal.MaterialExpressionLinearInterpolate)
    g.c(g.e(unreal.MaterialExpressionConstant3Vector, constant=LC(0, 0, 1)), nl, "A")
    g.c(nrm, nl, "B", "RGB"); g.c(g.scalar("NormalStrength", 1.0), nl, "Alpha")
    g.out(nl, MP.MP_NORMAL)
    MATS["M_A9_Boya"] = g.done()

def m_crt():
    g = G("M_A9_CRT", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    uv = g.uv(); U = g.mask(uv, r=True); V = g.mask(uv, g=True)
    grid = g.mulc(g.maxx(g.grid_line(U, 8, 30), g.grid_line(V, 6, 30)), 0.22)
    t = g.e(unreal.MaterialExpressionTime)
    wave = g.addc(g.mulc(g.sine(g.add(g.mulc(U, 2.0), g.mulc(t, 0.35))), 0.18), 0.5)
    d = g.absx(g.sub(V, wave))
    trace = g.add(g.sat(g.inv(g.mulc(d, 70))), g.mulc(g.sat(g.inv(g.mulc(d, 10))), 0.25))
    scan = g.addc(g.mulc(g.sine(g.mulc(V, 220)), 0.5), 0.5)
    scanmul = g.inv(g.mul(g.inv(scan), g.scalar("ScanDepth", 0.35)))
    cuv = g.subc(uv, 0.5)
    r2 = g.op(unreal.MaterialExpressionDotProduct, cuv, cuv)
    vig = g.sat(g.inv(g.mulc(r2, 2.4)))
    sig = g.mul(g.mul(g.addc(g.add(grid, trace), 0.05), scanmul), vig)
    em = g.mul(g.mul(g.mul(g.vec("Phosphor", LC(0.2, 1.0, 0.3)), g.scalar("Strength", 2200.0)), sig), g.power_gate("BusAGlow", 1.0))
    g.out(em, MP.MP_EMISSIVE_COLOR)
    g.out(g.e(unreal.MaterialExpressionConstant3Vector, constant=LC(0.004, 0.006, 0.005)), MP.MP_BASE_COLOR)
    g.out(g.scalar("GlassRoughness", 0.08), MP.MP_ROUGHNESS)
    g.out(g.scalar("Specular", 0.9), MP.MP_SPECULAR)
    MATS["M_A9_CRT"] = g.done()

def m_uyari():
    g = G("M_A9_Uyari", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    uv = g.uv(); U = g.mask(uv, r=True); V = g.mask(uv, g=True)
    lit = g.sat(g.floor(U)); u = g.frac(U)
    edge = g.minn(g.minn(u, g.inv(u)), g.minn(V, g.inv(V)))
    cell = g.sat(g.mulc(edge, 12))
    legend = g.mul(g.line(V, 0.42, 9), g.sat(g.inv(g.mulc(g.absx(g.subc(u, 0.5)), 2.6))))
    legend2 = g.mul(g.line(V, 0.66, 12), g.sat(g.inv(g.mulc(g.absx(g.subc(u, 0.5)), 3.6))))
    bright = g.mul(cell, g.addc(g.mulc(g.maxx(legend, legend2), 0.5), 0.5))
    on = g.lerp(None, None, lit, ca=0.015, cb=1.0)
    em = g.mul(g.mul(g.mul(g.mul(g.vec("LampColor", LC(1.0, 0.55, 0.1)), g.scalar("Strength", 1200.0)), bright), on), g.power_gate("BusAGlow", 1.0))
    g.out(em, MP.MP_EMISSIVE_COLOR)
    g.out(g.mul(g.vec("LensColor", LC(0.35, 0.16, 0.03)), cell), MP.MP_BASE_COLOR)
    g.out(g.const(0.1), MP.MP_ROUGHNESS)
    g.out(g.const(0.9), MP.MP_SPECULAR)
    MATS["M_A9_Uyari"] = g.done()

def m_lamba():
    g = G("M_A9_Lamba", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    cuv = g.subc(g.uv(), 0.5)
    r = g.sqrt(g.op(unreal.MaterialExpressionDotProduct, cuv, cuv))
    glow = g.addc(g.mulc(g.sat(g.inv(g.mulc(r, 1.4))), 0.7), 0.3)
    em = g.mul(g.mul(g.mul(g.vec("LampColor", LC(1.0, 0.04, 0.02)), g.scalar("Strength", 1500.0)), glow), g.power_gate("EmergencyLights", 1.0))
    g.out(em, MP.MP_EMISSIVE_COLOR)
    g.out(g.vec("LensColor", LC(0.45, 0.02, 0.01)), MP.MP_BASE_COLOR)
    g.out(g.const(0.08), MP.MP_ROUGHNESS)
    g.out(g.const(0.9), MP.MP_SPECULAR)
    MATS["M_A9_Lamba"] = g.done()

def m_fdai():
    g = G("M_A9_FDAI")
    uv = g.uv(); U = g.mask(uv, r=True); V = g.mask(uv, g=True)
    lower = g.sat(g.mulc(g.subc(V, 0.5), 400))
    col = g.lerp(g.vec("SkyColor", LC(0.62, 0.6, 0.55)), g.vec("GroundColor", LC(0.025, 0.025, 0.028)), lower)
    pitch = g.mulc(g.grid_line(V, 18, 26), 0.85)
    merid = g.mulc(g.grid_line(U, 12, 34), 0.6)
    horizon = g.line(V, 0.5, 150)
    lines_ = g.maxx(g.maxx(pitch, merid), horizon)
    linecol = g.lerp(None, None, lower, ca=0.04, cb=0.9)
    final = g.lerp(col, linecol, lines_)
    g.out(final, MP.MP_BASE_COLOR)
    g.out(g.const(0.35), MP.MP_ROUGHNESS)
    g.out(g.mul(g.mul(final, g.scalar("Glow", 4.0)), g.power_gate("BusAGlow", 1.0)), MP.MP_EMISSIVE_COLOR)
    MATS["M_A9_FDAI"] = g.done()

def m_kadran():
    g = G("M_A9_KadranYuz")
    cuv = g.subc(g.uv(), 0.5)
    r = g.sqrt(g.op(unreal.MaterialExpressionDotProduct, cuv, cuv))
    at = g.e(unreal.MaterialExpressionArctangent2)
    g.c(g.mask(cuv, g=True), at, "Y"); g.c(g.mask(cuv, r=True), at, "X")
    tt = g.addc(g.mulc(at, 1.0 / 6.2832), 0.5)
    ringm = g.mul(g.sat(g.mulc(g.subc(r, 0.36), 60)), g.sat(g.mulc(g.sub(g.const(0.46), r), 60)))
    minor = g.mul(g.grid_line(tt, 40, 14), ringm)
    majm = g.mul(g.sat(g.mulc(g.subc(r, 0.28), 60)), g.sat(g.mulc(g.sub(g.const(0.46), r), 60)))
    major = g.mul(g.grid_line(tt, 8, 22), majm)
    arc = g.line(r, 0.47, 110)
    mk = g.maxx(g.maxx(minor, major), arc)
    g.out(g.lerp(None, None, mk, ca=0.015, cb=0.85), MP.MP_BASE_COLOR)
    g.out(g.const(0.6), MP.MP_ROUGHNESS)
    g.out(g.mul(g.mul(g.mul(mk, g.vec("Luminous", LC(0.6, 1.0, 0.7))), g.scalar("Glow", 6.0)), g.power_gate("BusAGlow", 1.0)), MP.MP_EMISSIVE_COLOR)
    MATS["M_A9_KadranYuz"] = g.done()

def m_dsky():
    g = G("M_A9_DSKYEkran")
    uv = g.uv(); U = g.mask(uv, r=True); V = g.mask(uv, g=True)
    band = g.maxx(g.maxx(g.line(V, 0.22, 7), g.line(V, 0.5, 7)), g.line(V, 0.78, 7))
    band = g.sat(g.mulc(band, 3))
    dig = g.sat(g.mulc(g.sub(g.const(0.33), g.absx(g.subc(g.frac(g.mulc(U, 5)), 0.5))), 20))
    seg = g.inv(g.mulc(g.line(g.frac(g.mulc(V, 3.57)), 0.5, 30), 0.8))
    mk = g.mul(g.mul(band, dig), seg)
    em = g.mul(g.mul(g.mul(g.vec("ELColor", LC(0.35, 1.0, 0.45)), g.scalar("Strength", 500.0)), g.addc(mk, 0.02)), g.power_gate("BusAGlow", 1.0))
    g.out(em, MP.MP_EMISSIVE_COLOR)
    g.out(g.e(unreal.MaterialExpressionConstant3Vector, constant=LC(0.01, 0.02, 0.012)), MP.MP_BASE_COLOR)
    g.out(g.const(0.3), MP.MP_ROUGHNESS)
    MATS["M_A9_DSKYEkran"] = g.done()

def mi(name, parent, scalars=None, vectors=None, textures=None):
    if parent not in MATS:
        log("      UYARI %s atlandı (ebeveyn %s yok)" % (name, parent)); return None
    full = MAT_DIR + "/" + name
    if eal.does_asset_exist(full):
        inst = eal.load_asset(full)
    else:
        inst = tools.create_asset(name, MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    inst.set_editor_property("parent", MATS[parent])
    for k, v in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(inst, k, float(v))
    for k, v in (vectors or {}).items():
        mel.set_material_instance_vector_parameter_value(inst, k, LC(*v))
    for k, s in (textures or {}).items():
        mel.set_material_instance_texture_parameter_value(inst, k, s)
    eal.save_loaded_asset(inst)
    MATS[name] = inst
    return inst

def texset(setname):
    return {"BaseTex": TEX[(setname, "BaseColor")], "NormalTex": TEX[(setname, "Normal")], "ARMTex": TEX[(setname, "ARM")]}

def instances():
    mi("MI_A9_Panel", "M_A9_Boya", {"Tiling": 1.2, "Variation": 0.8, "RoughScale": 0.9, "RoughBias": 0.05, "RustMix": 0.04},
       {"PaintColor": (0.028, 0.03, 0.032)}, texset("Panel"))
    mi("MI_A9_Konsol", "M_A9_Boya", {"Tiling": 1.0, "Variation": 0.6, "RustMix": 0.10},
       {"PaintColor": (0.16, 0.18, 0.15)}, texset("Konsol"))
    mi("MI_A9_Duvar", "M_A9_Boya", {"Tiling": 0.8, "Variation": 0.45, "RustMix": 0.03, "RoughBias": 0.1},
       {"PaintColor": (0.6, 0.6, 0.56)}, texset("Duvar"))
    mi("MI_A9_Zemin", "M_A9_Boya", {"Tiling": 1.0, "Variation": 0.8, "RustMix": 0.15, "MetalScale": 0.6},
       {"PaintColor": (0.05, 0.05, 0.05)}, texset("Duvar"))
    mi("MI_A9_Koltuk", "M_A9_Boya", {"Tiling": 3.0, "Variation": 0.3, "RustMix": 0.0, "RoughBias": 0.35, "NormalStrength": 0.4},
       {"PaintColor": (0.1, 0.11, 0.06)}, texset("Konsol"))
    mi("MI_A9_MetalCiplak", "M_A9_Boya", {"Tiling": 4.0, "Variation": 0.25, "RustMix": 0.0, "MetalBias": 1.0, "RoughScale": 0.45, "NormalStrength": 0.3},
       {"PaintColor": (0.62, 0.62, 0.6)}, texset("Panel"))
    mi("MI_A9_Bakalit", "M_A9_Boya", {"Tiling": 4.0, "Variation": 0.2, "RustMix": 0.0, "RoughScale": 0.4, "NormalStrength": 0.2},
       {"PaintColor": (0.012, 0.012, 0.012)}, texset("Panel"))
    mi("MI_A9_KapakKirmizi", "M_A9_Boya", {"Tiling": 4.0, "Variation": 0.5, "RustMix": 0.0, "RoughScale": 0.7},
       {"PaintColor": (0.42, 0.03, 0.02)}, texset("Konsol"))
    mi("MI_A9_CRT", "M_A9_CRT")
    mi("MI_A9_Uyari", "M_A9_Uyari")
    mi("MI_A9_Alarm", "M_A9_Lamba")
    mi("MI_A9_FDAI", "M_A9_FDAI")
    mi("MI_A9_KadranYuz", "M_A9_KadranYuz")
    mi("MI_A9_DSKYEkran", "M_A9_DSKYEkran")

# ================================================================== 4. sahne
def find(label):
    for a in actors.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
    return None

def rot_pyr(p, y, r):
    return unreal.Rotator(roll=r, pitch=p, yaw=y)

STATE = {}
def snapshot():
    """Greybox (ya da önceki K3D_) konumlarını kaydeder."""
    craft = find("Aether9_Test")
    STATE["craft"] = craft
    STATE["T"] = {}
    for a in actors.get_all_level_actors():
        lab = a.get_actor_label()
        for pre in ("Kokpit_", "K3D_"):
            if lab.startswith(pre):
                key = lab[len(pre):]
                if key not in STATE["T"] or pre == "Kokpit_":
                    STATE["T"][key] = (a.get_actor_location(), a.get_actor_rotation())
    log("      %d konum kaydedildi" % len(STATE["T"]))

def clear_old():
    n = 0
    keep_lights = ("Isik_CRT", "Isik_Panel", "Isik_Acil")
    for a in actors.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith("K3D_") or (lab.startswith("Kokpit_") and lab[7:] not in keep_lights):
            actors.destroy_actor(a); n += 1
    log("      %d eski kokpit aktörü silindi" % n)

def place(label, mesh, mat, loc, rot):
    a = actors.spawn_actor_from_class(unreal.StaticMeshActor, loc, rot)
    a.set_actor_label("K3D_" + label)
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    if mesh in MESH:
        c.set_static_mesh(MESH[mesh])
    else:
        log("      UYARI mesh yok: " + mesh)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    if mat in MATS:
        c.set_material(0, MATS[mat])
    else:
        log("      UYARI materyal yok: " + mat)
    a.attach_to_actor(STATE["craft"], "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD,
                      unreal.AttachmentRule.KEEP_WORLD, False)
    return a

SHELL = {  # greybox etiketi -> (mesh, materyal)
    "Zemin": ("SM_A9_Zemin", "MI_A9_Zemin"), "Tavan": ("SM_A9_Tavan", "MI_A9_Duvar"),
    "ArkaDuvar": ("SM_A9_ArkaDuvar", "MI_A9_Duvar"), "SolDuvar": ("SM_A9_SolDuvar", "MI_A9_Duvar"),
    "SagDuvar": ("SM_A9_SagDuvar", "MI_A9_Duvar"), "OnAlt": ("SM_A9_OnAlt", "MI_A9_Duvar"),
    "OnUst": ("SM_A9_OnUst", "MI_A9_Duvar"), "OnSol": ("SM_A9_OnSol", "MI_A9_Duvar"), "OnSag": ("SM_A9_OnSag", "MI_A9_Duvar"),
    "AnaPanel": ("SM_A9_AnaPanel", "MI_A9_Panel"), "SalterRafi": ("SM_A9_SalterRafi", "MI_A9_Panel"),
    "SolKonsol": ("SM_A9_YanKonsol", "MI_A9_Konsol"), "SagKonsol": ("SM_A9_YanKonsol", "MI_A9_Konsol"),
    "TavanPaneli": ("SM_A9_TavanPaneli", "MI_A9_Konsol"),
    "KoltukOturak": ("SM_A9_KoltukOturak", "MI_A9_Koltuk"), "KoltukSirt": ("SM_A9_KoltukSirt", "MI_A9_Koltuk"),
}

def build_scene():
    T = STATE["T"]
    craft = STATE["craft"]
    ct = craft.get_actor_transform()
    for lab, (mesh, mat) in SHELL.items():
        if lab in T:
            place(lab, mesh, mat, T[lab][0], T[lab][1])
        else:
            log("      UYARI konum yok: " + lab)
    # Derin pencere çerçevesi: açıklık merkezi araca göre (165, 0, 97.5)
    place("PencereCerceve", "SM_A9_PencereCerceve", "MI_A9_Panel",
          ct.transform_location(unreal.Vector(165, 0, 97.5 + 0)), craft.get_actor_rotation())
    # ---- Ana panel cihazları (panel yerel çerçevesi: ön yüz x = -4)
    ploc, prot = T["AnaPanel"]
    PT = unreal.Transform(location=ploc, rotation=prot, scale=unreal.Vector(1, 1, 1))
    def local_of(label, default):
        if label in T:
            v = PT.inverse_transform_location(T[label][0]); return v.y, v.z
        return default
    def at(lx, y, z):
        return PT.transform_location(unreal.Vector(lx, y, z))
    def roll(deg):
        return unreal.MathLibrary.compose_rotators(rot_pyr(0, 0, deg), prot)
    for side in ("CRT_Sol", "CRT_Sag"):
        y, z = local_of(side, (-45 if side.endswith("Sol") else 45, 2))
        place(side + "_Cerceve", "SM_A9_CRT_Cerceve", "MI_A9_Panel", at(-6.5, y, z), prot)
        place(side, "SM_A9_CRT_Ekran", "MI_A9_CRT", at(-6.0, y, z), prot)
    y, z = local_of("UyariMatrisi", (0, 21)); z = min(z, 21.0)
    place("UyariMatrisi_Cerceve", "SM_A9_Uyari_Cerceve", "MI_A9_Panel", at(-6.7, y, z), prot)
    place("UyariMatrisi", "SM_A9_Uyari_Lens", "MI_A9_Uyari", at(-6.7, y, z), prot)
    y, z = local_of("AnaAlarm", (0, -21.6))
    place("AnaAlarm_Govde", "SM_A9_Alarm_Govde", "MI_A9_Bakalit", at(-6.1, y, z), prot)
    place("AnaAlarm", "SM_A9_Alarm_Lens", "MI_A9_Alarm", at(-6.1, y, z), prot)
    place("FDAI_Cerceve", "SM_A9_FDAI_Cerceve", "MI_A9_Panel", at(-7.0, 0, 0), prot)
    place("FDAI_Top", "SM_A9_FDAI_Top", "MI_A9_FDAI", at(-2.5, 0, 0), prot)
    import random
    random.seed(9)
    for i, (y, z) in enumerate([(-30, -24), (30, -24), (-48, -24), (48, -24), (-66, -24), (66, -24), (-84, 0), (84, 0)]):
        place("Kadran_%d_Govde" % i, "SM_A9_Kadran_Govde", "MI_A9_Bakalit", at(-7.0, y, z), prot)
        place("Kadran_%d_Yuz" % i, "SM_A9_Kadran_Yuz", "MI_A9_KadranYuz", at(-7.0, y, z), prot)
        place("Kadran_%d_Ibre" % i, "SM_A9_Kadran_Ibre", "MI_A9_Duvar", at(-7.3, y, z), roll(random.uniform(-120, 120)))
    # ---- DSKY: sol konsolun üstünde
    if "SolKonsol" in T:
        cloc, crot = T["SolKonsol"]
        CT = unreal.Transform(location=cloc, rotation=crot, scale=unreal.Vector(1, 1, 1))
        dl = CT.transform_location(unreal.Vector(12, 0, 31.3))
        place("DSKY_Govde", "SM_A9_DSKY_Govde", "MI_A9_Konsol", dl, crot)
        place("DSKY_Tus", "SM_A9_DSKY_Tus", "MI_A9_Bakalit", dl, crot)
        place("DSKY_Ekran", "SM_A9_DSKY_Ekran", "MI_A9_DSKYEkran", dl, crot)
    log("      kabuk, panel cihazları, pencere çerçevesi ve DSKY yerleştirildi")

def switches():
    n = 0
    for a in actors.get_all_level_actors():
        lab = a.get_actor_label()
        if not lab.startswith("Salter_"):
            continue
        for prop, mesh, mat, loc in (("housing_mesh", "SM_A9_Salter_Govde", "MI_A9_MetalCiplak", (0, 0, 0)),
                                     ("moving_mesh", "SM_A9_Salter_Kol", "MI_A9_MetalCiplak", (0, 0, 0))):
            c = a.get_editor_property(prop)
            c.set_editor_property("static_mesh", MESH[mesh])
            c.set_editor_property("relative_scale3d", unreal.Vector(1, 1, 1))
            c.set_editor_property("relative_location", unreal.Vector(*loc))
            if mat in MATS:
                c.set_material(0, MATS[mat])
        if lab == "Salter_DescentEngineArm":
            try:
                g = a.get_editor_property("guard_mesh")
                g.set_editor_property("static_mesh", MESH["SM_A9_Salter_Kapak"])
                g.set_editor_property("relative_scale3d", unreal.Vector(1, 1, 1))
                g.set_editor_property("relative_location", unreal.Vector(2.6, 0, -1.2))
                g.set_material(0, MATS["MI_A9_KapakKirmizi"])
                a.set_editor_property("has_guard", True)
                log("      koruma kapağı: " + lab)
            except Exception as e:
                log("      UYARI kapak: %s" % e)
        n += 1
    log("      %d şalter yeni gövde/kol ile" % n)

def save_all():
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    log("      seviye kaydı: %s" % les.save_current_level())
    eal.save_directory("/Game/_Project", only_if_is_dirty=True, recursive=True)
    eal.save_directory(MESH_DIR, only_if_is_dirty=True, recursive=True)

# ================================================================== çalıştır
def drop_test():
    if eal.does_directory_exist(MESH_DIR + "/_Test"):
        eal.delete_directory(MESH_DIR + "/_Test")
step("Kalibrasyon testini sil", drop_test)
step("Meshleri içe aktar", import_meshes)
step("Mesh ayarları (Nanite kapalı, LOD, lightmap UV, çarpışma)", fix_meshes)
step("Dokuları içe aktar", import_textures)
for nm, fn in (("M_A9_Boya", m_boya), ("M_A9_CRT", m_crt), ("M_A9_Uyari", m_uyari), ("M_A9_Lamba", m_lamba),
               ("M_A9_FDAI", m_fdai), ("M_A9_KadranYuz", m_kadran), ("M_A9_DSKYEkran", m_dsky)):
    step("Materyal " + nm, fn)
step("Materyal örnekleri", instances)
step("Konumları kaydet", snapshot)
if STATE.get("craft") and "AnaPanel" in STATE.get("T", {}):
    step("Eski kutuları sil", clear_old)
    step("Yeni kokpiti yerleştir", build_scene)
    step("Şalterler", switches)
    step("Kaydet", save_all)
else:
    log("HATA araç ya da ana panel bulunamadı; sahne değiştirilmedi")
log("BITTI")
flush()
