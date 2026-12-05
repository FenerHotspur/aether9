# Aether-9 hikâye döngüsü testi (Play'de). Aşamalar + ekran görüntüleri: alçalma, 1202 kırılma, geri dönüş (1957), dönüş, iniş sonucu.
# Çıktı: HikayeTestLog.txt (aşama zaman çizelgesi) + HighResShot'lar
import os, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
# Play'den ÖNCE de çalıştırılabilir: oyun dünyası açılana kadar bekler (+3 sn), sonra plana başlar.
G = {"w": None, "p": None, "story": None, "wait": 0.0}
def cmd(c): unreal.SystemLibrary.execute_console_command(G["w"], c)
# zaman çizelgesi (gerçek sn): yeniden başlat -> 9 sn alçalma çekimi -> zorla kırılma -> geri dönüş çekimleri -> alçak irtifadan iniş
PLAN = [(0.0, "a9.Hikaye 1"), (8.0, "HighResShot 2"), (9.0, "a9.Inis 420 -20"), (11.0, "HighResShot 2"), (14.5, "HighResShot 2"),
        (19.0, "HighResShot 2"), (24.0, "HighResShot 2"), (26.0, "a9.Inis 12 -1.2"), (38.0, "HighResShot 2"), (52.0, "END")]
S = {"t": 0.0, "i": 0, "out": [], "last": ""}
def tick(dt):
    if G["w"] is None:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        if not w: return
        G["wait"] += dt
        if G["wait"] < 3.0: return
        G["w"] = w; G["p"] = unreal.GameplayStatics.get_player_pawn(w, 0)
        G["story"] = None   # aşamalar Saved/Logs (LogA9Story) satırlarından okunur
        G["p"].set_editor_property("min_head_pitch", -14.0); G["p"].set_editor_property("max_head_pitch", -14.0); G["p"].set_editor_property("max_head_yaw", 0.0)
    p = G["p"]; story = G["story"]
    S["t"] += dt
    ph = str(story.get_phase()) if story else "?"
    if ph != S["last"]:
        S["out"].append("%6.2f sn  aşama: %s" % (S["t"], ph)); S["last"] = ph
    while S["i"] < len(PLAN) and S["t"] >= PLAN[S["i"]][0]:
        c = PLAN[S["i"]][1]; S["i"] += 1
        if c == "END":
            unreal.unregister_slate_post_tick_callback(unreal._a9_hik)
            p.set_editor_property("min_head_pitch", -60.0); p.set_editor_property("max_head_pitch", 35.0); p.set_editor_property("max_head_yaw", 110.0)
            open(os.path.join(PROJ, "HikayeTestLog.txt"), "w", encoding="utf-8").write("\n".join(S["out"]) + "\nBITTI\n"); return
        cmd(c); S["out"].append("%6.2f sn  komut: %s" % (S["t"], c))
unreal._a9_hik = unreal.register_slate_post_tick_callback(tick)
