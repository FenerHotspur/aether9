# önizleme: modeller sıralanır, tek kare
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=True;S.view_settings.view_transform='Standard'
im=bpy.data.images.load(os.path.abspath(D+'Doku/T_A9_PK_Atlas.png'));im.alpha_mode='CHANNEL_PACKED';ya=bpy.data.images.load(os.path.abspath(D+'Doku/T_A9_PK_Yaprak.png'));ek_=bpy.data.images.load(os.path.abspath(D+'Doku/T_A9_PK_Ekran.png'))
for m in bpy.data.materials:
    m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');b=t.nodes.new('ShaderNodeBsdfPrincipled');i=t.nodes.new('ShaderNodeTexImage');i.image=ya if 'Foliage' in m.name else ek_ if 'Screen' in m.name else im;t.links.new(b.outputs[0],o.inputs[0]);b.inputs['Roughness'].default_value=.5
    if 'Glass' in m.name: b.inputs['Base Color'].default_value=(.75,.85,.88,1);b.inputs['Alpha'].default_value=.18;continue
    t.links.new(i.outputs[0],b.inputs['Base Color'])
    if 'Foliage' in m.name: t.links.new(i.outputs[1],b.inputs['Alpha'])
    if 'Screen' in m.name: t.links.new(i.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.2
ks=int(os.environ.get('KS','6'));y0=0;X=0;sat=0;hx=0
for k,(ad,o) in enumerate(OB):
    bb=[V(c) for c in o.bound_box];w=max(c.y for c in bb)-min(c.y for c in bb);d=max(c.x for c in bb)-min(c.x for c in bb)
    if k%ks==0 and k: sat-=hx+float(os.environ.get('AR','130'));X=0;hx=0
    o.location=(sat,-(X+w/2)-((max(c.y for c in bb)+min(c.y for c in bb))/2),0);X+=w+float(os.environ.get('BO','35'));hx=max(hx,d)
ex=max(-o.location.y for _,o in OB)+90;pl=bpy.data.meshes.new('z');pl.from_pydata([(-3000,-3000,0),(3000,-3000,0),(3000,3000,0),(-3000,3000,0)],[],[(0,1,2,3)]);bpy.context.collection.objects.link(bpy.data.objects.new('z',pl))
w=bpy.data.worlds.new('g');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.78,.82,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
L=bpy.data.lights.new('G','SUN');L.energy=2.4;L.angle=.2;lo=bpy.data.objects.new('G',L);S.collection.objects.link(lo);lo.rotation_euler=V((-.6,.5,-.75)).to_track_quat('-Z','Y').to_euler()
ca=bpy.data.cameras.new('K');co=bpy.data.objects.new('K',ca);S.collection.objects.link(co);S.camera=co;ca.clip_end=9000;ca.angle=math.radians(28);W=ex;c=V((sat/2,-W/2+40,70));uz=float(os.environ.get('UZ','2.3'))*W;co.location=c+V((.86,.16,.48)).normalized()*uz;co.rotation_euler=(c-co.location).to_track_quat('-Z','Y').to_euler()
S.render.resolution_x=1600;S.render.resolution_y=int(os.environ.get('YU','1000'));S.render.filepath='/tmp/pk_bak.png';bpy.ops.render.render(write_still=True)
