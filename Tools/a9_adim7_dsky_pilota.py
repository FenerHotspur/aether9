# Aether-9 adım 7: DSKY'yi pilota döndürür. Tuşlar (-X) pilota, ekran (+X) uzak tarafta ve EGIM derece
# yukarıda; yüz normali pilota doğru EGIM derece. Konsol üstünde YAKLAS cm pilota yaklaştırılır.
# Grup (gövde, ekran, yazı, 19 tuş, kaide) gövdeyle birlikte taşınır. Uyarı lensi parlaklığı ayarlanır.
import os, sys, math, traceback, unreal

EGIM = float(sys.argv[1]) if len(sys.argv) > 1 else 28.0
YAKLAS = float(sys.argv[2]) if len(sys.argv) > 2 else 12.0
LIT = float(sys.argv[3]) if len(sys.argv) > 3 else 1000.0
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Adim7Log.txt")
MAT = "/Game/_Project/Art/Materials/Kokpit/"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ML = unreal.MathLibrary
lines = []
def log(m):
    lines.append(str(m)); unreal.log("[A9] " + str(m))
def find(label):
    for a in actors.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
def V(x, y, z): return unreal.Vector(x, y, z)
def add(a, b): return V(a.x + b.x, a.y + b.y, a.z + b.z)
def mul(a, k): return V(a.x * k, a.y * k, a.z * k)
def dot(a, b): return a.x * b.x + a.y * b.y + a.z * b.z
def norm(a):
    l = math.sqrt(dot(a, a)); return mul(a, 1.0 / l)

try:
    c = find("Aether9_Test"); ct = c.get_actor_transform()
    body = find("K3D_DSKY_Govde")
    group = [a for a in actors.get_all_level_actors()
             if a.get_actor_label().startswith("K3D_DSKY") or a.get_actor_label().startswith("DSKY_")]
    up = norm(ct.transform_direction(V(0, 0, 1)))
    yaw = math.radians(-70.0)
    h = norm(ct.transform_direction(V(-math.cos(yaw), -math.sin(yaw), 0)))     # DSKY -> pilot (yatay)
    bb = body.static_mesh_component.static_mesh.get_bounding_box()
    bt = body.get_actor_transform()
    # mevcut gövdenin alt köşeleri: en alçak olan konsol yüzeyi
    corners = [bt.transform_location(V(x, y, bb.min.z)) for x in (bb.min.x, bb.max.x) for y in (bb.min.y, bb.max.y)]
    level = min(dot(p, up) for p in corners)
    cx = mul(add(add(corners[0], corners[1]), add(corners[2], corners[3])), 0.25)
    th = math.radians(EGIM)
    fx = add(mul(h, -math.cos(th)), mul(up, math.sin(th)))   # ekran tarafı: pilottan uzak ve yukarı
    fz = add(mul(up, math.cos(th)), mul(h, math.sin(th)))    # yüz normali pilota eğik
    rot = ML.make_rot_from_xz(fx, fz)
    halfx = (bb.max.x - bb.min.x) / 2.0
    # yeni alt-merkez: yatayda eskisi + pilota YAKLAS; düşük (tuş) kenarı konsol yüzeyinde
    horiz = add(cx, mul(up, -dot(cx, up)))
    target_bottom_centre = add(add(horiz, mul(h, YAKLAS)), mul(up, level + halfx * math.sin(th) + 0.3))
    centre_local = V((bb.max.x + bb.min.x) / 2, (bb.max.y + bb.min.y) / 2, bb.min.z)
    newT = unreal.Transform(V(0, 0, 0), rot, V(1, 1, 1))
    origin = add(target_bottom_centre, mul(newT.transform_direction(centre_local), -1.0))
    newT = unreal.Transform(origin, rot, bt.scale3d)
    inv_old = ML.invert_transform(bt)
    plan = [(a, ML.compose_transforms(ML.compose_transforms(a.get_actor_transform(), inv_old), newT)) for a in group]
    for a, t in plan:
        a.set_actor_transform(t, False, True)
    # kaide daha derin: yükselen ekran kenarının altını kapatsın
    k = find("K3D_DSKY_Kaide")
    if k:
        s = k.get_actor_scale3d(); k.set_actor_scale3d(V(s.x, s.y, 0.24))
        kt = k.get_actor_transform()
        k.set_actor_location(add(newT.transform_location(V(centre_local.x, centre_local.y, bb.min.z - 12.0 + 0.05)), V(0, 0, 0)), False, True)
    nb = norm(body.get_actor_transform().transform_direction(V(0, 0, 1)))
    nx = norm(body.get_actor_transform().transform_direction(V(1, 0, 0)))
    log("OK    DSKY pilota döndü: %d aktör, yüz normali yukarıya göre %.1f°, pilota bakış bileşeni %.2f, ekran yönü pilottan uzak %.2f, %.0f cm yaklaştı"
        % (len(plan), math.degrees(math.acos(dot(nb, up))), dot(nb, h), -dot(nx, h), YAKLAS))
except Exception:
    log("HATA  DSKY\n" + traceback.format_exc())

try:
    for n, kk in (("MI_A9_Uyari", LIT), ("MI_A9_Alarm", LIT * 0.8)):
        mi = eal.load_asset(MAT + n)
        mel.set_material_instance_scalar_parameter_value(mi, "Strength", kk)
        mel.update_material_instance(mi); eal.save_loaded_asset(mi)
    log("OK    lens Strength %.0f / alarm %.0f" % (LIT, LIT * 0.8))
except Exception:
    log("HATA  lens\n" + traceback.format_exc())

log("      seviye kaydı: %s" % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
log("BITTI")
with open(LOG, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
