# Deniz kabuğu öbekleri: hiçbir pakette kabuk yoktu (EKSIK), kendi modelimiz. Kıyı midyesi (coquina/cockle) 2-6 cm, yelpaze biçimli, yivli. -> Kaynak_Varliklar/Florida/Pcg/SM_FL_Kabuk0..1.fbx  (köşe rengi: kabuğun rengi)
import bpy,bmesh,math,random
from mathutils import Matrix,Vector,Euler
K='/home/claude/aether9/Kaynak_Varliklar/Florida/Pcg/';random.seed(1969)
REN=((.86,.78,.68),(.80,.62,.50),(.90,.86,.80),(.62,.52,.48),(.82,.70,.72),(.55,.44,.36))
def kabuk(bm,cl,M,b,c):
    A,Q=11,5;g=[]
    for j in range(Q+1):
        t=j/Q;s=[]
        for i in range(A+1):
            a=math.radians(-68+136*i/A);r=t*(1.+.045*(i%2)*t)*(1.-.12*abs(math.sin(a))**2);z=.42*math.sin(min(1.,(1-t)*1.25+.12)*math.pi*.5)*(t*(2-t))**.5*(1.-.55*(abs(a)/1.19)**2)+.03*(i%2)*t
            s.append(bm.verts.new(M@Vector((math.sin(a)*r*b,(math.cos(a)*r-.45)*b,z*b))))
        g.append(s)
    for j in range(Q):
        for i in range(A):
            v=(g[j][i],g[j+1][i],g[j+1][i+1],g[j][i+1])
            if j==0: f=bm.faces.new((g[0][i],g[1][i],g[1][i+1]))
            else: f=bm.faces.new(v)
            f.smooth=True;k=.78+.22*((j%2)*.6+.4)
            for l in f.loops: l[cl]=(c[0]*k,c[1]*k,c[2]*k,1.)
bpy.ops.wm.read_factory_settings(use_empty=True)
for n in range(2):
    bm=bmesh.new();cl=bm.loops.layers.color.new('Renk')
    for i in range(7 if n==0 else 4):
        b=random.uniform(.011,.034);ters=random.random()<.3;x,y=random.gauss(0,.20),random.gauss(0,.20)
        M=Matrix.Translation((x,y,(.013*b/.03 if ters else -.002)))@Euler((math.radians(180 if ters else random.uniform(-14,14)),math.radians(random.uniform(-14,14)),random.uniform(0,6.28))).to_matrix().to_4x4();kabuk(bm,cl,M,b,random.choice(REN))
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    me=bpy.data.meshes.new('k');bm.to_mesh(me);me.transform(Matrix.Scale(100,4));o=bpy.data.objects.new('SM_FL_Kabuk%d'%n,me);bpy.context.collection.objects.link(o);me.materials.append(bpy.data.materials.new('Kabuk'))
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;print(o.name,sum(len(p.vertices)-2 for p in me.polygons))
    bpy.ops.export_scene.fbx(filepath=K+o.name+'.fbx',use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',colors_type='LINEAR',bake_anim=False,path_mode='STRIP')
