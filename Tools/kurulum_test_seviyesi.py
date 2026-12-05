# Aether-9 — ilk test seviyesini kurar: /Game/_Project/Maps/L_Test
# Düz zemin, güneş, gökyüzü, referans sütunları, yer tutucu gövdeli araç ve hepsi AÇIK
# konumda dokuz şalter (baralar, motor, dört RCS grubu, radar, O2). Tekrar çalıştırmak
# seviyeyi baştan kurar.
import os, traceback
import unreal

LOG_PATH = os.path.join(unreal.Paths.project_dir(), "SeviyeLog.txt")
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

eal = unreal.EditorAssetLibrary
MAP = "/Game/_Project/Maps/L_Test"
CUBE = "/Engine/BasicShapes/Cube.Cube"
BP_CRAFT = "/Game/_Project/Blueprints/BP_Aether9_LunarModule"
GM = "/Game/_Project/Blueprints/GM_Aether9"

state = {}

def rot_pyr(pitch, yaw, roll):
    # unreal.Rotator(...) konumsal argümanları (roll, pitch, yaw) sırasıyla alır; karışmasın diye adla ver.
    return unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw)

def spawn(cls, loc, rot=(0, 0, 0)):
    """rot = (pitch, yaw, roll)"""
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    return sub.spawn_actor_from_class(cls, unreal.Vector(*loc), rot_pyr(*rot))

def spawn_obj(obj, loc, rot=(0, 0, 0)):
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    return sub.spawn_actor_from_object(obj, unreal.Vector(*loc), rot_pyr(*rot))

# ---------------------------------------------------------------- araç: yer tutucu gövde
def hull_placeholder():
    bp = eal.load_asset(BP_CRAFT)
    cdo = unreal.get_default_object(bp.generated_class())
    hull = cdo.get_editor_property("hull_mesh")
    hull.set_editor_property("static_mesh", unreal.load_asset(CUBE))
    hull.set_editor_property("hidden_in_game", True)  # yer tutucu kutu pilotun görüşünü kapatmasın
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp)
    state["craft_bp"] = bp

step("Araç Blueprint'ine yer tutucu gövde (1 m küp)", hull_placeholder)

# ---------------------------------------------------------------- seviye
def new_level():
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if eal.does_asset_exist(MAP):
        les.load_level(MAP)
        sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        for a in sub.get_all_level_actors():
            try:
                sub.destroy_actor(a)
            except Exception:
                pass
    else:
        ok = les.new_level(MAP)
        log("      new_level -> %s" % ok)
    state["les"] = les

step("Seviye: " + MAP, new_level)

def cube_actor(label, loc, scale):
    a = spawn(unreal.StaticMeshActor, loc)
    a.set_actor_label(label)
    comp = a.static_mesh_component
    comp.set_static_mesh(unreal.load_asset(CUBE))
    a.set_actor_scale3d(unreal.Vector(*scale))
    return a

def build_world():
    cube_actor("Zemin", (0, 0, -50), (400, 400, 1))
    # Hareketi okumak için referans sütunları (20 m ve 60 m halkaları)
    import math
    n = 0
    for radius, height in ((2000, 4), (6000, 12)):
        for i in range(8):
            ang = math.radians(i * 45.0)
            x, y = radius * math.cos(ang), radius * math.sin(ang)
            cube_actor("Sutun_%02d" % n, (x, y, height * 50.0), (1, 1, height))
            n += 1

    sun = spawn(unreal.DirectionalLight, (0, 0, 1000), (-28, 200, 0))
    sun.set_actor_label("Gunes")
    lc = sun.light_component
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    # Proje fiziksel ışık birimleri kullanıyor (Extend Default Luminance Range açık):
    # gündüz güneşi ~75 000 lux. Küçük değerlerde sahne simsiyah görünür.
    lc.set_editor_property("intensity", 75000.0)
    try:
        lc.set_editor_property("atmosphere_sun_light", True)
    except Exception:
        pass

    spawn(unreal.SkyAtmosphere, (0, 0, 0)).set_actor_label("Gokyuzu")
    sky = spawn(unreal.SkyLight, (0, 0, 500))
    sky.set_actor_label("GokIsigi")
    sc = sky.light_component
    sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    try:
        sc.set_editor_property("real_time_capture", True)
    except Exception:
        log("UYARI SkyLight real_time_capture ayarlanamadı")

    # Pozlama: sınırsız hacim, otomatik pozlama gündüz aralığına sabitlenir.
    try:
        ppv = spawn(unreal.PostProcessVolume, (0, 0, 0))
        ppv.set_actor_label("Pozlama")
        ppv.set_editor_property("unbound", True)
        st = ppv.get_editor_property("settings")
        for k, v in (("override_auto_exposure_min_brightness", True), ("auto_exposure_min_brightness", 9.0),
                     ("override_auto_exposure_max_brightness", True), ("auto_exposure_max_brightness", 14.0)):
            st.set_editor_property(k, v)
        ppv.set_editor_property("settings", st)
        log("      pozlama hacmi: EV100 9-14")
    except Exception:
        log("UYARI pozlama hacmi kurulamadı: " + traceback.format_exc())

    spawn(unreal.PlayerStart, (0, 0, 250)).set_actor_label("Baslangic")

step("Zemin, sütunlar, ışık, başlangıç noktası", build_world)

# ---------------------------------------------------------------- araç ve şalterler
SWITCHES = ["MainBusA", "MainBusB", "DescentEngineArm", "RCSQuad1", "RCSQuad2", "RCSQuad3", "RCSQuad4", "LandingRadar", "CabinO2Recirc"]
CRAFT_Z = 55.0   # gövde küpünün altı zemine değsin
MAT_DIR = "/Game/_Project/Art/Materials/Greybox"
tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
mats = {}

def solid_mi(name, rgb):
    full = MAT_DIR + "/" + name
    if eal.does_asset_exist(full):
        mi = eal.load_asset(full)
    else:
        mi = tools.create_asset(name, MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mi.set_editor_property("parent", unreal.load_asset("/Engine/BasicShapes/BasicShapeMaterial"))
    mel.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(r=rgb[0], g=rgb[1], b=rgb[2], a=1.0))
    eal.save_loaded_asset(mi)
    return mi

def emissive_master():
    full = MAT_DIR + "/M_A9_Emissive"
    if eal.does_asset_exist(full):
        return eal.load_asset(full)
    m = tools.create_asset("M_A9_Emissive", MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
    col = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -600, 0)
    col.set_editor_property("parameter_name", "Color")
    strength = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -600, 200)
    strength.set_editor_property("parameter_name", "Strength")
    strength.set_editor_property("default_value", 20.0)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 100)
    mel.connect_material_expressions(col, "", mul, "A")
    mel.connect_material_expressions(strength, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    black = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, -150)
    black.set_editor_property("constant", unreal.LinearColor(r=0.01, g=0.01, b=0.01, a=1.0))
    mel.connect_material_property(black, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    return m

def emissive_mi(name, rgb, strength):
    full = MAT_DIR + "/" + name
    if eal.does_asset_exist(full):
        mi = eal.load_asset(full)
    else:
        mi = tools.create_asset(name, MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mi.set_editor_property("parent", emissive_master())
    mel.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(r=rgb[0], g=rgb[1], b=rgb[2], a=1.0))
    mel.set_material_instance_scalar_parameter_value(mi, "Strength", strength)
    eal.save_loaded_asset(mi)
    return mi

def make_materials():
    mats["panel"] = solid_mi("MI_Panel_Grey", (0.20, 0.21, 0.20))
    mats["wall"] = solid_mi("MI_Wall_White", (0.55, 0.56, 0.55))
    mats["dark"] = solid_mi("MI_Dark", (0.035, 0.035, 0.04))
    mats["seat"] = solid_mi("MI_Seat_Olive", (0.12, 0.13, 0.08))
    mats["crt"] = emissive_mi("MI_CRT_Green", (0.18, 1.0, 0.25), 900.0)
    mats["amber"] = emissive_mi("MI_Lamp_Amber", (1.0, 0.55, 0.1), 1200.0)
    mats["red"] = emissive_mi("MI_Lamp_Red", (1.0, 0.05, 0.03), 1500.0)

step("Greybox materyalleri", make_materials)

def piece(label, rel, size_cm, mat, rot=(0, 0, 0)):
    """rel: araç merkezine göre cm; size_cm: kutu boyutu (x, y, z)"""
    loc = (rel[0], rel[1], rel[2] + CRAFT_Z)
    a = spawn(unreal.StaticMeshActor, loc, rot)
    a.set_actor_label("Kokpit_" + label)
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_static_mesh(unreal.load_asset(CUBE))
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    if mat is not None:
        c.set_material(0, mat)
    a.set_actor_scale3d(unreal.Vector(size_cm[0] / 100.0, size_cm[1] / 100.0, size_cm[2] / 100.0))
    a.attach_to_actor(state["craft"], "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD,
                      unreal.AttachmentRule.KEEP_WORLD, False)
    return a

def cockpit_light(label, rel, cls, intensity, rgb, radius, tags, rot=(0, 0, 0)):
    loc = (rel[0], rel[1], rel[2] + CRAFT_Z)
    a = spawn(cls, loc, rot)
    a.set_actor_label("Kokpit_" + label)
    lc = a.get_component_by_class(unreal.LocalLightComponent)
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    lc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    lc.set_editor_property("intensity", intensity)
    lc.set_editor_property("light_color", unreal.Color(r=int(rgb[0] * 255), g=int(rgb[1] * 255), b=int(rgb[2] * 255), a=255))
    lc.set_editor_property("attenuation_radius", radius)
    lc.set_editor_property("cast_shadows", False)
    lc.set_editor_property("component_tags", [unreal.Name(t) for t in tags])
    a.attach_to_actor(state["craft"], "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD,
                      unreal.AttachmentRule.KEEP_WORLD, False)
    return a

def place_craft():
    craft = spawn(state["craft_bp"].generated_class(), (0, 0, CRAFT_Z))
    if craft is None:
        craft = spawn_obj(state["craft_bp"], (0, 0, CRAFT_Z))
    craft.set_actor_label("Aether9_Test")
    state["craft"] = craft

    P, W, D, S = mats["panel"], mats["wall"], mats["dark"], mats["seat"]
    # Kabin kabuğu: pilot (0,0,0) noktasında oturuyor, +X'e bakıyor; göz ~81 cm yukarıda.
    piece("Zemin",      (35, 0, -12),   (260, 230, 5), D)
    piece("Tavan",      (35, 0, 185),   (260, 230, 5), W)
    piece("ArkaDuvar",  (-95, 0, 85),   (5, 230, 195), W)
    piece("SolDuvar",   (35, -115, 85), (260, 5, 195), W)
    piece("SagDuvar",   (35, 115, 85),  (260, 5, 195), W)
    # Ön duvar: pencere göz hizasında (göz z=81). Açıklık y -50..50, z 60..135
    piece("OnAlt",      (165, 0, 24),   (5, 230, 72), W)
    piece("OnUst",      (165, 0, 161),  (5, 230, 52), W)
    piece("OnSol",      (165, -82.5, 97.5), (5, 65, 75), W)
    piece("OnSag",      (165, 82.5, 97.5),  (5, 65, 75), W)
    piece("PencereCerceve", (162, 0, 60), (8, 110, 4), D)
    # Ana gösterge paneli: üst kenarı göz hizasının altında, pilota doğru 40° eğik
    piece("AnaPanel",   (80, 0, 38),    (8, 190, 62), P, rot=(-40, 0, 0))
    piece("SalterRafi", (55, 0, 4),     (35, 190, 4), P)
    piece("SolKonsol",  (35, -95, 30),  (110, 40, 60), P)
    piece("SagKonsol",  (35, 95, 30),   (110, 40, 60), P)
    piece("TavanPaneli",(35, 0, 172),   (110, 120, 12), P)
    # Koltuk
    piece("KoltukOturak",(-5, 0, -2),   (55, 55, 12), S)
    piece("KoltukSirt", (-38, 0, 45),   (12, 55, 95), S, rot=(10, 0, 0))
    # Ekranlar ve lambalar: panel yüzeyinin 1 cm önünde (yüzey: x = 80 + dz*sin40 - 4*cos40)
    import math
    s40, c40 = math.sin(math.radians(40)), math.cos(math.radians(40))
    def on_panel(z):
        return 80.0 + (z - 38.0) * s40 - 4.0 * c40 - 1.0 * c40
    piece("CRT_Sol",    (on_panel(42), -45, 42), (2, 36, 28), mats["crt"], rot=(-40, 0, 0))
    piece("CRT_Sag",    (on_panel(42), 45, 42),  (2, 36, 28), mats["crt"], rot=(-40, 0, 0))
    piece("UyariMatrisi",(on_panel(58), 0, 58),  (2, 32, 14), mats["amber"], rot=(-40, 0, 0))
    piece("AnaAlarm",   (on_panel(24), 0, 24),   (2, 9, 6), mats["red"], rot=(-40, 0, 0))
    # Kabin ışıkları (gölgesiz; Light.Essential = PC'de açık kalanlar)
    cockpit_light("Isik_CRT", (70, 0, 75), unreal.PointLight, 40.0, (0.25, 1.0, 0.35), 160.0, ["Light.BusA", "Light.Essential"])
    cockpit_light("Isik_Panel", (40, 0, 150), unreal.PointLight, 25.0, (1.0, 0.55, 0.15), 220.0, ["Light.Backlight", "Light.Essential"])
    cockpit_light("Isik_Acil", (20, 0, -5), unreal.PointLight, 30.0, (1.0, 0.05, 0.03), 200.0, ["Light.Emergency", "Light.Essential"])

    # Şalterler: rafın üstünde, hepsi AÇIK
    sw_cls = unreal.load_class(None, "/Script/Aether9.BaseCockpitSwitch")
    cube = unreal.load_asset(CUBE)
    for i, sid in enumerate(SWITCHES):
        y = (i - (len(SWITCHES) - 1) / 2.0) * 16.0
        sw = spawn(sw_cls, (55, y, 8 + CRAFT_Z))
        sw.set_actor_label("Salter_" + sid)
        sw.set_editor_property("switch_id", sid)
        sw.set_editor_property("initial_position", 1)
        for prop, scale, mat in (("housing_mesh", (0.06, 0.05, 0.03), D), ("moving_mesh", (0.015, 0.015, 0.06), W)):
            try:
                c = sw.get_editor_property(prop)
                c.set_editor_property("static_mesh", cube)
                c.set_editor_property("relative_scale3d", unreal.Vector(*scale))
                c.set_material(0, mat)
            except Exception as e:
                log("UYARI %s.%s: %s" % (sid, prop, e))
        sw.attach_to_actor(craft, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD,
                           unreal.AttachmentRule.KEEP_WORLD, False)
    log("      kokpit kabuğu, panel, koltuk, 4 ekran/lamba, 3 ışık, %d şalter" % len(SWITCHES))

step("Araç ve greybox kokpit", place_craft)

def world_settings():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ws = world.get_world_settings()
    gm = eal.load_asset(GM)
    ws.set_editor_property("default_game_mode", gm.generated_class())

step("World Settings: GameMode = GM_Aether9", world_settings)

def save():
    ok = state["les"].save_current_level()
    log("      save_current_level -> %s" % ok)
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    log("      aktör sayısı: %d" % len(sub.get_all_level_actors()))

step("Kaydet", save)
log("BITTI")
flush()
