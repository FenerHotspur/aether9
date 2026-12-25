# Cape Halcyon çıkış tüneli -> SM_TN_Tunel. Metre; +X çıkışa bakar, ağız x=0, tünel -34'e gider, zemin z=0. Sol duvar +Y (Unreal'de aynalanır).  python3 Tools/a9_tn_mesh.py
import bpy,math,cv2,numpy as np
from mathutils import Vector
K='/home/claude/aether9/Kaynak_Varliklar/Paket/Tunel/';L=34.;YL,YR,YS=4.4,-4.6,-1.6;H,TP=4.1,1.85
V=[];F=[];U=[];M=[];R=[]                                                # köşe, yüz, uv, malzeme, renk (ışık payı)
def isik(x): return 1.                                                  
def q(p,uv,m,c=1.):
    b=len(V);V.extend(p);F.append(tuple(range(b,b+len(p))));U.append(uv);M.append(m);R.append([c(v) if callable(c) else c for v in p])
# ışık: lamba sıralarının altında açık, aralarında koyu; ağza doğru dışarının ışığı
ORTA=(0,2.);LX=[-31.2+3.4*i for i in range(9)];SON=(2,6)                            # iki lamba yanmaz
def I(p):
    x,y,z=p;t=.40
    for i,lx in enumerate(LX):
        for s in(-1,1):
            if (i in SON and s>0) or (i==4 and s<0): continue
            d2=(x-lx)**2+(y-s*1.75)**2+(z-4.45)**2;t+=1.55/(1.+d2*.55)
    return min(t+ .35*math.exp(min(x,0)/3.),1.6)
def duvar(x0,x1,n,f,uvf,m,w):                                           # f(x,t): t boyunca w parça
    for i in range(n):
        for j in range(w):
            a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;t0,t1=j/w,(j+1)/w;p=[f(a,t0),f(b,t0),f(b,t1),f(a,t1)];u=[uvf(a,t0),uvf(b,t0),uvf(b,t1),uvf(a,t1)];nn=(Vector(p[1])-Vector(p[0])).cross(Vector(p[3])-Vector(p[0]));ic_=Vector(((a+b)/2,ORTA[0],ORTA[1]))-Vector(p[0]);z_=nn.dot(ic_)<0;q(p[::-1] if z_ else p,u[::-1] if z_ else u,m,I)      # yüz hep tünelin eksenine bakar
N=5
duvar(-L,0,N,lambda x,t:(x,YL,H*(1-t)),lambda x,t:((x+L)/6.79,t),'TN_Sol',1)
duvar(-L,0,N,lambda x,t:(x,YR,H*t),lambda x,t:(-(x+L)/7.92,1-t),'TN_Sag',1)
duvar(-L,0,N,lambda x,t:(x,YS+(3.9+1.6)*t,0),lambda x,t:((x+L)/7.06,1-t),'TN_Yol',1)
duvar(-L,0,N,lambda x,t:(x,YL-.5*(1-t),.16-.0*t),lambda x,t:((x+L)/3.1,.60+.05*t),'TN_Sag',1);duvar(-L,0,N,lambda x,t:(x,YL-.5,.16*t),lambda x,t:((x+L)/3.1,.62+.02*t),'TN_Sag',1)
ark=lambda t:(YR+(YL-YR)*(.5-.5*math.cos(math.pi*t)),H+TP*math.sin(math.pi*t))
duvar(-L,0,N,lambda x,t:(x,*ark(t)),lambda x,t:((x+L)/7.8,t*4.6),'TN_Tavan',18)
# sağda yükseltilmiş yaya yolu ve korkuluk
KZ=.75;duvar(-L,-1.2,N,lambda x,t:(x,YR+(YS-YR)*t,KZ),lambda x,t:((x+L)/4.2,.55+.35*t),'TN_Sag',1);duvar(-L,-1.2,N,lambda x,t:(x,YS,KZ*(1-t)),lambda x,t:((x+L)/4.2,.70+.16*t),'TN_Sag',2);q([(-1.2,YR,0),(-1.2,YS,0),(-1.2,YS,KZ),(-1.2,YR,KZ)],[(0,.9),(.5,.9),(.5,.7),(0,.7)],'TN_Sag',I)
def boru(a,b,r,m,k=8,c=I,uv=(0,0)):
    a,b=Vector(a),Vector(b);t=(b-a).normalized();w=t.cross(Vector((0,0,1)) if abs(t.z)<.9 else Vector((1,0,0))).normalized();v=t.cross(w);n=5 if (b-a).length>20 else 1
    for i in range(n):
        for j in range(k):
            f0,f1=2*math.pi*j/k,2*math.pi*(j+1)/k;p=lambda i_,f:tuple(a+(b-a)*i_/n+r*(math.cos(f)*w+math.sin(f)*v));q([p(i,f1),p(i+1,f1),p(i+1,f0),p(i,f0)],[(uv[0]+j/k*.1,uv[1]+i*.3),(uv[0]+(j+1)/k*.1,uv[1]+i*.3)]*2,m,c)
    if (b-a).length<.1 or m=='TN_Tup':
        for o_,s in((a,-1),(b,1)): l=[tuple(o_+r*(math.cos(2*math.pi*j/k)*w+math.sin(2*math.pi*j/k)*v)) for j in range(k)];q(l if s>0 else l[::-1],[(.02,.02)]*k,m,c)
def kutu(c,s,m,cc=I,uvs=None):
    x,y,z=c;a,b,h=[v/2 for v in s];P=lambda i,j,k:(x+i*a,y+j*b,z+k*h);uv=[(0,1),(1,1),(1,0),(0,0)]
    for g in([(1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)],[(-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1)],[(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)],[(1,1,-1),(-1,1,-1),(-1,1,1),(1,1,1)],[(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],[(-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,-1)]): q([P(*v) for v in g],uvs or uv,m,cc)
yk=YS-.10
for z in(KZ+1.05,KZ+.55): boru((-L+.2,yk,z),(-1.5,yk,z),.028,'TN_Sari')
for i in range(17): boru((-L+.6+i*2.,yk,KZ),(-L+.6+i*2.,yk,KZ+1.05),.026,'TN_Sari')
# lambalar: sac başlık, iki tüp, askı çubuğu
for i,lx in enumerate(LX):
    for s in(-1,1):
        son=(i in SON and s>0) or (i==4 and s<0);y=s*1.75;kutu((lx,y,4.62),(1.28,.30,.06),'TN_Boya');[boru((lx+k,y,4.65),(lx+k,y,H+TP*.93),.010,'TN_Koyu',5) for k in(-.5,.5)]
        for sy in(-1,1): boru((lx-.6,y+sy*.07,4.565),(lx+.6,y+sy*.07,4.565),.019,'TN_Koyu' if son else 'TN_Tup',8,1.);kutu((lx,y+sy*.155,4.60),(1.28,.012,.10),'TN_Boya')
for y,z in((YL-.06,3.72),(YL-.06,3.60),(YR+.06,3.5),(YR+.06,3.72),(YR+.06,3.1)): boru((-L,y,z),(0,y,z),.032,'TN_Koyu',7)
# kablo merdiveni sağ üstte
for y in(-2.75,-3.25): [kutu((-L+L/5*(i+.5),y,5.02),(L/5,.035,.10),'TN_Koyu') for i in range(5)]
for i in range(113): kutu((-L+.15+i*.3,-3.0,5.0),(.035,.5,.025),'TN_Koyu')
for i in range(9): boru((-L+2+i*3.8,-3.0,5.0),(-L+2+i*3.8,-3.0,5.75),.012,'TN_Koyu',5)
# göz kaburgaları
for i in range(1,5):
    x=-L+i*6.79
    for a,b,y,n in((0,H,YL,-1),(0,H,YR,1)): kutu((x,y+n*.09,H/2),(.42,.20,H),'TN_Sag',I,[(.10,.95),(.15,.95),(.15,.05),(.10,.05)])
    for j in range(18):
        p0,p1=ark(j/18),ark((j+1)/18);g=lambda p,k:(p[0]*(1-k),H+(p[1]-H)*(1-k)-k*.12)
        a0,a1=g(p0,.045),g(p1,.045);uv=[(0,0),(.1,0),(.1,.3),(0,.3)]
        q([(x-.21,*a0),(x+.21,*a0),(x+.21,*a1),(x-.21,*a1)],uv,'TN_Tavan',I);q([(x-.21,*p0),(x-.21,*a0),(x-.21,*a1),(x-.21,*p1)],uv,'TN_Tavan',I);q([(x+.21,*a0),(x+.21,*p0),(x+.21,*p1),(x+.21,*a1)],uv,'TN_Tavan',I)
# dip: kapalı iki çelik kanat
KY0,KY1,KH=.56,1.64,2.16
for a,b,z0,z1 in((YR,KY0,0,KH),(KY1,YL,0,KH),(YR,YL,KH,6.0)):
    ny,nz=max(1,int((b-a)/60)),max(1,int((z1-z0)/60))
    for i in range(ny):
        for j in range(nz): p=[(-L,a+(b-a)*(i+u)/ny,z0+(z1-z0)*(j+v)/nz) for u,v in((0,0),(1,0),(1,1),(0,1))];q(p,[(v[1]/7.92,1-v[2]/4.1) for v in p],'TN_Sag',I)
for y in(KY0-.06,KY1+.06): kutu((-L+.03,y,KH/2),(.08,.12,KH+.24),'TN_Boya')
kutu((-L+.03,(KY0+KY1)/2,KH+.06),(.08,KY1-KY0+.24,.12),'TN_Boya')
# ağız: başlık duvarı, açıklık 7,6 x 4,55; kanat duvarları dışa açılır ve alçalır; iki patlama kapısı açık durur
Y0,Y1,ZB=-3.95,3.65,4.55
D=lambda p:.62+.10*min(p[2]/4,1)
def lev(P,uvk=4.): q(P,[((v[0]+v[1])/uvk,1-v[2]/4.6) for v in P],'TN_Dis',D)
for X,n in((0.,-1),(.7,1)):
    g=[[(X,Y1,0),(X,YL+4,0),(X,YL+4,7.2),(X,Y1,7.2)],[(X,YR-4,0),(X,Y0,0),(X,Y0,7.2),(X,YR-4,7.2)],[(X,Y0,ZB),(X,Y1,ZB),(X,Y1,7.2),(X,Y0,7.2)]]
    for P in g: lev(P if n>0 else P[::-1])
lev([(0,Y1,0),(.7,Y1,0),(.7,Y1,ZB),(0,Y1,ZB)][::-1]);lev([(0,Y0,0),(.7,Y0,0),(.7,Y0,ZB),(0,Y0,ZB)]);lev([(0,Y0,ZB),(.7,Y0,ZB),(.7,Y1,ZB),(0,Y1,ZB)])
for s,y in((1,Y1+.35),(-1,Y0-.35)):
    a,b=(.7,y,0),(8.2,y+s*2.6,0)
    for k in range(6):
        u,v=k/6,(k+1)/6;P=lambda w,z:(a[0]+(b[0]-a[0])*w,a[1]+(b[1]-a[1])*w,z);h=lambda w:7.2-5.9*w;r=[P(u,0),P(v,0),P(v,h(v)),P(u,h(u))];lev(r if s<0 else r[::-1])
        o=[tuple(Vector(p)+Vector((0,s*.45,0))) for p in r];lev(o[::-1] if s<0 else o);lev([r[3],r[2],o[2],o[3]] if s<0 else [r[3],o[3],o[2],r[2]])
for s,y in((1,YL-.14),(-1,YR+.14)): kutu((-2.15,y,2.30),(3.75,.16,4.4),'TN_Kapi',I)
# tünelin üstü ve yanları: otlu toprak set
def set_(P): q(P,[(v[0]/6,v[1]/6) for v in P],'TN_Toprak',1.)
XB=-64.;YA,YB=YL+4,YR-4;ZT=7.05
for i in range(8):
    x0,x1=.35+(XB-.35)*i/8,.35+(XB-.35)*(i+1)/8;set_([(x1,YB,ZT),(x0,YB,ZT),(x0,YA,ZT),(x1,YA,ZT)]);set_([(x1,YA,ZT),(x0,YA,ZT),(x0,YA+17,0),(x1,YA+17,0)]);set_([(x1,YB-17,0),(x0,YB-17,0),(x0,YB,ZT),(x1,YB,ZT)])
set_([(.35,YA,0),(.35,YA+17,0),(.35,YA,ZT)]);set_([(.35,YB,0),(.35,YB,ZT),(.35,YB-17,0)]);set_([(XB,YA,ZT),(XB,YA,0),(XB,YB,0),(XB,YB,ZT)])
# dışarıda yol: tünel yolunun devamı, sonra saha yoluna karışır
duvar(0,31,2,lambda x,t:(x,YS-1.+(3.9+2.6)*t,.0),lambda x,t:((x+L)/7.06,1-t),'TN_YolDis',1)
bpy.ops.wm.read_factory_settings(use_empty=True);ml=sorted(set(M));me=bpy.data.meshes.new('SM_TN_Tunel');me.from_pydata([tuple(100*c for c in v) for v in V],[],F)
MT={}
for n in ml:
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');gm=t.nodes.new('ShaderNodeNewGeometry');sh=t.nodes.new('ShaderNodeMixShader');ko=t.nodes.new('ShaderNodeEmission');ko.inputs[0].default_value=(1,0,1,1);t.links.new(gm.outputs['Backfacing'],sh.inputs[0]);t.links.new(e.outputs[0],sh.inputs[1]);t.links.new(ko.outputs[0],sh.inputs[2]);t.links.new(sh.outputs[0],o.inputs[0]);me.materials.append(m)
    d=dict(TN_Sari=(.55,.36,.04),TN_Boya=(.32,.33,.30),TN_Tup=(3.,3.3,2.9),TN_Koyu=(.03,.03,.028),TN_Toprak=(.07,.08,.03)).get(n);c=t.nodes.new('ShaderNodeVertexColor');c.layer_name='R';mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1.;t.links.new(c.outputs[0],mx.inputs[7]);t.links.new(mx.outputs[2],e.inputs[0])
    if d: mx.inputs[6].default_value=(*d,1)
    else: x=t.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(K+'T_TN_%s.png'%dict(TN_YolDis='Yol',TN_Dis='Sag').get(n,n[3:]));t.links.new(x.outputs[0],mx.inputs[6])
me.polygons.foreach_set('material_index',[ml.index(x) for x in M]);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for u in U for (a,b) in u for c in(a,1-b)]))
c=me.color_attributes.new('R','BYTE_COLOR','CORNER');c.data.foreach_set('color',np.float32([[min(v/1.6,1)]*3+[1] for r in R for v in r]).ravel());me.validate();me.update();o=bpy.data.objects.new('SM_TN_Tunel',me);bpy.context.scene.collection.objects.link(o);print('üçgen',sum(len(f)-2 for f in F))
o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.fbx(filepath=K+'SM_TN_Tunel.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',colors_type='LINEAR',bake_anim=False,path_mode='STRIP')
sc=bpy.context.scene;cd=bpy.data.cameras.new('c');cm=bpy.data.objects.new('c',cd);sc.collection.objects.link(cm);sc.camera=cm;cd.clip_end=90000;cd.angle=math.radians(81);sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.10,.13,.25,1)
sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.use_denoising=False;sc.render.resolution_x,sc.render.resolution_y=800,450;sc.view_settings.view_transform='Standard';J=[]
for i,(lo,z) in enumerate((((-32,0,1.7),(0,-.3,2.1)),((-17,0,1.7),(0,0,2.1)),((-9,-.5,1.7),(-34,1.1,1.8)),((9,1,1.7),(-6,0,2.6)))):
    cm.location=[100*v for v in lo];cm.rotation_euler=(Vector([100*v for v in z])-cm.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/tn%d.png'%i;bpy.ops.render.render(write_still=True);J.append(cv2.imread('/tmp/tn%d.png'%i))
cv2.imwrite('/tmp/tn.jpg',np.vstack([np.hstack(J[:2]),np.hstack(J[2:])]))
