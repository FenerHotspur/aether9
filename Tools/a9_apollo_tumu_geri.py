# APOLLO TUM KOKPIT geri al. Play KAPALIYKEN:  py Tools/a9_apollo_tumu_geri.py
# Sira: (1) tum orijinal malzemeler yuklenir ve dogrulanir  (2) her ust-yazim eski haline yazilir ve dogrulanir
#       (3) harita kaydedilir ve kayit dogrulanir            (4) ANCAK bundan sonra /Game/_Project/Cockpit/Apollo silinir.
# Herhangi bir adim basarisizsa durur ve HICBIR varlik silinmez. Bayt-bayt orijinal harita icin (editor kapaliyken): A9_Apollo_Harita_Geri.bat
import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); d = json.load(open(os.path.join(PROJ, "Tools", "a9_apollo_tumu_onceki.json")))
DST = "/Game/_Project/Cockpit/Apollo"; KAM = "A9APOLLO_Kamera"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); eal = unreal.EditorAssetLibrary
if unreal.EditorLevelLibrary.get_game_world(): raise RuntimeError("PIE acik: once Play'i durdur")
if any((p["eski"] or "").startswith(DST) for p in d["plan"]): raise RuntimeError("onceki.json orijinali gostermiyor: durdu, hicbir sey silinmedi")
if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": les.load_level("/Game/_Project/Maps/A9_Demo_Kokpit")
if ues.get_editor_world().get_name() != "A9_Demo_Kokpit": raise RuntimeError("demo haritasi acilamadi")
orij = {}
for y in set(p["eski"] for p in d["plan"] if p["eski"]):
    orij[y] = unreal.load_asset(y)
    if orij[y] is None: raise RuntimeError("orijinal malzeme yuklenemedi %s: durdu, hicbir sey silinmedi" % y)
bm = {}
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.StaticMeshComponent): bm[c.get_path_name()] = c
eksik = [p["bilesen"] for p in d["plan"] if p["bilesen"] not in bm]
if eksik: raise RuntimeError("bilesen bulunamadi (%d): durdu, hicbir sey silinmedi" % len(eksik))
def yol(c, i):
    ov = list(c.get_editor_property("override_materials")); m = ov[i] if len(ov) > i else None
    return m.get_path_name().split(".")[0] if m else None
degisti = 0
for p in d["plan"]:
    c = bm[p["bilesen"]]
    if yol(c, p["yuva"]) != p["eski"]: c.set_material(p["yuva"], orij.get(p["eski"])); degisti += 1
kalan = [p for p in d["plan"] if yol(bm[p["bilesen"]], p["yuva"]) != p["eski"]]
if kalan: raise RuntimeError("%d ust-yazim geri yazilamadi: durdu, hicbir sey silinmedi" % len(kalan))
for a in eas.get_all_level_actors():
    if a.get_actor_label() == KAM: eas.destroy_actor(a); degisti += 1
if degisti:
    if not les.save_current_level(): raise RuntimeError("harita kaydedilemedi: durdu, hicbir sey silinmedi")
silindi = None
if eal.does_directory_exist(DST): silindi = bool(eal.delete_directory(DST))
unreal.log("A9_APOLLO_TUMU_GERI_BITTI geri_yazilan=%d harita_kaydedildi=%s varliklar_silindi=%s" % (degisti, bool(degisti), silindi))
