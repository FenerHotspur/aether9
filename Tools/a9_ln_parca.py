# Seyir odasında ele alınan eşyalar: fincanlar ve satranç taşları ortak modelden çıkarılır, tek tek model olur.
#   python3 Tools/a9_ln_parca.py Kaynak_Varliklar/Moonbase <PolyHaven> <a9_ln_mesh.py'nin bıraktığı .blend>
# Yerler oyun koduna yazılır: Source/Aether9/Private/Moonbase/A9LoungeProps.inl
import sys, os, json, math
OUT, PH, BL = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])+'/', sys.argv[3]; BURA = os.path.dirname(os.path.abspath(__file__))
import bpy, bmesh
from mathutils import Matrix, Vector
bpy.ops.wm.open_mainfile(filepath=BL); es = bpy.data.objects['SM_MB_LOUNGE_Esya']; me = es.data; ad = [m.name for m in me.materials]
ZM = .30+.491*.84; TAS = Matrix.Translation((1.30, .02, ZM)) @ Matrix.Rotation(math.pi/2-.12, 4, 'Z') @ Matrix.Scale(.72, 4)   # a9_ln_mesh.py ile aynı
b = bmesh.new(); b.from_mesh(me); sil = [f for f in b.faces if ad[f.material_index].startswith('PH_chess_set_pieces')]
def ada(f0):
    s = {f0}; q = [f0]
    while q:
        for e in q.pop().edges:
            for f in e.link_faces:
                if f not in s: s.add(f); q.append(f)
    return s
kalan = {f for f in b.faces if ad[f.material_index] == 'PH_tea_set_01'}
while kalan:
    a = ada(next(iter(kalan))); kalan -= a; zs = [v.co.z for f in a for v in f.verts]
    if max(zs)-min(zs) > .03: sil += list(a)      # yüksek parça fincandır, alçak parça tabak
# tahta dört köşeli tek yüzdür: köşe ışığı üçgen gölge yapıyordu. Işığını yanındaki masadan alır.
u1 = b.loops.layers.uv['UV1']; masa = sorted((l[u1].uv.x, l[u1].uv.y) for f in b.faces if ad[f.material_index] == 'PH_coffee_table_round_01' and f.normal.z > .9 for l in f.loops); mo = masa[len(masa)//2]
for f in b.faces:
    if ad[f.material_index] == 'PH_chess_set_board':
        for l in f.loops: l[u1].uv = (mo[0]*(1. if f.normal.z > .5 else .62), mo[1])
print('silinen yüz', len(sil)); bmesh.ops.delete(b, geom=sil, context='FACES'); b.to_mesh(me); b.free()
def disa(o, n):
    [x.select_set(False) for x in bpy.context.selected_objects]; o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.export_scene.fbx(filepath=OUT+'/Modeller/'+n+'.fbx', use_selection=True, mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False)
disa(es, 'SM_MB_LOUNGE_Esya'); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
def oku(k, sec):
    g = PH+k+'/_p.gltf'; j = json.load(open(PH+k+'/'+k+'.gltf'))
    for m in j['materials']: m['pbrMetallicRoughness'] = {}; [m.pop(q, None) for q in ('normalTexture', 'occlusionTexture', 'emissiveTexture', 'extensions')]
    [j.pop(q, None) for q in ('images', 'textures', 'samplers', 'extensionsUsed', 'extensionsRequired')]; json.dump(j, open(g, 'w')); once = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=g); os.remove(g)
    return [o for o in bpy.data.objects if o not in once and o.type == 'MESH' and sec(o.name)]
def model(o, n, olcek, don, hedef, orta=True):
    m = o.data.copy(); m.transform(Matrix.Rotation(don, 4, 'Z') @ Matrix.Scale(olcek, 4)); x = bpy.data.objects.new(n, m); m.name = n; bpy.context.collection.objects.link(x)
    for mt in list(m.materials): pass
    k = m.materials[0].name.split('.')[0]; m.materials.clear(); m.materials.append(bpy.data.materials.get('PH_'+k) or bpy.data.materials.new('PH_'+k)); [setattr(p, 'material_index', 0) for p in m.polygons]
    [y.select_set(False) for y in bpy.context.selected_objects]; x.select_set(True); bpy.context.view_layer.objects.active = x; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.modifier_add(type='TRIANGULATE'); bpy.ops.object.modifier_apply(modifier=x.modifiers[0].name)
    if len(m.polygons) > hedef: d = x.modifiers.new('d', 'DECIMATE'); d.ratio = hedef/len(m.polygons); bpy.ops.object.modifier_apply(modifier='d')
    m = x.data; [setattr(p, 'use_smooth', True) for p in m.polygons]; m.set_sharp_from_angle(angle=.8); V = [v.co for v in m.vertices]; c = Vector(((min(v.x for v in V)+max(v.x for v in V))/2, (min(v.y for v in V)+max(v.y for v in V))/2, (min(v.z for v in V)+max(v.z for v in V))/2)); m.transform(Matrix.Translation(-c))
    m.uv_layers[0].name = 'UV0'; [m.uv_layers.remove(u) for u in list(m.uv_layers)[1:]]; u = m.uv_layers.new(name='UV1').data
    # odanın içinde yer değiştirir: ışığı yönüne göre yaklaşık (tavandan geniş, zeminden seken)
    for p in m.polygons:
        for l in p.loop_indices: nz = m.vertices[m.loops[l].vertex_index].normal.z; u[l].uv = (math.sqrt((.62+.42*nz)/4.), .16)
    m.uv_layers.active_index = 0; disa(x, n); print(n, len(m.polygons)); bpy.data.objects.remove(x); return c
R = []; ds = math.pi/2-.12; L = oku('chess_set', lambda n: n.startswith('piece_')); T = {}
for o in L:
    p = o.name.split('.')[0].split('_'); tur = '_'.join(p[1:3]); n = 'SM_LN_Tas_'+tur
    if tur not in T: T[tur] = model(o, n, .72, ds, 1100)
    w = TAS @ o.matrix_world.translation; R.append((n, w+T[tur], 1))
f = oku('tea_set_01', lambda n: 'cup_small_01' in n)[0]; c = model(f, 'SM_LN_Fincan', .72, 0, 3000)
for s in (-1, 1): R.append(('SM_LN_Fincan', Vector((1.02, s*.36, ZM+.007+c.z)), 0))
with open(os.path.join(BURA, '..', 'Source/Aether9/Private/Moonbase/A9LoungeProps.inl'), 'w', encoding='utf-8') as h:
    h.write('// Tools/a9_ln_parca.py yazar. Model, oda yerelinde merkez (cm), malzeme (0 seramik, 1 taş).\n'); [h.write('{ TEXT("%s"), FVector(%.2f, %.2f, %.2f), %d },\n' % (n, p.x*100, -p.y*100, p.z*100, m)) for n, p, m in R]
print(len(R), 'parça')
