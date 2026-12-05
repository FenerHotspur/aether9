# Aether-9 adım 1: Poly Haven'dan CC0 dokuları indirir (Unreal'ın Python'u ile, bu bilgisayardan)
# ve eksen kalibrasyon meshini içe aktarıp sınır kutusunu yazar. Çıktı: Adim1Log.txt
import os, json, traceback, urllib.request
import unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
TEX_DIR = os.path.join(PROJ, "Kaynak_Varliklar", "07_Dokular")
LOG = os.path.join(PROJ, "Adim1Log.txt")
SETS = {"Panel": "metal_plate_02", "Konsol": "green_metal_rust", "Duvar": "metal_plate"}
MAPS = (("Diffuse", "jpg", "BaseColor"), ("nor_dx", "png", "Normal"), ("arm", "png", "ARM"))
RES = "2k"
lines = []
def log(m):
    lines.append(str(m)); unreal.log("[A9] " + str(m))

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Aether9-AssetFetch/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()

try:
    for setname, slug in SETS.items():
        d = os.path.join(TEX_DIR, setname)
        os.makedirs(d, exist_ok=True)
        files = json.loads(get("https://api.polyhaven.com/files/" + slug))
        for key, fmt, suffix in MAPS:
            url = files[key][RES][fmt]["url"]
            out = os.path.join(d, "%s_%s_%s.%s" % (slug, suffix, RES, fmt))
            if not os.path.exists(out):
                data = get(url)
                with open(out, "wb") as f:
                    f.write(data)
            log("OK  %-8s %-10s %7d KB  %s" % (setname, suffix, os.path.getsize(out) // 1024, url))
except Exception:
    log("HATA indirme\n" + traceback.format_exc())

try:
    glb = os.path.join(PROJ, "Kaynak_Varliklar", "Uretilen", "SM_A9_Kalibrasyon.glb")
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", glb)
    t.set_editor_property("destination_path", "/Game/Meshes/Cockpit/_Test")
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    paths = list(t.get_editor_property("imported_object_paths") or [])
    log("ithal: %s" % paths)
    for p in paths:
        a = unreal.load_asset(p)
        if isinstance(a, unreal.StaticMesh):
            b = a.get_bounding_box()
            log("KALIBRE min=(%.2f, %.2f, %.2f) max=(%.2f, %.2f, %.2f)" % (b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z))
except Exception:
    log("HATA kalibrasyon\n" + traceback.format_exc())
log("BITTI")
with open(LOG, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
