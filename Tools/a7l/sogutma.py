# Su soğutmalı iç giysi (sahibin 03 numaralı resmi) -> SM_A7_Ic, SM_A7_Hortum, SM_A7_HortumKivrik + T_A7_Ic.png.  python3 Tools/a7l/sogutma.py
# Eksen: -X ön yüz, Z yukarı, cm; pivot zeminde, duvarda (x=0 duvar). Çorapsız gövde askıda durur, boş kumaş yassıdır.
import bpy,cv2,numpy as np
from mathutils import Vector
KOK='/home/claude/aether9/Kaynak_Varliklar/';P=KOK+'Paket/A7L/';a=cv2.imread(KOK+'Paketler_2412/apollo_a7l/temiz/03_sogutma.jpg');h0,w0=a.shape[:2];S=w0/1659
# kumaş maskesi: gri zeminden GrabCut
k=.5;s=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);m=np.full(s.shape[:2],cv2.GC_BGD,'uint8');q=lambda v:int(v*S*k)
m[q(150):q(2060),q(400):q(1262)]=cv2.GC_PR_BGD;lab=cv2.cvtColor(s,cv2.COLOR_BGR2LAB).astype(int);m[(lab[...,2]>133)&(m==cv2.GC_PR_BGD)]=cv2.GC_PR_FGD
cv2.grabCut(s,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK);M=((m==1)|(m==3)).astype('uint8')
M[q(1945):]=0;M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((9,9)));M=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((5,5)))
n,L,st,_=cv2.connectedComponentsWithStats(M);M=(L==1+st[1:,4].argmax()).astype('uint8')
# okunmaz yazılı küçük etiket düz kumaş olur
r=a.copy();e=np.zeros((h0,w0),'uint8');cv2.circle(e,(int(906*S),int(812*S)),int(27*S),255,-1);r=cv2.inpaint(r,e,5,cv2.INPAINT_TELEA)
# derinlik: uzuv ortası kabarık, kenar yassı; ince ayrıntı (hortumlar) resmin parlaklığından
d=cv2.distanceTransform(M,cv2.DIST_L2,5);cm=172/((1945-160)*S*k)
T=np.minimum(d*cm,11.);ge=6.5*np.sqrt(np.clip(1-(1-T/11.)**2,0,1));ge=cv2.GaussianBlur(ge.astype('f'),(0,0),4)
g=cv2.cvtColor(s,cv2.COLOR_BGR2GRAY).astype('f');ince=np.clip(cv2.GaussianBlur(g,(0,0),1.5)-cv2.GaussianBlur(g,(0,0),9),-14,14)/14*.35;D=(ge+ince)*M
# doku: maske dışı kenar rengiyle dolar
B=cv2.dilate(M,np.ones((3,3)));y0,y1,x0,x1=q(150),q(1950),q(405),q(1255);R_=cv2.resize(r,(s.shape[1],s.shape[0]),interpolation=cv2.INTER_AREA);ic=cv2.erode(M,np.ones((7,7)));dol=R_.copy();cur=ic.copy()
for _ in range(40):
    b=cv2.blur((dol*cur[...,None]).astype('f'),(5,5));c=cv2.blur(cur.astype('f'),(5,5));y=(cur==0)&(c>0);dol[y]=(b[y]/c[y][:,None]).clip(0,255).astype('uint8');cur[y]=1
dol[cur==0]=(205,216,222);t=dol[y0:y1,x0:x1];cv2.imwrite(P+'T_A7_Ic.png',cv2.resize(t,(1024,2048),interpolation=cv2.INTER_CUBIC))
bpy.ops.wm.read_factory_settings(use_empty=True)
MT={}
for n_,c in dict(Ic=(1,1,1),Celik=(.5,.5,.5),Hortum=(.8,.78,.68)).items():
    m_=bpy.data.materials.new('M_A7_'+n_);m_.use_nodes=True;b=m_.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.8 if n_=='Ic' else .3;MT[n_]=m_
    if n_=='Ic': tx=m_.node_tree.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(P+'T_A7_Ic.png');m_.node_tree.links.new(tx.outputs[0],b.inputs['Base Color'])
O={}
def yaz(ad,parca):
    V=[];F=[];U=[];I=[];ml=[];b=0
    for v,f,u,mt in parca:
        if mt not in ml: ml.append(mt)
        V+=[(x,-y,z) for x,y,z in v];F+=[tuple(int(i)+b for i in q_[::-1]) for q_ in f];U+=[tuple(u[i]) for q_ in f for i in q_[::-1]];I+=[ml.index(mt)]*len(f);b+=len(v)
    me=bpy.data.meshes.new(ad);me.from_pydata(V,[],F);l=me.uv_layers.new(name='u');l.data.foreach_set('uv',np.float32(U).ravel());[me.materials.append(MT[x]) for x in ml];me.polygons.foreach_set('material_index',I);me.polygons.foreach_set('use_smooth',[len(f)<9 for f in F]);me.validate();me.update()
    o=bpy.data.objects.new('SM_A7_'+ad,me);bpy.context.scene.collection.objects.link(o);O[ad]=o;print(ad,sum(len(x)-2 for x in F),'üçgen',[round(v,1) for v in o.dimensions])
# maskenin dışındaki her nokta için en yakın kenar noktası
_,LB=cv2.distanceTransformWithLabels(1-M,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.nonzero(M);LX=np.zeros(LB.max()+1,int);LY=LX.copy();LX[LB[yy,xx]]=xx;LY[LB[yy,xx]]=yy;EX,EY=LX[LB],LY[LB]
ORT=(415+1245)/2*S*k;TAB=14.                      # paçalar zeminden 14 cm yukarıda
yer=lambda px,py:((px-ORT)*cm,TAB+(q(1945)-py)*cm)
def yuz(on,ad):
    ys=np.arange(y0,y1,ad);xs=np.arange(x0,x1,ad);px,py=np.meshgrid(xs,ys);mm=M[np.ix_(ys,xs)]>0;ku=np.where(mm,0,1);px=np.where(mm,px,EX[np.ix_(ys,xs)]);py=np.where(mm,py,EY[np.ix_(ys,xs)]);dd=D[py,px] if 1 else D[np.ix_(ys,xs)];Y,Z=yer(px,py);X=-9.-dd if on else -9.+dd*.55;n_=len(xs);F=[]
    for j in range(len(ys)-1):
        for i in range(n_-1):
            K=[j*n_+i,j*n_+i+1,(j+1)*n_+i+1,(j+1)*n_+i];o=[mm.ravel()[v] for v in K]
            if sum(o)<1: continue
            qx=[int(px.ravel()[v]) for v in K];qy=[int(py.ravel()[v]) for v in K]
            if max(qx)-min(qx)>2*ad or max(qy)-min(qy)>2*ad: continue      # kol ile gövde arasında köprü kurma
            F.append(K if on else K[::-1])                  # kenardaki köşeler çizginin üstüne çekilmiştir
    kul=np.unique(np.concatenate([np.array(f) for f in F]));no=-np.ones(mm.size,int);no[kul]=np.arange(len(kul));u=np.stack([(px-x0)/(x1-x0),1-(py-y0)/(y1-y0)],-1).reshape(-1,2)
    return np.stack([X,Y,Z],-1).reshape(-1,3)[kul],[no[np.array(f)] for f in F],u[kul],'Ic'
def boru(yol,r,mt,n=8,yassi=None):
    p=np.float32(yol);V=[];F=[];U=[]
    for i in range(len(p)):
        t_=p[min(i+1,len(p)-1)]-p[max(i-1,0)];t_/=np.linalg.norm(t_);w=np.cross(t_,(1,0,0) if abs(t_[0])<.9 else (0,1,0));w/=np.linalg.norm(w);v_=np.cross(t_,w);e_=1. if yassi is None else yassi[i]
        for j in range(n): f=2*np.pi*j/n;V.append(p[i]+r*(np.cos(f)*w*(2-e_)+np.sin(f)*v_*e_));U.append((j/n,i/len(p)))
    for i in range(len(p)-1):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    F+=[tuple(range(n))[::-1],tuple((len(p)-1)*n+j for j in range(n))];return V,F,U,mt
def kub(P4,n=9):
    P4=np.float32(P4);r=[]
    for i in range(1,len(P4)-2):
        a_,b_,c_,d_=P4[i-1:i+3];tt=np.linspace(0,1,n,endpoint=False)[:,None];r.append(.5*((2*b_)+(-a_+c_)*tt+(2*a_-5*b_+4*c_-d_)*tt**2+(-a_+3*b_-3*c_+d_)*tt**3))
    return np.concatenate(r+[P4[-2:-1]])
ust=TAB+(q(1945)-q(165))*cm;om=ust-13                 # askı çubuğu omuz altında, kanca duvardaki rayda
ask=[boru([(-9,-19,om-2),(-9,-10,om+3),(-9,0,om+6),(-9,10,om+3),(-9,19,om-2)],.55,'Celik'),boru(kub([(-9,0,om),(-9,0,om+6),(-9,0,ust+4),(-9.6,0,ust+8),(-7,0,ust+10.5),(-4.6,0,ust+8.5),(-4.6,0,ust+7)]),.35,'Celik'),boru([(-6.5,-30,ust+8.6),(-6.5,30,ust+8.6)],.9,'Celik',10)]
ask+=[boru([(0,y,ust+8.6),(-6.5,y,ust+8.6)],.8,'Celik') for y in(-24,24)]+[boru([(0,y,ust+8.6),(-.8,y,ust+8.6)],3.,'Celik',14) for y in(-24,24)]
yaz('Ic',[yuz(1,6),yuz(0,7)]+ask)
# belden sarkan besleme hortumu: sağlamı yuvarlak bir ilmek, ezilmişi keskin katlanmış ve yassı
yb,zb=yer(972*S*k,868*S*k)[0],yer(0,868*S*k)[1];d0=-9-6.4
sag=kub([(d0+2,yb,zb+1),(d0+1,yb,zb),(d0-3.5,yb+3,zb-1),(d0-4.5,yb+8,zb-9),(d0-4,yb+6,zb-19),(d0-3,yb-1,zb-21),(d0-1.8,yb-3,zb-13),(d0+1,yb-2,zb-8),(d0+3,yb-2,zb-6)],12)
kiv=kub([(d0+2,yb,zb+1),(d0+1,yb,zb),(d0-3.5,yb+3,zb-1),(d0-5,yb+9,zb-6),(d0-5,yb+10.2,zb-8.6),(d0-4.6,yb+5,zb-9.4),(d0-3,yb-2,zb-15),(d0-1.8,yb-4,zb-12),(d0+1,yb-2,zb-8),(d0+3,yb-2,zb-6)],12)
ez=1-.72*np.exp(-(np.linalg.norm(kiv-np.float32([d0-5,yb+10.2,zb-8.6]),axis=1)/2.4)**2)
hal=lambda y:boru([(d0+.8,yb+y,zb+(0 if y==0 else -8)),(d0-.6,yb+y,zb+(0 if y==0 else -8))],1.7,'Celik',14)
yaz('Hortum',[boru(sag,.75,'Hortum',10),hal(0),hal(-2)]);yaz('HortumKivrik',[boru(kiv,.75,'Hortum',10,ez),hal(0),hal(-2)])
for n_,o in O.items():
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.fbx(filepath=P+'SM_A7_%s.fbx'%n_,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
sc=bpy.context.scene;cd=bpy.data.cameras.new('c');c=bpy.data.objects.new('c',cd);sc.collection.objects.link(c);sc.camera=c;cd.clip_end=5000;bak=lambda o,z:setattr(o,'rotation_euler',(Vector(z)-o.location).to_track_quat('-Z','Y').to_euler())
l=bpy.data.lights.new('l','AREA');l.energy=9e5;l.size=100;x=bpy.data.objects.new('l',l);x.location=(-260,190,280);sc.collection.objects.link(x);bak(x,(0,0,100))
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.3,.31,.32,1)
bpy.ops.mesh.primitive_plane_add(size=600,location=(0,0,0),rotation=(0,np.pi/2,0))
sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=False;sc.render.resolution_x,sc.render.resolution_y=480,640;sc.view_settings.view_transform='Standard';J=[]
for i,(lo,z,f,kv) in enumerate((((-360,40,120),(0,0,105),52,0),((-240,-230,150),(0,0,105),52,0),((-110,-60,115),(-15,-10,105),52,0),((-110,-60,115),(-15,-10,105),52,1))):
    O['Hortum'].hide_render=bool(kv);O['HortumKivrik'].hide_render=not kv;c.location=lo;cd.lens=f;bak(c,z);sc.render.filepath='/tmp/ic%d.png'%i;bpy.ops.render.render(write_still=True);J.append(cv2.imread('/tmp/ic%d.png'%i))
cv2.imwrite('/tmp/ic.jpg',cv2.hconcat(J))
