# AETHER9 DEMO: L_Test'in KOPYASI olan A9_Demo_Kokpit haritasina yeni kokpiti (v3) ve yeni dis govdeyi takar.
# L_Test'e ve A9_Dis_Test'e DOKUNMAZ (yalniz okunur). Iki asama:
#   1) acik harita L_Test ise: L_Test'in kopyasi A9_Demo_Kokpit olarak kaydedilir, betik durur (editor yeniden acilmali)
#   2) A9_Demo_Kokpit acilir, eski kokpit gorselleri GIZLENIR (silinmez), calisan oyun aktorleri yeni panellere tasinir,
#      yeni kokpit/dis govde araca baglanir, kaydedilir. Rapor: Saved/A9_Demo_Kur.json
import unreal, os, json, math
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Saved", "A9_Demo_Kur.json"); rep = {"hata": [], "uyari": []}
def dump(): json.dump(rep, open(LOG, "w"), indent=1, ensure_ascii=False, default=str)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); eal = unreal.EditorAssetLibrary
DEMO = "/Game/_Project/Maps/A9_Demo_Kokpit"; DEMO_F = os.path.join(PROJ, "Content", "_Project", "Maps", "A9_Demo_Kokpit.umap")
w = ues.get_editor_world()
if [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]:
    rep["hata"].append("acik harita kirli: kaydetmeden durdu"); dump(); raise SystemExit("A9: kirli")
if not os.path.exists(DEMO_F):
    if w.get_name() != "L_Test": rep["hata"].append("asama1 icin L_Test acik olmali: " + w.get_name()); dump(); raise SystemExit("A9")
    rep["asama1"] = bool(unreal.EditorLoadingAndSavingUtils.save_map(w, DEMO)); dump()
    raise SystemExit("A9: demo haritasi olusturuldu; editoru yeniden baslatip tekrar calistir")
if w.get_name() != "A9_Demo_Kokpit": les.load_level(DEMO)
w = ues.get_editor_world()
if w.get_name() != "A9_Demo_Kokpit": rep["hata"].append("demo haritasi acilamadi"); dump(); raise SystemExit("A9")

# ---------------------------------------------------------------- yardimcilar
V = unreal.Vector
ML = unreal.MathLibrary
SRC = os.path.join(PROJ, "Kaynak_Varliklar", "Blender", "Aether9_Kokpit", "UE")
DATA = json.load(open(os.path.join(SRC, "etkilesim_ue.json"), encoding="utf-8"))
P = {p["id"]: p for p in DATA["parcalar"]}
OFS = V(-46.0, 40.0, -429.0)   # yeni kokpit -> arac yerel: pilot gozu (55,-40,510) = eski goz (9,0,81); DSKY -60 derece bas egimi icinde kalsin
def lp(c): return V(c[0], c[1], c[2]) + OFS
def rot_from_inward(n):   # aktor +X'i panelin icine (izleyiciden uzaga) bakar
    return unreal.Rotator(0.0, math.degrees(math.atan2(n[2], math.hypot(n[0], n[1]))) * 1.0, math.degrees(math.atan2(n[1], n[0])))
def rr(pitch, yaw, roll=0.0): r = unreal.Rotator(); r.pitch, r.yaw, r.roll = pitch, yaw, roll; return r
OLD_EYE_REL = V(9.0, 0.0, 81.0)   # eski kokpitte pilot gozu (arac yerel)
def faces_viewer(a, center):
    eye = ML.transform_location(ST, OLD_EYE_REL); f = a.get_actor_forward_vector(); d = eye - center
    return (f.x * d.x + f.y * d.y + f.z * d.z) > 0
def out_rot(eks): return rr(math.degrees(math.atan2(eks[2], math.hypot(eks[0], eks[1]))), math.degrees(math.atan2(eks[1], eks[0])))
def fit_rot(a, center, eks):   # eski aktor +X izleyiciye bakiyorsa yeni +X de izleyiciye baksin
    return out_rot(eks) if faces_viewer(a, center) else inward_rot(eks)
def inward_rot(eks):   # eksen: dis normal (izleyiciye) -> ic normal
    n = (-eks[0], -eks[1], -eks[2]); return rr(math.degrees(math.atan2(n[2], math.hypot(n[0], n[1]))), math.degrees(math.atan2(n[1], n[0])))
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
S = acts.get("Aether9_Test")
if not S: rep["hata"].append("Aether9_Test araci yok"); dump(); raise SystemExit("A9")
ST = S.get_actor_transform()
def to_world(rel_loc, rel_rot=None, scale=None):
    t = unreal.Transform(rel_loc, rel_rot or rr(0, 0), scale or V(1, 1, 1)); return ML.compose_transforms(t, ST)
def place(a, rel_loc, rel_rot=None, scale=None):
    a.attach_to_actor(S, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
    a.root_component.set_editor_property("relative_location", rel_loc)
    a.root_component.set_editor_property("relative_rotation", rel_rot or rr(0, 0))
    a.root_component.set_editor_property("relative_scale3d", scale or V(1, 1, 1))
def hide(a, why):
    a.set_actor_hidden_in_game(True); a.set_is_temporarily_hidden_in_editor(False)
    try: a.set_editor_property("hidden", True)
    except Exception: pass
    a.set_actor_enable_collision(False); a.tags = list(a.tags) + ["A9_Demo_EskiGizli"]; rep.setdefault("gizlenen", []).append(a.get_actor_label())
def spawn_mesh(mesh, label, rel_loc, scale=V(1, 1, 1), collide=False):
    a = eas.spawn_actor_from_object(mesh, V(0, 0, 0), rr(0, 0)); a.set_actor_label(label)
    a.root_component.set_mobility(unreal.ComponentMobility.MOVABLE); place(a, rel_loc, rr(0, 0), scale)
    a.set_actor_enable_collision(collide); return a
# onceki calismanin ekledikleri (tekrar calistirilabilir)
for lab, a in list(acts.items()):
    if "A9_Demo_Yeni" in [str(t) for t in a.tags] or lab == "A9F2_Kamera": eas.destroy_actor(a)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
def tagnew(a): a.tags = list(a.tags) + ["A9_Demo_Yeni"]; return a
# tekrar calistirilabilirlik: tasinan eski aktorleri once L_Test'teki ORIJINAL donusumlerine geri al (Saved/A9_Dok_L_Test.json)
ORJ = {d["ad"]: d for d in json.load(open(os.path.join(PROJ, "Saved", "A9_Dok_L_Test.json"), encoding="utf-8"))["aktorler"]}
def restore(a):
    d = ORJ.get(a.get_actor_label())
    if not d: rep["uyari"].append("orijinal yok " + a.get_actor_label()); return
    a.set_actor_transform(unreal.Transform(V(*d["konum"]), rr(d["rot"][0], d["rot"][1], d["rot"][2]), V(*d["olcek"])), False, True)
for k in ("K3D_CRT_Sol", "K3D_CRT_Sag", "K3D_UyariPanel", "K3D_AnaAlarmPanel", "K3D_AlarmYazi", "K3D_Isik_AnaAlarm", "K3D_Isik_UyariMatrisi", "K3D_DSKY_Yazi") + tuple(f"K3D_UyariYazi_{i}" for i in range(12)):
    if k in acts: restore(acts[k])

# ---------------------------------------------------------------- 1) eski kokpit gorselleri: gizle (silme)
ESKI_GORSEL = ("K3D_LM_Kokpit", "K3D_AnaPanel", "K3D_SalterRafi", "K3D_SolKonsol", "K3D_SagKonsol", "K3D_KoltukOturak", "K3D_KoltukSirt",
               "K3D_CRT_Sol_Cerceve", "K3D_CRT_Sag_Cerceve", "K3D_UyariMatrisi_Cerceve", "K3D_AnaAlarm_Govde",
               "K3D_DSKY_Govde", "K3D_DSKY_Ekran", "K3D_DSKY_Kaide")
crt_mat = None
for lab, a in acts.items():
    if lab == "K3D_CRT_Sol":
        c = a.get_component_by_class(unreal.StaticMeshComponent); crt_mat = c.get_material(0) if c else None
    if a.get_class().get_name() == "CockpitGauge":
        continue   # FAZ 2: gostergeler gizlenmez, asagida yeni ibrelere gecirilir
    if lab in ESKI_GORSEL or lab.startswith(("K3D_Kadran_", "K3D_Detay_")):
        hide(a, "eski gorsel")
rep["crt_mat"] = crt_mat.get_path_name() if crt_mat else None

# ---------------------------------------------------------------- 2) yeni kokpit + dis govde (araca bagli)
st_dir = "/Game/_Project/Cockpit/v3/"
names = ["SM_A9_K_K01_Yapi_Kabuk", "SM_A9_K_K02_Pencereler", "SM_A9_K_K03_On_Paneller", "SM_A9_K_K04_DSKY_Demo", "SM_A9_K_K05_FDAI_Gostergeler",
         "SM_A9_K_K06_CRT", "SM_A9_K_K07_Sol_Duvar_CDR", "SM_A9_K_K08_Sag_Duvar_LMP", "SM_A9_K_K09_Tavan", "SM_A9_K_K10_Ayakta_Duzen",
         "SM_A9_K_K11_Orta_Bolum", "SM_A9_K_K12_Kablolama"]
for n in names:
    m = unreal.load_asset(st_dir + n)
    if not m: rep["hata"].append("mesh yok " + n); continue
    tagnew(spawn_mesh(m, n.replace("SM_A9_K_", "A9_Demo_K_"), OFS, collide=False))
ext = [a for a in eal.list_assets("/Game/_Project/Exterior/LM", recursive=False) if a.split("/")[-1].split(".")[0].startswith("SM_A9_LM_")]
rep["dis_govde"] = []
AYAK_CARPISMA = os.environ.get("A9_AYAK_CARPISMA", "1") == "1"
for p in ext:
    m = unreal.load_asset(p)
    if isinstance(m, unreal.StaticMesh):
        a = tagnew(spawn_mesh(m, "A9_Demo_Dis_" + m.get_name().replace("SM_A9_LM_", ""), OFS, collide=False)); rep["dis_govde"].append(m.get_name())
        if AYAK_CARPISMA and "Bacak" in m.get_name():
            # Ayaklar fizik govdesine kaynaklanir (weld): temas ayak tabanindan olur. Kutle ~0 -> ucus dinamigi degismez.
            c = a.static_mesh_component
            c.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
            c.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_BLOCK)
            for ch in (unreal.CollisionChannel.ECC_VISIBILITY, unreal.CollisionChannel.ECC_CAMERA, unreal.CollisionChannel.ECC_PAWN):
                c.set_collision_response_to_channel(ch, unreal.CollisionResponseType.ECR_IGNORE)
            c.set_mass_override_in_kg("", 1.0, True)
            a.set_actor_enable_collision(True); a.tags = list(a.tags) + ["A9_Temas"]; c.set_notify_rigid_body_collision(True)
            a.detach_from_actor(unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD)
            a.attach_to_actor(S, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, True)
            rep.setdefault("ayak_carpisma", []).append(m.get_name())
tel = [c for c in S.get_components_by_class(unreal.ActorComponent) if c.get_class().get_name() == "SpacecraftTelemetryComponent"]
if tel:
    rep["radar_ayak_once"] = tel[0].get_editor_property("radar_origin_to_footpad_cm")
    if AYAK_CARPISMA: tel[0].set_editor_property("radar_origin_to_footpad_cm", -OFS.z)

# ---------------------------------------------------------------- 3) etkilesim: eski calisan aktorleri yeni parcalara gecir
KE = "/Game/_Project/Cockpit/v3/Etkilesim/SM_A9_KE_"
kullanilan = set()
def ke_mesh(pid): return unreal.load_asset(KE + pid)
def reskin_switch(a, pid, axis, rest, act, kind):
    p = P[pid]; m = ke_mesh(pid)
    if not m: rep["hata"].append("KE yok " + pid); return
    try:   # bakis izi (odak) icin karmasik carpisma: KE parcalarinin basit carpismasi yok
        bs = m.get_editor_property("body_setup")
        if bs and bs.get_editor_property("collision_trace_flag") != unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
            bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); eal.save_loaded_asset(m)
    except Exception as e: rep["uyari"].append("carpisma " + pid + " " + str(e)[:60])
    place(a, lp(p["konum_cm"]), rr(0, 0), V(1, 1, 1))
    mv = a.get_editor_property("moving_mesh")
    for cn in ("housing_mesh", "label_mesh", "guard_mesh"):
        try:
            c = a.get_editor_property(cn)
            if c: c.set_visibility(False, True); c.set_hidden_in_game(True)
        except Exception: pass
    try:
        lt = a.get_editor_property("legend_text")
        if lt: lt.set_visibility(False); lt.set_hidden_in_game(True)
    except Exception: pass
    mv.set_static_mesh(m); mv.set_relative_location(V(0, 0, 0), False, True); mv.set_relative_rotation(rr(0, 0), False, True)
    mv.set_relative_scale3d(V(100, 100, 100))
    a.set_editor_property("motion_axis", V(*axis)); a.set_editor_property("rest_value", rest); a.set_editor_property("actuated_value", act)
    kullanilan.add(pid); rep.setdefault("etkilesimli", []).append([a.get_actor_label(), pid, kind])
LEG = {"VERB": "VERB", "NOUN": "NOUN", "+": "Arti", "-": "Eksi", "CLR": "CLR", "PRO": "PRO", "KEY\\nREL": "KEY_REL", "KEY\nREL": "KEY_REL", "ENTR": "ENTR", "RSET": "RSET"}
for lab, a in acts.items():
    if a.get_class().get_name() == "CockpitDSKYKey":
        lg = str(a.get_editor_property("legend")); key = LEG.get(lg, lg)
        pid = "DSKY_Tus_" + key
        if pid not in P: rep["hata"].append(f"DSKY tus eslesmedi {lab} '{lg}'"); continue
        reskin_switch(a, pid, P[pid]["eksen"], 0.0, -0.35, "dsky_tus")
TOG = ["P1_Alt_Salter_0_Kol", "P1_Alt_Salter_1_Kol", "P1_Alt_Salter_2_Kol", "P1_Alt_Salter_3_Kol", "P1_Alt_Salter_4_Kol", "P1_Alt_Salter_5_Kol",
       "P1_Alt_Salter_6_Kol", "P3_Salter_0_Kol", "P3_Salter_1_Kol", "P3_Salter_2_Kol", "P3_Salter_3_Kol"]
ti = 0
for lab, a in sorted(acts.items()):
    if a.get_class().get_name() == "BaseCockpitSwitch":
        if ti >= len(TOG): rep["uyari"].append("salter icin yer kalmadi " + lab); continue
        st = str(a.get_editor_property("switch_type"))
        reskin_switch(a, TOG[ti], (0.0, 1.0, 0.0), -25.0, 25.0, "salter " + str(a.get_editor_property("switch_id")) + " " + st); ti += 1
        for k, b in acts.items():   # eski koruma kapagi
            if k.startswith("K3D_Detay_" + lab) and b.get_actor_label() not in rep.get("gizlenen", []): hide(b, "koruma")

# FDAI: kure = yeni FDAI topu; ikinci FDAI (LMP) yeni aktor
def setup_fdai(a, pid):
    p = P[pid]; m = ke_mesh(pid)
    place(a, lp(p["konum_cm"]), rr(0, 0), V(1, 1, 1))
    hm = a.get_editor_property("housing_mesh"); bm = a.get_editor_property("ball_mesh")
    if hm: hm.set_visibility(False); hm.set_hidden_in_game(True)
    bm.set_static_mesh(m); bm.set_relative_location(V(0, 0, 0), False, True); bm.set_relative_rotation(rr(0, 0), False, True); bm.set_relative_scale3d(V(100, 100, 100))
    a.set_editor_property("reference_rotation", rr(0, 0)); kullanilan.add(pid); rep.setdefault("etkilesimli", []).append([a.get_actor_label(), pid, "fdai"])
f1 = [a for a in acts.values() if a.get_class().get_name() == "CockpitFDAI"]
if f1:
    setup_fdai(f1[0], "FDAI_1_CDR_Top")
    f2 = eas.spawn_actor_from_class(f1[0].get_class(), V(0, 0, 0), rr(0, 0)); f2.set_actor_label("A9_Demo_FDAI_LMP"); tagnew(f2)
    setup_fdai(f2, "FDAI_2_LMP_Top")
else: rep["hata"].append("CockpitFDAI yok")

# 12'li uyari paneli ve ana alarm: eski calisan grubu (panel + yazilar + isik) yeni yere rijit tasi + olcekle
def move_group(anchor, members, new_rel_loc, new_rel_rot, target_width, tag):
    if not anchor: rep["hata"].append("grup yok " + tag); return
    o, e = anchor.get_actor_bounds(False); w0 = max(2.0 * max(e.y, 0.01), 0.01); s = target_width / w0
    T0 = anchor.get_actor_transform(); T0inv = ML.invert_transform(T0)
    Tn = to_world(new_rel_loc, new_rel_rot, V(1, 1, 1))
    rep.setdefault("grup", []).append([tag, round(w0, 2), round(s, 3)])
    for m in [anchor] + members:
        rel = ML.compose_transforms(m.get_actor_transform(), T0inv)
        rel.translation = rel.translation * s; rel.scale3d = rel.scale3d * s
        W = ML.compose_transforms(rel, Tn)
        m.set_actor_transform(W, False, True)
annun = acts.get("K3D_UyariPanel"); legends = [a for k, a in acts.items() if k.startswith("K3D_UyariYazi_")] + [acts[k] for k in ("K3D_Isik_UyariMatrisi",) if k in acts]
cdr = [P[f"Uyari_Matrisi_CDR_L{r}{c}"]["konum_cm"] for r in range(5) for c in range(2)]
cen = [sum(x[i] for x in cdr) / len(cdr) for i in range(3)]
n_out = P["Uyari_Matrisi_CDR_L00"]["eksen"]
# BATCH 1: DSKY cercevesi/ust kiris arkasinda kalmasin -> bos CDR matris yuvalari (y -16..-9) ve FDAI (y<-31) arasina: y -24.5, 1.5 cm asagi, genislik 12 cm
move_group(annun, legends, lp([cen[0] + n_out[0] * 1.0, -24.5, cen[2] + n_out[2] * 1.0 - 1.5]), fit_rot(annun, annun.get_actor_location(), n_out) if annun else None, 12.0, "uyari_12")
for k in [k for k in P if k.startswith("Uyari_Matrisi_CDR_")]: kullanilan.add(k)   # yerini eski calisan panel aldi
alarm = acts.get("K3D_AnaAlarmPanel"); amem = [acts[k] for k in ("K3D_AlarmYazi", "K3D_Isik_AnaAlarm") if k in acts]
pa = P["Ana_Alarm_CDR"]
move_group(alarm, amem, lp([pa["konum_cm"][0] + pa["eksen"][0] * 0.5, pa["konum_cm"][1], pa["konum_cm"][2] + pa["eksen"][2] * 0.5]), fit_rot(alarm, alarm.get_actor_location(), pa["eksen"]) if alarm else None, 4.5, "ana_alarm")
kullanilan.add("Ana_Alarm_CDR")

# DSKY canli ekran: TextPlane'i (yazilarin duzlemi, +X izleyiciye) yeni EL penceresine oturt
disp = acts.get("K3D_DSKY_Yazi")
if disp:
    tp = [c for c in disp.get_components_by_class(unreal.SceneComponent) if c.get_name() == "TextPlane"][0]
    rel_loc = tp.get_editor_property("relative_location"); rel_rot = tp.get_editor_property("relative_rotation")
    pe = P["DSKY_EL_Pencere"]; n = V(*pe["eksen"]); n.normalize()
    up = V(0, 0, 1) - n * (n.z); up.normalize()
    des_rot_rel = ML.make_rot_from_xz(n, up)          # arac yerel uzayinda istenen TextPlane yonelimi
    SC = float(os.environ.get("A9_DSKY_OLCEK", "0.75"))
    Trel = unreal.Transform(V(0, 0, 0), rel_rot, V(1, 1, 1)); Tdes = unreal.Transform(V(0, 0, 0), des_rot_rel, V(1, 1, 1))
    act_rot = ML.compose_transforms(ML.invert_transform(Trel), Tdes).rotation.rotator()
    c = lp(pe["konum_cm"]) + n * 0.45
    act_loc = c - ML.transform_direction(unreal.Transform(V(0, 0, 0), act_rot, V(1, 1, 1)), rel_loc * SC)
    place(disp, act_loc, act_rot, V(SC, SC, SC)); rep["dsky_ekran"] = [str(act_rot), SC]
    for a in acts.values():   # hizli odak (sag tik / F): yeni DSKY ekrani
        if "QuickFocus" in [str(t) for t in a.tags]: a.tags = [t for t in a.tags if str(t) != "QuickFocus"]
    disp.tags = [t for t in disp.tags if str(t) != "QuickFocus"] + ["QuickFocus"]; rep["hizli_odak"] = disp.get_actor_label()
else: rep["hata"].append("DSKY ekran aktoru yok")

# CRT (BATCH 1): yeni KE ekran yuzeyinin UV'si animasyonlu CRT materyalini gostermiyor (kara ekran).
# Calisan eski CRT ekran aktorleri (SM_A9_CRT_Ekran + MI_A9_CRT) yeni CRT pencerelerine rijit tasinir ve olceklenir.
for side, pid in (("Sol", "CRT_Sol_Ekran"), ("Sag", "CRT_Sag_Ekran")):
    old = acts.get("K3D_CRT_" + side); m = ke_mesh(pid)
    if not old or not m: rep["hata"].append("CRT yok " + side); continue
    old.set_actor_hidden_in_game(False)
    try: old.set_editor_property("hidden", False)
    except Exception: pass
    old.tags = [t for t in old.tags if str(t) != "A9_Demo_EskiGizli"]
    bx = m.get_bounds().box_extent; w = 2.0 * 100.0 * min(bx.y, max(bx.x, bx.z)) * 0.95
    eks = P[pid]["eksen"]; p = P[pid]["konum_cm"]
    move_group(old, [], lp([p[0] + eks[0] * 0.25, p[1], p[2] + eks[2] * 0.25]), fit_rot(old, old.get_actor_location(), eks), w, "crt_" + side)
    kullanilan.add(pid)

# DSKY durum lambalari (14): grenli lamba malzemesi uzaktan sari cizgi gibi gorunuyordu -> temiz sonuk EL malzemesi
dsky_lamba_mat = unreal.load_asset("/Game/_Project/Cockpit/v3/Malzeme/MI_A9_Ic_EL_Sonuk")
DSKY_LAMBA = {pid for pid, p in P.items() if p.get("tur") == "dsky_lamba"}
rep["dsky_lamba"] = len(DSKY_LAMBA)

# BATCH 1: kabin zemini. Yeni kabugun "Zemin" yuzu tek tarafli ve icten gorunmuyor (hikaye kapaliyken ay yuzeyi gorunuyordu).
# Geometriye dokunmadan ustune iki ince zemin plakasi (yeni koordinat: z=366 cm; arka x -80..15 y+-110, on x 15..131 y+-55).
zmat = unreal.load_asset("/Game/_Project/Cockpit/v3/Malzeme/MI_A9_Ic_Koyu_Metal") or unreal.load_asset("/Game/_Project/Cockpit/v3/Malzeme/MI_A9_Ic_Yapi_Alu")
plane = unreal.load_asset("/Engine/BasicShapes/Plane")
for ad, (x0, x1, hw) in {"Arka": (-80.0, 15.0, 110.0), "On": (15.0, 131.0, 55.0)}.items():
    a = tagnew(spawn_mesh(plane, "A9_Demo_Zemin_" + ad, lp([(x0 + x1) / 2.0, 0.0, 366.3]), V((x1 - x0) / 100.0, 2.0 * hw / 100.0, 1.0)))
    if zmat: a.static_mesh_component.set_material(0, zmat)
    a.static_mesh_component.set_cast_shadow(False)
rep["zemin"] = zmat.get_path_name() if zmat else "malzeme yok"

# geri kalan tum yeni parcalar: gorsel (etkilesimsiz) olarak yerinde
n_dekor = 0
for pid, p in P.items():
    if pid in kullanilan: continue
    m = ke_mesh(pid)
    if not m: continue
    d = tagnew(spawn_mesh(m, "A9_Demo_KE_" + pid, lp(p["konum_cm"]), V(100, 100, 100))); n_dekor += 1
    if pid in DSKY_LAMBA and dsky_lamba_mat:
        sc = d.static_mesh_component
        for i in range(sc.get_num_materials()): sc.set_material(i, dsky_lamba_mat)
rep["dekor_parca"] = n_dekor

# ---------------------------------------------------------------- 4) isiklar: eski kokpit isiklarini yeni kabine tasi
ISIK = {"Kokpit_Isik_Panel": (55, -25, 548), "Kokpit_Isik_Pencere": (55, 25, 548), "Kokpit_Isik_Acil": (40, 0, 505), "Kokpit_Isik_CRT": (85, 0, 440),
        "Kokpit_Yan_Sol": (60, -80, 500), "Kokpit_Yan_Sag": (60, 80, 500), "Kokpit_Konsol_Sol": (75, -55, 430), "Kokpit_Konsol_Sag": (75, 55, 430)}
for k, c in ISIK.items():
    if k in acts: place(acts[k], lp(c)); rep.setdefault("isik", []).append(k)
les.save_current_level()
rep["kaydedildi"] = ues.get_editor_world().get_name(); dump()
unreal.log("A9_DEMO_KUR " + json.dumps(rep, default=str)[:1500])
