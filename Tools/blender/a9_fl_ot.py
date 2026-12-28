"""Florida kumulunun otu, kendi modelimiz: deniz yulafı (Uniola paniculata). Dipten çıkan ince, uçları dışa kıvrılan yapraklar; üstünde yaprağı aşan sap ve yazın sararan, tek yana sarkan yassı başakçıklar.
Eski paket otu (kaktüse benziyordu) yerine geçer. Köşe rengi taşır, normali göğe bakar -> Pcg/SM_FL_Yulaf0..3.fbx      python3 Tools/blender/a9_fl_ot.py"""
import bpy,math,random
C='/home/claude/aether9/Kaynak_Varliklar/Florida/Pcg/'
def yap(ad,toh,nb,R,sap):
    r=random.Random(toh);P=[];F=[];K=[]
    def ser(x,y,h,w,yn,e,dip,uc,kat,ince=.25,z0=-3.):
        c,s=math.cos(yn),math.sin(yn);b=len(P);sx,sy=-s*w*.5,c*w*.5
        for k in range(kat):
            u=k/kat;q=1-(1-ince)*u;zz=h*(1.32*u-.42*u**3);ex=e*u**1.9;P.extend([(x+c*ex-sx*q,y+s*ex-sy*q,zz if k else z0),(x+c*ex+sx*q,y+s*ex+sy*q,zz if k else z0)]);K.extend([tuple(dip[i]+(uc[i]-dip[i])*u for i in range(3))]*2)
        P.append((x+c*e,y+s*e,h*.86));K.append(uc)
        for k in range(kat-1): j=b+2*k;F.append((j,j+1,j+3,j+2))
        j=b+2*(kat-1);F.append((j,j+1,j+2))
    for _ in range(nb):      # yaprak
        a=r.uniform(0,6.283);d=R*r.random()**.7;yn=a+r.uniform(-.7,.7);h=r.uniform(34,66)*(1-.25*d/R);t=r.uniform(.82,1.18);kuru=r.random()<.24
        ser(d*math.cos(a),d*math.sin(a),h,r.uniform(.9,1.5),yn,h*r.uniform(.30,.95),(.090*t,.095*t,.042*t),(.36*t,.30*t,.15*t) if kuru else (.185*t,.235*t,.095*t),4)
    ruz=r.uniform(0,6.283)
    for _ in range(sap):      # sap ve başak: hepsi aşağı yukarı aynı yana, hâkim rüzgârın yönüne yatar
        a=r.uniform(0,6.283);d=R*.6*r.random();x,y=d*math.cos(a),d*math.sin(a);h=r.uniform(86,122);yn=ruz+r.uniform(-.5,.5);e=r.uniform(14,34);c,s=math.cos(yn),math.sin(yn);t=r.uniform(.85,1.15);b=len(P);kat=5;L=[]
        for k in range(kat+1): u=k/kat;L.append((x+c*e*u**2.2,y+s*e*u**2.2,h*(u-.06*u**4)))
        for k,(px,py,pz) in enumerate(L): w=.45*(1-.5*k/kat);P.extend([(px+s*w,py-c*w,pz-(3. if k==0 else 0)),(px-s*w,py+c*w,pz-(3. if k==0 else 0))]);u=k/kat;K.extend([(.16*t+.20*u,.17*t+.13*u,.07*t+.07*u)]*2)
        for k in range(kat): j=b+2*k;F.append((j,j+1,j+3,j+2))
        for q in range(16):      # başakçık: 2-3 cm, yassı, ince sapından sarkar
            u=.70+.30*q/15;i=min(int(u*kat),kat-1);f=u*kat-i;px,py,pz=(L[i][n]+(L[i+1][n]-L[i][n])*f for n in range(3));ya=yn+r.uniform(-1.3,1.3);l=r.uniform(3.4,5.6);w=r.uniform(.7,1.1);dx,dy=math.cos(ya),math.sin(ya);o=r.uniform(1.5,4.2);v=r.uniform(.85,1.2);b2=len(P)
            P.extend([(px,py,pz),(px+dx*o-dy*w,py+dy*o+dx*w,pz-l*.45),(px+dx*o*1.25,py+dy*o*1.25,pz-l),(px+dx*o+dy*w,py+dy*o-dx*w,pz-l*.45)]);K.extend([(.40*v,.31*v,.16*v)]*4);F.append((b2,b2+1,b2+2,b2+3))
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata(P,[],F);o=bpy.data.objects.new(ad,me);bpy.context.collection.objects.link(o);me.materials.append(bpy.data.materials.new('FlOt'));at=me.color_attributes.new('Renk','BYTE_COLOR','CORNER')
    for l in me.loops: at.data[l.index].color=(*K[l.vertex_index],1.)
    me.color_attributes.active_color=at;me.uv_layers.new(name='UV0');me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.normals_split_custom_set_from_vertices([(0,0,1)]*len(P));o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=C+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='OFF',bake_anim=False,path_mode='STRIP',colors_type='LINEAR');print(ad,sum(len(f)-2 for f in F),'üçgen')
    return P,F,K
M=[yap('SM_FL_Yulaf%d'%i,1969+i,n,R,s) for i,(n,R,s) in enumerate(((62,15.,5),(74,19.,7),(50,13.,3),(66,17.,0)))]
# önizleme: basit çizim
import numpy as np,cv2
im=np.full((520,1500,3),(196,190,178),np.uint8)
for i,(P,F,K) in enumerate(M):
    fs=sorted(F,key=lambda f:-sum(P[v][1] for v in f)/len(f))
    for f in fs:
        q=np.array([(200+360*i+P[v][0]*3.4,480-P[v][2]*3.4-P[v][1]*.5) for v in f],np.int32);c=np.mean([K[v] for v in f],0)**(1/2.2)*255;cv2.fillPoly(im,[q],tuple(int(min(255,x*1.15)) for x in c[::-1]),cv2.LINE_AA)
cv2.imwrite('/tmp/yulaf.png',im)
