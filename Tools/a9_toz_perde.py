# Aether-9: regolit toz örtüsü materyali (M_A9_TozPerde) + toz bileşenine bağlama. Editörde, Play kapalıyken.
#  Zemine 35 cm yukarıda, merkezden dışa akan ışınsal çizgiler; yarı saydam, aydınlatılmış (güneş + yansıma
#  zeminle aynı tonda). Optik derinlik bakış açısıyla artar: yatay bakışta perde kalınlaşır, tepeden incelir.
#  Parametreler (C++ yazar): Intensity 0..1, Center (cm).
# Çıktı: TozPerdeLog.txt
import os, traceback, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "TozPerdeLog.txt")
MAT = "/Game/_Project/Art/Materials/Ay/"
eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools(); MP = unreal.MaterialProperty
L = []
def log(m): L.append(str(m)); unreal.log("[A9] " + str(m))
def LC(r, g, b): return unreal.LinearColor(r=r, g=g, b=b, a=1.0)

class G:
    def __init__(self, m): self.m = m; self.x, self.y = -2200, 0
    def e(self, cls, **p):
        self.y += 90
        if self.y > 1500: self.y = 0; self.x += 260
        ex = mel.create_material_expression(self.m, cls, self.x, self.y)
        for k, v in p.items(): ex.set_editor_property(k, v)
        return ex
    def c(self, a, b, pin="", out=""): mel.connect_material_expressions(a, out, b, pin)
    def const(self, v): return self.e(unreal.MaterialExpressionConstant, r=float(v))
    def scalar(self, n, v): return self.e(unreal.MaterialExpressionScalarParameter, parameter_name=n, default_value=float(v))
    def vec(self, n, col): return self.e(unreal.MaterialExpressionVectorParameter, parameter_name=n, default_value=col)
    def op(self, cls, a, b=None, **p):
        ex = self.e(cls, **p)
        if a is not None: self.c(a, ex, "A")
        if b is not None: self.c(b, ex, "B")
        return ex
    def mul(self, a, b): return self.op(unreal.MaterialExpressionMultiply, a, b)
    def add(self, a, b): return self.op(unreal.MaterialExpressionAdd, a, b)
    def sub(self, a, b): return self.op(unreal.MaterialExpressionSubtract, a, b)
    def div(self, a, b): return self.op(unreal.MaterialExpressionDivide, a, b)
    def mulc(self, a, k): return self.op(unreal.MaterialExpressionMultiply, a, None, const_b=float(k))
    def addc(self, a, k): return self.op(unreal.MaterialExpressionAdd, a, None, const_b=float(k))
    def one(self, cls, a, **p):
        ex = self.e(cls, **p); self.c(a, ex, ""); return ex
    def sat(self, a): return self.one(unreal.MaterialExpressionSaturate, a)
    def inv(self, a): return self.one(unreal.MaterialExpressionOneMinus, a)
    def absx(self, a): return self.one(unreal.MaterialExpressionAbs, a)
    def sin(self, a): return self.one(unreal.MaterialExpressionSine, a, period=6.2831853)
    def wave(self, a):  # 0.5 + 0.5 sin
        return self.addc(self.mulc(self.sin(a), 0.5), 0.5)
    def mask(self, a, r=False, g=False, b=False):
        ex = self.e(unreal.MaterialExpressionComponentMask, r=r, g=g, b=b, a=False); self.c(a, ex, ""); return ex
    def out(self, ex, prop, o=""): mel.connect_material_property(ex, o, prop)

def build():
    full = MAT + "M_A9_TozPerde"
    if eal.does_asset_exist(full):
        m = eal.load_asset(full); mel.delete_all_material_expressions(m)
    else:
        m = tools.create_asset("M_A9_TozPerde", MAT[:-1], unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    m.set_editor_property("two_sided", True)
    try: m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    except Exception: log("uyarı: translucency_lighting_mode")
    g = G(m)
    wp = g.e(unreal.MaterialExpressionWorldPosition)
    cen = g.vec("Center", LC(0, 0, 0))
    rel = g.mulc(g.sub(g.mask(wp, r=True, g=True), g.mask(cen, r=True, g=True)), 0.01)   # m
    rx = g.mask(rel, r=True); ry = g.mask(rel, g=True)
    d = g.e(unreal.MaterialExpressionDistance); g.c(rel, d, "A"); g.c(g.const(0.0), d, "B")
    at = g.e(unreal.MaterialExpressionArctangent2); g.c(ry, at, "Y"); g.c(rx, at, "X")
    tm = g.e(unreal.MaterialExpressionTime)
    # ışınsal çizgiler (iki frekans + mesafeyle hafif kıvrım)
    r1 = g.wave(g.add(g.mulc(at, 53.0), g.mulc(d, 0.013)))
    r2 = g.wave(g.addc(g.add(g.mulc(at, 131.0), g.mulc(d, -0.021)), 2.0))
    r3 = g.wave(g.addc(g.mulc(at, 17.0), 0.7))
    rays = g.addc(g.mulc(g.mul(g.mul(r1, r2), g.addc(g.mulc(r3, 0.6), 0.4)), 0.55), 0.45)
    # dışa akan yoğunluk dalgaları (~30 m/s)
    pulse = g.addc(g.mulc(g.wave(g.sub(g.mulc(d, 0.33), g.mulc(tm, 10.0))), 0.45), 0.55)
    inner = g.sat(g.mulc(g.addc(d, -2.5), 1.0 / 7.0))
    reach = g.scalar("ReachM", 240.0)
    outer = g.inv(g.sat(g.div(d, reach)))
    camz = g.absx(g.mask(g.e(unreal.MaterialExpressionCameraVectorWS), b=True))
    grazing = g.sat(g.div(g.const(0.16), g.addc(camz, 0.02)))
    inten = g.scalar("Intensity", 0.0)
    opa = g.mul(g.mul(g.mul(g.mul(g.mul(g.mul(inten, g.scalar("MaxOpacity", 0.97)), rays), pulse), inner), outer), grazing)
    g.out(g.sat(opa), MP.MP_OPACITY)
    g.out(g.vec("DustColor", LC(0.30, 0.295, 0.285)), MP.MP_BASE_COLOR)
    g.out(g.const(1.0), MP.MP_ROUGHNESS)
    g.out(g.const(0.0), MP.MP_SPECULAR)
    mel.recompile_material(m); eal.save_loaded_asset(m)
    return m

try:
    m = build(); log("M_A9_TozPerde hazır")
    ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    craft = [a for a in ea.get_all_level_actors() if a.get_actor_label() == "Aether9_Test"][0]
    comp = craft.get_component_by_class(unreal.RegolithDustComponent)
    comp.set_editor_property("sheet_material", m)
    comp.set_editor_property("max_particles", 2000)
    log("toz bileşeni: SheetMaterial bağlandı, MaxParticles 2000")
    log("seviye kaydı: %s" % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
    log("BITTI")
except Exception:
    log(traceback.format_exc())
with open(LOG, "w", encoding="utf-8") as f: f.write("\n".join(L) + "\n")
