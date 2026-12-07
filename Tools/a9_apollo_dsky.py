# APOLLO DSKY TEST - yalniz DSKY cevre paneli (aktor A9_Demo_K_K04_DSKY_Demo, yuva 0). Yalniz editor PIE; paket YOK; commit YOK.
# YENI varliklar (hepsi /Game/_Project/Cockpit/Apollo altinda): T_A9_Apollo_Boya_N, T_A9_Apollo_Boya_M, M_A9_Apollo_Boya, MI_A9_Apollo_Panel_DSKY.
# DEGISEN mevcut sey: yalniz o aktorun yuva-0 malzeme ust-yazimi (harita kaydedilir). M_A9_Boya ve diger tum malzemeler/aktorler DOKUNULMAZ.
# Gecici kamera aktoru (A9APOLLO_Kamera) yalniz foto icin konur ve sonda silinir; mevcut kamera/isik/ekran/geometri degismez.
# Gecisler: once (mevcut malzeme) -> DetailTiling 3 -> 5 -> 8. Sonda 5 birakilir.
# Kullanim (editor konsolu, Play KAPALI):  py Tools/a9_apollo_dsky.py
# Cikti: Saved/A9_Apollo.json + Saved/Screenshots/WindowsEditor/A9APOLLO_{once|t3|t5|t8}_{pilot,dsky,dsky_orta}.png
# Guvenlik: harita ilk is olarak Kaynak_Varliklar/Yedek/2026-12-07_apollo/A9_Demo_Kokpit.umap.orig olarak yedeklenir (SHA1 dogrulanir).
#   Harita YALNIZ tum gecisler hatasiz bitince kaydedilir. Herhangi bir hatada: ust-yazim bellekte eski haline alinir, gecici kamera silinir, harita KAYDEDILMEZ.
# Geri al: py Tools/a9_apollo_geri.py   (Tools/a9_apollo_onceki.json)   |  bayt-bayt harita geri yukleme (editor kapaliyken): A9_Apollo_Harita_Geri.bat
import unreal, os, json, time, traceback, shutil, hashlib
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_Apollo.json")
ONCEKI = os.path.join(PROJ, "Tools", "a9_apollo_onceki.json")
SRC = os.path.join(PROJ, "Kaynak_Varliklar", "07_Dokular", "Apollo")
DST = "/Game/_Project/Cockpit/Apollo"
AKTOR = "A9_Demo_K_K04_DSKY_Demo"; YUVA = 0; MESH = "SM_A9_K_K04_DSKY_Demo"
MI_YOL = DST + "/MI_A9_Apollo_Panel_DSKY"
HARITA = os.path.join(PROJ, "Content", "_Project", "Maps", "A9_Demo_Kokpit.umap")
YEDEK_D = os.path.join(PROJ, "Kaynak_Varliklar", "Yedek", "2026-12-07_apollo"); YEDEK = os.path.join(YEDEK_D, "A9_Demo_Kokpit.umap.orig")
TILINGS = [3.0, 5.0, 8.0]; SON_TILING = 5.0
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); ML = unreal.MathLibrary; mel = unreal.MaterialEditingLibrary; eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools(); MP = unreal.MaterialProperty; LC = unreal.LinearColor
out = {"hata": [], "adim": [], "gecisler": ["once"] + ["t%g" % t for t in TILINGS]}
st = {"f": 0, "faz": "pie_bekle", "pi": 0, "t": None, "i": 0, "w": 0, "dt": []}
G = {}
def dump(): json.dump(out, open(LOG, "w"), indent=1, ensure_ascii=False, default=str)
def v(x): return [round(x.x, 1), round(x.y, 1), round(x.z, 1)]
def tur(): return out["gecisler"][st["pi"]]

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

def malzeme(tn, tm):
    p = DST + "/M_A9_Apollo_Boya"
    if eal.does_asset_exist(p):
        m = eal.load_asset(p); mel.delete_all_material_expressions(m)
    else:
        m = tools.create_asset("M_A9_Apollo_Boya", DST, unreal.Material, unreal.MaterialFactoryNew())
    g = GR(m)
    tc = g.e(unreal.MaterialExpressionTextureCoordinate, coordinate_index=0)
    uvD = g.mul(tc, g.scalar("DetailTiling", SON_TILING))       # ince boya dokusu (1 UV = 25 cm)
    uvM = g.mul(tc, g.scalar("MaskTiling", 0.5))                # 50 cm'de bir: panelde tekrar etmez, asinma konumu sabit
    uvU = g.mulc(uvD, 0.37)
    N = g.tex("NormalTex", tn, uvD, True)
    M = g.tex("MaskTex", tm, uvM, False)                        # R benek, G el temasi cilasi, B boya kopmasi, A ince surtunme
    U = g.tex("MicroTex", tm, uvU, False)                       # ayni doku, ince olcek: puruzluluk tanesi
    # asinma maskesi: yalniz dokudaki konumlar; yuzey normali ekseni KULLANILMAZ
    wa = g.scalar("WearAmount", 0.40)
    wear = g.sat(g.mulc(g.add(g.addc(M, -1.0, "B"), wa), 8.0))
    wear = g.mul(wear, g.sat(g.mulc(wa, 20.0)))
    # taban rengi
    mot = g.addc(g.mul(g.addc(M, -0.5, "R"), g.scalar("MottleAmount", 0.12)), 1.0)
    bc = g.mul(g.vec("PaintColor", LC(0.30, 0.295, 0.28, 1.0)), mot)
    bc = g.lerp(bc, g.vec("BareMetal", LC(0.40, 0.40, 0.385, 1.0)), wear)
    mel.connect_material_property(bc, "", MP.MP_BASE_COLOR)
    # puruzluluk
    r = g.add(g.scalar("RoughBase", 0.62), g.mul(g.addc(U, -0.5, "R"), g.scalar("RoughGrain", 0.10)))
    r = g.add(r, g.mul(g.addc(M, -0.5, "R"), g.scalar("RoughMottle", 0.10)))
    r = g.add(r, g.mul(g.mulc(M, -1.0, "G"), g.scalar("HandlingPolish", 0.20)))
    r = g.add(r, g.mul(g.mulc(M, 1.0, "A"), g.scalar("ScuffRough", 0.12)))
    r = g.lerp(g.sat(r), g.scalar("BareRough", 0.45), wear)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mel.connect_material_property(g.mul(wear, g.scalar("BareMetallic", 0.85)), "", MP.MP_METALLIC)
    mel.connect_material_property(g.scalar("Specular", 0.45), "", MP.MP_SPECULAR)
    flat = g.e(unreal.MaterialExpressionConstant3Vector, constant=LC(0.0, 0.0, 1.0, 1.0))
    mel.connect_material_property(g.lerp(flat, N, g.scalar("NormalStrength", 1.0)), "", MP.MP_NORMAL)
    mel.recompile_material(m); eal.save_loaded_asset(m); return m

def ornek(m):
    p = DST + "/MI_A9_Apollo_Panel_DSKY"
    mi = eal.load_asset(p) if eal.does_asset_exist(p) else tools.create_asset("MI_A9_Apollo_Panel_DSKY", DST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, m); mel.update_material_instance(mi); eal.save_loaded_asset(mi); return mi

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
def aktor_bul():
    bul = [a for a in eas.get_all_level_actors() if a.get_actor_label() == AKTOR]
    if len(bul) != 1: raise RuntimeError("aktor sayisi %d (1 olmali): %s" % (len(bul), AKTOR))
    a = bul[0]
    if not isinstance(a, unreal.StaticMeshActor): raise RuntimeError("aktor StaticMeshActor degil")
    sm = a.static_mesh_component.get_editor_property("static_mesh")
    if sm is None or sm.get_name() != MESH: raise RuntimeError("beklenmeyen mesh: %s" % (sm.get_name() if sm else None))
    return a
def ust_yazim_yolu():
    ov = list(aktor_bul().static_mesh_component.get_editor_property("override_materials"))
    cur = ov[YUVA] if len(ov) > YUVA else None
    return cur.get_path_name().split(".")[0] if cur else None
def ust_yaz(yol):
    m = None
    if yol:
        m = unreal.load_asset(yol)
        if m is None: raise RuntimeError("malzeme yuklenemedi " + yol)
    aktor_bul().static_mesh_component.set_material(YUVA, m)
    if ust_yazim_yolu() != yol: raise RuntimeError("ust-yazim dogrulanamadi")

def anlik():
    # tum aktorlerin tum StaticMeshComponent ust-yazimlari (hedef aktorun YUVA'si haric) -> baska hicbir sey degismedi dogrulamasi
    d = {}
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == KAM: continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            ov = [(m.get_path_name() if m else None) for m in list(c.get_editor_property("override_materials"))]
            if a.get_actor_label() == AKTOR and len(ov) > YUVA: ov[YUVA] = "<HEDEF>"
            d[c.get_path_name()] = ov
    return d
def dogrula():
    # kayittan ONCE: hepsi gecmezse harita kaydedilmez
    s1 = anlik(); s0 = st["anlik0"]
    fark = [k for k in set(s0) | set(s1) if s0.get(k) != s1.get(k)]
    out["dogrulama"] = {"bilesen_sayisi_once": len(s0), "bilesen_sayisi_sonra": len(s1), "degisen_diger_bilesen": fark}
    if fark: raise RuntimeError("hedef disi bilesen degismis: %s" % fark[:5])
    if ust_yazim_yolu() != MI_YOL: raise RuntimeError("beklenen ust-yazim yok")
    mi = eal.load_asset(MI_YOL); t = mel.get_material_instance_scalar_parameter_value(mi, "DetailTiling")
    out["dogrulama"]["son_tiling"] = t
    if abs(t - SON_TILING) > 1e-4: raise RuntimeError("son tiling %s (beklenen %s)" % (t, SON_TILING))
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

def kur():
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": raise RuntimeError("yanlis harita " + ues.get_editor_world().get_name())
    cur = ust_yazim_yolu()
    if not os.path.exists(ONCEKI):
        if cur == MI_YOL: raise RuntimeError("onceki.json yok ama yeni ornek zaten atanmis: orijinal bilinmiyor, durdu")
        json.dump({"aktor": AKTOR, "yuva": YUVA, "ust_yazim": cur, "harita_yedek": YEDEK, "harita_sha1": out.get("yedek_sha1")}, open(ONCEKI, "w"), indent=1)
    out["onceki"] = json.load(open(ONCEKI))
    tn = doku("T_A9_Apollo_Boya_N", True); tm = doku("T_A9_Apollo_Boya_M", False)
    m = malzeme(tn, tm); mi = ornek(m)
    out["yeni"] = {"malzeme": m.get_path_name(), "ornek": mi.get_path_name(), "dokular": [tn.get_path_name(), tm.get_path_name()]}
    st["degisti"] = True                    # bu satirdan sonra hata olursa temizle() ust-yazimi geri alir
    ust_yaz(MI_YOL)
    out["kuruldu"] = True

def tiling_yaz(t):
    mi = eal.load_asset(DST + "/MI_A9_Apollo_Panel_DSKY")
    mel.set_material_instance_scalar_parameter_value(mi, "DetailTiling", float(t)); mel.update_material_instance(mi); eal.save_loaded_asset(mi)

# ------------------------------------------------------------------ PIE olcum + foto (a9_lm_malzeme.py ile ayni yontem)
FOTO = [("pilot", [], 85.0), ("dsky_orta", [(56.2, 39.9, 24.5)], 55.0), ("dsky", [(56.2, 39.9, 24.5)], 30.0)]
KAM = "A9APOLLO_Kamera"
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
    for n in names: pts.append(ML.transform_location(T, unreal.Vector(*n)))
    cam = ML.transform_location(T, G["eye_local"])
    rot = ML.find_look_at_rotation(cam, pts[0]) if pts else G["rot0"]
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
            bekle = 45.0 if st["pi"] == 1 else 6.0          # ilk yeni-malzeme gecisinde shader derlemesi icin uzun bekleme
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
                if st["pi"] == 0:
                    kamera_sil(); kur(); kamera_koy()
                tiling_yaz(TILINGS[st["pi"]]); dump()
            finally: st["mesgul"] = False
            st["pi"] += 1; st["faz"] = "pie_bekle"; st["t"] = None; st["f"] = 0
            les.editor_request_begin_play(); return
    except Exception:
        out["hata"].append(traceback.format_exc()); fin()
def fin():
    # PIE'yi kapat ve temizligi PIE kapandiktan SONRA yap (kapanmadan harita kaydedilmez)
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
    if hata or pie or not kam_ok:
        # HATA YOLU: ust-yazimi bellekte eski haline al, haritayi KAYDETME -> diskteki harita dokunulmamis kalir
        try:
            if st.get("degisti") and os.path.exists(ONCEKI): ust_yaz(json.load(open(ONCEKI))["ust_yazim"]); out["ust_yazim_geri_alindi"] = True
        except Exception: out["hata"].append("ust-yazim geri alinamadi\n" + traceback.format_exc())
        out["harita_kaydedildi"] = False
        out["sonuc"] = "HATA: harita kaydedilmedi (diskteki harita ayni). Editorde harita 'kaydedilmemis' gorunebilir: kaydetmeden kapatmak guvenli. Yeni varliklari silmek icin: py Tools/a9_apollo_geri.py"
    else:
        try:
            tiling_yaz(SON_TILING); out["birakilan_tiling"] = SON_TILING
            dogrula()
            ok = bool(les.save_current_level()); out["harita_kaydedildi"] = ok
            if not ok: raise RuntimeError("harita kaydedilemedi")
            out["sonuc"] = "TAMAM"
        except Exception:
            out["hata"].append(traceback.format_exc())
            try:
                if not out.get("harita_kaydedildi"): ust_yaz(json.load(open(ONCEKI))["ust_yazim"]); out["ust_yazim_geri_alindi"] = True
            except Exception: out["hata"].append("ust-yazim geri alinamadi\n" + traceback.format_exc())
            out["sonuc"] = "HATA: son dogrulama/kayit asamasi; harita kaydedildi=%s. Geri al: py Tools/a9_apollo_geri.py" % out.get("harita_kaydedildi")
    try: out["harita_sha1_bitis"] = sha1(HARITA); out["harita_diskte_degisti"] = out["harita_sha1_bitis"] != out.get("harita_sha1_baslangic")
    except Exception: pass
    out["bitti"] = True; dump()
    if not out["hata"] and out.get("sonuc") == "TAMAM" and out.get("harita_kaydedildi"): unreal.log("A9_APOLLO_BITTI")
    else: unreal.log_error("A9_APOLLO_HATA hata=%d sonuc=%s" % (len(out["hata"]), out.get("sonuc")))

try:
    if unreal.EditorLevelLibrary.get_game_world(): raise RuntimeError("PIE acik: once Play'i durdur")
    if [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]: raise RuntimeError("acik harita kirli: durdu (once kaydet ya da vazgec)")
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": les.load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
    if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": raise RuntimeError("demo haritasi acilamadi")
    for ad in ("T_A9_Apollo_Boya_N", "T_A9_Apollo_Boya_M"):
        if not os.path.exists(os.path.join(SRC, ad + ".png")): raise RuntimeError("kaynak doku yok " + ad)
    aktor_bul()
    harita_yedekle()                        # her seyden once: hicbir kayit / degisiklik yapilmadan
    st["anlik0"] = anlik()
    if os.path.exists(ONCEKI) and ust_yazim_yolu() == MI_YOL:   # yeniden calistirma: "once" gecisi orijinal malzemeyle cekilsin (yalniz bellekte)
        st["degisti"] = True; ust_yaz(json.load(open(ONCEKI))["ust_yazim"])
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
