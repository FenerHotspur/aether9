# Lastikle tutturulmuş rulo gazete: sarımı uçlardan görünür, dış yüzünde sütunlar ve başlık lekesi.  python3 Tools/insan/gz_rulo.py <çıktı.fbx>
import bpy, sys, numpy as np
r = np.random.default_rng(3); L = 29.; n = 150; t = np.linspace(0, 6.2*2*np.pi, n); R = .75+1.75*(t/t[-1])**.9; ez = 1-.10*np.exp(-((np.arange(23)/22-.5)/.07)**2)      # lastik ortayı sıkar
X = np.linspace(-L/2, L/2, 23); P = []; C = []
for j, x in enumerate(X):
    kay = .35*np.sin(t*.31+x*.2)*(abs(x) > 12)
    for i in range(n): P.append((x+kay[i], R[i]*ez[j]*np.cos(t[i])*1.06, R[i]*ez[j]*np.sin(t[i])*.94))
F = [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(22) for i in range(n-1)]
bpy.ops.wm.read_factory_settings(use_empty=True); m = bpy.data.meshes.new('SM_GZ_Rulo'); m.from_pydata(P, [], F); m.update()
K = []
for f in m.polygons:
    j, i = divmod(f.vertices[0], n); kg = np.array([.56, .53, .45])*r.uniform(.93, 1.02)
    if i > n-27: sat = (i % 3 != 0) and (j % 7 not in (0,)); kg = kg*(.62 if sat and r.random() < .85 else 1.); kg = kg*(.30 if n-24 < i < n-20 and 3 < j < 19 and r.random() < .7 else 1.)      # dış yüz: sütunlar, başlık
    K += [np.r_[kg, 1.]]*f.loop_total
a = m.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); a.data.foreach_set('color', np.array(K, np.float32).ravel()); m.polygons.foreach_set('use_smooth', [True]*len(m.polygons))
def ekle(o): bpy.context.scene.collection.objects.link(o); o.select_set(True); bpy.context.view_layer.objects.active = o
o = bpy.data.objects.new('SM_GZ_Rulo', m); ekle(o); o.modifiers.new('K', 'SOLIDIFY').thickness = .07
bpy.ops.mesh.primitive_torus_add(major_radius=2.38, minor_radius=.13, major_segments=28, minor_segments=6, rotation=(0, np.pi/2, 0)); b = bpy.context.object; b.scale = (.94, 1.06, 1.6); a = b.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); a.data.foreach_set('color', np.tile(np.array([.34, .20, .09, 1], np.float32), len(b.data.loops)))
o.select_set(True); bpy.context.view_layer.objects.active = o
for q in (o, b):
    bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); bpy.context.view_layer.objects.active = q; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for md in list(q.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
bpy.ops.object.select_all(action='DESELECT'); b.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); o.data.uv_layers.new(name='UV')
# çarpışma: sekizgen silindir (UCX), yuvarlanır ama yuvarlak top gibi kaçmaz
bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=2.45, depth=L, rotation=(0, np.pi/2, 0)); u = bpy.context.object; u.name = 'UCX_SM_GZ_Rulo_01'; bpy.ops.object.transform_apply(rotation=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.fbx(filepath=sys.argv[1], use_selection=True, colors_type='LINEAR', axis_forward='-Y', axis_up='Z', global_scale=.01, apply_unit_scale=False, apply_scale_options='FBX_SCALE_NONE', mesh_smooth_type='FACE', bake_anim=False, path_mode='STRIP'); print('rulo', sum(len(p.vertices)-2 for p in o.data.polygons))
