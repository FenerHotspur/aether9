# Thomas'ın arabasının camındaki not (Documentation/USSUN_HIKAYESI.md, araba ipliği) -> Paket/Dis/SM_DV_Not.fbx + T_DV_Not.png.  python3 Tools/a9_dv_not.py     Eksen: SM_DV_Vagon ile aynı.
import bpy,numpy as np
from PIL import Image,ImageDraw,ImageFont
P='/home/claude/aether9/Kaynak_Varliklar/Paket/Dis/';F=lambda z,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),z)
im=Image.new('RGB',(512,384),(238,226,170));d=ImageDraw.Draw(im);[d.line([24,y,488,y],fill=(214,200,150),width=2) for y in range(128,350,44)];d.text((256,48),'MOTOR POOL',font=F(38,True),fill=(150,40,30),anchor='mm');d.line([24,84,488,84],fill=(150,40,30),width=4)
for i,s in enumerate(('Commander Marlow,','this is two spaces.','With respect.')): d.text((34,122+i*44),s,font=F(31),fill=(44,54,96),anchor='lm')
d.text((34,300),'THIS YEAR:',font=F(25,True),fill=(60,58,54),anchor='lm');[d.line([218+i*22,278,214+i*22,322],fill=(44,54,96),width=6) for i in range(4)]
a=np.dstack([np.asarray(im).astype('f')*(1+.02*np.random.default_rng(1).normal(0,1,(384,512,1))),np.full((384,512),220.)]).clip(0,255).astype('uint8');Image.fromarray(a,'RGBA').save(P+'T_DV_Not.png')
n=np.array((.71,0,.704));u=np.array((-.704,0,.71));y=np.array((0,1,0));c=np.array((-1.095,.40,1.19))+n*.006;f=lambda s,t,k=0.:tuple((c+y*s*.115+u*t*.086+n*k)*100)
V=[];Q=[];T=[]
for i in range(6):
    for j in range(2): s0,s1=-1+i/3,-1+(i+1)/3;t0,t1=-1+j,j;k=lambda s,t:.010*max(0,-t)*s*s;b=len(V);V+=[f(s0,t0,k(s0,t0)),f(s1,t0,k(s1,t0)),f(s1,t1,k(s1,t1)),f(s0,t1,k(s0,t1))];Q.append((b,b+1,b+2,b+3));T+=[((s+1)/2,(t+1)/2) for s,t in((s0,t0),(s1,t0),(s1,t1),(s0,t1))]
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('N');me.from_pydata(V,[],Q);l=me.uv_layers.new(name='UV0');[setattr(l.data[i],'uv',t) for i,t in enumerate(T)];me.materials.append(bpy.data.materials.new('M_DV_Not'));o=bpy.data.objects.new('SM_DV_Not',me);bpy.context.collection.objects.link(o);o.select_set(True)
bpy.ops.export_scene.fbx(filepath=P+'SM_DV_Not.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
print('normal',np.cross(np.subtract(V[1],V[0]),np.subtract(V[2],V[0])).round(1))
