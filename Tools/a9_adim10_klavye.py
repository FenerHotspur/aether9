# Aether-9 adım 10: klavye + fare eşlemeleri. Üç bağlam kumanda eşlemeleri AYNEN korunarak yeniden kurulur.
# Çıktı: Adim10Log.txt
import os, traceback, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Adim10Log.txt")
INPUT_DIR = "/Game/_Project/Input"
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
_lines = []
def log(m):
    _lines.append(str(m)); unreal.log("[A9] " + str(m))
def get_or_create(name, path, cls, factory):
    full = path + "/" + name
    return eal.load_asset(full) if eal.does_asset_exist(full) else tools.create_asset(name, path, cls, factory)
def make_factory(*names):
    for n in names:
        c = getattr(unreal, n, None)
        if c:
            return c()
ia = {}
for n in ("IA_Look", "IA_Interact", "IA_HoldPanel", "IA_TogglePanelLock", "IA_RecenterHead", "IA_CycleExternalCamera",
          "IA_CockpitView", "IA_DialAdjust", "IA_FocusZoom", "IA_Attitude", "IA_Yaw", "IA_ThrottleIncrease",
          "IA_ThrottleDecrease", "IA_QuickFocus"):
    ia[n] = eal.load_asset(INPUT_DIR + "/" + n)

def key(name):
    k = unreal.Key()
    k.import_text(name)
    return k

def mod_deadzone(outer, lower, upper=1.0, radial=False):
    m = unreal.new_object(unreal.InputModifierDeadZone, outer=outer)
    m.set_editor_property("lower_threshold", lower)
    m.set_editor_property("upper_threshold", upper)
    m.set_editor_property("type", unreal.DeadZoneType.RADIAL if radial else unreal.DeadZoneType.AXIAL)
    return m

def mod_negate(outer):
    return unreal.new_object(unreal.InputModifierNegate, outer=outer)

def mod_expo(outer, x, y, z):
    m = unreal.new_object(unreal.InputModifierResponseCurveExponential, outer=outer)
    m.set_editor_property("curve_exponent", unreal.Vector(x, y, z))
    return m

def trig_pressed(outer):
    return unreal.new_object(unreal.InputTriggerPressed, outer=outer)

def trig_down(outer, threshold):
    t = unreal.new_object(unreal.InputTriggerDown, outer=outer)
    t.set_editor_property("actuation_threshold", threshold)
    return t

def build_context(name, rows):
    """rows: (action adı, tuş adı, modifiers üreten fn, triggers üreten fn)"""
    imc = get_or_create(name, INPUT_DIR, unreal.InputMappingContext, make_factory("InputMappingContext_Factory"))
    imc.unmap_all()
    for action, key_name, _mods, _trigs in rows:
        imc.map_key(ia[action], key(key_name))

    # Modifier ve trigger'lar eşleme yapılarının içindedir; diziyi alıp geri yazarız.
    prop = None
    mappings = None
    for cand in ("default_key_mappings", "mappings"):
        try:
            mappings = imc.get_editor_property(cand)
            prop = cand
            break
        except Exception:
            continue
    if prop is None:
        log("UYARI %s: eşleme dizisi özelliği bulunamadı; modifier/trigger yazılamadı. dir=%s" % (name, [d for d in dir(imc) if "map" in d.lower()]))
    else:
        container = None
        if prop == "default_key_mappings":
            container = mappings
            mappings = container.get_editor_property("mappings")
        new_list = []
        for i, m in enumerate(mappings):
            _a, _k, mods_fn, trigs_fn = rows[i]
            if mods_fn:
                m.set_editor_property("modifiers", mods_fn(imc))
            if trigs_fn:
                m.set_editor_property("triggers", trigs_fn(imc))
            new_list.append(m)
        if container is not None:
            container.set_editor_property("mappings", new_list)
            imc.set_editor_property("default_key_mappings", container)
        else:
            imc.set_editor_property("mappings", new_list)
        log("      %s: %d eşleme, özellik=%s" % (name, len(new_list), prop))
        try:
            chk = imc.get_editor_property(prop)
            if prop == "default_key_mappings":
                chk = chk.get_editor_property("mappings")
            for m in chk:
                log("        %s <- %s  mod=%d trig=%d" % (m.get_editor_property("action").get_name(), m.get_editor_property("key").export_text(),
                    len(m.get_editor_property("modifiers")), len(m.get_editor_property("triggers"))))
        except Exception:
            log("UYARI doğrulama okunamadı: " + traceback.format_exc())
    eal.save_loaded_asset(imc)
    return imc


def mod_swizzle(outer):
    m = unreal.new_object(unreal.InputModifierSwizzleAxis, outer=outer)
    m.set_editor_property("order", unreal.InputAxisSwizzle.YXZ)
    return m

def mod_scale(outer, s):
    m = unreal.new_object(unreal.InputModifierScalar, outer=outer)
    m.set_editor_property("scalar", unreal.Vector(s, s, s))
    return m

try:
    build_context("IMC_Cockpit_Base", [
        # --- kumanda (değişmedi) ---
        ("IA_Look", "Gamepad_Right2D", lambda o: [mod_deadzone(o, 0.2, 0.95, radial=True), mod_expo(o, 2, 2, 1)], None),
        ("IA_Interact", "Gamepad_FaceButton_Bottom", None, None),
        ("IA_HoldPanel", "Gamepad_LeftShoulder", None, None),
        ("IA_TogglePanelLock", "Gamepad_FaceButton_Top", None, lambda o: [trig_pressed(o)]),
        ("IA_RecenterHead", "Gamepad_RightThumbstick", None, lambda o: [trig_pressed(o)]),
        ("IA_CycleExternalCamera", "Gamepad_DPad_Up", None, lambda o: [trig_pressed(o)]),
        ("IA_CockpitView", "Gamepad_DPad_Down", None, lambda o: [trig_pressed(o)]),
        ("IA_QuickFocus", "Gamepad_RightShoulder", None, None),
        # --- klavye + fare ---
        ("IA_Look", "Mouse2D", lambda o: [mod_scale(o, 0.08)], None),
        ("IA_HoldPanel", "SpaceBar", None, None),
        ("IA_TogglePanelLock", "Tab", None, lambda o: [trig_pressed(o)]),
        ("IA_RecenterHead", "C", None, lambda o: [trig_pressed(o)]),
        ("IA_CycleExternalCamera", "V", None, lambda o: [trig_pressed(o)]),
        ("IA_CockpitView", "B", None, lambda o: [trig_pressed(o)]),
        ("IA_QuickFocus", "RightMouseButton", None, None),
        ("IA_QuickFocus", "F", None, None),
    ])
    build_context("IMC_Cockpit_Flight", [
        ("IA_Attitude", "Gamepad_Left2D", lambda o: [mod_deadzone(o, 0.15, 1.0, radial=True)], None),
        ("IA_Yaw", "Gamepad_FaceButton_Right", None, None),
        ("IA_Yaw", "Gamepad_FaceButton_Left", lambda o: [mod_negate(o)], None),
        ("IA_ThrottleIncrease", "Gamepad_RightTriggerAxis", lambda o: [mod_deadzone(o, 0.05)], None),
        ("IA_ThrottleDecrease", "Gamepad_LeftTriggerAxis", lambda o: [mod_deadzone(o, 0.05)], None),
        # klavye: D/A roll, W/S pitch, E/Q yaw, Shift/Ctrl gaz
        ("IA_Attitude", "D", None, None),
        ("IA_Attitude", "A", lambda o: [mod_negate(o)], None),
        ("IA_Attitude", "W", lambda o: [mod_swizzle(o)], None),
        ("IA_Attitude", "S", lambda o: [mod_swizzle(o), mod_negate(o)], None),
        ("IA_Yaw", "E", None, None),
        ("IA_Yaw", "Q", lambda o: [mod_negate(o)], None),
        ("IA_ThrottleIncrease", "LeftShift", None, None),
        ("IA_ThrottleDecrease", "LeftControl", None, None),
    ])
    build_context("IMC_Cockpit_Panel", [
        ("IA_Interact", "Gamepad_RightTriggerAxis", None, lambda o: [trig_down(o, 0.5)]),
        ("IA_FocusZoom", "Gamepad_LeftTriggerAxis", None, lambda o: [trig_down(o, 0.3)]),
        ("IA_DialAdjust", "Gamepad_DPad_Right", None, None),
        ("IA_DialAdjust", "Gamepad_DPad_Left", lambda o: [mod_negate(o)], None),
        ("IA_DialAdjust", "Gamepad_LeftX", lambda o: [mod_deadzone(o, 0.3)], None),
        # klavye + fare
        ("IA_Interact", "LeftMouseButton", None, None),
        ("IA_FocusZoom", "Z", None, None),
        ("IA_DialAdjust", "MouseWheelAxis", None, None),
        ("IA_DialAdjust", "Right", None, None),
        ("IA_DialAdjust", "Left", lambda o: [mod_negate(o)], None),
    ])
    log("BITTI")
except Exception:
    log("HATA\n" + traceback.format_exc())
with open(LOG, "w", encoding="utf-8") as f:
    f.write("\n".join(_lines) + "\n")
