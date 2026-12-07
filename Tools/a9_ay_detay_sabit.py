# AYFIX: M_A9_Ay_Yorunge ayrinti dokusu iki SABIT dosemeden orneklenir ve capraz gecisle karistirilir (kayan doseme yerine).
#   Grafik a9_o1_ay_kur.py ile AYNI kurulur; tek fark: ayrinti = iki ornek (DetailTiling, DetailTilingB) + DetailBlend,
#   karisimda kontrast korunur ( 0.5 + (lerp - 0.5) / sqrt((1-b)^2 + b^2) ). DetailBlend = 0 iken eski malzemeyle birebir aynidir.
#   Renk, isik (Lambert: normal . SunDir), Brightness / Ambient, dokular DEGISMEZ. Cikti: Saved/A9_Ay_Detay_Sabit.json
#   Geri al: AyFix\Geri_Al.bat (yedek: Kaynak_Varliklar/Yedek/2026-12-07_ay/M_A9_Ay_Yorunge.uasset.orig)
import unreal, os, json, traceback
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
DEST = "/Game/_Project/Orbit"; LOG = os.path.join(PROJ, "Saved", "A9_Ay_Detay_Sabit.json")
MEL = unreal.MaterialEditingLibrary; EAL = unreal.EditorAssetLibrary
out = {"hata": [], "adim": []}
def sp(o, k, v):
    try: o.set_editor_property(k, v); return True
    except Exception as e: out["hata"].append("%s.%s: %s" % (o.get_name(), k, e)); return False
try:
    yedek = os.path.join(PROJ, "Kaynak_Varliklar", "Yedek", "2026-12-07_ay", "M_A9_Ay_Yorunge.uasset.orig")
    if not os.path.exists(yedek): raise RuntimeError("yedek yok, durduruldu: " + yedek)
    alb = unreal.load_asset(DEST + "/T_A9_Ay_Albedo"); nrm = unreal.load_asset(DEST + "/T_A9_Ay_Normal"); det = unreal.load_asset(DEST + "/T_A9_Ay_Detay")
    mat = unreal.load_asset(DEST + "/M_A9_Ay_Yorunge")
    if not (alb and nrm and det and mat): raise RuntimeError("varlik eksik")
    out["once_dugum"] = MEL.get_num_material_expressions(mat)
    MEL.delete_all_material_expressions(mat)
    sp(mat, "shading_model", unreal.MaterialShadingModel.MSM_UNLIT); sp(mat, "two_sided", True)
    def E(cls, x, y): return MEL.create_material_expression(mat, cls, x, y)
    def C(a, ao, b, bi):
        if not MEL.connect_material_expressions(a, ao, b, bi): out["hata"].append("baglanti: %s.%s -> %s.%s" % (a.get_name(), ao, b.get_name(), bi))
    def K(v, x, y):
        k = E(unreal.MaterialExpressionConstant, x, y); sp(k, "r", v); return k
    def P(ad, v, x, y):
        p = E(unreal.MaterialExpressionScalarParameter, x, y); sp(p, "parameter_name", ad); sp(p, "default_value", v); return p
    s_alb = E(unreal.MaterialExpressionTextureSample, -900, -300); sp(s_alb, "texture", alb); sp(s_alb, "sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    s_nrm = E(unreal.MaterialExpressionTextureSample, -900, 100); sp(s_nrm, "texture", nrm); sp(s_nrm, "sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    uvd = E(unreal.MaterialExpressionTextureCoordinate, -1900, -700); sp(uvd, "u_tiling", 1.0); sp(uvd, "v_tiling", 0.5)
    # ayrinti A (eski ornek, ayni parametre adi) ve B (yeni: iki kat sik, sabit)
    dtA = P("DetailTiling", 5.0, -1900, -580); uvA = E(unreal.MaterialExpressionMultiply, -1650, -700); C(uvd, "", uvA, "A"); C(dtA, "", uvA, "B")
    sA = E(unreal.MaterialExpressionTextureSample, -1400, -700); sp(sA, "texture", det); sp(sA, "sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS); C(uvA, "", sA, "UVs")
    dtB = P("DetailTilingB", 10.0, -1900, -900); uvB = E(unreal.MaterialExpressionMultiply, -1650, -960); C(uvd, "", uvB, "A"); C(dtB, "", uvB, "B")
    sB = E(unreal.MaterialExpressionTextureSample, -1400, -960); sp(sB, "texture", det); sp(sB, "sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS); C(uvB, "", sB, "UVs")
    bl = P("DetailBlend", 0.0, -1400, -1150)
    lr = E(unreal.MaterialExpressionLinearInterpolate, -1150, -800); C(sA, "R", lr, "A"); C(sB, "R", lr, "B"); C(bl, "", lr, "Alpha")
    # kontrast korumasi: w = sqrt((1-b)^2 + b^2);  ayrinti = 0.5 + (lerp - 0.5) / w
    omb = E(unreal.MaterialExpressionOneMinus, -1150, -1150); C(bl, "", omb, "")
    q1 = E(unreal.MaterialExpressionMultiply, -1000, -1150); C(omb, "", q1, "A"); C(omb, "", q1, "B")
    q2 = E(unreal.MaterialExpressionMultiply, -1000, -1050); C(bl, "", q2, "A"); C(bl, "", q2, "B")
    qs = E(unreal.MaterialExpressionAdd, -860, -1100); C(q1, "", qs, "A"); C(q2, "", qs, "B")
    w = E(unreal.MaterialExpressionSquareRoot, -740, -1100); C(qs, "", w, "")
    half = K(0.5, -1000, -900)
    cen = E(unreal.MaterialExpressionSubtract, -980, -800); C(lr, "", cen, "A"); C(half, "", cen, "B")
    dv = E(unreal.MaterialExpressionDivide, -840, -800); C(cen, "", dv, "A"); C(w, "", dv, "B")
    dfin = E(unreal.MaterialExpressionAdd, -700, -800); C(dv, "", dfin, "A"); C(half, "", dfin, "B")
    two = K(2.0, -700, -500)
    detm = E(unreal.MaterialExpressionMultiply, -550, -600); C(dfin, "", detm, "A"); C(two, "", detm, "B")
    col = E(unreal.MaterialExpressionMultiply, -400, -350); C(s_alb, "RGB", col, "A"); C(detm, "", col, "B")
    sun = E(unreal.MaterialExpressionVectorParameter, -900, 400); sp(sun, "parameter_name", "SunDir"); sp(sun, "default_value", unreal.LinearColor(-0.5, -0.6, 0.62, 0.0))
    ndl = E(unreal.MaterialExpressionDotProduct, -400, 200)
    yontem = "normal haritasi (teget->dunya)"
    try:
        tr = E(unreal.MaterialExpressionTransform, -650, 100)
        def en(cls, iste, yasak=()):
            ad = [n for n in dir(cls) if n.isupper() and iste in n and not any(y in n for y in yasak)]
            out["adim"].append({"enum": cls.__name__, "secilen": ad})
            return getattr(cls, sorted(ad, key=len)[0])
        tr.set_editor_property("transform_source_type", en(unreal.MaterialVectorCoordTransformSource, "TANGENT"))
        tr.set_editor_property("transform_type", en(unreal.MaterialVectorCoordTransform, "WORLD", ("TRANSLATED", "CAMERA", "PERIODIC", "INSTANCE", "ABSOLUTE")))
        C(s_nrm, "RGB", tr, ""); C(tr, "", ndl, "A")
    except Exception:
        out["hata"].append("transform dugumu: " + traceback.format_exc()); yontem = "kose normali (yedek)"
        vn = E(unreal.MaterialExpressionVertexNormalWS, -650, 250); C(vn, "", ndl, "A")
    C(sun, "", ndl, "B")
    sat = E(unreal.MaterialExpressionSaturate, -250, 200); C(ndl, "", sat, "")
    br = P("Brightness", 3.0, -400, 400); am = P("Ambient", 0.012, -400, 520)
    lit = E(unreal.MaterialExpressionMultiply, -100, 250); C(sat, "", lit, "A"); C(br, "", lit, "B")
    tot = E(unreal.MaterialExpressionAdd, 50, 300); C(lit, "", tot, "A"); C(am, "", tot, "B")
    fin = E(unreal.MaterialExpressionMultiply, 200, -50); C(col, "", fin, "A"); C(tot, "", fin, "B")
    if not MEL.connect_material_property(fin, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR): out["hata"].append("emissive baglanamadi")
    MEL.recompile_material(mat)
    out["malzeme"] = {"aydinlatma": yontem, "dugum": MEL.get_num_material_expressions(mat)}
    if out["hata"]:
        out["kaydedildi"] = False   # hata varsa diske YAZILMAZ: eski malzeme dosyasi oldugu gibi kalir
    else:
        out["kaydedildi"] = bool(EAL.save_loaded_asset(mat))
except Exception:
    out["hata"].append(traceback.format_exc())
out["bitti"] = True
json.dump(out, open(LOG, "w"), indent=1, default=str)
