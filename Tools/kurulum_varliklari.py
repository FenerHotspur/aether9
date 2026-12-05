# Aether-9 — editör varlıklarını kodla kurar (Part 1 ve Part 3'ün elle yapılan adımları).
# Çalıştırma: Kur.bat (UnrealEditor-Cmd -run=pythonscript). Tekrar çalıştırmak güvenlidir.
# Kurulanlar: 13 Input Action, 3 Input Mapping Context, MPC_Cockpit, BP_AstronautPawn,
#             BP_Aether9_LunarModule, GM_Aether9.
import os, traceback
import unreal

LOG_PATH = os.path.join(unreal.Paths.project_dir(), "KurulumLog.txt")
_lines = []

def log(msg):
    _lines.append(str(msg))
    unreal.log("[A9] " + str(msg))

def flush():
    with open(LOG_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(_lines) + "\n")

def step(name, fn):
    try:
        r = fn()
        log("OK    " + name)
        return r
    except Exception:
        log("HATA  " + name + "\n" + traceback.format_exc())
        return None

tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary

INPUT_DIR = "/Game/_Project/Input"
BP_DIR = "/Game/_Project/Blueprints"
MAT_DIR = "/Game/_Project/Art/Materials"

def get_or_create(name, path, cls, factory):
    full = path + "/" + name
    if eal.does_asset_exist(full):
        return eal.load_asset(full)
    return tools.create_asset(name, path, cls, factory)

def make_factory(*names):
    for n in names:
        c = getattr(unreal, n, None)
        if c:
            return c()
    return None

# ------------------------------------------------------------------ Input Actions
VT = unreal.InputActionValueType
ACTIONS = {
    "IA_Look": VT.AXIS2D,
    "IA_Interact": VT.BOOLEAN,
    "IA_HoldPanel": VT.BOOLEAN,
    "IA_TogglePanelLock": VT.BOOLEAN,
    "IA_RecenterHead": VT.BOOLEAN,
    "IA_CycleExternalCamera": VT.BOOLEAN,
    "IA_CockpitView": VT.BOOLEAN,
    "IA_DialAdjust": VT.AXIS1D,
    "IA_FocusZoom": VT.BOOLEAN,
    "IA_Attitude": VT.AXIS2D,
    "IA_Yaw": VT.AXIS1D,
    "IA_ThrottleIncrease": VT.AXIS1D,
    "IA_ThrottleDecrease": VT.AXIS1D,
}
ia = {}

def create_actions():
    for name, vt in ACTIONS.items():
        a = get_or_create(name, INPUT_DIR, unreal.InputAction, make_factory("InputAction_Factory"))
        a.set_editor_property("value_type", vt)
        ia[name] = a
        eal.save_loaded_asset(a)

step("Input Action'lar (13)", create_actions)

# ------------------------------------------------------------------ Mapping Contexts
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

imc = {}

def create_contexts():
    imc["Base"] = build_context("IMC_Cockpit_Base", [
        ("IA_Look", "Gamepad_Right2D", lambda o: [mod_deadzone(o, 0.2, 0.95, radial=True), mod_expo(o, 2, 2, 1)], None),
        ("IA_Interact", "Gamepad_FaceButton_Bottom", None, None),
        ("IA_HoldPanel", "Gamepad_LeftShoulder", None, None),
        ("IA_TogglePanelLock", "Gamepad_FaceButton_Top", None, lambda o: [trig_pressed(o)]),
        ("IA_RecenterHead", "Gamepad_RightThumbstick", None, lambda o: [trig_pressed(o)]),
        ("IA_CycleExternalCamera", "Gamepad_DPad_Up", None, lambda o: [trig_pressed(o)]),
        ("IA_CockpitView", "Gamepad_DPad_Down", None, lambda o: [trig_pressed(o)]),
    ])
    imc["Flight"] = build_context("IMC_Cockpit_Flight", [
        ("IA_Attitude", "Gamepad_Left2D", lambda o: [mod_deadzone(o, 0.15, 1.0, radial=True)], None),
        ("IA_Yaw", "Gamepad_FaceButton_Right", None, None),
        ("IA_Yaw", "Gamepad_FaceButton_Left", lambda o: [mod_negate(o)], None),
        ("IA_ThrottleIncrease", "Gamepad_RightTriggerAxis", lambda o: [mod_deadzone(o, 0.05)], None),
        ("IA_ThrottleDecrease", "Gamepad_LeftTriggerAxis", lambda o: [mod_deadzone(o, 0.05)], None),
    ])
    imc["Panel"] = build_context("IMC_Cockpit_Panel", [
        ("IA_Interact", "Gamepad_RightTriggerAxis", None, lambda o: [trig_down(o, 0.5)]),
        ("IA_FocusZoom", "Gamepad_LeftTriggerAxis", None, lambda o: [trig_down(o, 0.3)]),
        ("IA_DialAdjust", "Gamepad_DPad_Right", None, None),
        ("IA_DialAdjust", "Gamepad_DPad_Left", lambda o: [mod_negate(o)], None),
        ("IA_DialAdjust", "Gamepad_LeftX", lambda o: [mod_deadzone(o, 0.3)], None),
    ])

step("Input Mapping Context'ler (3)", create_contexts)

# ------------------------------------------------------------------ MPC_Cockpit
mpc_holder = {}

def create_mpc():
    mpc = get_or_create("MPC_Cockpit", MAT_DIR, unreal.MaterialParameterCollection,
                        make_factory("MaterialParameterCollectionFactoryNew"))
    params = []
    for pname in ("BusAPower", "BusAGlow", "Backlight", "EmergencyLights", "BakedLamps"):
        p = unreal.CollectionScalarParameter()
        p.set_editor_property("parameter_name", pname)
        p.set_editor_property("default_value", 0.0)
        params.append(p)
    mpc.set_editor_property("scalar_parameters", params)
    eal.save_loaded_asset(mpc)
    mpc_holder["mpc"] = mpc

step("MPC_Cockpit (5 skaler)", create_mpc)

# ------------------------------------------------------------------ Blueprint'ler
def make_bp(name, parent_class):
    full = BP_DIR + "/" + name
    if eal.does_asset_exist(full):
        return eal.load_asset(full)
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", parent_class)
    return tools.create_asset(name, BP_DIR, unreal.Blueprint, f)

def cdo_of(bp):
    return unreal.get_default_object(bp.generated_class())

def finish_bp(bp):
    try:
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    except Exception:
        log("UYARI derleme çağrısı başarısız: " + traceback.format_exc())
    eal.save_loaded_asset(bp)

bps = {}

def create_pawn():
    cls = unreal.load_class(None, "/Script/Aether9.AstronautPawn")
    bp = make_bp("BP_AstronautPawn", cls)
    cdo = cdo_of(bp)
    pairs = {
        "base_mapping_context": imc.get("Base"),
        "flight_mapping_context": imc.get("Flight"),
        "panel_mapping_context": imc.get("Panel"),
        "look_action": ia.get("IA_Look"),
        "interact_action": ia.get("IA_Interact"),
        "hold_panel_action": ia.get("IA_HoldPanel"),
        "toggle_panel_lock_action": ia.get("IA_TogglePanelLock"),
        "recenter_head_action": ia.get("IA_RecenterHead"),
        "cycle_external_camera_action": ia.get("IA_CycleExternalCamera"),
        "cockpit_view_action": ia.get("IA_CockpitView"),
        "dial_adjust_action": ia.get("IA_DialAdjust"),
        "focus_zoom_action": ia.get("IA_FocusZoom"),
        "attitude_action": ia.get("IA_Attitude"),
        "yaw_action": ia.get("IA_Yaw"),
        "throttle_increase_action": ia.get("IA_ThrottleIncrease"),
        "throttle_decrease_action": ia.get("IA_ThrottleDecrease"),
    }
    for prop, value in pairs.items():
        try:
            cdo.set_editor_property(prop, value)
        except Exception as e:
            log("UYARI BP_AstronautPawn.%s atanamadı: %s" % (prop, e))
    finish_bp(bp)
    bps["pawn"] = bp

step("BP_AstronautPawn", create_pawn)

def create_craft():
    cls = unreal.load_class(None, "/Script/Aether9.SpacecraftActor")
    bp = make_bp("BP_Aether9_LunarModule", cls)
    cdo = cdo_of(bp)
    mpc = mpc_holder.get("mpc")
    # Bileşenlerdeki MPC referansları (özellik adları sürüme göre değişebilir; her biri ayrı denenir)
    for comp_cls_path, prop in (("/Script/Aether9.ShipSystemsComponent", "cockpit_parameter_collection"),
                                ("/Script/Aether9.CockpitLightDriverComponent", "cockpit_parameter_collection")):
        try:
            comp_cls = unreal.load_class(None, comp_cls_path)
            comps = cdo.get_components_by_class(comp_cls)
            if not comps:
                log("UYARI %s bileşeni CDO'da bulunamadı" % comp_cls_path)
            for c in comps:
                c.set_editor_property(prop, mpc)
                log("      %s.%s = MPC_Cockpit" % (c.get_name(), prop))
        except Exception as e:
            log("UYARI %s.%s atanamadı: %s" % (comp_cls_path, prop, e))
    finish_bp(bp)
    bps["craft"] = bp

step("BP_Aether9_LunarModule", create_craft)

def create_gamemode():
    bp = make_bp("GM_Aether9", unreal.GameModeBase)
    cdo = cdo_of(bp)
    if bps.get("pawn"):
        cdo.set_editor_property("default_pawn_class", bps["pawn"].generated_class())
    finish_bp(bp)
    bps["gm"] = bp

step("GM_Aether9", create_gamemode)

step("Klasörü kaydet", lambda: eal.save_directory("/Game/_Project", only_if_is_dirty=False, recursive=True))

log("VARLIKLAR: " + ", ".join(sorted(str(a) for a in eal.list_assets("/Game/_Project", recursive=True))))
log("BITTI")
flush()
