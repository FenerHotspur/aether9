# Aether-9 adım 4: pişirilmiş iç AO + alarm lambası + çalışan DSKY tuşları + pozlama + kafa sınırları.
# Editörde, Play kapalıyken çalıştırın. Tekrar çalıştırılabilir. Çıktı: Adim4Log.txt
import os, glob, math, traceback, unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
GEN = os.path.join(PROJ, "Kaynak_Varliklar", "Uretilen")
LOG = os.path.join(PROJ, "Adim4Log.txt")
MAT = "/Game/_Project/Art/Materials/Kokpit/"
MESH = "/Game/Meshes/Cockpit/"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MP = unreal.MaterialProperty
lines = []
def log(m):
    lines.append(str(m)); unreal.log("[A9] " + str(m))
def step(name, fn):
    try:
        r = fn(); log("OK    " + name); return r
    except Exception:
        log("HATA  " + name + "\n" + traceback.format_exc())
def LC(r, g, b): return unreal.LinearColor(r=r, g=g, b=b, a=1.0)
def mat(n): return eal.load_asset(MAT + n)
def find(label):
    for a in actors.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
def craft(): return find("Aether9_Test")
def attach(a):
    a.attach_to_actor(craft(), "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD,
                      unreal.AttachmentRule.KEEP_WORLD, False)
_MC = {}
def mesh(n):
    if n not in _MC:
        for p in eal.list_assets(MESH + n, recursive=True, include_folder=False):
            a = eal.load_asset(p)
            if isinstance(a, unreal.StaticMesh) and a.get_name() == n:
                _MC[n] = a; break
    return _MC.get(n)

# ------------------------------------------------------------------ 1. AO'lu meshleri yeniden içe aktar
def reimport():
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    n = 0
    for f in sorted(glob.glob(os.path.join(GEN, "SM_A9_*.glb"))):
        name = os.path.splitext(os.path.basename(f))[0]
        if name in ("SM_A9_Kalibrasyon", "SM_A9_DSKY_Tus"):
            continue
        t = unreal.AssetImportTask()
        for k, v in (("filename", f), ("destination_path", MESH + name), ("automated", True),
                     ("replace_existing", True), ("save", True)):
            t.set_editor_property(k, v)
        tools.import_asset_tasks([t])
        _MC.pop(name, None)
        m = mesh(name)
        if m is None:
            log("      UYARI içe aktarılamadı: " + name); continue
        try:
            ns = m.get_editor_property("nanite_settings"); ns.set_editor_property("enabled", False)
            sms.set_nanite_settings(m, ns, apply_changes=True)
        except Exception:
            pass
        try:
            sms.remove_collisions(m)
            if name in ("SM_A9_Salter_Govde", "SM_A9_Salter_Kol", "SM_A9_Salter_Kapak", "SM_A9_DSKY_TekTus"):
                sms.add_simple_collisions(m, unreal.ScriptCollisionShapeType.BOX)
        except Exception as e:
            log("      UYARI çarpışma %s: %s" % (name, e))
        eal.save_loaded_asset(m); n += 1
    log("      %d mesh yeniden içe aktarıldı (köşe renginde pişirilmiş AO)" % n)
step("AO'lu meshler", reimport)

# ------------------------------------------------------------------ 2. materyallere köşe AO'su
def add_vertex_ao(mname):
    m = mat(mname)
    if m is None:
        log("      UYARI materyal yok: " + mname); return
    names = [str(x) for x in mel.get_scalar_parameter_names(m)]
    if "VertexAO" in names:
        return
    src = mel.get_material_property_input_node(m, MP.MP_AMBIENT_OCCLUSION)
    src_out = ""
    if src is not None:
        try:
            src_out = mel.get_material_property_input_node_output_name(m, MP.MP_AMBIENT_OCCLUSION)
        except Exception:
            src_out = "R"
    X = lambda cls, x, y: mel.create_material_expression(m, cls, x, y)
    vc = X(unreal.MaterialExpressionVertexColor, -900, 1300)
    amin = X(unreal.MaterialExpressionScalarParameter, -900, 1400)
    amin.set_editor_property("parameter_name", "AOMin"); amin.set_editor_property("default_value", 0.025)
    mx = X(unreal.MaterialExpressionMax, -700, 1300)
    mel.connect_material_expressions(vc, "R", mx, "A"); mel.connect_material_expressions(amin, "", mx, "B")
    amt = X(unreal.MaterialExpressionScalarParameter, -700, 1450)
    amt.set_editor_property("parameter_name", "VertexAO"); amt.set_editor_property("default_value", 1.0)
    lp = X(unreal.MaterialExpressionLinearInterpolate, -500, 1300)
    lp.set_editor_property("const_a", 1.0)
    mel.connect_material_expressions(mx, "", lp, "B"); mel.connect_material_expressions(amt, "", lp, "Alpha")
    out = lp
    if src is not None:
        mul = X(unreal.MaterialExpressionMultiply, -300, 1300)
        mel.connect_material_expressions(src, src_out, mul, "A"); mel.connect_material_expressions(lp, "", mul, "B")
        out = mul
    mel.connect_material_property(out, "", MP.MP_AMBIENT_OCCLUSION)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
def vertex_ao():
    for n in ("M_A9_Boya", "M_A9_CRT", "M_A9_Uyari", "M_A9_Lamba", "M_A9_FDAI", "M_A9_KadranYuz", "M_A9_DSKYEkran"):
        add_vertex_ao(n)
step("Materyallere pişirilmiş AO (VertexAO, AOMin)", vertex_ao)

def set_mi(name, scalars=None, vectors=None, parent=None, textures=None):
    full = MAT + name
    if eal.does_asset_exist(full):
        mi = eal.load_asset(full)
    else:
        mi = tools.create_asset(name, MAT[:-1], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    if parent is not None:
        mi.set_editor_property("parent", parent)
    for k, v in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    for k, v in (vectors or {}).items():
        mel.set_material_instance_vector_parameter_value(mi, k, LC(*v))
    for k, v in (textures or {}).items():
        mel.set_material_instance_texture_parameter_value(mi, k, v)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi)
    return mi

# ------------------------------------------------------------------ 3. ana alarm lambası
def alarm():
    # Kapalıyken koyu yakut cam; yalnızca acil durum grubunda (Bara A kaybı) tam parlaklık.
    set_mi("MI_A9_Alarm", {"UsePower": 1.0, "Strength": 1800.0}, {"LensColor": (0.09, 0.005, 0.003)})
step("Ana alarm: kapalıyken koyu cam", alarm)

# ------------------------------------------------------------------ 4. DSKY: ekran üstte, 19 çalışan tuş
KEYS = [("VERB", 0.5, 0, "VERB", 0), ("NOUN", 1.5, 0, "NOUN", 0), ("+", 0, 1, None, 0), ("-", 1, 1, None, 0),
        ("0", 2, 1, "DIGIT", 0), ("7", 0, 2, "DIGIT", 7), ("4", 1, 2, "DIGIT", 4), ("1", 2, 2, "DIGIT", 1),
        ("8", 0, 3, "DIGIT", 8), ("5", 1, 3, "DIGIT", 5), ("2", 2, 3, "DIGIT", 2), ("9", 0, 4, "DIGIT", 9),
        ("6", 1, 4, "DIGIT", 6), ("3", 2, 4, "DIGIT", 3), ("CLR", 0, 5, "CLEAR", 0), ("PRO", 1, 5, "PROCEED", 0),
        ("KEY\\nREL", 2, 5, None, 0), ("ENTR", 0.5, 6, "ENTER", 0), ("RSET", 1.5, 6, "RESET", 0)]
IDS = {"+": "PLUS", "-": "MINUS", "KEY\\nREL": "KEYREL"}

def dsky():
    body = find("K3D_DSKY_Govde")
    if body is None:
        raise RuntimeError("DSKY gövdesi yok")
    old = find("K3D_DSKY_Tus")
    if old:
        actors.destroy_actor(old)
    for a in actors.get_all_level_actors():
        if a.get_actor_label().startswith("DSKY_"):
            actors.destroy_actor(a)
    key_mi = set_mi("MI_A9_TusGri", {"Tiling": 5.0, "Variation": 0.25, "RustMix": 0.0, "RoughBias": 0.35, "Specular": 0.3, "NormalStrength": 0.2},
                    {"PaintColor": (0.30, 0.30, 0.28)}, parent=mat("M_A9_Boya"))
    legend_mi = set_mi("MI_A9_TusYazi", {"Strength": 40.0}, None, parent=mat("M_A9_DSKYYazi"))
    cls = unreal.load_class(None, "/Script/Aether9.CockpitDSKYKey")
    T = body.get_actor_transform(); rot = body.get_actor_rotation()
    keymesh = mesh("SM_A9_DSKY_TekTus")
    for legend, row, col, key, digit in KEYS:
        loc = T.transform_location(unreal.Vector(-3.6 - row * 2.9, (col - 3) * 2.75, 2.95))
        k = actors.spawn_actor_from_class(cls, loc, rot)
        kid = "DSKY_" + IDS.get(legend, legend)
        k.set_actor_label(kid)
        k.get_editor_property("moving_mesh").set_editor_property("static_mesh", keymesh)
        k.get_editor_property("moving_mesh").set_material(0, key_mi)
        k.set_editor_property("switch_id", kid)
        k.set_editor_property("display_name", unreal.Text(legend.replace("\\n", " ")))
        k.set_editor_property("legend", legend)
        k.set_editor_property("legend_material", legend_mi)
        k.set_editor_property("legend_size", 0.42 if len(legend) > 2 else 0.85)
        if key is None:
            k.set_editor_property("binding", unreal.DSKYKeyBinding.UNASSIGNED)
        else:
            k.set_editor_property("key", getattr(unreal.DSKYKey, key))
            k.set_editor_property("digit", digit)
        attach(k)
        try:
            k.rerun_construction_scripts()
        except Exception:
            pass
    # Ekran yazısı artık uzak (+X) tarafta
    d = find("K3D_DSKY_Yazi")
    if d:
        d.get_editor_property("text_plane").set_editor_property("relative_location", unreal.Vector(4.6, 0, 2.62))
    log("      19 DSKY tuşu (16 bilgisayara bağlı; +, -, KEY REL mekanik)")
step("DSKY tuşları -> ACockpitDSKYKey", dsky)

# ------------------------------------------------------------------ 5. pozlama: dışarısı sert, içerisi loş
def exposure():
    for a in actors.get_all_level_actors():
        if isinstance(a, unreal.PostProcessVolume):
            s = a.get_editor_property("settings")
            for k, v in (("override_auto_exposure_min_brightness", True), ("auto_exposure_min_brightness", 8.0),
                         ("override_auto_exposure_max_brightness", True), ("auto_exposure_max_brightness", 13.0),
                         ("override_auto_exposure_bias", True), ("auto_exposure_bias", -0.3),
                         ("override_bloom_intensity", True), ("bloom_intensity", 0.45),
                         ("override_vignette_intensity", True), ("vignette_intensity", 0.45)):
                try:
                    s.set_editor_property(k, v)
                except Exception as e:
                    log("      UYARI %s: %s" % (k, e))
            a.set_editor_property("settings", s)
            log("      %s: EV100 8..13, telafi -0.3, bloom 0.45, vinyet 0.45" % a.get_actor_label())
step("Pozlama", exposure)

# ------------------------------------------------------------------ 6. pilot kafası: dinlenme eğimi ve sınırlar
def head():
    bp = eal.load_asset("/Game/_Project/Blueprints/BP_AstronautPawn")
    cdo = unreal.get_default_object(bp.generated_class())
    for k, v in (("rest_head_pitch", -14.0), ("min_head_pitch", -60.0), ("max_head_pitch", 35.0), ("max_head_yaw", 110.0)):
        cdo.set_editor_property(k, v)
    eal.save_asset("/Game/_Project/Blueprints/BP_AstronautPawn", only_if_is_dirty=False)
    log("      dinlenme -14°, pitch -60..+35°, yaw ±110°")
step("Kafa sınırları (BP_AstronautPawn)", head)

def save():
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    log("      seviye kaydı: %s" % les.save_current_level())
step("Kaydet", save)
log("BITTI")
with open(LOG, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
