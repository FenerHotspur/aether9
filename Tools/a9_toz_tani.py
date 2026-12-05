# Aether-9 toz tanısı (Play'de): araç 6 m'de askıda, 3 sn sonra ISM durumunu yazar. Çıktı: TozTaniLog.txt
import os, traceback, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "TozTaniLog.txt")
S = {"t0": None, "L": []}
def log(m): S["L"].append(str(m))
def world(): return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
def fin():
    unreal.unregister_slate_post_tick_callback(unreal._a9_tt)
    with open(LOG, "w", encoding="utf-8") as f: f.write("\n".join(S["L"]) + "\n")
def tick(dt):
    try:
        w = world()
        if S["t0"] is None:
            unreal.SystemLibrary.execute_console_command(w, "a9.Zorluk 0")
            unreal.SystemLibrary.execute_console_command(w, "a9.Inis 8 0")
            S["t0"] = unreal.GameplayStatics.get_time_seconds(w); return
        t = unreal.GameplayStatics.get_time_seconds(w) - S["t0"]
        craft = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9.SpacecraftActor"))[0]
        gc = craft.get_guidance_computer()
        if not gc.has_throttle_authority():
            craft.set_throttle_lever(0.22)
        if t < 3.0: return
        dc = craft.get_components_by_class(unreal.load_class(None, "/Script/Aether9.RegolithDustComponent"))[0]
        log("toz yoğunluğu %.2f" % dc.get_intensity())
        for k in ("streak_mesh", "streak_material", "max_particles", "spawn_rate"):
            try: log("%s = %s" % (k, dc.get_editor_property(k)))
            except Exception as e: log("%s ?" % k)
        isms = craft.get_components_by_class(unreal.InstancedStaticMeshComponent)
        log("ISM sayısı %d" % len(isms))
        cl = craft.get_actor_location(); log("araç %s" % cl)
        for c in isms:
            log("ISM %s mesh=%s mat=%s vis=%s hidden=%s abs=%s" % (c.get_name(), c.static_mesh, c.get_material(0), c.is_visible(),
                c.get_editor_property("hidden_in_game"), c.get_editor_property("absolute_location")))
            n = c.get_instance_count(); alive = 0; samples = []
            for i in range(n):
                tr = c.get_instance_transform(i, True)
                if tr.translation.z > -1.0e6:
                    alive += 1
                    if len(samples) < 4: samples.append((tr.translation, tr.scale3d))
            log("  örnek %d, canlı %d" % (n, alive))
            for s in samples: log("   %s ölçek %s" % s)
            try: log("  bounds %s" % c.bounds)
            except Exception: pass
        cam = unreal.GameplayStatics.get_player_camera_manager(w, 0)
        log("kamera %s" % cam.get_camera_location())
        fin()
    except Exception:
        log(traceback.format_exc()); fin()
unreal._a9_tt = unreal.register_slate_post_tick_callback(tick)
