# Eddie'nin üstüpüsü: avuçta buruşan, iki ucu sarkan eski pamuklu bez. Renk köşelerdedir: solmuş kırmızı, yağ lekeli.  python3 Tools/insan/ed_4_bez.py <çıktı.fbx>
import bpy,sys,numpy as np
n=44;u,v=np.meshgrid(np.linspace(-1,1,n),np.linspace(-1,1,n),indexing='ij');r=np.random.default_rng(7)
def dal(f,g): a=r.uniform(0,6.28,(5,3));return sum(np.sin(f*(np.cos(k[0])*u+np.sin(k[0])*v)*(1+.3*i)+k[1]) for i,k in enumerate(a))*g/5
W,D=11.5,9.;s=np.abs(u)
x=u*W*(1-.34*s**2);y=v*D*(1-.62*np.exp(-(u/.42)**2)-.18)      # ortası avuçta toplanır
z=-np.clip(s-.34,0,1)**1.35*17.+dal(5.5,1.3)+dal(11,.55)+np.cos(v*7+dal(3,2.))*1.15*np.exp(-(u/.6)**2)
x+=dal(6,.7);y+=dal(6.5,.6)
P=np.stack([x,y,z],-1).reshape(-1,3);F=[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(n-1) for j in range(n-1)]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
m=bpy.data.meshes.new('SM_ED_Bez');m.from_pydata(P.tolist(),[],F);m.update()
kr=np.clip(dal(4,1.8)+dal(9,.9)-.12,0,1).reshape(-1,1);kn=np.maximum(s,np.abs(v)).reshape(-1,1)>.95;c=np.array([.27,.085,.062])*(1-kr*.80)+np.array([.03,.026,.022])*kr*.80;c=c*np.where(kn,.72,1.)*(1+.12*dal(14,1.).reshape(-1,1))
a=m.color_attributes.new('Col','BYTE_COLOR','CORNER');vi=np.array([l.vertex_index for l in m.loops]);a.data.foreach_set('color',np.c_[np.clip(c,0,1),np.ones(len(c))][vi].astype(np.float32).ravel())
uv=m.uv_layers.new(name='UV');uv.data.foreach_set('uv',np.c_[(u.ravel()+1)/2,(v.ravel()+1)/2][vi].astype(np.float32).ravel())
m.polygons.foreach_set('use_smooth',[True]*len(m.polygons));o=bpy.data.objects.new('SM_ED_Bez',m);sc.collection.objects.link(o);k=o.modifiers.new('K','SOLIDIFY');k.thickness=.12;o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=sys.argv[1],use_selection=True,object_types={'MESH'},use_mesh_modifiers=True,mesh_smooth_type='FACE',colors_type='LINEAR',axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',bake_anim=False,path_mode='STRIP');print('bez',len(F)*4,P.min(0).round(1),P.max(0).round(1))
