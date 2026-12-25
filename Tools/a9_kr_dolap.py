# Açılan yangın dolabı -> Paket/Koridor/SM_KR_Dolap (gövde + tüp), SM_KR_DolapKapak (menteşe x=0, kapı +x'e uzanır), T_KR_Cam (cam yazısı). Merkez duvarda (z=1,45), +y odaya, metre. Koridor modelindeki kapalı kutuyu da çıkarır.
import bpy,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Koridor/';W,H,D=.50,.86,.20
yf=R+'Content/Slate/Fonts/';FN=([f for f in glob.glob(yf+'*') if 'ondensed' in f] or glob.glob(yf+'Archivo-Medium*'))[0]
im=Image.new('L',(512,1024),0);d=ImageDraw.Draw(im);d.text((256,560),'FIRE',font=ImageFont.truetype(FN,230),fill=235,anchor='mm');a=np.asarray(im).astype('f');rg=np.random.default_rng(8);n=cv2.GaussianBlur(rg.normal(0,1,(1024,512)).astype('f'),(0,0),1.8)*4;a*=np.clip(1.4-.6*np.maximum(n-.6,0),0,1);yy,xx=np.mgrid[:1024,:512];s=((xx+yy*.35)%700);y=np.where((s>330)&(s<470),34,10)+np.clip(cv2.GaussianBlur(rg.normal(0,1,(1024,512)).astype('f'),(0,0),30)*30,0,1)*22
cv2.imwrite(K+'T_KR_Cam.png',np.dstack([y,np.clip(a,0,255),np.clip(a,0,255)]).clip(0,255).astype('uint8'))       # R yazı, B toz ve parlama
V=[];F=[];U=[];M=[];PR={}
def q(p,uv,m): b=len(V);V.extend(p);F.append(tuple(range(b,b+len(p))));U.append(uv);M.append(m)
def ku(c,s,m,ic=False,atla=()):
    x,y,z=c;a,b,h=[v/2 for v in s];P=lambda i,j,k:(x+i*a,y+j*b,z+k*h)
    for no,g in enumerate(([(1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)],[(-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1)],[(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)],[(1,1,-1),(-1,1,-1),(-1,1,1),(1,1,1)],[(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],[(-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,-1)])):
        if no in atla: continue
        p=[P(*v) for v in g];q(p[::-1] if ic else p,yan if m=='KR_Dolap' and no in(0,1) else [(1600/2048,450/2048)]*4,m)
yan=[((1535+u)/2048,v/2048) for u,v in((4,896),(166,896),(166,4),(4,4))]
def don(P,c,m,n=28,uv=None):                                             # dikey eksen; P: (r,z)
    for i,((r0,z0),(r1,z1)) in enumerate(zip(P,P[1:])):
        for j in range(n): f0,f1=2*math.pi*j/n,2*math.pi*(j+1)/n;C=lambda f,r,z:(c[0]+math.cos(f)*r,c[1]+math.sin(f)*r,c[2]+z);q([C(f0,r0,z0),C(f1,r0,z0),C(f1,r1,z1),C(f0,r1,z1)],[(j/n,z0),((j+1)/n,z0),((j+1)/n,z1),(j/n,z1)],m)
def bo(P,r,m,k=8):
    P=[np.array(p,float) for p in P]
    for a,b in zip(P,P[1:]):
        t=(b-a)/np.linalg.norm(b-a);w=np.cross(t,(.13,.2,1));w/=np.linalg.norm(w);v=np.cross(t,w)
        for j in range(k): c=lambda o,i:tuple(o+r*(math.cos(2*math.pi*i/k)*w+math.sin(2*math.pi*i/k)*v));q([c(a,j),c(a,j+1),c(b,j+1),c(b,j)],[(0,0)]*4,m)
def bit(ad):
    global V,F,U,M;PR[ad]=(V,F,U,M);V,F,U,M=[],[],[],[]
ku((0,D/2,0),(W,D-.0,H),'KR_Dolap',atla=(2,3));ku((0,D/2+.006,0),(W-.024,D-.012,H-.024),'KR_DolapIc',True,atla=(3,))
f=W/2;h=H/2
for p in([(-f,D,-h),(f,D,-h),(f-.012,D,-h+.012),(-f+.012,D,-h+.012)],[(f,D,-h),(f,D,h),(f-.012,D,h-.012),(f-.012,D,-h+.012)],[(f,D,h),(-f,D,h),(-f+.012,D,h-.012),(f-.012,D,h-.012)],[(-f,D,h),(-f,D,-h),(-f+.012,D,-h+.012),(-f+.012,D,h-.012)]): q(p[::-1],[(1600/2048,450/2048)]*4,'KR_Dolap')
c=(-.01,.105,-h+.045);don([(.0001,0),(.070,0),(.076,.006),(.076,.40),(.070,.435),(.050,.465),(.026,.480),(.024,.500),(.0001,.500)],c,'KR_Tup');don([(.0766,.215),(.0766,.330)],c,'KR_Etiket');don([(.0772,.120),(.0772,.140)],c,'KR_Koyu')
z=c[2];ku((c[0],c[1],z+.515),(.045,.040,.035),'KR_Celik');bo([(c[0]+.02,c[1],z+.535),(c[0]-.10,c[1],z+.575)],.009,'KR_Celik');bo([(c[0]+.02,c[1],z+.515),(c[0]-.10,c[1],z+.495)],.008,'KR_Celik');don([(.0001,0),(.02,0),(.02,.012),(.0001,.012)],(c[0]+.0,c[1]+.030,z+.50),'KR_Celik',14)
bo([(c[0]+.022+.075*math.sin(t)*1.25,c[1]+.02+.02*math.sin(t),z+.515-.40*(t/3.0)**1.25) for t in np.linspace(0,3.0,14)],.011,'KR_Koyu');ku((0,.05,-h+.028),(.24,.12,.012),'KR_DolapIc')
bit('SM_KR_Dolap')
# kapak: dört çerçeve şeridi dokudan, ince kasa, cam ayrı
t=.018;A=lambda u,v:((1010+520*u)/2048,900*v/2048);u0,u1,v0,v1=.188,.812,.10,.90
def se(a,b,c_,d_):                                                       # u bakanın solundan; bakanın solu +x
    X=lambda u:W*(1-u);Z=lambda v:h-H*v;q([(X(a),t,Z(d_)),(X(b),t,Z(d_)),(X(b),t,Z(c_)),(X(a),t,Z(c_))],[A(a,d_),A(b,d_),A(b,c_),A(a,c_)],'KR_Dolap')
    q([(X(b),0,Z(d_)),(X(a),0,Z(d_)),(X(a),0,Z(c_)),(X(b),0,Z(c_))],[(1600/2048,450/2048)]*4,'KR_Dolap')
for s in((0,1,0,v0),(0,1,v1,1),(0,u0,v0,v1),(u1,1,v0,v1)): se(*s)
ku((W/2,t/2,0),(W,t,H),'KR_Dolap',atla=(2,3));ku((W*(1-(u0+u1)/2),t/2,h-H*(v0+v1)/2),(W*(u1-u0),t,H*(v1-v0)),'KR_Dolap',True,atla=(2,3))
X=lambda u:W*(1-u);Z=lambda v:h-H*v;q([(X(u0),t*.6,Z(v1)),(X(u1),t*.6,Z(v1)),(X(u1),t*.6,Z(v0)),(X(u0),t*.6,Z(v0))],[(0,1),(1,1),(1,0),(0,0)],'KR_Cam');bit('SM_KR_DolapKapak')
def yazf(o,f):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.fbx(filepath=f,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
bpy.ops.wm.read_factory_settings(use_empty=True);import bmesh
for ad,(v,f_,u,m) in PR.items():
    me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*float(c) for c in p) for p in v],[],f_);ml=sorted(set(m));[me.materials.append(bpy.data.materials.get(x) or bpy.data.materials.new(x)) for x in ml];me.polygons.foreach_set('material_index',[ml.index(x) for x in m]);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for k in u for (a,b) in k for c in(a,1-b)]))
    b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.02);[x.__setattr__('smooth',True) for x in b.faces];[e.__setattr__('smooth',e.calc_face_angle(0)<.7) for e in b.edges];b.to_mesh(me);b.free()
    o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);yazf(o,K+ad+'.fbx');print(ad,'üçgen',sum(len(p.vertices)-2 for p in me.polygons))
# koridordan kapalı kutuyu çıkar (ışık dokusu yerleri değişmez)
bpy.ops.wm.read_factory_settings(use_empty=True);fb=K+'SM_KR_Koridor.fbx';bpy.ops.import_scene.fbx(filepath=fb);o=bpy.context.selected_objects[0];o.matrix_basis.identity();b=bmesh.new();b.from_mesh(o.data);S=[x for x in b.faces if abs(x.calc_center_median().x+4900)<27 and x.calc_center_median().y<-28 and 100<x.calc_center_median().z<190 and o.data.materials[x.material_index].name.startswith('KR_Esya')];print('silinen yüz',len(S));bmesh.ops.delete(b,geom=S,context='FACES');b.to_mesh(o.data);b.free();o.data.uv_layers.active=o.data.uv_layers['UV0'];o.data.uv_layers['UV0'].active_render=True
S and yazf(o,fb)
