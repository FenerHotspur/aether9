# PIE sirasinda calistir (A9_Demo_Kokpit oynarken): gorus izleri, DSKY tus dizisi (V16 N68 ENTR), Bara A salteri, uyari lambalari, FDAI.
import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); LOG = os.path.join(PROJ, "Saved", "A9_Demo_PIE_Test.json")
gw = unreal.EditorLevelLibrary.get_game_world(); out = {"adim": []}
if not gw: raise SystemExit("A9: PIE yok")
GS = unreal.GameplayStatics
pc = GS.get_player_controller(gw, 0); pawn = pc.get_controlled_pawn(); cm = pc.player_camera_manager
def v(x): return [round(x.x, 1), round(x.y, 1), round(x.z, 1)]
allacts = GS.get_all_actors_of_class(gw, unreal.Actor)
byname = {}
for a in allacts:
    try: byname[a.get_actor_label()] = a
    except Exception: byname[a.get_name()] = a
S = byname.get("Aether9_Test")
out["pawn"] = pawn.get_class().get_name() if pawn else None; out["kamera"] = v(cm.get_camera_location())
if S: out["kamera_arac_yerel"] = v(unreal.MathLibrary.inverse_transform_location(S.get_actor_transform(), cm.get_camera_location()))
keys = {a.get_editor_property("legend"): a for a in allacts if a.get_class().get_name() == "CockpitDSKYKey"}
sw = {str(a.get_editor_property("switch_id")): a for a in allacts if a.get_class().get_name() == "BaseCockpitSwitch"}
# 1) gorus izi: kameradan her tus/salter merkezine -> ilk carpan o aktor mu?
for a in list(keys.values()) + list(sw.values()): a.set_collision_active(True)
cam = cm.get_camera_location(); ok = 0; kotu = []
for nm, a in list(keys.items()) + list(sw.items()):
    tgt = a.get_actor_location()
    r = unreal.SystemLibrary.line_trace_single(gw, cam, tgt + (tgt - cam) * 0.02, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [pawn], unreal.DrawDebugTrace.NONE, True)
    h = r[1] if isinstance(r, tuple) else r
    who = h.to_tuple()[9] if h else None
    if who == a: ok += 1
    else: kotu.append([str(nm), who.get_actor_label() if who else None])
out["gorus_izi"] = {"isabet": ok, "toplam": len(keys) + len(sw), "kacan": kotu}
st = {"i": 0, "f": 0}
seq = ["VERB", "1", "6", "NOUN", "6", "8", "ENTR"]
def disp_text():
    d = byname.get("K3D_DSKY_Yazi"); r = {}
    for c in d.get_components_by_class(unreal.TextRenderComponent): r[c.get_name()] = str(c.get_editor_property("text"))
    return r
try: sys_ = S.get_systems_component()
except Exception:
    sys_ = None
    for c in S.get_components_by_class(unreal.ActorComponent):
        if c.get_class().get_name() == "ShipSystemsComponent": sys_ = c
def tick(dt):
    st["f"] += 1
    if st["f"] % 12: return
    i = st["i"]; st["i"] += 1
    if i < len(seq):
        k = keys.get(seq[i])
        if k: k.on_interact_pressed(pawn); k.on_interact_released(pawn); out["adim"].append(["tus", seq[i], k.get_position()])
        else: out["adim"].append(["tus_yok", seq[i]])
        return
    if i == len(seq): out["dsky_sonra"] = disp_text(); return
    if i == len(seq) + 1:
        a = sw.get("MainBusA"); out["busA_once"] = sys_.is_bus_a_powered() if sys_ else None
        a.on_interact_pressed(pawn); a.on_interact_released(pawn); out["busA_salter_konum"] = a.get_position(); return
    if i == len(seq) + 4:
        out["busA_sonra"] = sys_.is_bus_a_powered() if sys_ else None
        a = sw.get("MainBusA"); a.on_interact_pressed(pawn); a.on_interact_released(pawn); out["busA_geri_konum"] = a.get_position(); return
    if i == len(seq) + 6:
        out["busA_son"] = sys_.is_bus_a_powered() if sys_ else None
        pan = byname.get("K3D_UyariPanel"); pan.set_lamp_test(True); out["lamba_testi"] = "acik"; return
    if i == len(seq) + 9:
        byname.get("K3D_UyariPanel").set_lamp_test(False)
        f = [a for a in allacts if a.get_class().get_name() == "CockpitFDAI"]
        out["fdai"] = [[a.get_actor_label(), str(a.get_editor_property("ball_mesh").get_world_rotation())] for a in f]
        json.dump(out, open(LOG, "w"), indent=1, ensure_ascii=False, default=str)
        unreal.unregister_slate_post_tick_callback(st["h"]); unreal.log("A9_DEMO_PIE_TEST_BITTI")
st["h"] = unreal.register_slate_post_tick_callback(tick)
json.dump(out, open(LOG, "w"), indent=1, ensure_ascii=False, default=str)
