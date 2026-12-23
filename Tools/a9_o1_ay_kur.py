# O1 (Yorunge yaklasmasi): Ay kuresi varliklarini kurar. Harita DEGISMEZ (kure calisma aninda C++'tan dogar).
#   Kaynak_Varliklar/09_Yorunge/{T_A9_Ay_Albedo.jpg,T_A9_Ay_Normal.png,T_A9_Ay_Detay.png} + SM_A9_Ay_Kure.obj  ->  /Game/_Project/Orbit
#   Malzeme M_A9_Ay_Yorunge: UNLIT, isik malzemede hesaplanir (Lambert: normal haritasi . SunDir) -> golge/isik maliyeti yok,
#   Lumen/Nanite gerekmez. Parametreler: SunDir (vektor), Brightness, Ambient (C++ sahnenin yonlu isigindan ayarlar).
# Albedo ve normal: NASA SVS CGI Moon Kit (LROC + LOLA), Tools/a9_ay_nasa_uret.py. Yakin ayrinti: egim dokusu (Tools/a9_ay_detay_uret.py), gunesle isiklanir; altigen orneklemeyle tekrar deseni yok, iki sabit oktav arasinda yumusak gecis.
# Kullanim: py a9_o1_ay_kur.py     Cikti: Saved/A9_O1_Kur.json     Geri al: /Game/_Project/Orbit klasorunu sil.
import unreal, os, json, traceback
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SRC = os.path.join(PROJ, "Kaynak_Varliklar", "09_Yorunge"); DEST = "/Game/_Project/Orbit"
LOG = os.path.join(PROJ, "Saved", "A9_O1_Kur.json")
MEL = unreal.MaterialEditingLibrary; EAL = unreal.EditorAssetLibrary
out = {"hata": [], "adim": []}

def imp(fn):
    t = unreal.AssetImportTask(); t.filename = os.path.join(SRC, fn); t.destination_path = DEST
    t.automated = True; t.replace_existing = True; t.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    out["adim"].append({"ice_aktar": fn, "yollar": [str(p) for p in t.imported_object_paths]})
    return [str(p) for p in t.imported_object_paths]

def sp(o, k, v):
    try: o.set_editor_property(k, v); return True
    except Exception as e: out["hata"].append("%s.%s: %s" % (o.get_name(), k, e)); return False

try:
    for fn in ("T_A9_Ay_Albedo.jpg", "T_A9_Ay_Normal.png", "T_A9_Ay_Egim.png"): imp(fn)
    mesh_yol = imp("SM_A9_Ay_Kure.obj")
    alb = unreal.load_asset(DEST + "/T_A9_Ay_Albedo"); nrm = unreal.load_asset(DEST + "/T_A9_Ay_Normal"); det = unreal.load_asset(DEST + "/T_A9_Ay_Egim")
    sp(alb, "srgb", True); sp(alb, "compression_settings", unreal.TextureCompressionSettings.TC_DEFAULT)
    sp(nrm, "srgb", False); sp(nrm, "compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
    sp(det, "srgb", False); sp(det, "compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
    for t in (alb, nrm, det):
        sp(t, "lod_group", unreal.TextureGroup.TEXTUREGROUP_WORLD)
        EAL.save_loaded_asset(t)
        out["adim"].append({"doku": t.get_name(), "boyut": [t.blueprint_get_size_x(), t.blueprint_get_size_y()]})

    # kure mesh'i: carpisma yok, Nanite kapali
    mesh = None
    for p in mesh_yol:
        a = unreal.load_asset(p.split(".")[0])
        if isinstance(a, unreal.StaticMesh): mesh = a
    if mesh is None: mesh = unreal.load_asset(DEST + "/SM_A9_Ay_Kure")
    if mesh:
        try:
            ns = mesh.get_editor_property("nanite_settings"); ns.enabled = False; mesh.set_editor_property("nanite_settings", ns)
        except Exception as e: out["hata"].append("nanite: %s" % e)
        try: unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).remove_collisions(mesh)
        except Exception as e: out["hata"].append("carpisma: %s" % e)
        EAL.save_loaded_asset(mesh)
        b = mesh.get_bounds()
        out["mesh"] = {"yol": mesh.get_path_name(), "ucgen": mesh.get_num_triangles(0), "yaricap_cm": round(b.sphere_radius, 2),
                       "kutu": [round(b.box_extent.x, 2), round(b.box_extent.y, 2), round(b.box_extent.z, 2)]}
    else:
        out["hata"].append("SM_A9_Ay_Kure ice aktarilamadi (C++ /Engine/BasicShapes/Sphere'e duser)")

    # malzeme
    mp = DEST + "/M_A9_Ay_Yorunge"
    if EAL.does_asset_exist(mp):
        mat = unreal.load_asset(mp); MEL.delete_all_material_expressions(mat)
    else:
        mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_A9_Ay_Yorunge", DEST, unreal.Material, unreal.MaterialFactoryNew())
    sp(mat, "shading_model", unreal.MaterialShadingModel.MSM_UNLIT); sp(mat, "two_sided", True)
    def E(cls, x, y): return MEL.create_material_expression(mat, cls, x, y)
    def C(a, ao, b, bi):
        if not MEL.connect_material_expressions(a, ao, b, bi): out["hata"].append("baglanti: %s.%s -> %s.%s" % (a.get_name(), ao, b.get_name(), bi))
    s_alb = E(unreal.MaterialExpressionTextureSample, -900, -300); sp(s_alb, "texture", alb); sp(s_alb, "sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    s_nrm = E(unreal.MaterialExpressionTextureSample, -900, 100); sp(s_nrm, "texture", nrm); sp(s_nrm, "sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    def P(ad, v, x, y):
        q = E(unreal.MaterialExpressionScalarParameter, x, y); sp(q, "parameter_name", ad); sp(q, "default_value", v); return q
    def H(kod, tip, girdi, x, y):
        c = E(unreal.MaterialExpressionCustom, x, y); c.set_editor_property("output_type", tip); c.set_editor_property("code", kod); L = []
        for ad in girdi: q = unreal.CustomInput(); q.set_editor_property("input_name", ad); L.append(q)
        c.set_editor_property("inputs", L)
        for ad, (n, o) in girdi.items(): C(n, o, c, ad)
        return c
    uvh = E(unreal.MaterialExpressionTextureCoordinate, -1500, -900); dok = E(unreal.MaterialExpressionTextureObject, -1500, -760); sp(dok, "texture", det); sp(dok, "sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    # Altigen ornekleme (uc komsu hucre, her biri kaydirilmis ve dondurulmus): doseme gorunmez. Donen hucrede egim de geri dondurulur.
    s_det = H("""struct K{float2 h(float2 p){return frac(sin(float2(dot(p,float2(127.1,311.7)),dot(p,float2(269.5,183.3))))*43758.5453);}
float3 t(Texture2D T,SamplerState S,float2 uv,float2 dx,float2 dy,float2 c){float2 r=h(c);float a=r.x*6.2831853;float2x2 m=float2x2(cos(a),-sin(a),sin(a),cos(a));float3 q=T.SampleGrad(S,mul(m,uv)+r*13.7,mul(m,dx),mul(m,dy)).rgb;return float3(mul((q.xy-.5)*1.2,m),q.z-.5);}
float3 s(Texture2D T,SamplerState S,float2 uv,float2 dx,float2 dy){float2 k=float2(uv.x-uv.y*.57735,uv.y*1.1547)*1.7;float2 b=floor(k);float3 f=float3(frac(k),0.);f.z=1.-f.x-f.y;float o=step(0.,-f.z),g=2.*o-1.;float3 w=float3(-f.z*g,o-f.y*g,o-f.x*g);w=w*w;w*=w;w/=w.x+w.y+w.z;
float2 v0=b+o,v1=b+float2(o,1.-o),v2=b+float2(1.-o,o);return w.x*t(T,S,uv,dx,dy,v0)+w.y*t(T,S,uv,dx,dy,v1)+w.z*t(T,S,uv,dx,dy,v2);}};
K z;float2 u=UV*float2(1.,.5);float kut=smoothstep(.10,.42,sin(saturate(UV.y)*3.14159));float2 dx=ddx(u),dy=ddy(u);
float3 A=z.s(D,DSampler,u*TA,dx*TA,dy*TA),B=z.s(D,DSampler,u*TB+.37,dx*TB,dy*TB);float3 r=(A*(1.-Bl)+B*Bl)/sqrt((1.-Bl)*(1.-Bl)+Bl*Bl);
float TC=TB*4.37;r+=z.s(D,DSampler,u*TC+.71,dx*TC,dy*TC)*.55;return r*Guc*kut;""", unreal.CustomMaterialOutputType.CMOT_FLOAT3, {"UV": (uvh, ""), "D": (dok, ""), "TA": (P("DetailTiling", 60.0, -1500, -640), ""), "TB": (P("DetailTilingB", 120.0, -1500, -540), ""), "Bl": (P("DetailBlend", 0.0, -1500, -440), ""), "Guc": (P("EgimGuc", 0.8, -1500, -340), "")}, -1150, -700)
    egik = H("return normalize(float3(N.xy-E.xy,N.z));", unreal.CustomMaterialOutputType.CMOT_FLOAT3, {"N": (s_nrm, "RGB"), "E": (s_det, "")}, -760, 60)
    col = H("return C*(1.+2.*E.z);", unreal.CustomMaterialOutputType.CMOT_FLOAT3, {"C": (s_alb, "RGB"), "E": (s_det, "")}, -400, -350)
    sun = E(unreal.MaterialExpressionVectorParameter, -900, 400); sp(sun, "parameter_name", "SunDir"); sp(sun, "default_value", unreal.LinearColor(-0.5, -0.6, 0.62, 0.0))
    ndl = E(unreal.MaterialExpressionDotProduct, -400, 200)
    yontem = "normal haritasi (teget->dunya)"
    try:
        tr = E(unreal.MaterialExpressionTransform, -650, 100)
        def en(cls, iste, yasak=()):
            ad = [n for n in dir(cls) if n.isupper() and iste in n and not any(y in n for y in yasak)]
            out["adim"].append({"enum": cls.__name__, "secilen": ad, "hepsi": [n for n in dir(cls) if n.isupper()]})
            return getattr(cls, sorted(ad, key=len)[0])
        tr.set_editor_property("transform_source_type", en(unreal.MaterialVectorCoordTransformSource, "TANGENT"))
        tr.set_editor_property("transform_type", en(unreal.MaterialVectorCoordTransform, "WORLD", ("TRANSLATED", "CAMERA", "PERIODIC", "INSTANCE", "ABSOLUTE")))
        C(egik, "", tr, ""); C(tr, "", ndl, "A")
    except Exception:
        out["hata"].append("transform dugumu: " + traceback.format_exc()); yontem = "kose normali (yedek)"
        vn = E(unreal.MaterialExpressionVertexNormalWS, -650, 250); C(vn, "", ndl, "A")
    C(sun, "", ndl, "B")
    sat = E(unreal.MaterialExpressionSaturate, -250, 200); C(ndl, "", sat, "")
    br = E(unreal.MaterialExpressionScalarParameter, -400, 400); sp(br, "parameter_name", "Brightness"); sp(br, "default_value", 3.0)
    am = E(unreal.MaterialExpressionScalarParameter, -400, 520); sp(am, "parameter_name", "Ambient"); sp(am, "default_value", 0.012)
    lit = E(unreal.MaterialExpressionMultiply, -100, 250); C(sat, "", lit, "A"); C(br, "", lit, "B")
    tot = E(unreal.MaterialExpressionAdd, 50, 300); C(lit, "", tot, "A"); C(am, "", tot, "B")
    fin = E(unreal.MaterialExpressionMultiply, 200, -50); C(col, "", fin, "A"); C(tot, "", fin, "B")
    # Yüzey sahnesinde arazinin kapladığı kare küreden kesilir (gerçek kanyon tabanı kürenin altında kalır): DelikCm = 0 ise kesik yok
    sp(mat, "blend_mode", unreal.BlendMode.BLEND_MASKED)
    wp = E(unreal.MaterialExpressionWorldPosition, -400, 700); dl = E(unreal.MaterialExpressionScalarParameter, -400, 820); sp(dl, "parameter_name", "DelikCm"); sp(dl, "default_value", 0.0)
    cu = E(unreal.MaterialExpressionCustom, -100, 700); cu.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1); cu.set_editor_property("code", "return max(abs(P.x),abs(P.y))<D?0.:1.;")
    gi = []
    for ad in ("P", "D"): q = unreal.CustomInput(); q.set_editor_property("input_name", ad); gi.append(q)
    cu.set_editor_property("inputs", gi); C(wp, "", cu, "P"); C(dl, "", cu, "D")
    if not MEL.connect_material_property(cu, "", unreal.MaterialProperty.MP_OPACITY_MASK): out["hata"].append("maske baglanamadi")
    if not MEL.connect_material_property(fin, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR): out["hata"].append("emissive baglanamadi")
    MEL.recompile_material(mat); EAL.save_loaded_asset(mat)
    out["malzeme"] = {"yol": mp, "aydinlatma": yontem, "dugum": MEL.get_num_material_expressions(mat)}
    if mesh:
        try: mesh.set_material(0, mat); EAL.save_loaded_asset(mesh)
        except Exception as e: out["hata"].append("mesh malzeme: %s" % e)
    EAL.save_directory(DEST, only_if_is_dirty=True, recursive=True)
except Exception:
    out["hata"].append(traceback.format_exc())
out["bitti"] = True
json.dump(out, open(LOG, "w"), indent=1, default=str)
