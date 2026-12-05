# Aether-9 adım 16: son görsel rötuşlar. Editörde, Play KAPALIYKEN. Çıktı: Adim16Log.txt
#  1. Baklava desenli plaka dokusu kaldırılır: desensiz fırçalanmış / mat anodize havacılık alüminyumu
#     (T_A9_LM_Firca_BaseColor/Normal/ARM, 2K, prosedürel, ARM.G pürüzlülük 0.65–0.85) -> alüminyum ve çelik/bakalit.
#  2. Parlama dengesi: aşınma çiplerinin parlak çıplak metali kısılır (BareRough 0.62, BareMetal koyu), pürüzlülük 0.65–0.85.
#  3. Yan duvar dolgusu: iki yumuşak, gölgesiz, düşük şiddetli nokta ışık (yalnız kabin kanalı 1, araca bağlı).
#  4. Işık oluşturma (Build Lighting) + yansıma yakalamaları, kaydet.
import os, traceback, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Adim16Log.txt")
TSRC = os.path.join(PROJ, "Kaynak_Varliklar", "07_Dokular", "LM")
TEXD = "/Game/_Project/Art/Cockpit/Dokular/LM"
MAT = "/Game/_Project/Art/Materials/Kokpit/"
eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
L = []
def log(m): L.append(str(m)); unreal.log("[A9] " + str(m))
def step(name, fn):
    try:
        r = fn(); log("OK    " + name); return r
    except Exception:
        log("HATA  " + name + "\n" + traceback.format_exc())
def find(label):
    for a in actors.get_all_level_actors():
        if a.get_actor_label() == label: return a
CRAFT = find("Aether9_Test"); CT = CRAFT.get_actor_transform()
TEX = {}

def textures():
    TCS = unreal.TextureCompressionSettings
    for suf in ("BaseColor", "Normal", "ARM"):
        src = os.path.join(TSRC, "T_Firca_%s.png" % suf); name = "T_A9_LM_Firca_" + suf
        t = unreal.AssetImportTask()
        for k, v in (("filename", src), ("destination_path", TEXD), ("destination_name", name), ("automated", True), ("replace_existing", True), ("save", False)):
            t.set_editor_property(k, v)
        tools.import_asset_tasks([t])
        tex = eal.load_asset(TEXD + "/" + name)
        if suf == "Normal":
            tex.set_editor_property("compression_settings", TCS.TC_NORMALMAP); tex.set_editor_property("srgb", False)
            tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP)
        elif suf == "ARM":
            tex.set_editor_property("compression_settings", TCS.TC_MASKS); tex.set_editor_property("srgb", False)
        else:
            tex.set_editor_property("srgb", True)
        tex.set_editor_property("max_texture_size", 2048); eal.save_loaded_asset(tex); TEX[suf] = tex
    log("      T_A9_LM_Firca_BaseColor/Normal/ARM içe aktarıldı (desensiz fırçalanmış alüminyum, 2K)")
step("Fırçalanmış alüminyum dokuları", textures)

def mi_set(name, sc, vec):
    mi = eal.load_asset(MAT + name)
    for p, suf in (("BaseTex", "BaseColor"), ("NormalTex", "Normal"), ("ARMTex", "ARM")):
        mel.set_material_instance_texture_parameter_value(mi, p, TEX[suf])
    for k, v in sc.items(): mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    for k, v in vec.items(): mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(v[0], v[1], v[2], 1.0))
    mel.update_material_instance(mi); eal.save_loaded_asset(mi)
def materials():
    # Pürüzlülük = ARM.G (0.65–0.85) + RoughBias; çipler BareRough'a gider. Parlak beyaz çip/yansıma kısıldı.
    mi_set("M_A9_PaintedAluminum",
           {"Tiling": 22.0, "Variation": 0.35, "RustMix": 0.0, "RoughBias": 0.0, "NormalStrength": 1.3,
            "WearAmount": 0.16, "BrushAmount": 0.12, "SmudgeAmount": 0.12, "DustAmount": 0.18, "BareRough": 0.62, "WearTiling": 30.0},
           {"PaintColor": (0.062, 0.065, 0.07), "BareMetal": (0.3, 0.3, 0.29)})
    mi_set("M_A9_DarkSteel_Bakelite",
           {"Tiling": 34.0, "Variation": 0.3, "RustMix": 0.0, "RoughBias": 0.04, "NormalStrength": 1.0,
            "WearAmount": 0.12, "BrushAmount": 0.1, "SmudgeAmount": 0.15, "DustAmount": 0.08, "BareRough": 0.65, "WearTiling": 40.0},
           {"PaintColor": (0.026, 0.026, 0.028), "BareMetal": (0.24, 0.24, 0.24)})
    fab = eal.load_asset(MAT + "M_A9_Cables_Fabrics")
    mel.set_material_instance_scalar_parameter_value(fab, "NormalStrength", 1.2); mel.update_material_instance(fab); eal.save_loaded_asset(fab)
    log("      alüminyum: antrasit, Tiling 22, Normal 1.3, pürüzlülük 0.65–0.85, çip BareRough 0.62 | çelik/bakalit: Tiling 34, RoughBias +0.04 | kumaş Normal 1.2")
step("Materyaller: desensiz mat alüminyum + pürüzlülük dengesi", materials)

def side_lights():
    src = find("Kokpit_Isik_Pencere")
    for lab in ("Kokpit_Yan_Sol", "Kokpit_Yan_Sag"):
        a = find(lab)
        if a: actors.destroy_actor(a)
    for lab, y in (("Kokpit_Yan_Sol", -62.0), ("Kokpit_Yan_Sag", 62.0)):
        a = actors.duplicate_actor(src)                      # kanal 1 + gölgesiz ayarlar korunur
        a.set_actor_label(lab)
        a.detach_from_actor(unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD)
        a.set_actor_location(CT.transform_location(unreal.Vector(30.0, y, 112.0)), False, False)
        a.attach_to_actor(CRAFT, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
        c = a.get_component_by_class(unreal.LocalLightComponent)
        c.set_editor_property("intensity", 55.0); c.set_editor_property("attenuation_radius", 130.0)
        c.set_editor_property("light_color", unreal.Color(r=255, g=236, b=214, a=255))   # sıcak-nötr, C atmosferi
        c.set_editor_property("cast_shadows", False)
        try: c.set_editor_property("specular_scale", 0.25)
        except Exception: pass
        try: c.set_editor_property("source_radius", 25.0)
        except Exception: pass
        lc = c.get_editor_property("lighting_channels")
        log("      %s: araç yereli (30, %.0f, 112), 55 cd, yarıçap 130, gölgesiz, speküler 0.25, kanal0=%s kanal1=%s" % (
            lab, y, lc.get_editor_property("channel0"), lc.get_editor_property("channel1")))
step("Yan duvar dolgu ışıkları", side_lights)

def build():
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.save_current_level()
    try:
        r = les.build_light_maps(unreal.LightingBuildQuality.QUALITY_PRODUCTION, True)
        log("      Build Lighting (Production) + yansıma yakalamaları: %s (kokpit ışıkları hareketli/dinamik; ışık haritası yalnız statik ışıklarda pişer)" % r)
    except Exception as e:
        log("      Build Lighting çağrısı: %s" % e)
    log("      seviye kaydı: %s" % les.save_current_level())
step("Işık oluşturma ve kayıt", build)
log("BITTI")
open(LOG, "w", encoding="utf-8").write("\n".join(L) + "\n")
