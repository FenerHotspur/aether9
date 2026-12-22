# Fotogerçekçi Dünya: dokular + üç malzeme (yüzey, bulut kabuğu, atmosfer halkası) -> /Game/_Project/Orbit/Dunya
#   Işık malzemede hesaplanır (SunDir, Parlaklik: C++ UA9EarthSubsystem sahnenin yönlü ışığından yazar): gölge haritası ve GI maliyeti yok.
#   Kaynak dokular: Tools/a9_dunya_uret.py (NASA). Çıktı: Saved/A9_Dunya_Kur.json. Geri al: klasörü sil (menü eski Dünya'ya düşer).
import unreal, os, json, traceback
P = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); SRC = os.path.join(P, "Kaynak_Varliklar", "Dunya"); G = "/Game/_Project/Orbit/Dunya"
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); R = {"hata": [], "adim": []}
TC = unreal.TextureCompressionSettings; CT = unreal.CustomMaterialOutputType; MP = unreal.MaterialProperty; BM = unreal.BlendMode; ST = unreal.MaterialSamplerType
def doku(ad, srgb, sik):
    t = unreal.AssetImportTask()
    for k, v in dict(filename=os.path.join(SRC, ad + ".jpg"), destination_path=G, automated=True, replace_existing=True, save=False).items(): t.set_editor_property(k, v)
    AT.import_asset_tasks([t]); x = EAL.load_asset(G + "/" + ad)
    for k, v in dict(srgb=srgb, compression_settings=sik, lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD, address_x=unreal.TextureAddress.TA_WRAP, address_y=unreal.TextureAddress.TA_CLAMP).items(): x.set_editor_property(k, v)
    EAL.save_loaded_asset(x); R["adim"].append([ad, x.blueprint_get_size_x(), x.blueprint_get_size_y()]); return x
def malzeme(ad, blend, kod, dokular, sk, opak=False):
    y = G + "/" + ad
    m = EAL.load_asset(y) if EAL.does_asset_exist(y) else AT.create_asset(ad, G, unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(m)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property("blend_mode", blend)
    def E(c, i): return MEL.create_material_expression(m, c, -900, -600 + i * 130)
    gir = {"N": E(unreal.MaterialExpressionVertexNormalWS, 0), "V": E(unreal.MaterialExpressionCameraVectorWS, 1), "UV": E(unreal.MaterialExpressionTextureCoordinate, 2)}
    s = E(unreal.MaterialExpressionVectorParameter, 3); s.set_editor_property("parameter_name", "SunDir"); s.set_editor_property("default_value", unreal.LinearColor(-.8, -.56, .21, 0)); gir["L"] = s
    i = 4
    for k, v in sk.items(): q = E(unreal.MaterialExpressionScalarParameter, i); i += 1; q.set_editor_property("parameter_name", k); q.set_editor_property("default_value", float(v)); gir[k] = q
    for k, (t, st) in dokular.items(): q = E(unreal.MaterialExpressionTextureObjectParameter, i); i += 1; q.set_editor_property("parameter_name", k); q.set_editor_property("texture", t); q.set_editor_property("sampler_type", st); gir[k] = q
    c = MEL.create_material_expression(m, unreal.MaterialExpressionCustom, -300, 0); c.set_editor_property("output_type", CT.CMOT_FLOAT4 if opak else CT.CMOT_FLOAT3); c.set_editor_property("code", kod)
    L = []
    for k in gir: q = unreal.CustomInput(); q.set_editor_property("input_name", k); L.append(q)
    c.set_editor_property("inputs", L)
    for k, n in gir.items():
        if not MEL.connect_material_expressions(n, "", c, k): R["hata"].append("%s: %s bağlanamadı" % (ad, k))
    if opak:
        for sat, (kan, hed) in enumerate((("rgb", MP.MP_EMISSIVE_COLOR), ("a", MP.MP_OPACITY))):
            k = MEL.create_material_expression(m, unreal.MaterialExpressionComponentMask, 0, sat * 150)
            for ch in "rgba": k.set_editor_property(ch, ch in kan)
            MEL.connect_material_expressions(c, "", k, ""); MEL.connect_material_property(k, "", hed)
    else: MEL.connect_material_property(c, "", MP.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m); EAL.save_loaded_asset(m); R["adim"].append([ad, MEL.get_num_material_expressions(m)])
try:
    Y = doku("T_A9_Dunya_Yuzey", True, TC.TC_DEFAULT); K = doku("T_A9_Dunya_Maske", False, TC.TC_BC7)
    # Yüzey: güneş açısına bağlı gün/gece, bulut gölgesi, okyanusta güneş parıltısı, hava perdesi, gece ışıkları
    malzeme("M_A9_Dunya_Yuzey", BM.BLEND_OPAQUE, """float3 n=normalize(N),v=normalize(V),l=normalize(L);float nl=dot(n,l),nv=saturate(dot(n,v));
float3 s=Yuzey.Sample(YuzeySampler,UV).rgb;float3 k=Maske.Sample(MaskeSampler,UV).rgb;
float cg=Maske.Sample(MaskeSampler,UV-float2(BulutKay,0)+float2(.0012,.0006)).g;
float gun=saturate(nl*1.03+.03);float sea=k.b;
float3 c=pow(s,float3(.92,.94,.95))*1.25*gun*(1.-.45*smoothstep(.15,.8,cg));
float3 h=normalize(l+v);float nh=saturate(dot(n,h));float fr=.02+.98*pow(1.-saturate(dot(v,h)),5.);
c+=sea*gun*(1.-smoothstep(.1,.6,cg))*(pow(nh,90.)*1.5+pow(nh,14.)*.10)*(.35+fr*3.)*float3(1.,.95,.84);
float yol=1./max(nv,.12);float3 hava=float3(.10,.23,.52)*(1.-exp(-yol*.17))*pow(gun,.8);
c=c*exp(-yol*float3(.035,.07,.14))+hava;
float al=smoothstep(.16,.0,abs(nl-.045));c*=lerp(float3(1,1,1),float3(1.12,.86,.68),al);
c+=k.r*float3(1.,.62,.28)*Gece*smoothstep(.02,-.12,nl)*(1.-smoothstep(.2,.8,cg));
return c*Parlaklik;""", {"Yuzey": (Y, ST.SAMPLERTYPE_COLOR), "Maske": (K, ST.SAMPLERTYPE_LINEAR_COLOR)}, {"Parlaklik": 24000, "Gece": .010, "BulutKay": 0})
    # Bulut kabuğu: ayrı, kendi hızında dönen küre
    malzeme("M_A9_Dunya_Bulut", BM.BLEND_TRANSLUCENT, """float3 n=normalize(N),v=normalize(V),l=normalize(L);float nl=dot(n,l),nv=saturate(dot(n,v));
float c=Maske.Sample(MaskeSampler,UV).g;float cx=Maske.Sample(MaskeSampler,UV+float2(.0015,.0008)).g;
float a=smoothstep(.10,.78,c);a=1.-pow(1.-a,1.+.5*(1.-nv));
float gun=saturate(nl*1.05+.05);float kab=saturate(1.+(c-cx)*1.6);
float3 r=(.62+.30*c)*kab*gun*float3(1.,1.,1.02);float al=smoothstep(.20,.0,abs(nl-.06));r*=lerp(float3(1,1,1),float3(1.10,.80,.58),al);
r+=float3(.05,.11,.24)*pow(1.-nv,2.)*gun;
return float4(r*Parlaklik,a*.94*smoothstep(.02,.16,nv));""", {"Maske": (K, ST.SAMPLERTYPE_LINEAR_COLOR)}, {"Parlaklik": 24000}, True)
    # Atmosfer: görüş ışınının Dünya merkezine en yakın geçiş uzaklığından ince mavi halka (yalnız güneşli tarafta)
    malzeme("M_A9_Dunya_Hava", BM.BLEND_ADDITIVE, """float3 n=normalize(N),v=normalize(V),l=normalize(L);float nv=saturate(dot(n,v));
float b=Kabuk*sqrt(saturate(1.-nv*nv));float3 kenar=normalize(n-v*nv+1e-4);float g=saturate(dot(kenar,l)*1.1+.18);
float dis=exp(-max(b-1.,0.)/.0062)*step(1.,b);float ic=pow(saturate(b),26.)*step(b,1.)*.55;
return (float3(.20,.45,1.)*dis*.60+float3(.16,.36,.80)*ic*.42)*pow(g,1.2)*Parlaklik*saturate((Kabuk-b)/.006);""", {}, {"Parlaklik": 24000, "Kabuk": 1.035})
    EAL.save_directory(G, only_if_is_dirty=True, recursive=True)
except Exception: R["hata"].append(traceback.format_exc())
R["bitti"] = True; json.dump(R, open(P + "Saved/A9_Dunya_Kur.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
