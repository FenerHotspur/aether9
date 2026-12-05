# Aether-9 adım 17 (otonom döngü): git dalı + sesler + şalter sesleri + kokpit v2 (Blender) + kanal-2 yan dolgu ışıkları.
# Editörde, Play KAPALIYKEN. Çıktı: Adim17Log.txt
import os, subprocess, traceback, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()).rstrip("/")
LOG = os.path.join(PROJ, "Adim17Log.txt")
SES = os.path.join(PROJ, "Kaynak_Varliklar", "08_Ses")
AUD = "/Game/_Project/Audio/A9"
eal = unreal.EditorAssetLibrary; tools = unreal.AssetToolsHelpers.get_asset_tools()
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
L = []
def log(m): L.append(str(m)); unreal.log("[A9] " + str(m))
def flush(): open(LOG, "w", encoding="utf-8").write("\n".join(L) + "\n")
def step(name, fn):
    try:
        r = fn(); log("OK    " + name); flush(); return r
    except Exception:
        log("HATA  " + name + "\n" + traceback.format_exc()); flush()
def find(label):
    for a in actors.get_all_level_actors():
        if a.get_actor_label() == label: return a
GITEXE = "git"
for _c in (r"C:\Program Files\Git\cmd\git.exe", r"C:\Program Files\Git\bin\git.exe"):
    if os.path.exists(_c): GITEXE = _c; break
def git(*args):
    r = subprocess.run([GITEXE] + list(args), cwd=PROJ, capture_output=True, text=True, creationflags=0x08000000)
    return (r.returncode, (r.stdout + r.stderr).strip())

GITIGNORE = """Binaries/
DerivedDataCache/
Intermediate/
Saved/
Aether9_Windows_Test/
.vs/
*.sln
*.blend1
Kaynak_Varliklar/Yedek/
"""
def git_branch():
    if not os.path.isdir(os.path.join(PROJ, ".git")):
        open(os.path.join(PROJ, ".gitignore"), "w", encoding="utf-8").write(GITIGNORE)
        log("      init: %s" % (git("init", "-b", "main"),))
        git("config", "user.name", "Aether9 Ajan"); git("config", "user.email", "aether9@local")
        git("config", "core.autocrlf", "false")
        git("add", "-A")
        log("      temel commit: %s" % (git("commit", "-q", "-m", "Temel: Aether9 calisan durum (v1 kokpit, 26.9k ucgen)")[0],))
    rc, out = git("rev-parse", "--abbrev-ref", "HEAD")
    if out != "feat/aether9-complete-loop":
        rc2, o2 = git("checkout", "-b", "feat/aether9-complete-loop")
        if rc2 != 0: rc2, o2 = git("checkout", "feat/aether9-complete-loop")
        log("      dal: %s" % o2)
    log("      HEAD: %s | %s" % (git("rev-parse", "--abbrev-ref", "HEAD")[1], git("log", "--oneline", "-1")[1]))
step("Git: izole çalışma dalı feat/aether9-complete-loop", git_branch)

LOOPS = ("SW_A9_MasterAlarm", "SW_A9_TelsizParazit", "SW_A9_InisMotoru", "SW_A9_KabinOrtam", "SW_A9_ZaryaBip")
def sounds():
    n = 0
    for f in sorted(os.listdir(SES)):
        if not f.endswith(".wav"): continue
        name = f[:-4]; t = unreal.AssetImportTask()
        for k, v in (("filename", os.path.join(SES, f)), ("destination_path", AUD), ("destination_name", name), ("automated", True), ("replace_existing", True), ("save", False)):
            t.set_editor_property(k, v)
        tools.import_asset_tasks([t])
        w = eal.load_asset(AUD + "/" + name)
        if w:
            w.set_editor_property("looping", name in LOOPS)
            eal.save_loaded_asset(w); n += 1
    log("      %d ses içe aktarıldı (%s), döngü: %s" % (n, AUD, ", ".join(LOOPS)))
step("Sesler (1957–1969 kaset-fütürizmi katmanı)", sounds)

def switch_sounds():
    S = {k: eal.load_asset(AUD + "/" + k) for k in ("SW_A9_SalterKlik", "SW_A9_SalterBirak", "SW_A9_KapakAc", "SW_A9_KapakKapa", "SW_A9_DSKYTus")}
    n = d = 0
    for a in actors.get_all_level_actors():
        if not isinstance(a, unreal.BaseCockpitSwitch): continue
        try:
            if isinstance(a, unreal.CockpitDSKYKey):
                a.set_editor_property("actuate_sound", S["SW_A9_DSKYTus"]); a.set_editor_property("release_sound", None); d += 1
            else:
                a.set_editor_property("actuate_sound", S["SW_A9_SalterKlik"]); a.set_editor_property("release_sound", S["SW_A9_SalterBirak"])
                a.set_editor_property("guard_open_sound", S["SW_A9_KapakAc"]); a.set_editor_property("guard_close_sound", S["SW_A9_KapakKapa"]); n += 1
        except Exception as e:
            log("      %s: %s" % (a.get_actor_label(), e))
    log("      şalter sesleri: %d şalter/devre kesici, %d DSKY tuşu" % (n, d))
step("Şalter, kapak ve DSKY tuş sesleri", switch_sounds)

def cockpit():
    g = {"__name__": "__a9_adim15__"}
    exec(compile(open(os.path.join(PROJ, "Tools", "a9_adim15_gercek_kokpit.py"), encoding="utf-8").read(), "adim15", "exec"), g)
    log("      Adim15Log:\n" + open(os.path.join(PROJ, "Adim15Log.txt"), encoding="utf-8").read())
step("Kokpit v2: Blender -> FBX -> sahne (adım 15)", cockpit)

def side_lights():
    craft = find("Aether9_Test"); CT = craft.get_actor_transform()
    src = find("Kokpit_Yan_Sol") or find("Kokpit_Isik_Pencere")
    plan = (("Kokpit_Yan_Sol", (25.0, -78.0, 118.0), 1600.0, 175.0), ("Kokpit_Yan_Sag", (25.0, 78.0, 118.0), 1600.0, 175.0),
            ("Kokpit_Konsol_Sol", (30.0, -45.0, 62.0), 520.0, 85.0), ("Kokpit_Konsol_Sag", (30.0, 45.0, 62.0), 520.0, 85.0))
    for lab, pos, cd, rad in plan:
        a = find(lab)
        if a is None:
            a = actors.duplicate_actor(src); a.set_actor_label(lab)
        a.detach_from_actor(unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD)
        a.set_actor_location(CT.transform_location(unreal.Vector(*pos)), False, False)
        a.attach_to_actor(craft, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
        c = a.get_component_by_class(unreal.LocalLightComponent)
        c.set_editor_property("intensity", cd); c.set_editor_property("attenuation_radius", rad)
        c.set_editor_property("light_color", unreal.Color(r=255, g=234, b=212, a=255))
        c.set_editor_property("cast_shadows", False)
        try: c.set_editor_property("specular_scale", 0.2)
        except Exception: pass
        lc = unreal.LightingChannels(); lc.set_editor_property("channel0", False); lc.set_editor_property("channel1", False); lc.set_editor_property("channel2", True)
        c.set_editor_property("lighting_channels", lc)
        log("      %s: araç yereli %s, %.0f cd, yarıçap %.0f, yalnız kanal 2 (kabuk), gölgesiz" % (lab, pos, cd, rad))
step("Yan dolgu ışıkları (kanal 2: yalnız kabuk -> CRT/panel parlaması yok)", side_lights)

def save():
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    log("      seviye kaydı: %s" % les.save_current_level())
    eal.save_directory(AUD, only_if_is_dirty=True, recursive=True)
    git("add", "-A")
    log("      commit: %s" % (git("commit", "-q", "-m", "Kokpit v2 yogunluk, sesler, kanal-2 yan isiklar, hikaye dongusu kodu")[1] or "ok",))
step("Kaydet + commit", save)
log("BITTI"); flush()
