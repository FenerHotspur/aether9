# Aether-9 adım 15: GERÇEK ölçümden (cockpit_real_measurements.json) Blender'da kurulan LM kokpitini içe aktarır.
# Editörde, Play KAPALIYKEN çalışır. Çıktı: Adim15Log.txt
#  1. K3D_LM_* (önceki tahmini kabuk) ve eski mesh varlığı silinir. Enstrümanlara dokunulmaz.
#  2. blender --background --factory-startup --python Tools/blender/build_cockpit.py -- <json> <fbx>
#  3. FBX içe aktarma (Nanite kapalı), 3 yuvaya PBR materyaller, araç köküne birebir (ölçek/dönüş düzeltmesi YOK).
#  4. Hizalama denetimi: içe aktarılan mesh sınırı == Blender raporundaki UE-cm sınır (tolerans 0.5 cm).
#  5. C aydınlatması (kabin kanal 0+1), kaydet.
import os, json, subprocess, traceback, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Adim15Log.txt")
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
BUILD = os.path.join(PROJ, "Tools", "blender", "build_cockpit.py")
MJSON = os.path.join(PROJ, "cockpit_real_measurements.json")
FBX = os.path.join(PROJ, "Kaynak_Varliklar", "Blender", "SM_A9_LM_Cockpit.fbx")
REP = os.path.splitext(FBX)[0] + "_rapor.json"
MESHD = "/Game/Meshes/Cockpit/LM_Blender"
MAT = "/Game/_Project/Art/Materials/Kokpit/"
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
L = []
def log(m): L.append(str(m)); unreal.log("[A9] " + str(m))
def step(name, fn):
    try:
        r = fn(); log("OK    " + name); return r
    except Exception:
        log("HATA  " + name + "\n" + traceback.format_exc())
def flush():
    with open(LOG, "w", encoding="utf-8") as f: f.write("\n".join(L) + "\n")
def find(label):
    for a in actors.get_all_level_actors():
        if a.get_actor_label() == label: return a
CRAFT = find("Aether9_Test"); CT = CRAFT.get_actor_transform()
S = {}

def clean():
    gone = []
    for a in actors.get_all_level_actors():
        if a.get_actor_label().startswith("K3D_LM_"): gone.append(a.get_actor_label()); actors.destroy_actor(a)
    if eal.does_directory_exist(MESHD): eal.delete_directory(MESHD)
    log("      silindi: %s ; %s klasörü temizlendi" % (gone, MESHD))
step("Önceki tahmini kabuk temizliği", clean)

def blender():
    if not os.path.exists(MJSON): raise RuntimeError("cockpit_real_measurements.json yok (önce a9_olcum_gercek.py, Play'de)")
    os.makedirs(os.path.dirname(FBX), exist_ok=True)
    for f in (FBX, REP):
        if os.path.exists(f): os.remove(f)
    r = subprocess.run([BLENDER, "--background", "--factory-startup", "--python", BUILD, "--", MJSON, FBX], capture_output=True, text=True, timeout=900)
    open(os.path.join(PROJ, "BlenderLog.txt"), "w", encoding="utf-8").write(r.stdout + "\n---stderr---\n" + r.stderr)
    if not os.path.exists(FBX): raise RuntimeError("Blender FBX üretmedi, kod %s (BlenderLog.txt)" % r.returncode)
    S["rep"] = rep = json.load(open(REP, encoding="utf-8"))
    log("      %d üçgen | %s | görünürlük son tur: %s" % (rep["ucgen"], rep["yuva_ucgen"], rep["gorunurluk"][-1]))
step("Blender (gerçek ölçüm)", blender)

def alu_doku():
    # painted_metal_shutter dokusu duvarlarda oluklu kepenk çizgisi veriyordu: düz plaka dokusuna geçilir, renk antrasit kalır
    mel = unreal.MaterialEditingLibrary; mi = eal.load_asset(MAT + "M_A9_PaintedAluminum")
    D = "/Game/_Project/Art/Cockpit/Dokular/LM/T_A9_LM_Celik_"
    for prm, suf in (("BaseTex", "BaseColor"), ("NormalTex", "Normal"), ("ARMTex", "ARM")):
        if eal.does_asset_exist(D + suf): mel.set_material_instance_texture_parameter_value(mi, prm, eal.load_asset(D + suf))
    mel.set_material_instance_scalar_parameter_value(mi, "Tiling", 22.0)
    mel.update_material_instance(mi); eal.save_loaded_asset(mi)
    log("      M_A9_PaintedAluminum: düz plaka dokusu (metal_plate), Tiling 22, antrasit boya korunur")
step("Alüminyum dokusu", alu_doku)

def imp():
    MI = {k: eal.load_asset(MAT + k) for k in ("M_A9_PaintedAluminum", "M_A9_DarkSteel_Bakelite", "M_A9_Cables_Fabrics")}
    t = unreal.AssetImportTask()
    for k, v in (("filename", FBX), ("destination_path", MESHD), ("automated", True), ("replace_existing", True), ("save", False)):
        t.set_editor_property(k, v)
    tools.import_asset_tasks([t])
    m = next((eal.load_asset(p) for p in eal.list_assets(MESHD, recursive=True, include_folder=False)
              if isinstance(eal.load_asset(p), unreal.StaticMesh)), None)
    if m is None: raise RuntimeError("FBX içe aktarılamadı")
    ns = m.get_editor_property("nanite_settings"); ns.set_editor_property("enabled", False)
    sms.set_nanite_settings(m, ns, apply_changes=True); sms.remove_collisions(m)
    names = []
    for i, sm in enumerate(m.get_editor_property("static_materials")):
        sn = str(sm.get_editor_property("material_slot_name")); mi_ = sm.get_editor_property("material_interface")
        key = next((k for k in MI if k in sn or (mi_ and k in mi_.get_name())), "M_A9_PaintedAluminum")
        m.set_material(i, MI[key]); names.append("%d:%s" % (i, key))
    eal.save_loaded_asset(m); S["m"] = m
    log("      %s: %d üçgen (LOD0), yuvalar %s" % (m.get_name(), m.get_num_triangles(0), names))
step("FBX içe aktarma + PBR", imp)

def place():
    m = S["m"]; b = m.get_bounding_box(); want = S["rep"]["sinir_ue_cm"]
    got = [[b.min.x, b.min.y, b.min.z], [b.max.x, b.max.y, b.max.z]]
    err = max(abs(got[i][j] - want[i][j]) for i in range(2) for j in range(3))
    log("      mesh sınırı %s / beklenen %s / en büyük sapma %.2f cm" % ([[round(v, 2) for v in r] for r in got], want, err))
    if err > 0.5: raise RuntimeError("eksen/ölçek uyuşmuyor (sapma %.2f cm) — yerleştirilmedi" % err)
    a = actors.spawn_actor_from_object(m, CT.translation, CRAFT.get_actor_rotation())
    a.set_actor_label("K3D_LM_Kokpit"); a.set_actor_scale3d(unreal.Vector(1, 1, 1))
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    c.set_editor_property("cast_shadow", True)
    lc = unreal.LightingChannels(); lc.set_editor_property("channel0", True); lc.set_editor_property("channel1", True); lc.set_editor_property("channel2", True)   # kanal 2: yalnız kabuğa düşen yan dolgu
    c.set_editor_property("lighting_channels", lc)
    a.attach_to_actor(CRAFT, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
    rel = a.get_actor_transform().make_relative(CT)
    log("      K3D_LM_Kokpit araç yerelinde konum (%.3f, %.3f, %.3f), dönüş %s" % (rel.translation.x, rel.translation.y, rel.translation.z, rel.rotation.rotator()))
step("Araç köküne birebir yerleştir", place)

def lighting():
    d = find("Kokpit_Dolgu"); p = find("Kokpit_Isik_Pencere"); y = find("Ay_Yansima")
    log("      C: Kokpit_Dolgu %s lux, pencere %s cd, Ay_Yansima %s lux" % (
        d.light_component.get_editor_property("intensity") if d else "?",
        p.get_component_by_class(unreal.LocalLightComponent).get_editor_property("intensity") if p else "?",
        y.light_component.get_editor_property("intensity") if y else "?"))
step("C aydınlatması", lighting)

def save():
    log("      seviye kaydı: %s" % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
    eal.save_directory(MESHD, only_if_is_dirty=True, recursive=True)
step("Kaydet", save)
log("BITTI"); flush()
