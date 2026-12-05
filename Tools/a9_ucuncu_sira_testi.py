# Play'de üçüncü uyarı sırası testi.
#  t=1 sn: ENG_THRUST, BUS_B_FAIL, LR_DATA + LOW_FUEL yakılır -> HighResShot (Bara A enerjili)
#  t=4 sn: uyarılar söndürülür, Bara A sigortası gerçekten attırılır -> yalnız BUS A (acil durum devresi) yanmalı -> HighResShot
#  t=7 sn: Bara A şalteri KAPALI/AÇIK ile sıfırlanır. Çıktı: UcuncuSiraLog.txt
import os, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
craft = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9.SpacecraftActor"))[0]
cw, sysc = craft.get_caution_warning_component(), craft.get_systems_component()
p = unreal.GameplayStatics.get_player_pawn(w, 0)
p.set_editor_property("min_head_pitch", -16.0); p.set_editor_property("max_head_pitch", -12.0)
S = {"t": 0.0, "done": set(), "out": []}
def state(tag):
    S["out"].append("%-28s uyarılar: %s | MASTER ALARM %s | Bara A %s" % (tag, ",".join(sorted(str(x) for x in cw.get_active_warnings())) or "-",
                    cw.is_master_alarm_active(), sysc.is_bus_a_powered()))
def once(tag, t, fn):
    if S["t"] >= t and tag not in S["done"]:
        S["done"].add(tag); fn()
def lit_a():
    for wid in ("ENG_THRUST", "BUS_B_FAIL", "LR_DATA", "LOW_FUEL"):
        cw.set_warning(wid, True)
def bus_a():
    for wid in ("ENG_THRUST", "BUS_B_FAIL", "LR_DATA", "LOW_FUEL"):
        cw.set_warning(wid, False)
    sysc.trip_bus(0, False)
def reset_a():
    sysc.set_main_bus_a(False); sysc.set_main_bus_a(True)
def shot(): unreal.SystemLibrary.execute_console_command(w, "HighResShot 2")
def tick(dt):
    S["t"] += dt
    once("a", 1.0, lit_a)
    once("a2", 2.2, lambda: (state("1 yeni sıra yanık"), shot()))
    once("b", 4.0, bus_a)
    once("b2", 5.8, lambda: (state("2 Bara A sigortası attı"), shot()))
    once("c", 7.0, reset_a)
    once("c2", 8.5, lambda: state("3 Bara A sıfırlandı"))
    if S["t"] > 8.7:
        unreal.unregister_slate_post_tick_callback(unreal._a9_us)
        open(os.path.join(PROJ, "UcuncuSiraLog.txt"), "w", encoding="utf-8").write("\n".join(S["out"]) + "\n")
unreal._a9_us = unreal.register_slate_post_tick_callback(tick)
