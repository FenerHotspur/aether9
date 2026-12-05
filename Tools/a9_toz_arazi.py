# Aether-9: regolit tozunu arazi materyaline taşı + kokpite pencere dolgu ışığı. Editörde, Play kapalıyken.
#  1. MPC_A9_Toz (DustIntensity, DustCenter) - C++ RegolithDustComponent her kare yazar
#  2. M_A9_Regolit'e toz katmanı: merkezden dışa akan ışınsal çizgiler, dışa doğru incelir; temel rengi
#     açar ve gölgeleri doldurur (güneşte parlayan asılı toz) -> yakında krater/kaya ayrıntısı kaybolur.
#     Arazinin kendisine çizildiği için tümsek/kraterleri birebir izler, ek çizim çağrısı yoktur.
#  3. Toz bileşeni: DustCollection bağlanır, düz örtü (SheetMaterial) kapatılır
#  4. Kokpit_Isik_Pencere: pencereden giren zemin yansıması (soğuk gri, gölgesiz nokta ışık)
# Çıktı: TozAraziLog.txt
import os, traceback, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "TozAraziLog.txt")
DIR = "/Game/_Project/Art/Materials/Ay"
eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools(); MP = unreal.MaterialProperty
L = []
def log(m): L.append(str(m)); unreal.log("[A9] " + str(m))
def LC(r, g, b, a=1.0): return unreal.LinearColor(r=r, g=g, b=b, a=a)

class G:
    def __init__(self, m): self.m = m; self.x, self.y = -3400, 1800
    def e(self, cls, **p):
        self.y += 90
        if self.y > 3200: self.y = 1800; self.x += 260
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
    def sin(self, a): return self.one(unreal.MaterialExpressionSine, a, period=6.2831853)
    def wave(self, a): return self.addc(self.mulc(self.sin(a), 0.5), 0.5)
    def mask(self, a, r=False, g=False, b=False):
        ex = self.e(unreal.MaterialExpressionComponentMask, r=r, g=g, b=b, a=False); self.c(a, ex, ""); return ex

def mpc():
    full = DIR + "/MPC_A9_Toz"
    if eal.does_asset_exist(full):
        c = eal.load_asset(full)
    else:
        c = tools.create_asset("MPC_A9_Toz", DIR, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
    sp = unreal.CollectionScalarParameter(); sp.set_editor_property("parameter_name", "DustIntensity"); sp.set_editor_property("default_value", 0.0)
    vp = unreal.CollectionVectorParameter(); vp.set_editor_property("parameter_name", "DustCenter"); vp.set_editor_property("default_value", LC(0, 0, 0, 0))
    c.set_editor_property("scalar_parameters", [sp]); c.set_editor_property("vector_parameters", [vp])
    eal.save_loaded_asset(c)
    log("MPC_A9_Toz: DustIntensity, DustCenter")
    return c

def input_of(m, prop):
    node = mel.get_material_property_input_node(m, prop)
    out = ""
    try: out = mel.get_material_property_input_node_output_name(m, prop) or ""
    except Exception: pass
    return node, out

def regolit(col):
    m = eal.load_asset(DIR + "/M_A9_Regolit")
    bc, bco = input_of(m, MP.MP_BASE_COLOR)
    if bc is None:
        raise RuntimeError("M_A9_Regolit temel renk girişi bulunamadı")
    if bc.get_editor_property("desc") == "A9TOZ":
        log("toz katmanı zaten var, M_A9_Regolit atlandı"); return m
    em, emo = input_of(m, MP.MP_EMISSIVE_COLOR)
    g = G(m)
    di = g.e(unreal.MaterialExpressionCollectionParameter, collection=col, parameter_name="DustIntensity")
    dc = g.e(unreal.MaterialExpressionCollectionParameter, collection=col, parameter_name="DustCenter")
    wp = g.e(unreal.MaterialExpressionWorldPosition)
    rel = g.mulc(g.sub(g.mask(wp, r=True, g=True), g.mask(dc, r=True, g=True)), 0.01)
    rx = g.mask(rel, r=True); ry = g.mask(rel, g=True)
    d = g.e(unreal.MaterialExpressionDistance); g.c(rel, d, "A"); g.c(g.const(0.0), d, "B")
    at = g.e(unreal.MaterialExpressionArctangent2); g.c(ry, at, "Y"); g.c(rx, at, "X")
    tm = g.e(unreal.MaterialExpressionTime)
    r1 = g.wave(g.add(g.mulc(at, 53.0), g.mulc(d, 0.013)))
    r2 = g.wave(g.addc(g.add(g.mulc(at, 131.0), g.mulc(d, -0.021)), 2.0))
    r3 = g.wave(g.addc(g.mulc(at, 17.0), 0.7))
    rays = g.addc(g.mulc(g.mul(g.mul(r1, r2), g.addc(g.mulc(r3, 0.6), 0.4)), 0.55), 0.45)
    pulse = g.addc(g.mulc(g.wave(g.sub(g.mulc(d, 0.33), g.mulc(tm, 10.0))), 0.4), 0.6)
    inner = g.sat(g.mulc(g.addc(d, -2.5), 1.0 / 6.0))
    outer = g.inv(g.sat(g.div(d, g.scalar("DustReachM", 260.0))))
    amt = g.sat(g.mul(g.mul(g.mul(g.mul(g.mul(di, g.scalar("DustDensity", 1.15)), rays), pulse), inner), outer))
    dcol = g.vec("DustColor", LC(0.34, 0.335, 0.325))
    lb = g.e(unreal.MaterialExpressionLinearInterpolate); g.c(bc, lb, "A", bco); g.c(dcol, lb, "B"); g.c(g.mulc(amt, 0.8), lb, "Alpha")
    lb.set_editor_property("desc", "A9TOZ")
    mel.connect_material_property(lb, "", MP.MP_BASE_COLOR)
    glow = g.mul(g.mul(dcol, g.scalar("DustGlow", 260.0)), g.mulc(amt, 0.65))   # gölgeyi dolduran saçılmış güneş
    if em is not None:
        ea = g.e(unreal.MaterialExpressionAdd); g.c(em, ea, "A", emo); g.c(glow, ea, "B")
        mel.connect_material_property(ea, "", MP.MP_EMISSIVE_COLOR)
    else:
        mel.connect_material_property(glow, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m); eal.save_loaded_asset(m)
    log("M_A9_Regolit: toz katmanı eklendi (emisif önceden %s)" % ("vardı" if em else "yoktu"))
    return m

def bind(col):
    ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = ea.get_all_level_actors()
    craft = [a for a in acts if a.get_actor_label() == "Aether9_Test"][0]
    comp = craft.get_component_by_class(unreal.RegolithDustComponent)
    comp.set_editor_property("dust_collection", col)
    comp.set_editor_property("sheet_material", None)
    log("toz bileşeni: DustCollection bağlandı, düz örtü kapalı")
    panel = [a for a in acts if a.get_actor_label() == "Kokpit_Isik_Panel"]
    if not panel:
        log("uyarı: Kokpit_Isik_Panel yok, pencere ışığı eklenmedi"); return
    ct = craft.get_actor_transform()
    rel = ct.inverse_transform_location(panel[0].get_actor_location())
    loc = ct.transform_location(unreal.Vector(rel.x + 55.0, rel.y, rel.z - 20.0))
    old = [a for a in acts if a.get_actor_label() == "Kokpit_Isik_Pencere"]
    a = old[0] if old else ea.spawn_actor_from_class(unreal.PointLight, loc, unreal.Rotator(0, 0, 0))
    a.set_actor_location(loc, False, False)
    a.set_actor_label("Kokpit_Isik_Pencere")
    lc = a.get_component_by_class(unreal.LocalLightComponent)
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    lc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    lc.set_editor_property("intensity", 90.0)
    lc.set_editor_property("light_color", unreal.Color(r=196, g=206, b=224, a=255))
    lc.set_editor_property("attenuation_radius", 280.0)
    lc.set_editor_property("cast_shadows", False)
    lc.set_editor_property("source_radius", 25.0)
    if not old:
        a.attach_to_actor(craft, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD,
                          unreal.AttachmentRule.KEEP_WORLD, False)
    log("Kokpit_Isik_Pencere: 90 cd soğuk gri, panel ışığının %+.0f cm önünde" % 55.0)

try:
    col = mpc(); regolit(col); bind(col)
    log("seviye kaydı: %s" % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
    log("BITTI")
except Exception:
    log(traceback.format_exc())
with open(LOG, "w", encoding="utf-8") as f: f.write("\n".join(L) + "\n")
