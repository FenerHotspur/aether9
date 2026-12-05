# Aether-9 adım 5: uyarı matrisi ve MASTER ALARM'ı C&W sistemine bağlar.
#  - SM_A9_Uyari_Lens yeniden içe aktarılır (kutucuk dizini UV'de).
#  - M_A9_Uyari: kutucuk k, ACockpitAnnunciatorPanel'in Custom Primitive Data[k]'sını okur.
#  - M_A9_Lamba: MASTER ALARM (CPD 0) ya da acil durum (Bara A kaybı) yakar.
#  - Kutucuk etiketleri, DSKY otomatik izleme kapalı (ekranı programlar ister).
# Editörde, Play kapalıyken. Çıktı: Adim5Log.txt
import os, traceback, unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Adim5Log.txt")
MAT = "/Game/_Project/Art/Materials/Kokpit/"
MESH = "/Game/Meshes/Cockpit/"
MPC = "/Game/_Project/Art/Materials/MPC_Cockpit"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MP = unreal.MaterialProperty
lines = []
def log(m):
    lines.append(str(m)); unreal.log("[A9] " + str(m))
def step(name, fn):
    try:
        r = fn(); log("OK    " + name); return r
    except Exception:
        log("HATA  " + name + "\n" + traceback.format_exc())
def LC(r, g, b): return unreal.LinearColor(r=r, g=g, b=b, a=1.0)
def find(label):
    for a in actors.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
def craft(): return find("Aether9_Test")
def attach(a):
    a.attach_to_actor(craft(), "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD,
                      unreal.AttachmentRule.KEEP_WORLD, False)
def mesh(n):
    for p in eal.list_assets(MESH + n, recursive=True, include_folder=False):
        a = eal.load_asset(p)
        if isinstance(a, unreal.StaticMesh) and a.get_name() == n:
            return a

TILES = [("LOW_FUEL", "LOW\nFUEL"), ("SINK_RATE", "SINK\nRATE"), ("CONTACT", "CONTACT"), ("PROG_ALARM", "PROG\nALARM"),
         ("GIMBAL_LOCK", "GIMBAL\nLOCK"), ("RCS_PRESS_LOW", "RCS\nPRESS"), ("BATT_LOW", "BATT\nLOW"), ("O2_LOW", "O2\nLOW")]

# ------------------------------------------------------------------ 1. cam mesh'i
def reimport():
    f = os.path.join(PROJ, "Kaynak_Varliklar", "Uretilen", "SM_A9_Uyari_Lens.glb")
    t = unreal.AssetImportTask()
    for k, v in (("filename", f), ("destination_path", MESH + "SM_A9_Uyari_Lens"), ("automated", True),
                 ("replace_existing", True), ("save", True)):
        t.set_editor_property(k, v)
    tools.import_asset_tasks([t])
    m = mesh("SM_A9_Uyari_Lens")
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    ns = m.get_editor_property("nanite_settings"); ns.set_editor_property("enabled", False)
    sms.set_nanite_settings(m, ns, apply_changes=True)
    sms.remove_collisions(m)
    eal.save_loaded_asset(m)
step("Uyarı camı (kutucuk dizini UV'de)", reimport)

# ------------------------------------------------------------------ 2. materyaller
class G:
    def __init__(self, name):
        self.m = eal.load_asset(MAT + name)
        mel.delete_all_material_expressions(self.m)
        self.m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
        self.x, self.y = -1800, 0
    def e(self, cls, **props):
        self.y += 80
        if self.y > 1500:
            self.y = 0; self.x += 240
        ex = mel.create_material_expression(self.m, cls, self.x, self.y)
        for k, v in props.items():
            ex.set_editor_property(k, v)
        return ex
    def c(self, a, b, pin="", out=""): mel.connect_material_expressions(a, out, b, pin)
    def const(self, v): return self.e(unreal.MaterialExpressionConstant, r=float(v))
    def scalar(self, n, v): return self.e(unreal.MaterialExpressionScalarParameter, parameter_name=n, default_value=float(v))
    def cpd(self, n, idx):
        return self.e(unreal.MaterialExpressionScalarParameter, parameter_name=n, default_value=0.0,
                      use_custom_primitive_data=True, primitive_data_index=idx)
    def vec(self, n, col): return self.e(unreal.MaterialExpressionVectorParameter, parameter_name=n, default_value=col)
    def op(self, cls, a, b=None, **props):
        ex = self.e(cls, **props)
        if a is not None: self.c(a, ex, "A")
        if b is not None: self.c(b, ex, "B")
        return ex
    def mul(self, a, b): return self.op(unreal.MaterialExpressionMultiply, a, b)
    def add(self, a, b): return self.op(unreal.MaterialExpressionAdd, a, b)
    def mulc(self, a, k): return self.op(unreal.MaterialExpressionMultiply, a, None, const_b=float(k))
    def addc(self, a, k): return self.op(unreal.MaterialExpressionAdd, a, None, const_b=float(k))
    def subc(self, a, k): return self.op(unreal.MaterialExpressionSubtract, a, None, const_b=float(k))
    def maxx(self, a, b): return self.op(unreal.MaterialExpressionMax, a, b)
    def minn(self, a, b): return self.op(unreal.MaterialExpressionMin, a, b)
    def one(self, cls, a):
        ex = self.e(cls); self.c(a, ex, ""); return ex
    def sat(self, a): return self.one(unreal.MaterialExpressionSaturate, a)
    def frac(self, a): return self.one(unreal.MaterialExpressionFrac, a)
    def absx(self, a): return self.one(unreal.MaterialExpressionAbs, a)
    def inv(self, a): return self.one(unreal.MaterialExpressionOneMinus, a)
    def floor(self, a): return self.one(unreal.MaterialExpressionFloor, a)
    def sqrt(self, a): return self.one(unreal.MaterialExpressionSquareRoot, a)
    def lerpc(self, alpha, ca, cb):
        ex = self.e(unreal.MaterialExpressionLinearInterpolate, const_a=float(ca), const_b=float(cb)); self.c(alpha, ex, "Alpha"); return ex
    def mask(self, a, r=False, g=False):
        ex = self.e(unreal.MaterialExpressionComponentMask, r=r, g=g, b=False, a=False); self.c(a, ex, ""); return ex
    def uv(self): return self.e(unreal.MaterialExpressionTextureCoordinate, coordinate_index=0)
    def mpc(self, pname):
        ex = self.e(unreal.MaterialExpressionCollectionParameter)
        ex.set_editor_property("collection", eal.load_asset(MPC)); ex.set_editor_property("parameter_name", pname); return ex
    def out(self, ex, prop): mel.connect_material_property(ex, "", prop)
    def done(self):
        mel.recompile_material(self.m); eal.save_loaded_asset(self.m)

def add_vertex_ao(m):
    X = lambda cls, x, y: mel.create_material_expression(m, cls, x, y)
    vc = X(unreal.MaterialExpressionVertexColor, -900, 1600)
    amin = X(unreal.MaterialExpressionScalarParameter, -900, 1700)
    amin.set_editor_property("parameter_name", "AOMin"); amin.set_editor_property("default_value", 0.025)
    mx = X(unreal.MaterialExpressionMax, -700, 1600)
    mel.connect_material_expressions(vc, "R", mx, "A"); mel.connect_material_expressions(amin, "", mx, "B")
    amt = X(unreal.MaterialExpressionScalarParameter, -700, 1750)
    amt.set_editor_property("parameter_name", "VertexAO"); amt.set_editor_property("default_value", 1.0)
    lp = X(unreal.MaterialExpressionLinearInterpolate, -500, 1600); lp.set_editor_property("const_a", 1.0)
    mel.connect_material_expressions(mx, "", lp, "B"); mel.connect_material_expressions(amt, "", lp, "Alpha")
    mel.connect_material_property(lp, "", MP.MP_AMBIENT_OCCLUSION)

def m_uyari():
    g = G("M_A9_Uyari")
    uv = g.uv(); U = g.mask(uv, r=True); V = g.mask(uv, g=True)
    idx = g.floor(U); u = g.frac(U)
    lit = None
    for k in range(8):
        sel = g.sat(g.inv(g.absx(g.subc(idx, k))))          # 1 yalnızca kutucuk k'da
        term = g.mul(g.cpd("Lit%d" % k, k), sel)
        lit = term if lit is None else g.add(lit, term)
    edge = g.minn(g.minn(u, g.inv(u)), g.minn(V, g.inv(V)))
    cell = g.sat(g.mulc(edge, 12))
    cu = g.subc(u, 0.5); cv = g.subc(V, 0.5)
    r = g.sqrt(g.add(g.mul(cu, cu), g.mul(cv, cv)))
    bright = g.mul(cell, g.addc(g.mulc(g.sat(g.inv(g.mulc(r, 1.6))), 0.35), 0.65))
    on = g.lerpc(lit, 0.012, 1.0)
    gate = g.e(unreal.MaterialExpressionLinearInterpolate, const_a=1.0); g.c(g.mpc("BusAGlow"), gate, "B"); g.c(g.scalar("UsePower", 1.0), gate, "Alpha")
    em = g.mul(g.mul(g.mul(g.mul(g.vec("LampColor", LC(1.0, 0.55, 0.1)), g.scalar("Strength", 2600.0)), bright), on), gate)
    g.out(em, MP.MP_EMISSIVE_COLOR)
    g.out(g.mul(g.vec("LensColor", LC(0.09, 0.04, 0.007)), cell), MP.MP_BASE_COLOR)
    g.out(g.const(0.1), MP.MP_ROUGHNESS)
    g.out(g.const(0.9), MP.MP_SPECULAR)
    add_vertex_ao(g.m)
    g.done()
step("M_A9_Uyari: kutucuk başına Custom Primitive Data", m_uyari)

def m_lamba():
    g = G("M_A9_Lamba")
    uv = g.uv(); cu = g.subc(g.mask(uv, r=True), 0.5); cv = g.subc(g.mask(uv, g=True), 0.5)
    r = g.sqrt(g.add(g.mul(cu, cu), g.mul(cv, cv)))
    glow = g.addc(g.mulc(g.sat(g.inv(g.mulc(r, 1.4))), 0.7), 0.3)
    gate = g.maxx(g.cpd("Lit0", 0), g.mpc("EmergencyLights"))   # MASTER ALARM ya da Bara A kaybı
    em = g.mul(g.mul(g.mul(g.vec("LampColor", LC(1.0, 0.04, 0.02)), g.scalar("Strength", 1800.0)), glow), gate)
    g.out(em, MP.MP_EMISSIVE_COLOR)
    g.out(g.vec("LensColor", LC(0.09, 0.005, 0.003)), MP.MP_BASE_COLOR)
    g.out(g.const(0.08), MP.MP_ROUGHNESS)
    g.out(g.const(0.9), MP.MP_SPECULAR)
    add_vertex_ao(g.m)
    g.done()
step("M_A9_Lamba: MASTER ALARM (CPD 0) + acil durum", m_lamba)

for n in ("MI_A9_Uyari", "MI_A9_Alarm"):
    mi = eal.load_asset(MAT + n)
    mel.update_material_instance(mi); eal.save_loaded_asset(mi)

def legend_mi():
    full = MAT + "MI_A9_UyariYazi"
    mi = eal.load_asset(full) if eal.does_asset_exist(full) else tools.create_asset(
        "MI_A9_UyariYazi", MAT[:-1], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", eal.load_asset(MAT + "M_A9_DSKYYazi"))
    mel.set_material_instance_scalar_parameter_value(mi, "Strength", 6.0)
    mel.update_material_instance(mi); eal.save_loaded_asset(mi)
    return mi

# ------------------------------------------------------------------ 3. sahne
def text_actor(label, parent_t, parent_rot, local, text, size, mi, color):
    a = actors.spawn_actor_from_class(unreal.TextRenderActor, parent_t.transform_location(unreal.Vector(*local)),
                                      unreal.MathLibrary.compose_rotators(unreal.Rotator(roll=0, pitch=0, yaw=180), parent_rot))
    a.set_actor_label(label)
    tr = a.text_render
    tr.set_editor_property("text", unreal.Text(text))
    tr.set_editor_property("world_size", size)
    tr.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    tr.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    tr.set_editor_property("text_render_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    tr.set_text_material(mi)
    tr.set_editor_property("cast_shadow", False)
    tr.set_mobility(unreal.ComponentMobility.MOVABLE)
    attach(a)

def panels():
    cls = unreal.load_class(None, "/Script/Aether9.CockpitAnnunciatorPanel")
    mi_legend = legend_mi()
    for a in actors.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith("K3D_UyariYazi_") or lab in ("K3D_AlarmYazi",):
            actors.destroy_actor(a)
    # Uyarı matrisi
    src = find("K3D_UyariMatrisi") or find("K3D_UyariPanel")
    t, rot = src.get_actor_transform(), src.get_actor_rotation()
    loc = src.get_actor_location()
    actors.destroy_actor(src)
    p = actors.spawn_actor_from_class(cls, loc, rot)
    p.set_actor_label("K3D_UyariPanel")
    pm = p.get_editor_property("panel_mesh")
    pm.set_editor_property("static_mesh", mesh("SM_A9_Uyari_Lens")); pm.set_material(0, eal.load_asset(MAT + "MI_A9_Uyari"))
    p.set_editor_property("use_custom_primitive_data", True)
    p.set_editor_property("tiles", [unreal.AnnunciatorTile(warning_id=wid, material_slot=k, flash=False) for k, (wid, _) in enumerate(TILES)])
    attach(p)
    for k, (wid, legend) in enumerate(TILES):
        row, col = divmod(k, 4)
        text_actor("K3D_UyariYazi_%d" % k, t, rot, (-0.12, -12 + col * 8, 3.5 - row * 7), legend, 1.25, mi_legend, (255, 214, 150))
    # MASTER ALARM
    src = find("K3D_AnaAlarm") or find("K3D_AnaAlarmPanel")
    t2, rot2, loc2 = src.get_actor_transform(), src.get_actor_rotation(), src.get_actor_location()
    actors.destroy_actor(src)
    a = actors.spawn_actor_from_class(cls, loc2, rot2)
    a.set_actor_label("K3D_AnaAlarmPanel")
    am = a.get_editor_property("panel_mesh")
    am.set_editor_property("static_mesh", mesh("SM_A9_Alarm_Lens")); am.set_material(0, eal.load_asset(MAT + "MI_A9_Alarm"))
    a.set_editor_property("use_custom_primitive_data", True)
    a.set_editor_property("tiles", [unreal.AnnunciatorTile(warning_id="MASTER_ALARM", material_slot=0, flash=True)])
    attach(a)
    text_actor("K3D_AlarmYazi", t2, rot2, (-0.75, 0, 0), "MASTER\nALARM", 1.25, mi_legend, (255, 150, 140))
    log("      8 uyarı kutucuğu: " + ", ".join(w for w, _ in TILES) + " | MASTER ALARM yanıp söner")
step("Uyarı paneli ve MASTER ALARM -> ACockpitAnnunciatorPanel", panels)

def misc():
    l = find("K3D_Isik_UyariMatrisi")
    if l:
        l.get_component_by_class(unreal.LocalLightComponent).set_editor_property("intensity", 2.0)
    d = find("K3D_DSKY_Yazi")
    if d:
        d.set_editor_property("auto_start_monitor", False)
    log("      DSKY açılış izlemesi kapalı (ekranı program ister), matris dolgu ışığı 2 cd")
step("Diğer", misc)

def save():
    log("      seviye kaydı: %s" % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
step("Kaydet", save)
log("BITTI")
with open(LOG, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
