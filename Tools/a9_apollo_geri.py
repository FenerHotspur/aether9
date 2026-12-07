# APOLLO DSKY TEST geri al. Play KAPALIYKEN:  py Tools/a9_apollo_geri.py
# Sira: (1) orijinal malzeme yuklenir ve dogrulanir  (2) DSKY panel aktorunun yuva-0 ust-yazimi geri yazilir ve dogrulanir
#       (3) harita kaydedilir ve kayit dogrulanir      (4) ANCAK bundan sonra /Game/_Project/Cockpit/Apollo silinir.
# Herhangi bir adim basarisizsa durur ve HICBIR varlik silinmez. Yalniz AKTOR ve gecici A9APOLLO_Kamera'ya dokunur.
# Bayt-bayt orijinal harita icin (editor kapaliyken): A9_Apollo_Harita_Geri.bat
import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); d = json.load(open(os.path.join(PROJ, "Tools", "a9_apollo_onceki.json")))
DST = "/Game/_Project/Cockpit/Apollo"; MI_YOL = DST + "/MI_A9_Apollo_Panel_DSKY"; KAM = "A9APOLLO_Kamera"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); eal = unreal.EditorAssetLibrary
if unreal.EditorLevelLibrary.get_game_world(): raise RuntimeError("PIE acik: once Play'i durdur")
if d["ust_yazim"] == MI_YOL: raise RuntimeError("onceki.json orijinali gostermiyor: durdu, hicbir sey silinmedi")
if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": les.load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": raise RuntimeError("demo haritasi acilamadi")
orij = None
if d["ust_yazim"]:
    orij = unreal.load_asset(d["ust_yazim"])
    if orij is None: raise RuntimeError("orijinal malzeme yuklenemedi: durdu, hicbir sey silinmedi")
bul = [a for a in eas.get_all_level_actors() if a.get_actor_label() == d["aktor"]]
if len(bul) != 1: raise RuntimeError("aktor sayisi %d (1 olmali): durdu" % len(bul))
comp = bul[0].static_mesh_component
def yol():
    ov = list(comp.get_editor_property("override_materials")); c = ov[d["yuva"]] if len(ov) > d["yuva"] else None
    return c.get_path_name().split(".")[0] if c else None
degisti = False
if yol() != d["ust_yazim"]:
    comp.set_material(d["yuva"], orij); degisti = True
if yol() != d["ust_yazim"]: raise RuntimeError("ust-yazim geri yazilamadi: durdu, hicbir sey silinmedi")
for a in eas.get_all_level_actors():
    if a.get_actor_label() == KAM: eas.destroy_actor(a); degisti = True
if degisti:
    if not les.save_current_level(): raise RuntimeError("harita kaydedilemedi: durdu, hicbir sey silinmedi")
silindi = None
if eal.does_directory_exist(DST):
    silindi = bool(eal.delete_directory(DST))
unreal.log("A9_APOLLO_GERI_BITTI ust_yazim=%s harita_kaydedildi=%s varliklar_silindi=%s" % (yol(), degisti, silindi))
