# Aether-9 adım 8: DSKY'yi ÖLÇEK kat büyütür (gövde, ekran, yazı, 19 tuş, kaide orantılı) ve hızlı odak kurar.
#  - Ölçek merkezi: gövdenin pilota yakın alt kenarı (konsol yüzeyinde kalır, büyüme geriye doğru).
#  - K3D_DSKY_Govde "QuickFocus" etiketi alır (AAstronautPawn bunu hedefler).
#  - IA_QuickFocus: IMC_Cockpit_Base'de RB (Gamepad_RightShoulder), sağ fare tuşu ve F. Basılı tut.
# Editörde, Play kapalıyken. Çıktı: Adim8Log.txt
import os, sys, traceback, unreal

OLCEK = float(sys.argv[1]) if len(sys.argv) > 1 else 1.28
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Adim8Log.txt")
INPUT_DIR = "/Game/_Project/Input"
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lines = []
def log(m):
    lines.append(str(m)); unreal.log("[A9] " + str(m))
def step(name, fn):
    try:
        r = fn(); log("OK    " + name); return r
    except Exception:
        log("HATA  " + name + "\n" + traceback.format_exc())
def find(label):
    for a in actors.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
def V(x, y, z): return unreal.Vector(x, y, z)

def scale():
    body = find("K3D_DSKY_Govde")
    tags = list(body.get_editor_property("tags"))
    if "A9_Olcekli" in [str(t) for t in tags]:
        log("      DSKY zaten ölçekli, atlandı"); return
    group = [a for a in actors.get_all_level_actors()
             if a.get_actor_label().startswith("K3D_DSKY") or a.get_actor_label().startswith("DSKY_")]
    bb = body.static_mesh_component.static_mesh.get_bounding_box()
    bt = body.get_actor_transform()
    pivot = bt.transform_location(V(bb.min.x, (bb.min.y + bb.max.y) / 2, bb.min.z))   # tuş tarafı alt kenar
    plan = []
    for a in group:
        p = a.get_actor_location(); s = a.get_actor_scale3d()
        np_ = V(pivot.x + (p.x - pivot.x) * OLCEK, pivot.y + (p.y - pivot.y) * OLCEK, pivot.z + (p.z - pivot.z) * OLCEK)
        plan.append((a, np_, V(s.x * OLCEK, s.y * OLCEK, s.z * OLCEK)))
    for a, np_, ns in plan:
        a.set_actor_location(np_, False, True)
        a.set_actor_scale3d(ns)
    tags += [unreal.Name("A9_Olcekli"), unreal.Name("QuickFocus")]
    body.set_editor_property("tags", tags)
    log("      %d aktör %.2f kat büyütüldü; gövde 'QuickFocus' etiketli" % (len(plan), OLCEK))
step("DSKY ölçeklendi", scale)

def key(name):
    k = unreal.Key(); k.import_text(name); return k

def input_setup():
    full = INPUT_DIR + "/IA_QuickFocus"
    ia = eal.load_asset(full) if eal.does_asset_exist(full) else tools.create_asset(
        "IA_QuickFocus", INPUT_DIR, unreal.InputAction, unreal.InputAction_Factory())
    ia.set_editor_property("value_type", unreal.InputActionValueType.BOOLEAN)
    eal.save_loaded_asset(ia)
    imc = eal.load_asset(INPUT_DIR + "/IMC_Cockpit_Base")
    have = set()
    try:
        cont = imc.get_editor_property("default_key_mappings")
        for m in cont.get_editor_property("mappings"):
            if m.get_editor_property("action") == ia:
                have.add(m.get_editor_property("key").export_text())
    except Exception:
        pass
    added = []
    for kn in ("Gamepad_RightShoulder", "RightMouseButton", "F"):
        if kn not in have:
            imc.map_key(ia, key(kn)); added.append(kn)
    eal.save_loaded_asset(imc)
    bp = eal.load_asset("/Game/_Project/Blueprints/BP_AstronautPawn")
    cdo = unreal.get_default_object(bp.generated_class())
    cdo.set_editor_property("quick_focus_action", ia)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp)
    log("      IA_QuickFocus -> IMC_Cockpit_Base (+%s), BP_AstronautPawn.QuickFocusAction atandı" % (", ".join(added) or "zaten eşli"))
step("Hızlı odak girdisi (RB / sağ tık / F)", input_setup)

def save():
    log("      seviye kaydı: %s" % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
step("Kaydet", save)
log("BITTI")
with open(LOG, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
