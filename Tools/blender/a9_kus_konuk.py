# KONAN KUŞ: sahibin levhasından (Tools/a9_kus_levha.py) şişirilmiş gövde + modellenmiş bacak ve perdeli ayak. a9_kus.py'nin SM_KS2_<ad>_Konuk.fbx dosyasının yerine geçer.   python3 Tools/blender/a9_kus_konuk.py cik bak
# +X ön, metre; sıfır ayak tabanı. Malzemeler: KS_<ad>Resim (UV0 = levha), KS_<ad>Ayak
import bpy,sys,os,math,numpy as np
from mathutils import Matrix as Mx,Vector as V
_d=os.path.dirname(os.path.abspath(__file__));K=_d+'/../../Kaynak_Varliklar/Florida/Kuslar/';bpy.ops.wm.read_factory_settings(use_empty=True)
import cv2
AY=dict(Pelikan=dict(x=(.0,),y=.062,r=.0125,perde=.105,ucgen=2600,renk=(.035,.032,.030)),Marti=dict(x=(.0,),y=.024,r=.0042,perde=.036,ucgen=1500,renk=(.085,.020,.020)));O={}
for ad,A in AY.items():
    Z=np.load('/tmp/t/ks_%s.npz'%ad);t=Z['t'];S=Z['S'];s=float(Z['s']);px=float(Z['px']);w,h,ay=int(Z['w']),int(Z['h']),int(Z['ayak']);ad_x=3 if ad=='Pelikan' else 3
    t=cv2.GaussianBlur(t,(0,0),1.2)*(S>0);H,W=t.shape;I=-np.ones((2,H,W),int);P=[];ko=lambda x,z,y:(-(x/s-cx)*px,y,(ay-z/s)*px)
    k=S.sum(0);mr=np.average(np.arange(W),weights=(t**2).sum(0));cx=mr/s;kenar=np.zeros_like(S)
    G=S&np.roll(S,1,0)&np.roll(S,-1,0)&np.roll(S,1,1)&np.roll(S,-1,1);q=S[:-1,:-1]&S[1:,:-1]&S[:-1,1:]&S[1:,1:];kul=np.zeros_like(S);kul[:-1,:-1]|=q;kul[1:,:-1]|=q;kul[:-1,1:]|=q;kul[1:,1:]|=q
    ic=np.zeros_like(S);ic[1:-1,1:-1]=q[:-1,:-1]&q[1:,:-1]&q[:-1,1:]&q[1:,1:]
    for z,x in zip(*np.nonzero(kul)):
        if ic[z,x]:
            for yz,sg in((0,1),(1,-1)): I[yz,z,x]=len(P);P.append(ko(x,z,sg*max(t[z,x],.0006)))
        else: I[:,z,x]=len(P);P.append(ko(x,z,0.))
    F=[]
    for z,x in zip(*np.nonzero(q)):
        for yz in(0,1): f=(I[yz,z,x],I[yz,z,x+1],I[yz,z+1,x+1],I[yz,z+1,x]);F.append(f if yz else f[::-1])
    me=bpy.data.meshes.new(ad);me.from_pydata(P,[],F);me.validate();o=bpy.data.objects.new(ad,me);bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o
    m=o.modifiers.new('y','SMOOTH');m.factor=.5;m.iterations=2;d=o.modifiers.new('d','DECIMATE');d.ratio=A['ucgen']/(len(F)*2);d.use_symmetry=True;d.symmetry_axis='Y'
    for q_ in('y','d'): bpy.ops.object.modifier_apply(modifier=q_)
    me=o.data;V0=np.array([v.co[:] for v in me.vertices]);n0=len(me.polygons);uv=[((cx-p[0]/px)/w,1-(ay-p[2]/px)/h) for p in V0]
    # bacak: diz, tarak ve üç parmaklı perde
    LP=[];LF=[];zt=float(V0[np.abs(V0[:,0])<.05,2].min())+.03*(ad=='Pelikan')+.012
    def boru(C,seg=7):
        b=len(LP)
        for i,(x,y,z,r) in enumerate(C):
            for a in range(seg): LP.append((x+r*math.cos(a*2*math.pi/seg),y+r*math.sin(a*2*math.pi/seg),z))
        for i in range(len(C)-1):
            for a in range(seg): LF.append((b+i*seg+a,b+(i+1)*seg+a,b+(i+1)*seg+(a+1)%seg,b+i*seg+(a+1)%seg))
    for sg in(1,-1):
        r=A['r'];y=sg*A['y'];pr=A['perde'];boru([(-.10*zt,y*.9,zt,r*1.5),(-.13*zt,y,zt*.62,r*1.05),(-.14*zt,y,zt*.52,r*1.35),(-.10*zt,y,zt*.40,r*.95),(-.02*zt,y,zt*.12,r*.95),(0,y,.006,r*1.1)][::1]);b=len(LP);u=[(a,pr*g_) for a,g_ in((-.62,.92),(-.30,.74),(0.,1.),(.30,.74),(.62,.92))]
        T=[(-.012 if ad=='Pelikan' else -.004,y,r*1.2)]+[(l*math.cos(a),y+l*math.sin(a),r*(.45 if i%2==0 else .18)) for i,(a,l) in enumerate(u)];LP+=T+[(p[0],p[1],0.) for p in T];LF+=[(b,b+i,b+i+1) for i in range(1,5)]+[(b+6,b+7+i,b+6+i) for i in range(1,5)]+[(b+i,b+i+6,b+i+7,b+i+1) for i in range(1,5)]+[(b,b+6,b+7,b+1),(b+5,b+11,b+6,b)]
    nv=len(V0);PP=[tuple(p) for p in V0]+LP;FF=[tuple(p.vertices) for p in me.polygons]+[tuple(i+nv for i in f) for f in LF];y=bpy.data.meshes.new(ad+'_Konuk');y.from_pydata(PP,[],FF);R=bpy.data.materials.new('KS_%sResim'%ad);R2=bpy.data.materials.new('KS_%sAyak'%ad);y.materials.append(R);y.materials.append(R2)
    for i,p in enumerate(y.polygons): p.material_index=int(i>=n0);p.use_smooth=True
    y.update();ul=y.uv_layers.new(name='UVMap').data;N=np.array([v.normal[:] for v in y.vertices]);ca=y.color_attributes.new('Renk','BYTE_COLOR','CORNER').data
    for l in y.loops: i=l.vertex_index;ul[l.index].uv=uv[i] if i<nv else (0,0);g=.62+.38*min(max(N[i][2]*.7+.55,0),1);ca[l.index].color=(0,g,0,1)
    bpy.data.objects.remove(o);o=bpy.data.objects.new(ad+'_Konuk',y);bpy.context.collection.objects.link(o);O[ad]=o;print(ad,'üçgen',sum(len(p.vertices)-2 for p in y.polygons),'boy',V0[:,2].max(),'x',V0[:,0].min(),V0[:,0].max(),'en',V0[:,1].max()*2)
    for a_,m_ in((R,None),(R2,A['renk'])):
        a_.use_nodes=True;bs=a_.node_tree.nodes['Principled BSDF'];bs.inputs['Roughness'].default_value=.7
        if m_: bs.inputs['Base Color'].default_value=(*m_,1)
        else: tx=a_.node_tree.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(os.path.abspath(K+'T_KS_%s.png'%ad));a_.node_tree.links.new(tx.outputs[0],bs.inputs['Base Color'])
if 'cik' in sys.argv:
    for ad,o in O.items():
        for q in bpy.context.selected_objects: q.select_set(False)
        o.data.transform(Mx.Scale(100,4));o.select_set(True);bpy.context.view_layer.objects.active=o;o.data.color_attributes.active_color=o.data.color_attributes['Renk'];bpy.ops.export_scene.fbx(filepath=K+'SM_KS2_%s_Konuk.fbx'%ad,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',colors_type='LINEAR',bake_anim=False,object_types={'MESH'});o.data.transform(Mx.Scale(.01,4))
if 'bak' in sys.argv:
    s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.72,1);p=O['Pelikan'];p.location=(0,-.45,0);p.rotation_euler[2]=-.9;b=p.copy();b.location=(0,.55,0);b.rotation_euler[2]=.5;s.collection.objects.link(b);m=O['Marti'];m.location=(.55,-.05,0);m.rotation_euler[2]=-.8;c2=m.copy();c2.location=(.6,.75,0);c2.rotation_euler[2]=2.6;s.collection.objects.link(c2)
    l=bpy.data.lights.new('l','SUN');l.energy=3;q=bpy.data.objects.new('l',l);q.rotation_euler=(.6,.3,.5);s.collection.objects.link(q);bpy.ops.mesh.primitive_plane_add(size=20);c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;co.location=(3.0,.1,.95);co.rotation_euler=(V((.1,.1,.45))-V(co.location)).to_track_quat('-Z','Y').to_euler();c.lens=52;s.render.engine='CYCLES';s.cycles.samples=16;s.view_settings.view_transform='Standard';s.render.resolution_x=1200;s.render.resolution_y=700;s.render.filepath='/tmp/kus.png';bpy.ops.render.render(write_still=True)
