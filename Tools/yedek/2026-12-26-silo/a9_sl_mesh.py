# SHADOWLINE-14: kurgusal küçük krater (Shackleton sırtında). Arazi, sonda, röle, gök kubbesi. python3 Tools/a9_sl_mesh.py
# Metre; +X kraterin içi, Z yukarı, güneş -X yönünde 1,5 derece yüksekte. Köşe rengi: R güneş (0-1), G aydınlık sırttan gelen soluk ışık, B kırağı (tahmin).
import bpy,bmesh,math,os,numpy as np
from scipy.ndimage import zoom,gaussian_filter
K='Kaynak_Varliklar/Golge/';rg=np.random.default_rng(14);H=5.
X=np.arange(-260,1500+H,H);Y=np.arange(-560,560+H,H);x,y=np.meshgrid(X,Y,indexing='ij')
S=lambda t:(lambda t:t*t*t*(t*(6*t-15)+10))(np.clip(t,0,1))
SIRT=((175,105,9.),(345,-95,9.),(520,135,8.5),(690,-70,7.5))                       # x, geçidin y'si, yükseklik
def gur(b,s):
    r=np.random.default_rng(s).standard_normal((int((X[-1]-X[0])/b)+4,int((Y[-1]-Y[0])/b)+4));f=zoom(r,(x.shape[0]/r.shape[0],x.shape[1]/r.shape[1]),order=3)[:x.shape[0],:x.shape[1]];return f/f.std()
h=-118*S(x/760.)+185*S((x-960)/420.)+165*S((np.abs(y+25*np.sin(x/210.))-300)/230.)*S((x+90)/260.)
for i,(cx,gy,a) in enumerate(SIRT):
    c=cx+30*np.sin(y/95.+i*1.7);h+=a*np.exp(-((x-c)/27.)**2)*(1-.86*np.exp(-((y-gy)/46.)**2))
P=(828.,92.);d=np.hypot(x-P[0],y-P[1]);h+=-13*np.exp(-(d/52.)**2)+2.6*np.exp(-((d-78)/20.)**2)                                      # iki kez gölgeli çukur
g1,g2,g3=gur(70,1),gur(26,2),gur(11,3);h+=1.1*g1+.42*g2+.11*g3
for _ in range(150):
    cx,cy,r=rg.uniform(-240,1000),rg.uniform(-330,330),rg.uniform(3.5,17)**1.0
    if any(math.hypot(cx-q[0],cy-q[1])<r+34 for q in(P,)) or (-70<cx<30 and abs(cy)<40): continue
    q=np.hypot(x-cx,y-cy)/r;h+=np.where(q<1,-.17*r*(1-q**2),0)+.035*r*np.exp(-((q-1.08)/.22)**2)
yol=np.exp(-((x+30)/50.)**2-(y/36.)**2);h=h*(1-yol)+np.where(True,0,0)*yol
gx,gy=np.gradient(h,H);egim=np.degrees(np.arctan(np.hypot(gx,gy)))
# güneş: her noktadan ufka yürü; disk yarım derece, yumuşak kenar
e0=1.5;gorun=np.full(h.shape,9.)
for k in range(1,x.shape[0]):
    t=k*H;v=np.full(h.shape,-9.);v[k:]=np.degrees(np.arctan((h[:-k]-h[k:])/t));gorun=np.minimum(gorun,e0-v)
gorun=np.minimum(gorun,e0);gun=np.clip(gorun/.53+.5,0,1);n=np.stack([-gx,-gy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);sd=np.array([-math.cos(math.radians(e0)),0,math.sin(math.radians(e0))]);carp=np.clip(n@sd,0,1);R_=gun*carp
# karşı sırtın aydınlık tepesinden gelen ışık: açık gökyüzü payı ve doğuya (karşı duvara) dönüklük
lit=np.argwhere((R_>.25)&(x>1000));lit=lit[rg.permutation(len(lit))[:60]];G_=np.zeros_like(h)
for i,j in lit:
    dx,dy,dz=X[i]-x,Y[j]-y,h[i,j]-h;l=np.sqrt(dx*dx+dy*dy+dz*dz)+1;G_+=np.clip((n[...,0]*dx+n[...,1]*dy+n[...,2]*dz)/l,0,1)/l**2
G_=gaussian_filter(G_,1);cukur=np.exp(-(d/60.)**4);G_=np.clip(G_/np.percentile(G_[(x<950)&(x>50)],97),0,1)*(1-.93*cukur)
B_=np.clip(np.exp(-(d/50.)**2)*(.55+.35*g2),0,1)
print('güneşli pay x<0: %.2f, 60<x<900: %.4f'%((gun[(x<-10)&(abs(y)<150)]>.5).mean(),(gun[(x>60)&(x<900)]>.05).mean()),'eğim yüzdelik',np.percentile(egim[(x>0)&(x<800)&(abs(y)<250)],[50,80,95]).round(1),'dip',h.min().round(1))
np.savez_compressed('/tmp/sl.npz',X=X,Y=Y,h=h,egim=egim,R=R_,G=G_)
bpy.ops.wm.read_factory_settings(use_empty=True)
def yaz(ad,V,F,mat,renk=None,uv=None):
    me=bpy.data.meshes.new(ad);me.from_pydata([(a,-b,c) for a,b,c in V],[],[f[::-1] for f in F]);me.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat));me.polygons.foreach_set('use_smooth',[True]*len(F))
    if renk is not None: c=me.color_attributes.new('Col','BYTE_COLOR','CORNER');ix=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',ix);c.data.foreach_set('color_srgb',np.concatenate([renk[ix],np.ones((len(ix),1))],1).astype('f').ravel())
    me.update();o=bpy.data.objects.new(ad,me);bpy.context.collection.objects.link(o);print(ad,len(V),len(F));return o
nx,ny=x.shape;I=np.arange(nx*ny).reshape(nx,ny);F=[]
for i in range(nx-1):
    for j in range(ny-1): a,b,c,e=I[i,j],I[i+1,j],I[i+1,j+1],I[i,j+1];F+=[(a,b,c),(a,c,e)] if abs(h[i,j]-h[i+1,j+1])<abs(h[i+1,j]-h[i,j+1]) else [(a,b,e),(b,c,e)]
O=[yaz('SM_SL_Arazi',np.stack([x,y,h],-1).reshape(-1,3).tolist(),[tuple(int(k) for k in f) for f in F],'M_SL_Zemin',np.stack([R_**.5,G_**.5,B_],-1).reshape(-1,3))]
# dış ufuk: arazinin ötesinde kaybolmasın diye geniş halka gerekmez; yan duvarlar 165 m yükselir.
def parca(ad,L):
    V,F,M=[],[],[]
    for v,f,m in L: b=len(V);V+=v;F+=[tuple(i+b for i in q) for q in f];M+=[m]*len(f)
    me=bpy.data.meshes.new(ad);me.from_pydata([(a,-b,c) for a,b,c in V],[],[f[::-1] for f in F]);ml=sorted(set(M));[me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m)) for m in ml];me.polygons.foreach_set('material_index',[ml.index(m) for m in M]);me.uv_layers.new(name='u');me.update();o=bpy.data.objects.new(ad,me);bpy.context.collection.objects.link(o);O.append(o);print(ad,len(F))
def kutu(c,b,m,ry=0.,rz=0.):
    v=[];cy,sy,cz,sz=math.cos(ry),math.sin(ry),math.cos(rz),math.sin(rz)
    for i in(-.5,.5):
        for j in(-.5,.5):
            for k in(-.5,.5): p=[i*b[0],j*b[1],k*b[2]];p=[p[0]*cy+p[2]*sy,p[1],-p[0]*sy+p[2]*cy];p=[p[0]*cz-p[1]*sz,p[0]*sz+p[1]*cz,p[2]];v.append((c[0]+p[0],c[1]+p[1],c[2]+p[2]))
    return v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m
def boru(a,b,r,m,n=10,r2=None):
    a,b=np.array(a,float),np.array(b,float);t=(b-a)/np.linalg.norm(b-a);e=np.cross(t,(0,0,1) if abs(t[2])<.9 else (1,0,0));e/=np.linalg.norm(e);g=np.cross(t,e);v=[tuple(p+(e*math.cos(2*math.pi*k/n)+g*math.sin(2*math.pi*k/n))*q) for p,q in((a,r),(b,r if r2 is None else r2)) for k in range(n)]
    return v,[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))],m
def canak(c,r,der,m,ry=0.,n=20,k=5):
    v=[];f=[]
    for i in range(k+1):
        q=i/k
        for j in range(n): a=2*math.pi*j/n;p=(der*q*q,r*q*math.cos(a),r*q*math.sin(a));v.append((c[0]+p[0]*math.cos(ry)+p[2]*math.sin(ry),c[1]+p[1],c[2]-p[0]*math.sin(ry)+p[2]*math.cos(ry)))
    for i in range(k):
        for j in range(n): f+=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)]
    return v,f+[q[::-1] for q in f],m
AL,FO,BE,EK,KO,IS='EX_Alu','EX_Folyo','EX_Beyaz','EX_Ekran','EX_Koyu','EX_Turuncu'
# röle: üç ayak, 2,4 m direk, küçük çanak, lamba
parca('SM_SL_Role',[boru((math.cos(a)*.55,math.sin(a)*.55,0),(0,0,.75),.018,AL) for a in(0,2.094,4.189)]+[boru((0,0,.5),(0,0,2.35),.022,AL),kutu((0,0,.85),(.26,.20,.30),FO),canak((-.02,0,2.05),.24,.07,BE),boru((0,0,2.35),(0,0,2.43),.035,IS)])
# sonda: yana yatmış; bir ayağı kırık, çanağı yukarı bakıyor, kapağı kapalı
parca('SM_SL_Sonda',[kutu((0,0,.62),(1.15,1.15,.72),FO,.30),kutu((0,0,1.02),(1.22,1.22,.05),BE,.30),kutu((-.62,0,.55),(.05,.46,.40),BE,.30),kutu((-.66,0,.56),(.03,.10,.14),IS,.30),canak((.18,.05,1.45),.46,.13,BE,-1.15),boru((.05,0,1.0),(.2,.05,1.45),.03,AL)]+[boru((.45*sx,.45*sy,.45),(1.05*sx,1.05*sy,-.05 if (sx,sy)!=(1,1) else .35),.035,AL) for sx in(-1,1) for sy in(-1,1)]+[boru((1.05*sx,1.05*sy,-.06),(1.05*sx,1.05*sy,.0),.18,AL,14) for sx,sy in((-1,-1),(-1,1),(1,-1))]+[kutu((.1,1.05,.95),(.8,.9,.03),EK,.1)])
bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=1.);o=bpy.context.object;o.name=o.data.name='SM_SL_Gok';o.data.materials.append(bpy.data.materials.new('M_SL_Gok'))
b=bmesh.new();b.from_mesh(o.data);bmesh.ops.reverse_faces(b,faces=b.faces);b.to_mesh(o.data);b.free();O.append(o)
for o in O:
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+o.name+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=1.,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP',colors_type='SRGB')
