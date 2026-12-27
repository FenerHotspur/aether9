# Eski şehrin otu: biçilmiş çim tutamı (geniş bıçaklı, Florida'nın St. Augustine çimi gibi) ve uzun ot. Köşe rengi taşır, normali göğe bakar -> EskiSehir/SM_ES_Cimen.fbx, SM_ES_UzunOt.fbx
import bpy,math,random,os,mathutils
C='/home/claude/aether9/Kaynak_Varliklar/Florida/EskiSehir/'
def yap(ad,n,R,boy,en,egim,toh,kat):
    r=random.Random(toh);P=[];F=[];K=[]
    for _ in range(n):
        a=r.uniform(0,6.283);d=R*math.sqrt(r.random());x,y=d*math.cos(a),d*math.sin(a);h=r.uniform(*boy)*(1-.35*(d/R)**2);w=r.uniform(*en)*.5;yn=a+r.uniform(-1.1,1.1);e=r.uniform(*egim)*h;c,s=math.cos(yn),math.sin(yn);sx,sy=-s*w,c*w
        sar=r.random()<.16;t=r.uniform(.8,1.2);dip=(.040*t,.060*t,.016*t) if not sar else (.10*t,.080*t,.035*t);uc=(.105*t,.190*t,.040*t) if not sar else (.30*t,.235*t,.095*t);b=len(P)
        for k in range(kat):
            u=k/kat;q=1-.35*u*u;zz=h*(u-.18*u*u*u);ex=e*u**1.8;P+=[(x+c*ex-sx*q,y+s*ex-sy*q,zz-(1. if k==0 else 0)),(x+c*ex+sx*q,y+s*ex+sy*q,zz-(1. if k==0 else 0))];K+=[tuple(dip[i]+(uc[i]-dip[i])*u for i in range(3))]*2
        P.append((x+c*e,y+s*e,h*.82));K.append(uc)
        for k in range(kat-1): j=b+2*k;F.append((j,j+1,j+3,j+2))
        j=b+2*(kat-1);F.append((j,j+1,j+2))
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata(P,[],F);o=bpy.data.objects.new(ad,me);bpy.context.collection.objects.link(o);me.materials.append(bpy.data.materials.new('EsOt'));at=me.color_attributes.new('Renk','BYTE_COLOR','CORNER')
    for l in me.loops: at.data[l.index].color=(*K[l.vertex_index],1.)
    me.color_attributes.active_color=at;me.uv_layers.new(name='UV0');me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.normals_split_custom_set_from_vertices([(0,0,1)]*len(P));o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=C+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='OFF',bake_anim=False,path_mode='STRIP',colors_type='LINEAR');print(ad,sum(len(f)-2 for f in F),'üçgen')
yap('SM_ES_Cimen',85,52.,(5.,11.),(.7,1.15),(.35,.95),1,2)
yap('SM_ES_UzunOt',46,20.,(26.,58.),(.55,1.0),(.20,.75),2,3)
