# a9_oc_mesh.py'nin ikinci yarısı: birleştirme, yön, ışık pişirme, FBX.
RENK = {'OC_Duvar': (.34, .345, .33), 'OC_Kaburga': (.42, .42, .40), 'OC_Folyo': (.52, .51, .48), 'OC_Zemin': (.13, .13, .125), 'OC_Koyu': (.03, .03, .03), 'OC_Kapak': (.36, .37, .34), 'OC_Kutu': (.40, .41, .37), 'OC_Kirmizi': (.40, .04, .02), 'OC_Yesil': (.05, .2, .06), 'OC_Etiket': (.6, .58, .5), 'OC_Pano': (.32, .24, .16), 'OC_Alu': (.5, .5, .5), 'OC_Kablo': (.025, .025, .025), 'OC_KabloK': (.22, .04, .02), 'MB_Cam': (.02, .02, .02),
        'OE_Masa': (.22, .225, .215), 'OE_MasaK': (.05, .05, .05), 'OE_Alu': (.45, .45, .44), 'OE_Kasa': (.52, .49, .40), 'OE_Siyah': (.03, .03, .03), 'OE_Tus': (.07, .07, .065), 'OE_Etiket': (.6, .56, .46), 'OE_Kagit': (.72, .70, .62), 'OE_Kagit2': (.62, .57, .46), 'OE_Ekran': (.02, .03, .01), 'OE_Bakalit': (.07, .03, .018), 'OE_Bej': (.42, .38, .30), 'OE_Pirinc': (.40, .30, .16), 'OE_Deri': (.045, .047, .040), 'OE_Sandik': (.36, .34, .24), 'OE_KabloK': (.22, .04, .02), 'OE_Kalem': (.50, .28, .04), 'OE_Kapak0': (.13, .03, .018), 'OE_Kapak1': (.09, .06, .025), 'OE_Kapak2': (.03, .045, .06), 'OE_Radar': (.02, .03, .01), 'OE_Cizim': (.70, .68, .60)}
IS_ = {'OC_Isik': ((1., .955, .87), 48.), 'OC_Isik2': ((1., .6, .2), 2.), 'OE_Ampul': ((1., .74, .42), 110.), 'OE_LAmber': ((1., .5, .1), .6), 'OE_LKirmizi': ((1., .08, .03), .6), 'OE_LYesil': ((.2, 1., .3), .6), 'OE_Ekran': ((.75, 1., .25), .55)}
SC = bpy.context.scene; SC.render.engine = 'CYCLES'; SC.cycles.device = 'CPU'; w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
for m in bpy.data.materials:
    m.use_nodes = True; T = m.node_tree; T.nodes.clear(); o = T.nodes.new('ShaderNodeOutputMaterial')
    if m.name in IS_: b = T.nodes.new('ShaderNodeEmission'); b.inputs[0].default_value = (*IS_[m.name][0], 1); b.inputs[1].default_value = IS_[m.name][1]
    elif m.name == 'MB_Cam': b = T.nodes.new('ShaderNodeBsdfTransparent')
    else: b = T.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value = (*RENK[m.name], 1)
    T.links.new(b.outputs[0], o.inputs[0])
# pencereden giren güneşli zemin ışığı: dışarıda yumuşak parlak levha
g = k((.52, 4.6, .3), (5, .02, 1.6), 'DIS', pah=0); m = bpy.data.materials['DIS']; m.use_nodes = True; T = m.node_tree; T.nodes.clear(); o = T.nodes.new('ShaderNodeOutputMaterial'); b = T.nodes.new('ShaderNodeEmission'); b.inputs[0].default_value = (1, .97, .92, 1); b.inputs[1].default_value = 5.; T.links.new(b.outputs[0], o.inputs[0])
_q = open(os.path.join(BURA, 'a9_ln_mesh.py'), encoding='utf-8').read(); exec(_q[_q.index('def birles(L, ad):'):_q.index('kb = birles(')]); exec(_q[_q.index('def ada(o):'):_q.index('AD = ada(kb)')])
kb = birles(KABUK, 'SM_OC_Ic'); es = birles(ESYA, 'SM_OC_Esya'); a2 = birles(A2.L, 'SM_OC_Asama2')
MER = Vector((0, 0, 1.2))
def yonle(o, icbukey):
    """kapalı parçalar dışa; açık levhalar odanın ortasına bakar"""
    bpy.context.view_layer.objects.active = o; [x.select_set(False) for x in bpy.context.selected_objects]; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    AD = ada(o); b = bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table(); acik = {AD[e.link_faces[0].index] for e in b.edges if len(e.link_faces) == 1}; oy = {}; mer = {}
    for f in b.faces:
        if AD[f.index] in acik: c = f.calc_center_median(); t = mer.setdefault(AD[f.index], [Vector(), 0]); t[0] += c; t[1] += 1
    for f in b.faces:
        a = AD[f.index]
        if a in acik: d = (MER if icbukey else Vector((-.1, .45, 1.45)))-f.calc_center_median(); oy[a] = oy.get(a, 0)+f.normal.dot(d.normalized())*f.calc_area()
    bmesh.ops.reverse_faces(b, faces=[f for f in b.faces if AD[f.index] in acik and oy[AD[f.index]] < 0]); b.to_mesh(o.data); b.free()
yonle(kb, True); yonle(es, False); yonle(a2, False)
def bol(o, L):
    b = bmesh.new(); b.from_mesh(o.data)
    for _ in range(4):
        e = [e for e in b.edges if e.calc_length() > L]
        if not e: break
        bmesh.ops.subdivide_edges(b, edges=e, cuts=1, use_grid_fill=True)
    b.to_mesh(o.data); b.free()
bol(es, .16); bol(a2, .20)
BOY = 1024 if TASLAK else 2048; kb.data.materials
l1 = kb.data.uv_layers.new(name='UV1'); kb.data.uv_layers.active = l1; bpy.context.view_layer.objects.active = kb; [x.select_set(False) for x in bpy.context.selected_objects]; kb.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.05, island_margin=2/BOY, area_weight=.4, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=2/BOY, rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
im = bpy.data.images.new('isik', BOY, BOY, float_buffer=True, alpha=False)
for m in kb.data.materials: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
SC.cycles.samples = 24 if TASLAK else 64; SC.cycles.use_denoising = False; SC.cycles.max_bounces = 8; SC.cycles.diffuse_bounces = 8; SC.cycles.sample_clamp_indirect = 4
import time
def gizle(L, v): 
    for o in L: o.hide_render = v
bk = SC.render.bake; bk.use_pass_direct = True; bk.use_pass_indirect = True; bk.use_pass_color = False; bk.margin = 4; bk.margin_type = 'EXTEND'
gizle([a2], True); t0 = time.time(); bpy.ops.object.bake(type='DIFFUSE'); print('kabuk pişti %.0f sn' % (time.time()-t0), flush=True)
Q = np.array(im.pixels[:], dtype=np.float32).reshape(BOY, BOY, -1)[..., :3]; np.save('/tmp/oc_ham.npy', Q); import cv2; exec(open(os.path.join(BURA, 'a9_oc_suz.py'), encoding='utf-8').read()); suz2(Q, UST, OUT+'/Dokular/T_OC_Isik.png'); print('ışık ort %.2f, %%99 %.2f' % (Q[Q.sum(2) > 0].mean(), np.percentile(Q, 99)))
bk.target = 'VERTEX_COLORS'; SC.cycles.samples = 48 if TASLAK else 256
for o, v in ((es, True), (a2, False)):
    gizle([a2], v); ca = o.data.color_attributes.new('isik', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = ca; [x.select_set(False) for x in bpy.context.selected_objects]; o.select_set(True); bpy.context.view_layer.objects.active = o; t0 = time.time(); bpy.ops.object.bake(type='DIFFUSE'); print(o.name, 'pişti %.0f sn' % (time.time()-t0), len(o.data.vertices), flush=True)
    q = np.zeros(len(o.data.vertices)*4, dtype=np.float32); ca.data.foreach_get('color', q); q = q.reshape(-1, 4)[:, :3]; L = q @ np.array([.3, .59, .11]); sic = np.clip(q[:, 0]/np.maximum(q[:, 2], 1e-4)-1, 0, 2)/2; E1 = np.clip(np.sqrt(L/UST), 0, 1)
    u = o.data.uv_layers.new(name='UV1'); vi = np.zeros(len(o.data.loops), dtype=np.int32); o.data.loops.foreach_get('vertex_index', vi); u.data.foreach_set('uv', np.stack([E1[vi], sic[vi]], 1).astype(np.float32).ravel())
bpy.data.objects.remove(g)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/ops.blend')
for o in (kb, es, a2):
    [o.data.color_attributes.remove(c) for c in list(o.data.color_attributes)]; o.hide_render = False; o.data.uv_layers.active_index = 0; [x.select_set(False) for x in bpy.context.selected_objects]; o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=OUT+'/Modeller/'+o.name+'.fbx', use_selection=True, mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False); print(o.name, sum(len(p.vertices)-2 for p in o.data.polygons), [m.name for m in o.data.materials])
