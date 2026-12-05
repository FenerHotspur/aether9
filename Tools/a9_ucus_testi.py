# Aether-9 uçuş testi (Play açıkken). Xbox kumandasının tetiklediği Enhanced Input eylemlerinin
# AYNISINI enjekte eder ve telemetri + gösterge okumalarını UcusTestLog.txt'ye ekler.
# Kullanım:  py ".../a9_ucus_testi.py" <komut> [değerler]
#   oku                      telemetri / kadran / DSKY oku
#   gaz <0..1>               RT (IA_ThrottleIncrease) sürekli basılı
#   azalt <0..1>             LT (IA_ThrottleDecrease)
#   tutum <x> <y>            sol çubuk (IA_Attitude): x=roll, y=pitch
#   yaw <-1..1>              B / X (IA_Yaw)
#   birak                    tüm enjeksiyonları bırak
import os, sys, time, traceback, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "UcusTestLog.txt")
IA = "/Game/_Project/Input/"
out = []
def log(m): out.append(str(m))

def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()

def input_sub(pc):
    # Python'da yerel oyuncu alt sistemi kütüphanesi yok: canlı nesneler arasında bul.
    subs = [s for s in unreal.ObjectIterator(unreal.EnhancedInputLocalPlayerSubsystem)
            if not s.get_path_name().startswith("/Script") and "Default__" not in s.get_name()]
    if not subs:
        raise RuntimeError("Enhanced Input alt sistemi bulunamadı")
    return subs[-1]

# Basılı tutulan girdiler: her editör karesinde tek seferlik enjeksiyon (kumandanın her karede
# gönderdiği değerle aynı). Durum py çağrıları arasında 'unreal' modülünde saklanır.
if not hasattr(unreal, "_a9_held"):
    unreal._a9_held = {}
    unreal._a9_cb = None

def _tick(dt):
    try:
        if not world() or not unreal._a9_held:
            return
        sub = input_sub(None)
        for name, vec in list(unreal._a9_held.items()):
            sub.inject_input_vector_for_action(unreal.load_asset(IA + name), vec, [], [])
    except Exception:
        pass

def inject(sub, action, vec):
    unreal._a9_held[action] = vec
    if unreal._a9_cb is None:
        unreal._a9_cb = unreal.register_slate_post_tick_callback(_tick)
    log("basılı: %s = (%.2f, %.2f, %.2f)" % (action, vec.x, vec.y, vec.z))

def stop(sub, action):
    unreal._a9_held.pop(action, None)

def read(w):
    craft = None
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9.SpacecraftActor")):
        craft = a
    if craft is None:
        log("araç yok"); return
    r = craft.get_actor_rotation(); l = craft.get_actor_location()
    log("araç z=%.0f cm  pitch=%.1f roll=%.1f yaw=%.1f" % (l.z, r.pitch, r.roll, r.yaw))
    try:
        t = craft.get_telemetry_component().get_editor_property("telemetry") if False else None
    except Exception:
        t = None
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9.CockpitGauge")):
        try:
            log("  %-28s %-22s %8.2f" % (a.get_name(), str(a.get_editor_property("source")).split(".")[-1].split(":")[0], a.get_displayed_value()))
        except Exception as e:
            log("  kadran okunamadı: %s" % e)
    try:
        d = craft.get_guidance_computer().get_display()
        log("  DSKY PROG %s VERB %s NOUN %s | R1 %s R2 %s R3 %s" % (d.prog, d.verb, d.noun, d.r1, d.r2, d.r3))
    except Exception as e:
        log("  DSKY okunamadı: %s" % e)
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9.CockpitFDAI")):
        b = a.get_editor_property("ball_mesh").get_world_rotation()
        log("  8-Ball dünya yönelimi pitch=%.1f roll=%.1f yaw=%.1f (sabit kalmalı)" % (b.pitch, b.roll, b.yaw))

try:
    w = world()
    if not w:
        raise RuntimeError("Play açık değil")
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    args = sys.argv[1:]
    cmd = args[0] if args else "oku"
    log("---- %s  %s" % (time.strftime("%H:%M:%S"), " ".join(args)))
    if cmd != "oku":
        sub = input_sub(pc)
        if cmd == "gaz":
            inject(sub, "IA_ThrottleIncrease", unreal.Vector(float(args[1]), 0, 0))
        elif cmd == "azalt":
            inject(sub, "IA_ThrottleDecrease", unreal.Vector(float(args[1]), 0, 0))
        elif cmd == "tutum":
            inject(sub, "IA_Attitude", unreal.Vector(float(args[1]), float(args[2]), 0))
        elif cmd == "yaw":
            inject(sub, "IA_Yaw", unreal.Vector(float(args[1]), 0, 0))
        elif cmd == "birak":
            for a in ("IA_ThrottleIncrease", "IA_ThrottleDecrease", "IA_Attitude", "IA_Yaw"):
                stop(sub, a)
            log("tüm girdiler bırakıldı")
    read(w)
except Exception:
    log(traceback.format_exc())
with open(LOG, "a", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")
