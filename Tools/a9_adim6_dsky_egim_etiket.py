# Aether-9 adım 6:
#  1. DSKY (gövde, ekran, 19 tuş) sol konsolda pilota doğru EGIM derece eğilir; altına dolgu kaidesi konur.
#  2. Uyarı etiketleri: arkadan aydınlatmalı opak maske. Kutucuk yanınca etiket koyulaşır
#     (ACockpitAnnunciatorPanel etiket aktörünün CPD[0]'ını yazar), sönükken hafif okunur.
#  3. Lens parlaklığı yazıyı yutmayacak düzeye çekilir.
# Editörde, Play kapalıyken. Çıktı: Adim6Log.txt
import os, sys, math, traceback, unreal

EGIM = float(sys.argv[1]) if len(sys.argv) > 1 else 28.0
LIT_STRENGTH = float(sys.argv[2]) if len(sys.argv) > 2 else 700.0
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Adim6Log.txt")
MAT = "/Game/_Project/Art/Materials/Kokpit/"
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
def find(label):
    for a in actors.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
def craft(): return find("Aether9_Test")
def attach(a):
    a.attach_to_actor(craft(), "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD,
                      unreal.AttachmentRule.KEEP_WORLD, False)
def V(x, y, z): return unreal.Vector(x, y, z)
def add(a, b): return V(a.x + b.x, a.y + b.y, a.z + b.z)
def sub(a, b): return V(a.x - b.x, a.y - b.y, a.z - b.z)
def mul(a, k): return V(a.x * k, a.y * k, a.z * k)
def dot(a, b): return a.x * b.x + a.y * b.y + a.z * b.z
def cross(a, b): return V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x)
def norm(a):
    l = math.sqrt(dot(a, a)); return mul(a, 1.0 / l)
def rodrigues(v, k, th):
    c, s = math.cos(th), math.sin(th)
    return add(add(mul(v, c), mul(cross(k, v), s)), mul(k, dot(k, v) * (1 - c)))

# ------------------------------------------------------------------ 1. DSKY eğimi
def dsky_tilt():
    if find("K3D_DSKY_Kaide"):
        log("      DSKY zaten eğik (K3D_DSKY_Kaide var), atlandı"); return
    c = craft(); ct = c.get_actor_transform()
    body = find("K3D_DSKY_Govde")
    group = [a for a in actors.get_all_level_actors()
             if a.get_actor_label().startswith("K3D_DSKY") or a.get_actor_label().startswith("DSKY_")]
    log("      grup: %d aktör (%s ...)" % (len(group), ", ".join(a.get_actor_label() for a in group[:6])))
    up = norm(ct.transform_direction(V(0, 0, 1)))
    # Pilot gözünden DSKY craft çerçevesinde yaw -70 yönünde: DSKY'den pilota yön = -(cos-70, sin-70)
    yaw = math.radians(-70.0)
    h = norm(ct.transform_direction(V(-math.cos(yaw), -math.sin(yaw), 0)))
    k = norm(cross(up, h))                      # bu eksende +açı yüzü pilota (h) çevirir
    th = math.radians(EGIM)
    # Mente: gövdenin pilota yakın alt kenarı (yerinde kalır, uzak kenar yükselir)
    bt = body.get_actor_transform()
    sm = body.static_mesh_component.static_mesh
    bb = sm.get_bounding_box()
    hl = bt.inverse_transform_direction(h)
    edge_y = bb.max.y if hl.y > 0 else bb.min.y
    edge_x = bb.max.x if hl.x > 0 else bb.min.x
    pivot_l = V(0, edge_y, bb.min.z) if abs(hl.y) >= abs(hl.x) else V(edge_x, 0, bb.min.z)
    pivot = bt.transform_location(pivot_l)
    plan = []
    for a in group:   # önce hepsini hesapla (iç içe bağlı olanlar ikinci kez dönmesin)
        t = a.get_actor_transform()
        fx = rodrigues(norm(t.transform_direction(V(1, 0, 0))), k, th)
        fz = rodrigues(norm(t.transform_direction(V(0, 0, 1))), k, th)
        plan.append((a, add(pivot, rodrigues(sub(a.get_actor_location(), pivot), k, th)), unreal.MathLibrary.make_rot_from_xz(fx, fz)))
    for a, np_, nr in plan:
        a.set_actor_location_and_rotation(np_, nr, False, True)
    nup = norm(body.get_actor_transform().transform_direction(V(0, 0, 1)))
    log("      DSKY %.0f° eğildi: yüz normali pilota doğru %.1f° (yukarıya göre %.1f°)"
        % (EGIM, math.degrees(math.asin(max(-1, min(1, dot(nup, h))))), math.degrees(math.acos(max(-1, min(1, dot(nup, up)))))))
    # Kaide: gövdenin tabanından aşağı uzanan kutu, uzak kenardaki boşluğu doldurur, konsola gömülür
    sx, sy = bb.max.x - bb.min.x, bb.max.y - bb.min.y
    depth = 16.0
    bt2 = body.get_actor_transform()
    centre = bt2.transform_location(V((bb.max.x + bb.min.x) / 2, (bb.max.y + bb.min.y) / 2, bb.min.z - depth / 2 + 0.05))
    kaide = actors.spawn_actor_from_class(unreal.StaticMeshActor, centre, body.get_actor_rotation())
    kaide.set_actor_label("K3D_DSKY_Kaide")
    mc = kaide.static_mesh_component
    mc.set_editor_property("static_mesh", eal.load_asset("/Engine/BasicShapes/Cube"))
    mc.set_material(0, body.static_mesh_component.get_material(0))
    kaide.set_actor_scale3d(V(sx * 0.98 / 100.0, sy * 0.98 / 100.0, depth / 100.0))
    mc.set_editor_property("cast_shadow", True)
    mc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    attach(kaide)
step("DSKY pilota doğru eğildi + kaide", dsky_tilt)

# ------------------------------------------------------------------ 2. etiket materyali
def legend_material():
    dst = MAT + "M_A9_UyariEtiket"
    if eal.does_asset_exist(dst):
        eal.delete_asset(dst)
    m = eal.duplicate_asset("/Engine/EngineMaterials/DefaultTextMaterialOpaque", dst)
    src = mel.get_material_property_input_node(m, MP.MP_EMISSIVE_COLOR)
    prop = MP.MP_EMISSIVE_COLOR
    if src is None:
        src = mel.get_material_property_input_node(m, MP.MP_BASE_COLOR); prop = MP.MP_BASE_COLOR
    try:
        out = mel.get_material_property_input_node_output_name(m, prop)
    except Exception:
        out = ""
    X = lambda cls, x, y: mel.create_material_expression(m, cls, x, y)
    lit = X(unreal.MaterialExpressionScalarParameter, -700, 500)
    lit.set_editor_property("parameter_name", "Lit"); lit.set_editor_property("use_custom_primitive_data", True)
    lit.set_editor_property("primitive_data_index", 0); lit.set_editor_property("default_value", 0.0)
    unlit = X(unreal.MaterialExpressionOneMinus, -500, 500); mel.connect_material_expressions(lit, "", unlit, "")
    stren = X(unreal.MaterialExpressionScalarParameter, -700, 650)
    stren.set_editor_property("parameter_name", "Strength"); stren.set_editor_property("default_value", 5.0)
    # Emissive: sönükken hafif sıcak beyaz, yanıkken sıfır
    e1 = X(unreal.MaterialExpressionMultiply, -300, 300); mel.connect_material_expressions(src, out, e1, "A"); mel.connect_material_expressions(stren, "", e1, "B")
    e2 = X(unreal.MaterialExpressionMultiply, -150, 300); mel.connect_material_expressions(e1, "", e2, "A"); mel.connect_material_expressions(unlit, "", e2, "B")
    mel.connect_material_property(e2, "", MP.MP_EMISSIVE_COLOR)
    # Temel renk: sönükken açık gri boyalı harf, yanıkken siyah maske
    bc = X(unreal.MaterialExpressionLinearInterpolate, -300, 450)
    bc.set_editor_property("const_a", 0.25); bc.set_editor_property("const_b", 0.003)
    mel.connect_material_expressions(lit, "", bc, "Alpha")
    mel.connect_material_property(bc, "", MP.MP_BASE_COLOR)
    r = X(unreal.MaterialExpressionConstant, -150, 600); r.set_editor_property("r", 0.85)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mel.recompile_material(m); eal.save_loaded_asset(m)
    return m
LEGMAT = step("M_A9_UyariEtiket (yanınca koyulaşan etiket)", legend_material)

# ------------------------------------------------------------------ 3. lens parlaklığı ve panel bağlantısı
def lens():
    for n, k in (("MI_A9_Uyari", LIT_STRENGTH), ("MI_A9_Alarm", LIT_STRENGTH * 0.8)):
        mi = eal.load_asset(MAT + n)
        mel.set_material_instance_scalar_parameter_value(mi, "Strength", k)
        mel.update_material_instance(mi); eal.save_loaded_asset(mi)
    log("      yanık lens Strength: uyarı %.0f, alarm %.0f (önceki 2600/1800)" % (LIT_STRENGTH, LIT_STRENGTH * 0.8))
step("Lens parlaklığı dengelendi", lens)

def wire():
    def setup(panel_label, legend_labels):
        p = find(panel_label)
        tiles = list(p.get_editor_property("tiles"))
        for i, lab in enumerate(legend_labels):
            lg = find(lab)
            if lg is None or i >= len(tiles):
                continue
            tr = lg.text_render
            tr.set_text_material(LEGMAT)
            tr.set_editor_property("text_render_color", unreal.Color(r=255, g=244, b=225, a=255))
            # kalın, hafif yukarı kaydırılmış harf; lensin 0.25 cm önünde
            t = tiles[i]
            t.set_editor_property("legend_actor", lg)
            tiles[i] = t
        p.set_editor_property("tiles", tiles)
        return len(tiles)
    n = setup("K3D_UyariPanel", ["K3D_UyariYazi_%d" % k for k in range(8)])
    setup("K3D_AnaAlarmPanel", ["K3D_AlarmYazi"])
    log("      %d uyarı kutucuğu + MASTER ALARM etiketlerine bağlandı" % n)
step("Etiketler panele bağlandı", wire)

def save():
    log("      seviye kaydı: %s" % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
step("Kaydet", save)
log("BITTI")
with open(LOG, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
