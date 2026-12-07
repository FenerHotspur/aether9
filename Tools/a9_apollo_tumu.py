# APOLLO KOKPIT MALZEMELERI - TUM KOKPIT (v3 kokpit: 12 statik govde A9_Demo_K_* + on guverte duzlemi A9_Demo_Zemin_On).
# Yalniz editor PIE; paket YOK; commit YOK. Geometri / UV / isik / kamera / ekran / etiket / islev DEGISMEZ.
# YENI varliklar (hepsi /Game/_Project/Cockpit/Apollo altinda): 5 doku, 1 ana malzeme (M_A9_Apollo_Boya), ornekler (MI_A9_Apollo_*).
# DEGISEN mevcut sey: YALNIZ A9_Demo_Kokpit haritasindaki malzeme ust-yazimlari (yuva adina gore). M_A9_Boya, M_A9_Dis_PBR, mevcut ornekler ve mesh varliklari DOKUNULMAZ.
#   Yuva adi -> malzeme:  Ic_Panel_Gri -> A boyali panel | Ic_Yapi_Alu -> B ciplak aluminyum | Ic_Yuz_Siyah, Ic_Koyu_Metal -> C siyah/koyu yuzey
#                         Ic_Bakelit_Siyah -> D bakalit | on guverte duzlemi (A9_Demo_Zemin_On) -> E Velcro hav | F Beta kumas: ATANMAZ (kaynak dogrulanamadi)
#   DOKUNULMAYAN yuvalar: kumas (Ic_Kumas_Beta), kaucuk (conta/hortum), yazi, cam, EL, lamba, CRT, krom, talkback, uyari sarisi, kirmizi korumalik, kablo. Eski K3D_* nesli, A9_Demo_KE_* etkilesim parcalari (dugme, kol, ibre, lamba) ve oyun siniflari (salter, DSKY tusu, gosterge) DOKUNULMAZ.
# Guvenlik: harita ilk is olarak Kaynak_Varliklar/Yedek/2026-12-07_apollo/A9_Demo_Kokpit.umap.orig olarak yedeklenir (varsa korunur).
#   Harita YALNIZ tum dogrulamalar gecince kaydedilir. Herhangi bir hatada tum ust-yazimlar bellekte eski haline alinir, harita KAYDEDILMEZ.
# Kullanim (editor konsolu, Play KAPALI):  py Tools/a9_apollo_tumu.py
# Cikti: Saved/A9_Apollo_Tumu.json + Saved/Screenshots/WindowsEditor/A9APOLLO_{once|sonra}_{pilot,dsky,salter,pencere_cerceve,sol_duvar,zemin,sag_duvar}.png
# Geri al: py Tools/a9_apollo_tumu_geri.py  |  bayt-bayt harita (editor kapaliyken): A9_Apollo_Harita_Geri.bat
import unreal, os, json, time, traceback, shutil, hashlib
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_Apollo_Tumu.json")
ONCEKI = os.path.join(PROJ, "Tools", "a9_apollo_tumu_onceki.json"); DSKY_ONCEKI = os.path.join(PROJ, "Tools", "a9_apollo_onceki.json")
SRC = os.path.join(PROJ, "Kaynak_Varliklar", "07_Dokular", "Apollo")
DST = "/Game/_Project/Cockpit/Apollo"
HARITA = os.path.join(PROJ, "Content", "_Project", "Maps", "A9_Demo_Kokpit.umap")
YEDEK_D = os.path.join(PROJ, "Kaynak_Varliklar", "Yedek", "2026-12-07_apollo"); YEDEK = os.path.join(YEDEK_D, "A9_Demo_Kokpit.umap.orig")
DSKY_AKTOR = "A9_Demo_K_K04_DSKY_Demo"; KAM = "A9APOLLO_Kamera"
BEKLENEN_AKTOR = ["A9_Demo_K_K01_Yapi_Kabuk", "A9_Demo_K_K02_Pencereler", "A9_Demo_K_K03_On_Paneller", "A9_Demo_K_K04_DSKY_Demo", "A9_Demo_K_K05_FDAI_Gostergeler", "A9_Demo_K_K06_CRT",
                  "A9_Demo_K_K07_Sol_Duvar_CDR", "A9_Demo_K_K08_Sag_Duvar_LMP", "A9_Demo_K_K09_Tavan", "A9_Demo_K_K10_Ayakta_Duzen", "A9_Demo_K_K11_Orta_Bolum", "A9_Demo_K_K12_Kablolama",
                  "A9_Demo_Zemin_On"]
BEKLENEN_YUVA = 42
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); ML = unreal.MathLibrary; mel = unreal.MaterialEditingLibrary; eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools(); MP = unreal.MaterialProperty; LC = unreal.LinearColor
out = {"hata": [], "adim": [], "gecisler": ["once", "sonra"]}
st = {"f": 0, "faz": "pie_bekle", "pi": 0, "t": None, "i": 0, "w": 0, "dt": []}
G = {}
def dump(): json.dump(out, open(LOG, "w"), indent=1, ensure_ascii=False, default=str)
def v(x): return [round(x.x, 1), round(x.y, 1), round(x.z, 1)]
def tur(): return out["gecisler"][st["pi"]]

DOKULAR = [("T_A9_Apollo_Boya_N", True), ("T_A9_Apollo_Boya_M", False), ("T_A9_Apollo_Genel_M", False),
           ("T_A9_Apollo_Islem_N", True), ("T_A9_Apollo_Hav_N", True)]
# ornek adi -> (skalerler, vektorler, dokular)   [1 UV = 25 cm; DetailTiling 5 = 5 cm'de bir]
GENEL = {"MaskTex": "T_A9_Apollo_Genel_M", "MicroTex": "T_A9_Apollo_Genel_M"}
ORNEK = {
 "MI_A9_Apollo_Panel":      ({"DetailTiling": 5.0, "WearAmount": 0.0, "RoughBase": 0.72, "Specular": 0.30}, {"PaintColor": (0.38, 0.375, 0.355)}, GENEL),   # 2026-12-07 ince ayar: gunes alan boyada parlama azaltildi (RoughBase 0.62->0.72, Specular 0.45->0.30); renk AYNI
 "MI_A9_Apollo_Panel_DSKY": ({"DetailTiling": 5.0, "WearAmount": 0.40, "RoughBase": 0.72, "Specular": 0.30}, {"PaintColor": (0.38, 0.375, 0.355)}, {}),
 "MI_A9_Apollo_Alu":        ({"DetailTiling": 8.0, "WearAmount": 0.0, "BaseMetallic": 0.9, "RoughBase": 0.42, "RoughGrain": 0.08, "RoughMottle": 0.08, "MottleAmount": 0.06, "NormalStrength": 0.35, "Specular": 0.5},   # 2026-12-07 ince ayar: isleme cizgileri inceltildi (DetailTiling 4->8, NormalStrength 1.0->0.35)
                             {"PaintColor": (0.62, 0.62, 0.60)}, dict(GENEL, NormalTex="T_A9_Apollo_Islem_N")),
 "MI_A9_Apollo_Siyah":      ({"DetailTiling": 6.0, "WearAmount": 0.0, "RoughBase": 0.72, "RoughGrain": 0.08, "RoughMottle": 0.08, "MottleAmount": 0.10, "NormalStrength": 0.6, "Specular": 0.4},
                             {"PaintColor": (0.03, 0.03, 0.032)}, GENEL),
 "MI_A9_Apollo_Koyu":       ({"DetailTiling": 6.0, "WearAmount": 0.0, "RoughBase": 0.58, "RoughGrain": 0.08, "RoughMottle": 0.08, "MottleAmount": 0.10, "NormalStrength": 0.5, "Specular": 0.45},
                             {"PaintColor": (0.05, 0.05, 0.052)}, GENEL),
 "MI_A9_Apollo_Bakalit_Siyah": ({"DetailTiling": 6.0, "WearAmount": 0.0, "RoughBase": 0.42, "RoughGrain": 0.03, "RoughMottle": 0.06, "MottleAmount": 0.04, "NormalStrength": 0.0, "Specular": 0.5},
                             {"PaintColor": (0.02, 0.02, 0.021)}, GENEL),
 "MI_A9_Apollo_Velcro":     ({"DetailTiling": 10.0, "WearAmount": 0.0, "RoughBase": 0.95, "RoughGrain": 0.04, "RoughMottle": 0.04, "MottleAmount": 0.10, "NormalStrength": 0.6, "Specular": 0.25},
                             {"PaintColor": (0.20, 0.195, 0.18)}, dict(GENEL, NormalTex="T_A9_Apollo_Hav_N")),
}
YUVA = {"Ic_Panel_Gri": "MI_A9_Apollo_Panel", "Ic_Yapi_Alu": "MI_A9_Apollo_Alu", "Ic_Yuz_Siyah": "MI_A9_Apollo_Siyah", "Ic_Koyu_Metal": "MI_A9_Apollo_Koyu",
        "Ic_Bakelit_Siyah": "MI_A9_Apollo_Bakalit_Siyah"}
# Ic_Kumas_Beta BILEREK yok: o yuva motor kapagi, kapitone duvar yalitimi ve ayak pedleridir; hicbiri icin Beta kumas kaynagi dogrulanamadi -> dokunulmaz (F malzemesi atanmaz).
# Ic_Kaucuk BILEREK yok: o yuva pencere contasi, koruk, hortum ve goz lastigidir (zemin degil) -> dokunulmaz. Velcro hav YALNIZ on murettebat guvertesi duzlemine (A9_Demo_Zemin_On).

# ------------------------------------------------------------------ yedek / durum
def sha1(p):
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def harita_yedekle():
    os.makedirs(YEDEK_D, exist_ok=True)
    if not os.path.exists(YEDEK):
        shutil.copy2(HARITA, YEDEK)
        if sha1(HARITA) != sha1(YEDEK): raise RuntimeError("harita yedegi dogrulanamadi")
        out["yedek_yeni"] = True
    out["yedek"] = YEDEK; out["yedek_sha1"] = sha1(YEDEK); out["harita_sha1_baslangic"] = sha1(HARITA)
def yol(m): return m.get_path_name().split(".")[0] if m else None
def bilesenler():
    r = []
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == KAM: continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent): r.append((a, c))
    return r
def anlik():
    return {c.get_path_name(): [yol(m) for m in list(c.get_editor_property("override_materials"))] for a, c in bilesenler()}
def plan_cikar():
    # (bilesen yolu, yuva indeksi) -> yeni ornek adi ; yalniz StaticMeshActor + etiket on-eki ; yuva ADINA gore
    plan = []; say = {}
    for a in eas.get_all_level_actors():
        if not isinstance(a, unreal.StaticMeshActor): continue
        lab = a.get_actor_label(); c = a.static_mesh_component
        if lab.startswith("A9_Demo_K_"):                         # yalniz 12 statik kokpit govdesi; A9_Demo_KE_* (etkilesim parcalari) DOKUNULMAZ
            for i, n in enumerate([str(x) for x in c.get_material_slot_names()]):
                hedef = YUVA.get(n.split(".")[0])
                if not hedef: continue
                if lab == DSKY_AKTOR and hedef == "MI_A9_Apollo_Panel": hedef = "MI_A9_Apollo_Panel_DSKY"
                plan.append({"aktor": lab, "bilesen": c.get_path_name(), "yuva": i, "yuva_adi": n, "yeni": hedef}); say[hedef] = say.get(hedef, 0) + 1
        elif lab == "A9_Demo_Zemin_On":                          # yalniz on murettebat guvertesi (NASA: Velcro hav guverte ustune yapistirilmis); arka zemin dokunulmaz
            o, e = a.get_actor_bounds(False); boy = max(e.x, e.y, e.z) * 2.0                 # cm; duzlemin UV'si 0-1 -> 25 cm/UV'ye cevir
            ad = "MI_A9_Apollo_Velcro_" + lab.replace("A9_Demo_", "")
            plan.append({"aktor": lab, "bilesen": c.get_path_name(), "yuva": 0, "yuva_adi": "zemin_duzlemi", "yeni": ad, "olcek": max(boy / 25.0, 1.0)}); say["zemin_duzlemi"] = say.get("zemin_duzlemi", 0) + 1
    return plan, say
def bilesen_haritasi(): return {c.get_path_name(): c for a, c in bilesenler()}
def ust_yazimlari_uygula(plan, hedef_al):
    bm = bilesen_haritasi()
    for p in plan:
        c = bm.get(p["bilesen"])
        if c is None: raise RuntimeError("bilesen yok " + p["bilesen"])
        y = hedef_al(p); m = None
        if y:
            m = unreal.load_asset(y)
            if m is None: raise RuntimeError("malzeme yuklenemedi " + y)
        c.set_material(p["yuva"], m)
def beklenen(s0, plan, alan):
    s = {k: list(x) for k, x in s0.items()}
    for p in plan:
        l = s[p["bilesen"]]
        while len(l) <= p["yuva"]: l.append(None)
        l[p["yuva"]] = p[alan] if alan == "eski" else DST + "/" + p["yeni"]
    return s
def esit(a, b):
    def norm(l):
        l = list(l)
        while l and l[-1] is None: l.pop()
        return l
    return [k for k in set(a) | set(b) if norm(a.get(k, [])) != norm(b.get(k, []))]

# ------------------------------------------------------------------ varliklar
def doku(ad, normal):
    t = unreal.AssetImportTask()
    for k, x in (("filename", os.path.join(SRC, ad + ".png")), ("destination_path", DST), ("destination_name", ad), ("automated", True), ("replace_existing", True), ("save", False)):
        t.set_editor_property(k, x)
    tools.import_asset_tasks([t])
    tex = eal.load_asset(DST + "/" + ad)
    if tex is None: raise RuntimeError("doku ice aktarilamadi " + ad)
    TCS = unreal.TextureCompressionSettings
    if normal:
        tex.set_editor_property("compression_settings", TCS.TC_NORMALMAP); tex.set_editor_property("srgb", False)
        tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP)
    else:
        tex.set_editor_property("compression_settings", TCS.TC_MASKS); tex.set_editor_property("srgb", False)
    tex.set_editor_property("max_texture_size", 1024); eal.save_loaded_asset(tex); return tex

class GR:
    def __init__(self, m): self.m = m; self.x, self.y = -2600, -600
    def e(self, cls, **p):
        self.y += 110
        if self.y > 1400: self.y = -600; self.x += 280
        ex = mel.create_material_expression(self.m, cls, self.x, self.y)
        for k, x in p.items(): ex.set_editor_property(k, x)
        return ex
    def c(self, a, b, pin="", o=""): mel.connect_material_expressions(a, o, b, pin)
    def scalar(self, n, x): return self.e(unreal.MaterialExpressionScalarParameter, parameter_name=n, default_value=float(x))
    def vec(self, n, col): return self.e(unreal.MaterialExpressionVectorParameter, parameter_name=n, default_value=col)
    def op(self, cls, a, b=None, ao="", bo="", **p):
        ex = self.e(cls, **p)
        if a is not None: self.c(a, ex, "A", ao)
        if b is not None: self.c(b, ex, "B", bo)
        return ex
    def mul(self, a, b, ao="", bo=""): return self.op(unreal.MaterialExpressionMultiply, a, b, ao, bo)
    def add(self, a, b, ao="", bo=""): return self.op(unreal.MaterialExpressionAdd, a, b, ao, bo)
    def mulc(self, a, k, ao=""): return self.op(unreal.MaterialExpressionMultiply, a, None, ao, const_b=float(k))
    def addc(self, a, k, ao=""): return self.op(unreal.MaterialExpressionAdd, a, None, ao, const_b=float(k))
    def sat(self, a):
        ex = self.e(unreal.MaterialExpressionSaturate); self.c(a, ex, ""); return ex
    def lerp(self, a, b, alpha, ao="", bo=""):
        ex = self.e(unreal.MaterialExpressionLinearInterpolate)
        self.c(a, ex, "A", ao); self.c(b, ex, "B", bo); self.c(alpha, ex, "Alpha"); return ex
    def tex(self, pname, t, uv, normal):
        ST = unreal.MaterialSamplerType
        ex = self.e(unreal.MaterialExpressionTextureSampleParameter2D, parameter_name=pname, texture=t,
                    sampler_type=ST.SAMPLERTYPE_NORMAL if normal else ST.SAMPLERTYPE_MASKS)
        self.c(uv, ex, "UVs"); return ex

def malzeme(T):
    p = DST + "/M_A9_Apollo_Boya"
    if eal.does_asset_exist(p):
        m = eal.load_asset(p); mel.delete_all_material_expressions(m)
    else:
        m = tools.create_asset("M_A9_Apollo_Boya", DST, unreal.Material, unreal.MaterialFactoryNew())
    g = GR(m)
    tc = g.e(unreal.MaterialExpressionTextureCoordinate, coordinate_index=0)
    uvD = g.mul(tc, g.scalar("DetailTiling", 5.0))              # ince doku (1 UV = 25 cm)
    uvM = g.mul(tc, g.scalar("MaskTiling", 0.5))                # 50 cm'de bir: panelde tekrar etmez
    uvU = g.mulc(uvD, 0.37)
    N = g.tex("NormalTex", T["T_A9_Apollo_Boya_N"], uvD, True)
    M = g.tex("MaskTex", T["T_A9_Apollo_Boya_M"], uvM, False)   # R benek, G el temasi cilasi, B boya kopmasi, A ince surtunme
    U = g.tex("MicroTex", T["T_A9_Apollo_Boya_M"], uvU, False)  # ince olcek: puruzluluk tanesi
    wa = g.scalar("WearAmount", 0.40)                           # asinma yalniz maskedeki konumlarda; yuzey normali ekseni KULLANILMAZ
    wear = g.sat(g.mulc(g.add(g.addc(M, -1.0, "B"), wa), 8.0))
    wear = g.mul(wear, g.sat(g.mulc(wa, 20.0)))
    mot = g.addc(g.mul(g.addc(M, -0.5, "R"), g.scalar("MottleAmount", 0.12)), 1.0)
    bc = g.mul(g.vec("PaintColor", LC(0.38, 0.375, 0.355, 1.0)), mot)
    bc = g.lerp(bc, g.vec("BareMetal", LC(0.40, 0.40, 0.385, 1.0)), wear)
    mel.connect_material_property(bc, "", MP.MP_BASE_COLOR)
    r = g.add(g.scalar("RoughBase", 0.62), g.mul(g.addc(U, -0.5, "R"), g.scalar("RoughGrain", 0.10)))
    r = g.add(r, g.mul(g.addc(M, -0.5, "R"), g.scalar("RoughMottle", 0.10)))
    r = g.add(r, g.mul(g.mulc(M, -1.0, "G"), g.scalar("HandlingPolish", 0.20)))
    r = g.add(r, g.mul(g.mulc(M, 1.0, "A"), g.scalar("ScuffRough", 0.12)))
    r = g.lerp(g.sat(r), g.scalar("BareRough", 0.45), wear)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mel.connect_material_property(g.lerp(g.scalar("BaseMetallic", 0.0), g.scalar("BareMetallic", 0.85), wear), "", MP.MP_METALLIC)
    mel.connect_material_property(g.scalar("Specular", 0.45), "", MP.MP_SPECULAR)
    flat = g.e(unreal.MaterialExpressionConstant3Vector, constant=LC(0.0, 0.0, 1.0, 1.0))
    mel.connect_material_property(g.lerp(flat, N, g.scalar("NormalStrength", 1.0)), "", MP.MP_NORMAL)
    mel.recompile_material(m); eal.save_loaded_asset(m); return m

def ornek(ad, m, sc, vec, tex, T):
    p = DST + "/" + ad
    mi = eal.load_asset(p) if eal.does_asset_exist(p) else tools.create_asset(ad, DST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.clear_all_material_instance_parameters(mi); mel.set_material_instance_parent(mi, m)
    for k, t in tex.items(): mel.set_material_instance_texture_parameter_value(mi, k, T[t])
    for k, x in sc.items(): mel.set_material_instance_scalar_parameter_value(mi, k, float(x))
    for k, c in vec.items(): mel.set_material_instance_vector_parameter_value(mi, k, LC(c[0], c[1], c[2], 1.0))
    mel.update_material_instance(mi); eal.save_loaded_asset(mi); return mi

def kur():
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": raise RuntimeError("yanlis harita " + ues.get_editor_world().get_name())
    plan = st["plan"]; s0 = st["anlik0"]
    for p in plan:
        l = s0.get(p["bilesen"], []); p["eski"] = l[p["yuva"]] if len(l) > p["yuva"] else None
    if not os.path.exists(ONCEKI):
        if any((p["eski"] or "").startswith(DST) for p in plan): raise RuntimeError("onceki.json yok ama Apollo malzemesi zaten atanmis: orijinal bilinmiyor, durdu")
        json.dump({"plan": plan, "harita_yedek": YEDEK, "harita_sha1": out.get("yedek_sha1")}, open(ONCEKI, "w"), indent=1)
    else:
        esk = {(q["bilesen"], q["yuva"]): q["eski"] for q in json.load(open(ONCEKI))["plan"]}
        for p in plan: p["eski"] = esk.get((p["bilesen"], p["yuva"]), p["eski"])
    T = {ad: doku(ad, n) for ad, n in DOKULAR}
    m = malzeme(T)
    for ad, (sc, vec, tex) in ORNEK.items(): ornek(ad, m, sc, vec, tex, T)
    for p in plan:
        if "olcek" in p:                                         # zemin duzlemi: UV 0-1 -> tiling olcegi
            sc, vec, tex = ORNEK["MI_A9_Apollo_Velcro"]; sc = dict(sc); sc["DetailTiling"] = sc["DetailTiling"] * p["olcek"]; sc["MaskTiling"] = 0.5 * p["olcek"]
            ornek(p["yeni"], m, sc, vec, tex, T)
    out["yeni"] = {"malzeme": m.get_path_name(), "ornekler": sorted(set(p["yeni"] for p in plan)), "dokular": [a for a, n in DOKULAR]}
    st["degisti"] = True                                         # bu satirdan sonra hata olursa temizle() tum ust-yazimlari geri alir
    ust_yazimlari_uygula(plan, lambda p: DST + "/" + p["yeni"])
    out["kuruldu"] = True

def geri_al_bellekte():
    ust_yazimlari_uygula(st["plan"], lambda p: p.get("eski"))

def dogrula():
    s1 = anlik(); bek = beklenen(st["anlik0_orij"], st["plan"], "yeni")
    fark = esit(bek, s1)
    out["dogrulama"] = {"bilesen_sayisi": len(s1), "degisen_yuva": len(st["plan"]), "beklenmeyen_fark": fark[:10]}
    if fark: raise RuntimeError("beklenmeyen ust-yazim farki: %d bilesen" % len(fark))
    m = eal.load_asset(DST + "/M_A9_Apollo_Boya"); ds = {}
    try:
        stt = mel.get_statistics(m)
        for k in ("num_vertex_shader_instructions", "num_pixel_shader_instructions", "num_samplers", "num_pixel_texture_samples"):
            try: ds[k] = stt.get_editor_property(k)
            except Exception: pass
    except Exception as e: ds["okunamadi"] = str(e)
    out["dogrulama"]["malzeme_derleme"] = ds
    if ds.get("num_pixel_shader_instructions", 1) == 0: raise RuntimeError("malzeme derlenmemis gorunuyor (0 piksel komutu)")
    out["dogrulama"]["gecti"] = True

# ------------------------------------------------------------------ PIE olcum + foto (a9_lm_malzeme.py ile ayni kamera noktalari)
FOTO = [("pilot", [], 85.0), ("dsky", [(56.2, 39.9, 24.5)], 30.0), ("salter", ["Salter_MainBusB", "K3D_FDAI"], 42.0), ("pencere_cerceve", [(72.0, 28.0, 62.0)], 40.0),
        ("sol_duvar", [(30.0, -45.0, 50.0)], 60.0), ("zemin", [(45.0, 0.0, 8.0)], 75.0), ("sag_duvar", [(30.0, 45.0, 50.0)], 60.0)]
def kamera_sil():
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == KAM: eas.destroy_actor(a)
def kamera_koy():
    kamera_sil(); k = eas.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)); k.set_actor_label(KAM)
def setup(gw):
    GS = unreal.GameplayStatics; G2 = {}
    G2["gw"] = gw; G2["pc"] = GS.get_player_controller(gw, 0); G2["pawn"] = G2["pc"].get_controlled_pawn()
    acts = GS.get_all_actors_of_class(gw, unreal.Actor); by = {}
    for a in acts:
        try: by[a.get_actor_label()] = a
        except Exception: by[a.get_name()] = a
    G2["by"] = by; G2["S"] = by.get("Aether9_Test"); G2["rot0"] = G2["pc"].player_camera_manager.get_camera_rotation()
    if G2["S"] is None: raise RuntimeError("Aether9_Test PIE dunyasinda yok")
    G2["eye_local"] = ML.inverse_transform_location(G2["S"].get_actor_transform(), G2["pc"].player_camera_manager.get_camera_location())
    out["goz_arac_yerel"] = v(G2["eye_local"]); G.update(G2)
def cmd(c): unreal.SystemLibrary.execute_console_command(G["gw"], c, G["pc"]); out["adim"].append([tur(), c])
def look_at(names, fov):
    pts = []; T = G["S"].get_actor_transform()
    for n in names:
        if isinstance(n, tuple): pts.append(ML.transform_location(T, unreal.Vector(*n))); continue
        a = G["by"].get(n)
        if a: o, e = a.get_actor_bounds(False); pts.append(o)
        else: out.setdefault("uyari", []).append("foto hedefi yok " + n)
    cam = ML.transform_location(T, G["eye_local"])
    if pts:
        c = unreal.Vector(sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts), sum(p.z for p in pts) / len(pts)); rot = ML.find_look_at_rotation(cam, c)
    else: rot = G["rot0"]
    ca = G["by"].get(KAM)
    if not ca: raise RuntimeError(KAM + " PIE dunyasinda yok")
    ca.detach_from_actor(); ca.set_actor_location_and_rotation(cam, rot, False, True)
    ca.attach_to_actor(G["S"], "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
    ca.camera_component.set_field_of_view(fov); G["pc"].set_view_target_with_blend(ca, 0.0)
def tick(dt):
    if st.get("mesgul"): return
    st["f"] += 1
    if st["faz"] == "temizle_bekle":        # PIE tamamen kapanana kadar bekle, sonra tek seferlik temizlik
        if unreal.EditorLevelLibrary.get_game_world() and time.time() - st["t"] < 60.0: return
        if time.time() - st["t"] < 3.0: return
        st["faz"] = "bitti"; temizle(); return
    if st["faz"] == "bitti": return
    try:
        fz = st["faz"]
        if fz == "pie_bekle":
            gw = unreal.EditorLevelLibrary.get_game_world()
            if not gw:
                if st["f"] > 20000: out["hata"].append("PIE baslamadi " + tur()); fin()
                return
            if st["t"] is None: st["t"] = time.time()
            if time.time() - st["t"] < 6.0: return
            setup(gw); cmd("a9.Hikaye 0"); cmd("a9.Inis 300 -3"); st["faz"] = "isin"; st["t"] = time.time(); return
        if fz == "isin":
            bekle = 60.0 if st["pi"] == 1 else 6.0          # yeni malzeme gecisinde shader derlemesi icin uzun bekleme
            if time.time() - st["t"] < bekle: return
            st["faz"] = "olc"; st["t"] = time.time(); st["dt"] = []; return
        if fz == "olc":
            st["dt"].append(dt)
            if time.time() - st["t"] < 10.0: return
            d = sorted(st["dt"]); n = len(d)
            out["fps_" + tur()] = {"kare": n, "ort_fps": round(n / max(sum(d), 1e-6), 1), "yuzde1_dusuk_fps": round(1.0 / max(d[int(n * 0.99) - 1 if n > 100 else -1], 1e-6), 1),
                                   "not": "editor PIE; paket olcumu degil"}
            cmd("rhi.DumpMemory"); st["faz"] = "foto"; st["i"] = 0; st["w"] = 0; dump(); return
        if fz == "foto":
            if st["i"] >= len(FOTO):
                G["pc"].set_view_target_with_blend(G["pawn"], 0.0)
                les.editor_request_end_play(); st["faz"] = "kapan"; st["t"] = time.time(); return
            ad, names, fov = FOTO[st["i"]]
            if st["w"] == 0: look_at(names, fov)
            st["w"] += 1
            if st["w"] == 40: cmd("HighResShot 1600x900 filename=A9APOLLO_%s_%s" % (tur(), ad))
            if st["w"] >= 90: st["i"] += 1; st["w"] = 0
            return
        if fz == "kapan":
            if unreal.EditorLevelLibrary.get_game_world() or time.time() - st["t"] < 4.0:
                if time.time() - st["t"] > 60: out["hata"].append("PIE kapanmadi"); fin()
                return
            if st["pi"] + 1 >= len(out["gecisler"]): fin(); return
            st["mesgul"] = True
            try:
                kamera_sil(); kur(); kamera_koy(); dump()
            finally: st["mesgul"] = False
            st["pi"] += 1; st["faz"] = "pie_bekle"; st["t"] = None; st["f"] = 0
            les.editor_request_begin_play(); return
    except Exception:
        out["hata"].append(traceback.format_exc()); fin()
def fin():
    try:
        if unreal.EditorLevelLibrary.get_game_world(): les.editor_request_end_play()
    except Exception: pass
    st["faz"] = "temizle_bekle"; st["t"] = time.time()
def temizle():
    hata = bool(out["hata"]); pie = bool(unreal.EditorLevelLibrary.get_game_world())
    try: unreal.unregister_slate_post_tick_callback(st["h"])
    except Exception: pass
    try: unreal.SystemLibrary.execute_console_command(None, "a9.Menu 1")
    except Exception: pass
    kam_ok = False
    try:
        kamera_sil(); kam_ok = not [a for a in eas.get_all_level_actors() if a.get_actor_label() == KAM]
    except Exception: out["hata"].append("kamera silinemedi\n" + traceback.format_exc())
    out["gecici_kamera_silindi"] = kam_ok
    kaydet = not (hata or pie or not kam_ok)
    if kaydet:
        try:
            dogrula()
            ok = bool(les.save_current_level()); out["harita_kaydedildi"] = ok
            if not ok: raise RuntimeError("harita kaydedilemedi")
            out["sonuc"] = "TAMAM"
        except Exception:
            out["hata"].append(traceback.format_exc()); kaydet = False
    if not kaydet and not out.get("harita_kaydedildi"):
        # HATA YOLU: tum ust-yazimlari bellekte eski haline al, haritayi KAYDETME -> diskteki harita dokunulmamis kalir
        try:
            if st.get("degisti"): geri_al_bellekte(); out["ust_yazimlar_geri_alindi"] = True
        except Exception: out["hata"].append("ust-yazimlar geri alinamadi\n" + traceback.format_exc())
        out["harita_kaydedildi"] = False
        out["sonuc"] = "HATA: harita kaydedilmedi (diskteki harita ayni). Editorde harita 'kaydedilmemis' gorunebilir: kaydetmeden kapatmak guvenli. Yeni varliklari silmek icin: py Tools/a9_apollo_tumu_geri.py"
    try: out["harita_sha1_bitis"] = sha1(HARITA); out["harita_diskte_degisti"] = out["harita_sha1_bitis"] != out.get("harita_sha1_baslangic")
    except Exception: pass
    out["bitti"] = True; dump()
    if not out["hata"] and out.get("sonuc") == "TAMAM" and out.get("harita_kaydedildi"): unreal.log("A9_APOLLO_BITTI")
    else: unreal.log_error("A9_APOLLO_HATA hata=%d sonuc=%s" % (len(out["hata"]), out.get("sonuc")))

try:
    if unreal.EditorLevelLibrary.get_game_world(): raise RuntimeError("PIE acik: once Play'i durdur")
    if [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]: raise RuntimeError("acik harita kirli: durdu (once kaydet ya da vazgec)")
    if os.path.exists(DSKY_ONCEKI): raise RuntimeError("tek-panel DSKY testi uygulanmis gorunuyor (Tools/a9_apollo_onceki.json var): once  py Tools/a9_apollo_geri.py  calistir ve o dosyayi sil")
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": les.load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": raise RuntimeError("demo haritasi acilamadi")
    for ad, n in DOKULAR:
        if not os.path.exists(os.path.join(SRC, ad + ".png")): raise RuntimeError("kaynak doku yok " + ad)
    harita_yedekle()                        # her seyden once: hicbir kayit / degisiklik yapilmadan
    st["anlik0"] = anlik(); st["plan"], out["plan_sayim"] = plan_cikar()
    if not st["plan"]: raise RuntimeError("degistirilecek yuva bulunamadi")
    izinli = set(BEKLENEN_AKTOR); plan_akt = set(p["aktor"] for p in st["plan"])
    if not plan_akt <= izinli: raise RuntimeError("plan izinli olmayan aktor iceriyor: %s" % sorted(plan_akt - izinli)[:5])
    out["plan"] = [{k: p[k] for k in ("aktor", "yuva", "yuva_adi", "yeni")} for p in st["plan"]]
    if len(st["plan"]) != BEKLENEN_YUVA or len(plan_akt) != len(BEKLENEN_AKTOR): raise RuntimeError("kapsam beklenenden farkli: %d yuva / %d aktor (beklenen %d / %d)" % (len(st["plan"]), len(plan_akt), BEKLENEN_YUVA, len(BEKLENEN_AKTOR)))
    if os.path.exists(ONCEKI):              # yeniden calistirma: "once" gecisi orijinal malzemelerle cekilsin (yalniz bellekte)
        esk = {(q["bilesen"], q["yuva"]): q["eski"] for q in json.load(open(ONCEKI))["plan"]}
        if any((p["bilesen"], p["yuva"]) not in esk for p in st["plan"]): raise RuntimeError("onceki.json bu haritadaki bilesenlerle eslesmiyor: durdu")
        for p in st["plan"]: p["eski"] = esk.get((p["bilesen"], p["yuva"]))
        st["degisti"] = True; geri_al_bellekte(); st["anlik0"] = anlik()
    st["anlik0_orij"] = {k: list(x) for k, x in st["anlik0"].items()}
    st["basladi"] = True
    kamera_koy(); dump()
    unreal.SystemLibrary.execute_console_command(None, "a9.Menu 0")
    st["h"] = unreal.register_slate_post_tick_callback(tick)
    les.editor_request_begin_play()
except Exception:
    out["hata"].append(traceback.format_exc())
    if st.get("basladi"): fin() if st.get("h") else temizle()
    else:
        out["bitti"] = True; out["sonuc"] = "BASLAMADI: hicbir sey degismedi"; dump(); unreal.log_error("A9_APOLLO_HATA baslamadi: " + out["hata"][-1])
