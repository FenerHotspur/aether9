# Aether-9: M_A9_Regolit3 = M_A9_Regolit2 (organik toz aynı) + gerçek bölge verisi (LROC NAC DTM, Tools/meshgen/ay_arazi_gercek.py).
#   T_A9_Bolge_Normal : dünya uzayı normali (3 m/piksel, ±6144 m) -> ağın çözemediği krater ve yamaçlar uzakta ışık alır
#   T_A9_Bolge_Renk   : R boşluk, G pişmiş güneş gölgesi (300 m'lik gölge haritasının ötesi), B parlaklık
#   Yakında (ayak hizası) 0.6 m'lik ek ayrıntı katmanı. Kayalar (köşe rengi B = 0) kendi normalini korur.
# MI_A9_Regolit'in parametre değerleri korunur. Geri almak: MI_A9_Regolit ebeveynini M_A9_Regolit2 yap, eski GLB'leri git'ten al.
import os, traceback, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Saved", "A9_Regolit3.txt")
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
    if eal.does_asset_exist(DIR + "/M_A9_Regolit3"):
        m = eal.load_asset(DIR + "/M_A9_Regolit3")
    else:
        m = tools.create_asset("M_A9_Regolit3", DIR, unreal.Material, unreal.MaterialFactoryNew())
    col = eal.load_asset(DIR + "/MPC_A9_Toz")
    TB = eal.load_asset("/Game/_Project/Art/Textures/Ay/T_A9_Regolit_BaseColor")
    TN = eal.load_asset("/Game/_Project/Art/Textures/Ay/T_A9_Regolit_Normal")
    TW = eal.load_asset("/Game/_Project/Art/Cockpit/Dokular/Asinma/T_A9_Asinma")
    SRC = os.path.join(PROJ, "Kaynak_Varliklar", "Ay")
    TC = unreal.TextureCompressionSettings
    def bolge(ad, sik):
        t = unreal.AssetImportTask()
        for k, v in dict(filename=os.path.join(SRC, ad + ".png"), destination_path="/Game/_Project/Art/Textures/Ay", automated=True, replace_existing=True, save=False).items(): t.set_editor_property(k, v)
        tools.import_asset_tasks([t]); x = eal.load_asset("/Game/_Project/Art/Textures/Ay/" + ad)
        for k, v in dict(srgb=False, compression_settings=sik, flip_green_channel=False, address_x=unreal.TextureAddress.TA_CLAMP, address_y=unreal.TextureAddress.TA_CLAMP,
                         never_stream=False,     # Ay sahnesinde kod tam çözünürlükte tutar (A9MoonMaps::Hold); Dünya yörüngesinde bırakır
                         lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP if "Normal" in ad else unreal.TextureGroup.TEXTUREGROUP_WORLD).items(): x.set_editor_property(k, v)
        eal.save_loaded_asset(x); log("%s %dx%d" % (ad, x.blueprint_get_size_x(), x.blueprint_get_size_y())); return x
    RN = bolge("T_A9_Bolge_Normal", TC.TC_NORMALMAP); RC = bolge("T_A9_Bolge_Renk", TC.TC_MASKS)
    if None in (m, col, TB, TN, TW, RN, RC):
        raise RuntimeError("varlık eksik: %s" % [x is None for x in (m, col, TB, TN, TW, RN, RC)])
    mel.delete_all_material_expressions(m)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT); m.set_editor_property("tangent_space_normal", False)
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
    vcol = g.e(unreal.MaterialExpressionVertexColor)
    vc = g.mask(vcol, r=True); arazi = g.mask(vcol, b=True)
    cam = g.e(unreal.MaterialExpressionCameraPositionWS)
    dist = g.mulc(g.op(unreal.MaterialExpressionDistance, wp, cam), 0.01)
    na = g.tex(TN, uvA, "normal"); nb = g.tex(TN, uvB, "normal")
    uvR = g.addc(g.mulc(xy, 1.0 / 12288.0), 0.5)
    rn = g.tex(RN, uvR, "normal"); rc = g.tex(RC, uvR, "mask")
    uvK = g.mulc(xy, 1.0 / 0.61); kb = g.tex(TB, uvK); kn = g.tex(TN, uvK, "normal"); uvG = g.addc(g.mulc(xy, 1.0 / 53.0), 0.13); gb = g.tex(TB, uvG)
    vn = g.e(unreal.MaterialExpressionVertexNormalWS)
    def cust(code, girdi, tip):
        c = g.e(unreal.MaterialExpressionCustom); c.set_editor_property("output_type", tip); c.set_editor_property("code", code)
        L2 = []
        for n in girdi: q = unreal.CustomInput(); q.set_editor_property("input_name", n); L2.append(q)
        c.set_editor_property("inputs", L2)
        for n, (nd, o) in girdi.items(): g.c(nd, c, n, o)
        return c
    CT = unreal.CustomMaterialOutputType
    # Bölge dokuları ±6144 m'dir: ötesinde (etek) ağın kendi normali ve düz renk konuşur, dokunun kenarı uzamaz.
    ic = cust("return 1.-smoothstep(5650.,6100.,max(abs(Xy.x),abs(Xy.y)));", dict(Xy=(xy, "")), CT.CMOT_FLOAT1)
    # Orta uzaklık (60 m - 5 km): DTM'in 3 m'lik pikseli ile ayak dibindeki toz arasında kalan 0,5-40 m kraterler. Küreyle aynı eğim dokusu, altıgen örnekleme.
    EG = eal.load_asset("/Game/_Project/Orbit/T_A9_Ay_Egim")
    HEX = open(os.path.join(PROJ, "Tools", "a9_o1_ay_kur.py"), encoding="utf-8").read(); HEX = HEX[HEX.index("struct K{"):HEX.index("K z;float3 p=")]
    ego = g.e(unreal.MaterialExpressionTextureObject, texture=EG, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    egim = cust(HEX + """float w=smoothstep(55.,160.,Dist)*Arazi;float2 dx=ddx(Xy),dy=ddy(Xy);[branch]if(w<.01)return float3(0.,0.,0.);
K z;float3 a=z.s(D,DSampler,Xy/260.,dx/260.,dy/260.),b=z.s(D,DSampler,Xy/57.+.3,dx/57.,dy/57.);return (a*.85+b*.7*saturate(1.6-Dist/900.))*w*Guc2;""", dict(Xy=(xy, ""), D=(ego, ""), Dist=(dist, ""), Arazi=(arazi, ""), Guc2=(g.scalar("KraterGucu", 0.8), "")), unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    # bölge normali 45 m'den sonra devreye girer; ayrıntı normalleri uzakta söner
    nrm = cust("""float k=smoothstep(45.,170.,Dist)*Arazi*Ic;float3 r=normalize(Rn);float3 b=normalize(lerp(Vn,r,k));
float2 d=(Na.xy*.62+Nb.xy*.5*(1.-saturate(Dist/520.)))*(1.-saturate(Dist/260.))+Kn.xy*.75*saturate(1.-Dist/14.);
b=normalize(b);b=normalize(b-float3(Eg.xy,0.)*saturate(b.z*1.5));
return normalize(b+float3(d,0.)*Guc);""", dict(Ic=(ic, ""), Eg=(egim, ""), Dist=(dist, ""), Arazi=(arazi, ""), Rn=(rn, "RGB"), Vn=(vn, ""), Na=(na, "RGB"), Nb=(nb, "RGB"), Kn=(kn, "RGB"), Guc=(g.scalar("NormalGucu", 0.85), "")), CT.CMOT_FLOAT3)
    base = cust("""float kn=dot(Kb,float3(.3,.59,.11));float gn=dot(Gb,float3(.3,.59,.11));
float c=Con*.9+.35;c*=lerp(1.,.55+kn*1.05,saturate(1.-Dist/14.)*.75);c*=lerp(1.,.72+gn*.65,.6);
float bolge=lerp(Vc,lerp(.75,Rc.b/.55*.75*(.82+.36*Rc.r),Ic),Arazi);
float sh=lerp(1.,lerp(Golge,1.,Rc.g),smoothstep(210.,290.,Dist)*Arazi*Ic);
float3 V=normalize(Cam-Wp);float ph=saturate(dot(V,normalize(Gun.xyz)));float opp=1.+.38*exp((ph-1.)*9.);
return c*bolge*sh*opp*Alb*Tin*(1.+1.7*Eg.z);""", dict(Ic=(ic, ""), Eg=(egim, ""), Con=(contrast, ""), Kb=(kb, "RGB"), Gb=(gb, "RGB"), Dist=(dist, ""), Vc=(vc, ""), Rc=(rc, "RGB"), Arazi=(arazi, ""), Golge=(g.scalar("GolgeTabani", 0.05), ""),
        Cam=(cam, ""), Wp=(wp, ""), Gun=(g.vec("GunesYonu", LC(-0.8012, -0.5610, 0.2079)), ""), Alb=(g.scalar("Albedo", 0.16), ""), Tin=(g.vec("Tint", LC(1.0, 0.985, 0.96)), "")), CT.CMOT_FLOAT3)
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
    # Etek (6-20 km) 13,5-19,5 km arasında noktalanarak söner; yalnız maskeli örnek (MI_A9_Regolit_Etek) bunu kullanır, asıl arazi opaktır.
    sol = cust("float f=smoothstep(13500.,19500.,length(Xy));return InterleavedGradientNoise(Parameters.SvPosition.xy,View.StateFrameIndexMod8)>=f?1.:0.;", dict(Xy=(xy, "")), CT.CMOT_FLOAT1)
    mel.connect_material_property(sol, "", MP.MP_OPACITY_MASK)
    mel.recompile_material(m); eal.save_loaded_asset(m)
    mi = eal.load_asset(DIR + "/MI_A9_Regolit")
    mi.set_editor_property("parent", m); mel.update_material_instance(mi); eal.save_loaded_asset(mi)
    log("MI_A9_Regolit -> M_A9_Regolit3")
    ye = DIR + "/MI_A9_Regolit_Etek"
    if eal.does_asset_exist(ye): eal.delete_asset(ye)
    me = eal.duplicate_asset(DIR + "/MI_A9_Regolit", ye); bo = me.get_editor_property("base_property_overrides")
    bo.set_editor_property("override_blend_mode", True); bo.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED); me.set_editor_property("base_property_overrides", bo); mel.update_material_instance(me); eal.save_loaded_asset(me)
    log("M_A9_Regolit3 kuruldu: organik toz (kutupsal kümeler + yarıçap iplikleri, tek bükük ışın)")
    # ---- arazi ağları: aynı yollara yeniden içe aktar (harita aktörleri değişmez)
    import glob
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); top = 0
    # Saved/A9_Ay3_Suzgec.txt varsa yalnız adı bu metni içeren parçalar (ör. H3) yenilenir: tam kurulum ~17 dk sürer
    sz = os.path.join(PROJ, "Saved", "A9_Ay3_Suzgec.txt"); suz = open(sz).read().split() if os.path.exists(sz) else [""]
    for f in sorted(glob.glob(os.path.join(SRC, "SM_A9_Ay_*.glb"))):
        if not any(q in f for q in suz): continue
        n = os.path.splitext(os.path.basename(f))[0]; t = unreal.AssetImportTask()
        for k, v in dict(filename=f, destination_path="/Game/Meshes/Ay/" + n, automated=True, replace_existing=True, save=False).items(): t.set_editor_property(k, v)
        tools.import_asset_tasks([t]); y = "/Game/Meshes/Ay/%s/%s/StaticMeshes/%s" % (n, n, n); sm = eal.load_asset(y)
        if not sm: raise RuntimeError("mesh yok " + y)
        ns = sm.get_editor_property("nanite_settings"); ns.set_editor_property("enabled", False); sms.set_nanite_settings(sm, ns, apply_changes=False)
        sms.remove_collisions(sm); sm.get_editor_property("body_setup").set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        if "_H3_" not in n and "Etek" not in n:
            o = unreal.EditorScriptingMeshReductionOptions(); st = []
            for pct, scr in ((1.0, 1.0), (0.45, 0.30), (0.18, 0.10)):
                q = unreal.EditorScriptingMeshReductionSettings(); q.set_editor_property("percent_triangles", pct); q.set_editor_property("screen_size", scr); st.append(q)
            o.set_editor_property("reduction_settings", st); o.set_editor_property("auto_compute_lod_screen_size", False); sms.set_lods(sm, o)
        sm.set_material(0, me if "Etek" in n else mi); eal.save_loaded_asset(sm); top += sm.get_num_triangles(0)
        b = sm.get_bounding_box(); log("%s LOD %s kutu %.0f..%.0f %.0f..%.0f m" % (n, [sm.get_num_triangles(i) for i in range(sm.get_num_lods())], b.min.x/100, b.max.x/100, b.min.y/100, b.max.y/100))
    log("arazi LOD0 toplam %d" % top)
    log("BITTI")
except Exception:
    log(traceback.format_exc())
with open(LOG, "w", encoding="utf-8") as f: f.write("\n".join(L) + "\n")
