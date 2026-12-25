# Mürettebat minibüsü -> Paket/Tunel/SM_TN_Van.fbx + T_TN_Van.png (A: boya 1, cam 0). Kendi çizimimiz: 1960'ların burunsuz minibüsü, marka taşımaz. +X ön, metre.  python3 Tools/a9_tn_van.py
import bpy,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Tunel/';rg=np.random.default_rng(3);yf=R+'Content/Slate/Fonts/';FN=([f for f in glob.glob(yf+'*') if 'ondensed' in f] or glob.glob(yf+'Archivo-Medium*'))[0]
L2,W2,ZT=2.18,.98,2.10;BOYA=(214,211,200);CIZ=(96,95,90);CAM=(26,31,34);KRM=(168,170,170)
class Yuz:                                                               # s: m başına piksel; x0: soldaki kenarın metre değeri; yon: +1 sağa artar
    def __init__(s,en,boy,pm): s.s=pm*2;s.im=Image.new('RGB',(int(en*s.s),int(boy*s.s)),BOYA);s.m=Image.new('L',s.im.size,255);s.d=ImageDraw.Draw(s.im);s.e=ImageDraw.Draw(s.m);s.boy=boy;s.yuva=[]
    def p(s,x,z): return (x*s.s,(s.boy-z)*s.s)
    def kut(s,x0,z0,x1,z1,r,dol=None,ciz=None,w=.008,cam=False):
        a,b=s.p(min(x0,x1),z1),s.p(max(x0,x1),z0);s.d.rounded_rectangle([*a,*b],r*s.s,fill=dol,outline=ciz,width=max(1,int(w*s.s)))
        if cam: s.e.rounded_rectangle([*a,*b],r*s.s,fill=0)
    def hat(s,P,c=CIZ,w=.007): s.d.line([s.p(*q) for q in P],fill=c,width=max(1,int(w*s.s)),joint='curve')
    def yaz(s,t,x,z,h,c): s.d.text(s.p(x,z),t,font=ImageFont.truetype(FN,int(h*s.s)),fill=c,anchor='mm')
    def dai(s,x,z,r,c): a,b=s.p(x-r,z+r),s.p(x+r,z-r);s.d.ellipse([*a,*b],fill=c)
    def cam(s,x0,z0,x1,z1): s.kut(x0-.035,z0-.035,x1+.035,z1+.035,.085,(44,44,43));s.kut(x0-.022,z0-.022,x1+.022,z1+.022,.075,KRM);s.kut(x0,z0,x1,z1,.06,CAM,cam=True)
    def bit(s,cam_isik=.0):
        a=np.asarray(s.im).astype('f');h,w=a.shape[:2];z=np.linspace(s.boy,0,h)[:,None];n=lambda k:cv2.GaussianBlur(rg.normal(0,1,(h//4+1,w//4+1)).astype('f'),(0,0),k)
        g=lambda k,q:cv2.resize(n(k),(w,h),interpolation=cv2.INTER_CUBIC)*k*q;m=np.asarray(s.m)/255.
        kir=np.clip((.78-z)/.45,0,1)**1.4*(.55+.45*g(9,3))+.10*np.clip(g(3,3)-.6,0,1);kir=np.clip(kir,0,.85)[...,None]*m[...,None]        # çamur alt kenarda
        ak=cv2.resize(cv2.GaussianBlur(rg.normal(0,1,(4,w//3+1)).astype('f'),(0,0),2.),(w,h))*2;ak=np.clip(ak-.8,0,1)*.10*np.clip((1.45-z)/.5,0,1)
        a=a*(1-ak[...,None]*m[...,None])*(1+.028*g(26,3))[...,None];a=a*(1-kir)+np.float32((112,98,76))*kir;ch=(np.clip(g(1.2,3)+.5*g(12,3)-2.35,0,1)*3).clip(0,1)*np.clip((1.0-z)/.4,0,1)
        a=a*(1-ch[...,None])+np.float32((104,62,40))*ch[...,None];
        for x,zz,r in s.yuva: yy,xx=np.mgrid[:h,:w];u=np.hypot(xx-x*s.s,yy-(s.boy-zz)*s.s)/(r*s.s);k_=np.clip((1-u)*r*s.s/2,0,1)[...,None];a=a*(1-k_)+np.float32((17,16,15))*(1+.5*np.clip(u-.7,0,1))[...,None]*k_
        q=np.dstack([a[:,:,::-1],m*255*(1-.55*kir[...,0])]).clip(0,255).astype('uint8');return cv2.resize(q,(w//2,h//2),interpolation=cv2.INTER_AREA)
def yan(pm,sol):                                                         # resimde ön solda ise sol yan; x: burundan arkaya metre
    f=Yuz(2*L2,ZT,pm);X=(lambda d:d) if sol else (lambda d:2*L2-d)
    f.hat([(X(.0),1.30),(X(4.36),1.30)],(176,173,163),.012);f.hat([(X(0),.93),(X(4.36),.93)],(150,148,140),.010);f.hat([(X(0),.905),(X(4.36),.905)],(232,230,222),.006)
    k=lambda a,z0,b,z1:f.cam(min(X(a),X(b)),z0,max(X(a),X(b)),z1)
    k(.98,1.36,1.62,1.84);f.hat([(X(1.20),1.36),(X(1.16),1.84)],(44,44,43),.03);[k(1.98+i*.74,1.38,2.62+i*.74,1.83) for i in range(3)]
    f.hat([(X(.84),.52),(X(.80),1.32),(X(.98),1.94),(X(1.72),1.94),(X(1.74),.46),(X(1.12),.46),(X(.84),.52)]);f.hat([(X(4.22),.5),(X(4.22),1.95)])
    f.kut(min(X(1.52),X(1.68)),1.09,max(X(1.52),X(1.68)),1.13,.015,KRM,CIZ,.004);[f.kut(min(X(.80),X(.86)),z,max(X(.80),X(.86)),z+.09,.01,(196,193,183),CIZ,.004) for z in(.70,1.12)]
    f.yaz('CAPE HALCYON',X(2.92),1.13,.155,(34,44,58));f.yaz('CREW TRANSPORT  3',X(2.92),.80,.085,(46,52,60));f.kut(min(X(.30),X(.48)),.98,max(X(.30),X(.48)),1.04,.01,(196,110,24),CIZ,.004);f.kut(min(X(4.02),X(4.14)),1.0,max(X(4.02),X(4.14)),1.06,.01,(140,20,16),CIZ,.004)
    for x in(.78,3.42): f.yuva.append((X(x),.36,.43));f.d.ellipse([*f.p(X(x)-.45,.81),*f.p(X(x)+.45,-.09)],outline=(150,147,138),width=int(.018*f.s))
    return f.bit()
def arka(pm):
    f=Yuz(2*W2,ZT,pm);c=W2;f.cam(c-.74,1.34,c-.10,1.82);f.cam(c+.10,1.34,c+.74,1.82);f.hat([(c,.50),(c,1.97)],(52,51,48),.012);f.kut(c-.86,.48,c+.86,1.96,.07,None,CIZ,.009);f.hat([(.03,.93),(1.93,.93)],(150,148,140),.010);f.hat([(.03,.905),(1.93,.905)],(232,230,222),.006)
    f.kut(c+.05,1.02,c+.09,1.20,.015,KRM,CIZ,.004);[f.kut(c+q*.88-.05,z,c+q*.88+.03,z+.10,.01,(196,193,183),CIZ,.004) for q in(-1,1) for z in(.62,1.10,1.70)]
    f.yaz('CAPE HALCYON',c-.44,1.13,.10,(34,44,58));f.yaz('3',c+.46,1.12,.17,(34,44,58));f.kut(c-.17,.66,c+.17,.82,.01,(214,186,92),(60,56,40),.006);f.yaz('CH  0347',c,.74,.085,(30,34,40))
    for q in(-1,1): f.kut(c+q*.885-.045,.66,c+q*.885+.045,.92,.02,(150,18,14),(170,170,168),.008);f.dai(c+q*.885,.60,.034,(210,206,196))
    return f.bit()
def on(pm):
    f=Yuz(2*W2,ZT,pm);c=W2;f.cam(c-.80,1.36,c+.80,1.90);f.hat([(c,1.36),(c,1.90)],(44,44,43),.03);f.kut(c-.62,.70,c+.62,.96,.05,(34,34,33),KRM,.014)
    [f.hat([(c-.60,z),(c+.60,z)],(150,150,148),.010) for z in(.75,.80,.85,.90)];f.yaz('CAPE HALCYON',c,1.10,.10,(34,44,58))
    for q in(-1,1): f.dai(c+q*.77,.85,.125,KRM);f.dai(c+q*.77,.85,.10,(226,224,212));f.kut(c+q*.77-.07,.60,c+q*.77+.07,.67,.01,(196,110,24),CIZ,.004)
    f.hat([(c-.70,1.35),(c-.1,1.42)],(20,20,20),.012);f.hat([(c+.05,1.35),(c+.65,1.42)],(20,20,20),.012);return f.bit()
A=np.zeros((2048,2048,4),'uint8');A[:]=(200,211,214,255);PS=375;YR={}
def koy(ad,t,x,y): A[y:y+t.shape[0],x:x+t.shape[1]]=t;YR[ad]=(x,y,t.shape[1],t.shape[0])
koy('sol',yan(PS,True),0,0);koy('arka',arka(PS),0,800);koy('on',on(PS),745,800);koy('sag',yan(220,False),0,1580);dz=Yuz(1.4,1.2,300);koy('ust',dz.bit(),1000,1595);cv2.imwrite(K+'T_TN_Van.png',A)
# ---- gövde
V=[];F=[];U=[];M=[]
def q(p,uv,m): b=len(V);V.extend(p);F.append(tuple(range(b,b+len(p))));U.append(uv);M.append(m)
IS=[(2.18,.62,1.05,.80),(2.175,.52,1.12,.90),(2.13,.44,1.22,.965),(2.02,.40,1.285,.975),(1.90,.40,1.335,.98),(1.62,.38,1.66,.98),(1.40,.38,1.915,.98),(1.27,.38,2.01,.98),(1.10,.38,2.065,.98),(.6,.38,2.095,.98),(-1.5,.38,2.095,.98),(-1.95,.38,2.075,.98),(-2.08,.40,2.02,.97),(-2.145,.44,1.94,.95),(-2.17,.50,1.80,.93),(-2.18,.60,1.60,.90)]
NN=56
def kes(x,z0,z1,w):
    P=[];rt=min(.17,(z1-z0)*.3);rb=.07
    def g(y,z): return y*(1-.115*max(0,(z-1.28)/.82)**1.25)             # yukarı doğru daralır
    kose=[(w-rb,z0+rb,rb,-90),(w-rt,z1-rt,rt,0),(-w+rt,z1-rt,rt,90),(-w+rb,z0+rb,rb,180)]
    for (cy,cz,r,a0) in kose:
        for i in range(NN//4): a=math.radians(a0+90*i/(NN//4-1));y,z=cy+r*math.cos(a),cz+r*math.sin(a);P.append((x,g(y,z),z+.035*(1-(y/w)**2)*(z>z1-.02)))
    return P
KS=[kes(*s) for s in IS]
def nor(p): a,b,c=[np.array(v) for v in p[:3]];n=np.cross(b-a,c-a);d=np.array(p[-1]);n=n if np.linalg.norm(n)>1e-9 else np.cross(c-a,d-a);return n/(np.linalg.norm(n)+1e-12)
def uvle(p,n):
    if n[0]>.33 and p[0][0]>1.0: ad,f='on',lambda v:(W2-v[1]*0+0,0)
    ad='on' if n[0]>.30 and min(v[0] for v in p)>1.05 else 'arka' if n[0]<-.45 else 'ust' if n[2]>.80 or n[2]<-.6 else 'sol' if n[1]>0 else 'sag'
    x,y,w,h=YR[ad];o=[]
    for v in p:
        a=dict(on=(v[1]+W2)/(2*W2),arka=(W2-v[1])/(2*W2),sol=(L2-v[0])/(2*L2),sag=(L2+v[0])/(2*L2),ust=.5+v[0]*.1).get(ad);b=(ZT-v[2])/ZT if ad!='ust' else .3+v[1]*.1
        o.append(((x+2+min(max(a,0),1)*(w-4))/2048,(y+2+min(max(b,0),1)*(h-4))/2048))
    return o
# önden bakışta +y sağda görünür: dışarıdan bakan için u = (y+W)/2W
for i in range(len(KS)-1):
    a,b=KS[i],KS[i+1];n_=len(a)
    for j in range(n_):
        p=[a[j],b[j],b[(j+1)%n_],a[(j+1)%n_]];n=nor(p);c=np.mean(p,0);m=np.array((0,0,1.2));d=c-m;d[0]=0 if -2<c[0]<1.9 else d[0]
        if np.dot(n,d)<0: p=p[::-1];n=-n
        q(p,uvle(p,n),'TN_Van')
for P,s in((KS[0],1),(KS[-1],-1)):
    c=tuple(np.mean(P,0))
    for j in range(len(P)): p=[c,P[j],P[(j+1)%len(P)]];n=nor(p+[p[2]]);p=p if n[0]*s>0 else [p[0],p[2],p[1]];q(p,uvle(p,np.array((float(s),0,0))),'TN_Van')
def kutu(c,s,m):
    x,y,z=c;a,b,h=[v/2 for v in s];P=lambda i,j,k:(x+i*a,y+j*b,z+k*h)
    for g in([(1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)],[(-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1)],[(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)],[(1,1,-1),(-1,1,-1),(-1,1,1),(1,1,1)],[(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],[(-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,-1)]): q([P(*v) for v in g],[(.55,.80)]*4,m)
def don(P,x,s,m,n=40):                                                   # teker ekseni y: (r, y) profili
    for (r0,y0),(r1,y1) in zip(P,P[1:]):
        for j in range(n): f0,f1=2*math.pi*j/n,2*math.pi*(j+1)/n;c=lambda f,r,y:(x+math.cos(f)*r,s*y,.345+math.sin(f)*r);p=[c(f0,r0,y0),c(f0,r1,y1),c(f1,r1,y1),c(f1,r0,y0)];q(p if s<0 else p[::-1],[(.55,.80)]*4,m)
for x in(L2-.78,L2-3.42):
    for s in(-1,1): don([(.20,.70),(.33,.71),(.345,.74),(.345,.88),(.325,.905),(.235,.90)],x,s,'TN_Lastik');don([(.235,.90),(.225,.86),(.16,.85),(.13,.90),(.075,.925),(.001,.93)],x,s,'TN_Krom')
def boru(a,b,r,m,k=8):
    a,b=np.array(a,float),np.array(b,float);t=(b-a)/np.linalg.norm(b-a);w=np.cross(t,(0,0,1) if abs(t[2])<.9 else (1,0,0));w/=np.linalg.norm(w);v=np.cross(t,w)
    for j in range(k): c=lambda o,i:tuple(o+r*(math.cos(2*math.pi*i/k)*w+math.sin(2*math.pi*i/k)*v));q([c(a,j),c(b,j),c(b,j+1),c(a,j+1)][::-1] if 0 else [c(a,j+1),c(b,j+1),c(b,j),c(a,j)][::-1],[(.55,.80)]*4,m)
for x,s in((2.21,1),(-2.21,-1)): kutu((x,0,.53),(.07,1.86,.13),'TN_Krom');[kutu((x-s*.10,y*.96,.53),(.24,.05,.13),'TN_Krom') for y in(-1,1)]
for s in(-1,1): boru((1.42,s*.95,1.42),(1.50,s*1.13,1.50),.012,'TN_Krom');kutu((1.50,s*1.15,1.60),(.035,.15,.24),'TN_Krom')
for x in(.7,-.5,-1.7): boru((x,-.80,2.20),(x,.80,2.20),.018,'TN_Krom');[boru((x,y*.80,2.03),(x,y*.80,2.24),.016,'TN_Krom') for y in(-1,1)]
for y in(-.22,.18): kutu((-.5,y,2.245),(3.3,.03,.07),'TN_Merdiven')
for i in range(11): boru((-2.05+i*.31,-.22,2.245),(-2.05+i*.31,.18,2.245),.014,'TN_Merdiven')
q([(-2.75,-1.45,.012),(2.75,-1.45,.012),(2.75,1.45,.012),(-2.75,1.45,.012)],[(0,0),(1,0),(1,1),(0,1)],'TN_Golge')
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_TN_Van');me.from_pydata([tuple(100*float(c) for c in v) for v in V],[],F);ml=sorted(set(M));[me.materials.append(bpy.data.materials.new(x)) for x in ml];me.polygons.foreach_set('material_index',[ml.index(x) for x in M]);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for u in U for (a,b) in u for c in(a,1-b)]))
import bmesh
b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.05);[f.__setattr__('smooth',True) for f in b.faces];[e.__setattr__('smooth',e.calc_face_angle(0)<.62) for e in b.edges];b.to_mesh(me);b.free()
o=bpy.data.objects.new('SM_TN_Van',me);sc=bpy.context.scene;sc.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.fbx(filepath=K+'SM_TN_Van.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP',use_mesh_modifiers=True);print('üçgen',sum(len(p.vertices)-2 for p in me.polygons))
from mathutils import Vector
for m in me.materials:
    m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF'];n=m.name;p.inputs['Base Color'].default_value=dict(TN_Lastik=(.02,.02,.02,1),TN_Krom=(.6,.6,.6,1),TN_Merdiven=(.5,.5,.48,1)).get(n,(1,1,1,1));p.inputs['Metallic'].default_value=n in('TN_Krom','TN_Merdiven');p.inputs['Roughness'].default_value=dict(TN_Krom=.22,TN_Lastik=.8).get(n,.4)
    if n=='TN_Van': x=t.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(K+'T_TN_Van.png');x.image.alpha_mode='CHANNEL_PACKED';t.links.new(x.outputs[0],p.inputs['Base Color']);mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[3].default_value=.06;mr.inputs[4].default_value=.38;t.links.new(x.outputs[1],mr.inputs[0]);t.links.new(mr.outputs[0],p.inputs['Roughness'])
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.5,.8,1);sl=bpy.data.lights.new('s','SUN');sl.energy=4;sl.color=(1,.86,.66);so=bpy.data.objects.new('s',sl);so.rotation_euler=(1.1,0,2.2);sc.collection.objects.link(so);bpy.ops.mesh.primitive_plane_add(size=9000);bpy.context.object.location=(0,0,0)
cd=bpy.data.cameras.new('c');cm=bpy.data.objects.new('c',cd);sc.collection.objects.link(cm);sc.camera=cm;cd.clip_end=90000;cd.angle=.75;sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=False;sc.render.resolution_x,sc.render.resolution_y=900,560;sc.view_settings.view_transform='Standard';J=[]
for i,(lo,z) in enumerate((((-6.2,4.0,1.7),(-.2,0,1.05)),((5.6,-4.6,1.7),(.2,0,1.05)))): cm.location=[100*v for v in lo];cm.rotation_euler=(Vector([100*v for v in z])-cm.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/van%d.png'%i;bpy.ops.render.render(write_still=True);J.append(cv2.imread('/tmp/van%d.png'%i))
cv2.imwrite('/tmp/w.jpg',np.vstack(J+[cv2.resize(A[:,:,:3],(900,900))]))
