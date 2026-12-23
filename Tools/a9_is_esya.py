# Meridian istasyonunun eşyaları: Poly Haven (CC0) modelleri bölümlerin içine yerleştirilir; her bölümün eşyası tek modeldir (SM_IS_Esya_*).
#   python3 Tools/a9_is_esya.py Kaynak_Varliklar/Station Kaynak_Varliklar/Indirilen/PolyHaven
# Modelleri Tools/a9_ph_indir.py indirir. Koordinatlar a9_is_mesh.py ile aynıdır: bölüm +X yönünde, metre.
import sys, os
OUT = os.path.abspath(sys.argv[1]); PH = os.path.abspath(sys.argv[2]) + '/'; sys.argv = [sys.argv[0], OUT]
_b = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_b, 'a9_is_mesh.py'), encoding='utf-8').read().split('def giysi(')[0])
SABLON = {}; HEDEF = {'vintage_radio_transceiver': 9000, 'Camera_01': 5000, 'binoculars': 5000, 'power_box_01': 5000, 'industrial_microscope': 6000, 'metal_tool_chest': 6000, 'metal_toolbox': 6000, 'retro_multimeter': 5000, 'vintage_spacecraft_instrument': 7000, 'korean_fire_extinguisher_01': 5000, 'small_lpg_tank': 5000, 'adjustable_wrench': 1800, 'combination_wrench': 900, 'Drill_01': 2200, 'fire_alarm': 1600, 'industrial_pastic_container': 3500}
ATLA = ('paper',)   # gerçek ürün etiketi oyunda yer almaz
def oku(ad):
    """gltf'yi dokusuz okur, tek ağ yapar, hedef üçgen sayısına indirir. Malzeme adı PH_<ad>; cam yüzeyler istasyon camı olur."""
    j = json.load(open(PH+ad+'/'+ad+'.gltf')); cam = {m['name'] for m in j['materials'] if m.get('alphaMode') == 'BLEND'}
    for m in j['materials']: m['pbrMetallicRoughness'] = {}; [m.pop(q, None) for q in ('normalTexture', 'occlusionTexture', 'emissiveTexture', 'extensions')]
    [j.pop(q, None) for q in ('images', 'textures', 'samplers')]; g = PH+ad+'/_yalin.gltf'; json.dump(j, open(g, 'w'))
    once = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=g); os.remove(g); yeni_ = [o for o in bpy.data.objects if o not in once]
    V, F, U, MI, adlar = [], [], [], [], []
    for o in yeni_:
        if o.type != 'MESH' or o.name.startswith('Icosphere'): continue
        me = o.data; me.calc_loop_triangles(); b = len(V); V += [o.matrix_world @ v.co for v in me.vertices]; uv = me.uv_layers[0].data
        for t in me.loop_triangles:
            n = me.materials[t.material_index].name.split('.')[0]
            if any(a in n for a in ATLA): continue
            n = 'IS_Cam' if n in cam or n == 'Camera_01_lens' else 'PH_'+n
            if n not in adlar: adlar.append(n)
            F.append([b+i for i in t.vertices]); U.append([tuple(uv[l].uv) for l in t.loops]); MI.append(adlar.index(n))
    [bpy.data.objects.remove(o) for o in yeni_]
    me = bpy.data.meshes.new('ph_'+ad); me.from_pydata([tuple(v) for v in V], [], F); [me.materials.append(mat_(n)) for n in adlar]; q = me.uv_layers.new(name='UV0').data
    for p, u, m in zip(me.polygons, U, MI): p.material_index = m; p.use_smooth = True; [setattr(q[l], 'uv', x) for l, x in zip(p.loop_indices, u)]
    o = bpy.data.objects.new('ph', me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; h = HEDEF.get(ad, 4500); o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT')
    n0 = len(me.polygons)
    if n0 > h: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = h/n0; bpy.ops.object.modifier_apply(modifier='d')
    try: o.data.set_sharp_from_angle(angle=.7)
    except Exception: pass
    SON = o.data.copy(); SON.use_fake_user = True; bpy.data.objects.remove(o); print(ad, n0, len(SON.polygons), adlar); SABLON[ad] = SON
def e(ad, c, rz=0., rot=None, ol=1.):
    """eşyayı koyar: c taban noktası (model kökeni), rz düşey dönüş (0 = ön yüz -Y)"""
    if ad not in SABLON: oku(ad)
    o = bpy.data.objects.new('e', SABLON[ad].copy()); bpy.context.collection.objects.link(o); E = __import__('mathutils').Euler(rot or (0, 0, rz)).to_matrix().to_4x4()
    o.matrix_world = Matrix.Translation(c) @ E @ Matrix.Scale(ol, 4); return o
def raf(x, y, z, w, d): k((x, y, z-.02), (w, d, .04), 'IS_Alu', pah=.008); [k((x+a*(w/2-.05), y+(.04 if y > 0 else -.04), z-.12), (.03, d-.08, .16), 'IS_Alu', pah=.006) for a in (-1, 1)]
def kemer(c, s): x, y, z = c; w, d, h = s; [k((x, y+a*(d/2+.004), z+h/2), (.045, .006, h), 'IS_Kumas', pah=0) for a in (-1, 1)]; k((x, y, z+h+.004), (.045, d+.012, .006), 'IS_Kumas', pah=0); k((x, y+(-1 if y > 0 else 1)*(d/2+.012), z+h*.6), (.07, .016, .05), 'IS_Alu', pah=.004)
def alarm(y, z, x=2.225): k((x, y, z), (.03, .16, .20), 'IS_Beyaz', pah=.006); e('fire_alarm', (x+.045, y, z), pi/2)
def sondurucu(x, s, z=-1.18): y = s*1.45; k((x, y+s*.16, z+.36), (.34, .03, .62), 'IS_Kirmizi', pah=.01); e('korean_fire_extinguisher_01', (x, y, z), 0 if s > 0 else pi); [k((x, y-s*.0, z+h), (.30, .30, .03), 'IS_Alu', pah=.006) for h in ()]
def ayar(ad, yon):
    M = {'-x': Matrix.Rotation(pi, 4, 'Z'), '+y': Matrix.Rotation(pi/2, 4, 'Z'), '-y': Matrix.Rotation(-pi/2, 4, 'Z'), '+z': Matrix.Rotation(-pi/2, 4, 'Y'), '-z': Matrix.Rotation(pi/2, 4, 'Y')}[yon]
    for o in list(bpy.context.scene.objects): o.matrix_world = M @ o.matrix_world
    for m in list(SABLON): SABLON.pop(m).use_fake_user = False
    yaz(ad)
Z0 = -1.22
# komuta: telsiz masası, uzay aracı göstergesi, söndürücü, sigorta kutusu, alarm
temizle(); raf(6.55, -1.48, -.62, .86, .50); e('vintage_radio_transceiver', (6.58, -1.46, -.62), pi); k((4.15, 1.72, -.19), (.60, .16, .40), 'IS_Beyaz', pah=.02); e('vintage_spacecraft_instrument', (4.15, 1.54, -.19)); sondurucu(4.15, 1)
k((4.15, -1.72, -.25), (.62, .10, .70), 'IS_Beyaz', pah=.02); e('power_box_01', (4.10, -1.62, -.25), pi); alarm(-.82, .62); e('cassette_player', (6.74, 1.40, -.46)); ayar('SM_IS_Esya_Komuta', '-x')
# yaşam: pencerenin altında televizyon, masada kasetçalar, dürbün
temizle(); raf(11.22, 1.45, -.45, .80, .52); e('television_02', (11.22, 1.42, -.45)); kemer((11.22, 1.45, -.45), (.41, .30, .415)); e('cassette_player', (14.52, 1.42, -.21)); e('Camera_01', (13.66, 1.30, -.29), .5); e('industrial_pastic_container', (14.8, -.86, Z0), pi/2); ayar('SM_IS_Esya_Yasam', '-x')
# yakıt: basınçlandırma tüpleri, ölçü aleti, söndürücü, alarm
temizle(); [e('small_lpg_tank', (x, 1.42, Z0), pi) for x in (6.45, 6.95)]; k((6.7, 1.66, -.72), (1.1, .04, .10), 'IS_Alu'); [setattr(torus('kk%d' % i, .212, .012, 28, 6, ['IS_Kumas']), 'location', (x, 1.42, z)) for i, (x, z) in enumerate(((6.45, -1.02), (6.95, -1.02), (6.45, -.86), (6.95, -.86)))]; raf(5.35, 1.45, -1.02+.62-.02, .5, .30) if 0 else None
sondurucu(6.72, -1); alarm(-.82, .62); ayar('SM_IS_Esya_Yakit', '+y')
# kargo: yer kutuları, söndürücü yok (raflar dolu), alarm
temizle(); e('industrial_pastic_container', (8.52, .86, Z0), pi/2); e('industrial_pastic_container', (8.52, .86, Z0+.43), pi/2); kemer((8.52, .86, Z0), (.5, .48, .86)); e('metal_toolbox', (8.50, -.84, Z0), pi/2); alarm(-.82, .62); ayar('SM_IS_Esya_Kargo', '-y')
# atölye: tezgâh üstü ve askı panosu
temizle(); T = -.36; e('bench_vice_01', (2.86, -1.36, T), pi); e('retro_multimeter', (3.42, -1.46, T), pi); e('industrial_microscope', (4.02, -1.52, T), pi); e('metal_toolbox', (4.70, -1.44, T), pi); e('Drill_01', (5.30, -1.42, T), .5); e('measuring_tape_01', (5.62, -1.36, T), 2.6); e('pastic_torch_6v', (5.88, -1.44, T+.07), pi)
P_ = -1.675; [e('adjustable_wrench', (2.80+i*.16, P_, .42-.02*i), 0., None, 1.-.14*i) for i in range(4)]; [e('combination_wrench', (3.60+i*.13, P_, .52), 0., (pi/2, 0, 0), 1.-.11*i) for i in range(6)]; e('Drill_01', (4.75, P_+.04, .30), 0.); [e('adjustable_wrench', (5.05+i*.18, P_, .44), 0., None, .9) for i in range(2)]; e('measuring_tape_01', (5.55, P_+.02, .36), pi/2)
e('metal_tool_chest', (6.50, -1.42, Z0), pi); alarm(-.82, .62); ayar('SM_IS_Esya_Atolye', '+z')
# kubbe: dürbün ve fotoğraf makinesi duvarda, elin altında
temizle()
for ad, a, y in (('binoculars', pi/6+pi/3, 0.), ('Camera_01', pi/6+pi, 0.)):   # taban dışa, üst eksene bakar; ön yüz geçide (-X)
    R_ = Matrix(((0, S(a), -C(a)), (0, -C(a), -S(a)), (0, 0, 0))); d = Vector((0, C(a), S(a))); u = -d; y_ = Vector((1, 0, 0)); x_ = y_.cross(u); M = Matrix((x_, y_, u)).transposed(); E_ = M.to_euler(); e(ad, tuple(Vector((2.52, 0, 0))+d*1.335), 0., tuple(E_))
ayar('SM_IS_Esya_Kubbe', '-z')
json.dump(TOPLAM, open(OUT+'/Modeller/ucgen_esya.json', 'w'), indent=1); print(TOPLAM)
