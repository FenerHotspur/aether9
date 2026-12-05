# Aether-9: M_A9_Regolit'i yeniden kurar; toz katmanı organik. Editörde, Play kapalıyken (adım 12'den sonra).
#  Eski desen: iki sinüs ışını (53 ve 131 çizgi) -> yakında dikey şeritlenme (bantlama).
#  Yeni: tek düşük frekans ışın + kutupsal koordinatta T_A9_Asinma'dan
#    - R (uzun ince çizgi) yarıçap boyunca: dışa akan ince toz iplikleri
#    - G (leke) dışa kayan kümeler: düzensiz yoğunluk bulutları
#    - açı küme gürültüsüyle bükülür -> düz ışın yok
#  Parametre adları aynı (DustDensity, DustGlow, DustReachM): MI_A9_Regolit değerleri korunur.
import os, traceback, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "TozOrganikLog.txt")
DIR = "/Game/_Project/Art/Materials/Ay"
eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary; MP = unreal.MaterialProperty
L = []
def log(m): L.append(str(m)); unreal.log("[A9] " + str(m))
def LC(r, g, b, a=1.0): return unreal.LinearColor(r=r, g=g, b=b, a=a)

class G:
    def __init__(self, m): self.m = m; self.x, self.y = -2600, 0
    def e(self, cls, **p):
        self.y += 90
        if self.y > 1800: self.y = 0; self.x += 260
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
    def sub(self, a, b): return self.op(unreal.MaterialExpressionSubtract, a, b)
    def div(self, a, b): return self.op(unreal.MaterialExpressionDivide, a, b)
    def mulc(self, a, k, ao=""): return self.op(unreal.MaterialExpressionMultiply, a, None, ao, const_b=float(k))
    def addc(self, a, k, ao=""): return self.op(unreal.MaterialExpressionAdd, a, None, ao, const_b=float(k))
    def subc(self, a, k): return self.op(unreal.MaterialExpressionSubtract, a, None, const_b=float(k))
    def one(self, cls, a, ao="", **p):
        ex = self.e(cls, **p); self.c(a, ex, "", ao); return ex
    def sat(self, a): return self.one(unreal.MaterialExpressionSaturate, a)
    def inv(self, a): return self.one(unreal.MaterialExpressionOneMinus, a)
    def sin(self, a): return self.one(unreal.MaterialExpressionSine, a, period=6.2831853)
    def wave(self, a): return self.addc(self.mulc(self.sin(a), 0.5), 0.5)
    def mask(self, a, r=False, g=False, b=False, ao=""):
        ex = self.e(unreal.MaterialExpressionComponentMask, r=r, g=g, b=b, a=False); self.c(a, ex, "", ao); return ex  # tüm kanallar açıkça
    def append(self, a, b):
        ex = self.e(unreal.MaterialExpressionAppendVector); self.c(a, ex, "A"); self.c(b, ex, "B"); return ex
    def lerp(self, a, b, alpha, ao=""):
        ex = self.e(unreal.MaterialExpressionLinearInterpolate); self.c(a, ex, "A", ao); self.c(b, ex, "B"); self.c(alpha, ex, "Alpha"); return ex
    def tex(self, t, uv, kind="color"):
        ST = unreal.MaterialSamplerType
        ex = self.e(unreal.MaterialExpressionTextureSample, texture=t,
                    sampler_type={"color": ST.SAMPLERTYPE_COLOR, "normal": ST.SAMPLERTYPE_NORMAL, "mask": ST.SAMPLERTYPE_MASKS}[kind])
        self.c(uv, ex, "UVs"); return ex

try:
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    if eal.does_asset_exist(DIR + "/M_A9_Regolit2"):
        m = eal.load_asset(DIR + "/M_A9_Regolit2")
    else:
        m = tools.create_asset("M_A9_Regolit2", DIR, unreal.Material, unreal.MaterialFactoryNew())
    col = eal.load_asset(DIR + "/MPC_A9_Toz")
    TB = eal.load_asset("/Game/_Project/Art/Textures/Ay/T_A9_Regolit_BaseColor")
    TN = eal.load_asset("/Game/_Project/Art/Textures/Ay/T_A9_Regolit_Normal")
    TW = eal.load_asset("/Game/_Project/Art/Cockpit/Dokular/Asinma/T_A9_Asinma")
    if None in (m, col, TB, TN, TW):
        raise RuntimeError("varlık eksik: %s" % [x is None for x in (m, col, TB, TN, TW)])
    mel.delete_all_material_expressions(m)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    g = G(m)
    # ---- regolit (adım 11 ile aynı)
    wp = g.e(unreal.MaterialExpressionWorldPosition)
    xy = g.mulc(g.mask(wp, r=True, g=True), 0.01)
    uvA = g.mulc(xy, 1.0 / 2.3); uvB = g.addc(g.mulc(xy, 1.0 / 9.7), 0.37)
    a = g.tex(TB, uvA); b = g.tex(TB, uvB)
    lw = g.e(unreal.MaterialExpressionConstant3Vector, constant=LC(0.3, 0.59, 0.11))
    la = g.op(unreal.MaterialExpressionDotProduct, a, lw, "RGB"); lb = g.op(unreal.MaterialExpressionDotProduct, b, lw, "RGB")
    lum = g.mulc(g.add(la, lb), 0.5)
    contrast = g.sat(g.addc(g.mul(g.subc(lum, 0.42), g.scalar("Contrast", 2.4)), 0.5))
    vc = g.mask(g.e(unreal.MaterialExpressionVertexColor), r=True)
    base = g.mul(g.mul(g.mul(g.addc(g.mulc(contrast, 0.9), 0.35), vc), g.scalar("Albedo", 0.16)), g.vec("Tint", LC(1.0, 0.985, 0.96)))
    na = g.tex(TN, uvA, "normal"); nb = g.tex(TN, uvB, "normal")
    n = g.lerp(na, nb, g.const(0.45), "RGB"); g.c(nb, n, "B", "RGB")
    cam = g.e(unreal.MaterialExpressionCameraPositionWS)
    dist = g.mulc(g.op(unreal.MaterialExpressionDistance, wp, cam), 0.01)
    fade = g.sat(g.mulc(dist, 1.0 / 260.0))
    nrm = g.lerp(n, g.e(unreal.MaterialExpressionConstant3Vector, constant=LC(0, 0, 1)), fade)
    # ---- toz (organik)
    di = g.e(unreal.MaterialExpressionCollectionParameter, collection=col, parameter_name="DustIntensity")
    dc = g.e(unreal.MaterialExpressionCollectionParameter, collection=col, parameter_name="DustCenter")
    rel = g.mulc(g.sub(g.mask(wp, r=True, g=True), g.mask(dc, r=True, g=True)), 0.01)
    d = g.op(unreal.MaterialExpressionDistance, rel, g.const(0.0))
    at = g.e(unreal.MaterialExpressionArctangent2); g.c(g.mask(rel, g=True), at, "Y"); g.c(g.mask(rel, r=True), at, "X")
    t = g.e(unreal.MaterialExpressionTime)
    an = g.mulc(at, 1.0 / 6.2831853)                                        # -0.5..0.5 (tam sayı katlarında dikişsiz)
    # dışa kayan kümeler: kutupsal UV (açı x 5, yarıçap/34 - zaman)
    uv_c = g.append(g.mulc(an, 5.0), g.sub(g.mulc(d, 1.0 / 34.0), g.mulc(t, 0.85)))
    clump = g.mulc(g.tex(TW, uv_c, "mask"), 1.0, "G")
    # ince iplikler: R kanalının uzun ekseni yarıçap boyunca
    uv_s = g.append(g.sub(g.mulc(d, 1.0 / 95.0), g.mulc(t, 0.55)), g.add(g.mulc(an, 21.0), g.mulc(clump, 0.35)))
    strand = g.mulc(g.tex(TW, uv_s, "mask"), 1.0, "R")
    # kümelerle bükülen tek düşük frekans ışın
    ray = g.wave(g.add(g.mulc(at, 23.0), g.mulc(clump, 2.2)))
    rays = g.addc(g.mulc(g.add(g.mulc(ray, 0.35), g.mulc(strand, 0.65)), 0.75), 0.25)
    clumps = g.addc(g.mulc(clump, 1.1), 0.3)
    pulse = g.addc(g.mulc(g.wave(g.sub(g.mulc(d, 0.21), g.mulc(t, 6.5))), 0.3), 0.7)
    inner = g.sat(g.mulc(g.addc(d, -2.5), 1.0 / 6.0))
    outer = g.inv(g.sat(g.div(d, g.scalar("DustReachM", 260.0))))
    amt = g.sat(g.mul(g.mul(g.mul(g.mul(g.mul(g.mul(di, g.scalar("DustDensity", 1.15)), rays), clumps), pulse), inner), outer))
    dcol = g.vec("DustColor", LC(0.34, 0.335, 0.325))
    bcol = g.lerp(base, dcol, g.mulc(amt, 0.8))
    mel.connect_material_property(bcol, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(g.mul(g.mul(dcol, g.scalar("DustGlow", 260.0)), g.mulc(amt, 0.65)), "", MP.MP_EMISSIVE_COLOR)
    mel.connect_material_property(nrm, "", MP.MP_NORMAL)
    mel.connect_material_property(g.const(0.96), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(g.const(0.25), "", MP.MP_SPECULAR)
    mel.recompile_material(m); eal.save_loaded_asset(m)
    mi = eal.load_asset(DIR + "/MI_A9_Regolit")
    mi.set_editor_property("parent", m); mel.update_material_instance(mi); eal.save_loaded_asset(mi)
    log("MI_A9_Regolit -> M_A9_Regolit2")
    log("M_A9_Regolit2 kuruldu: organik toz (kutupsal kümeler + yarıçap iplikleri, tek bükük ışın)")
    log("BITTI")
except Exception:
    log(traceback.format_exc())
with open(LOG, "w", encoding="utf-8") as f: f.write("\n".join(L) + "\n")
