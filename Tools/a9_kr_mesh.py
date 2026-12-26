# Yeraltı koridoru -> SM_KR_Koridor, SM_KR_Kanat (tünele açılan kapı), SM_KR_Akrep/Yelkovan/Saniye. Tünelle aynı eksen (Tools/a9_tn_mesh.py): x -52..-34, orta çizgi y=1,1.  python3 Tools/a9_kr_mesh.py
import bpy,math,cv2,numpy as np
from mathutils import Vector
s_=open('/home/claude/aether9/Tools/a9_tn_mesh.py',encoding='utf-8').read();K='/home/claude/aether9/Kaynak_Varliklar/Paket/Koridor/'
X0,X1,YC,YL,YR,H=-52.,-34.32,1.1,2.7,-.5,2.88;V=[];F=[];U=[];M=[];R=[];ORTA=(1.1,1.5);LX=[-50.4,-47.2,-44.,-40.8,-37.6];PARCA={}
def q(p,uv,m,c=1.):
    b=len(V);V.extend(p);F.append(tuple(range(b,b+len(p))));U.append(uv);M.append(m);R.append([c(v) if callable(c) else c for v in p])
def I(p):
    x,y,z=p;t=.30
    for i,lx in enumerate(LX): d2=(x-lx)**2+(y-YC)**2+(z-2.52)**2;t+=(.55 if i==3 else 1.)*1.15/(1.+d2*.75)
    k=min(y-YR,YL-y,.6)/.6;t*=.72+.28*min(1,max(k,0)+.25*(.4<z<2.4));t*=.80+.20*min(z/.5,1);t*=1.-.45*max(0,(z-2.45)/.43);return min(t,1.6)
exec(s_[s_.index('def duvar('):s_.index('\nN=5')]);exec(s_[s_.index('def boru('):s_.index('yk=YS')])
A=lambda x,y,w,h,k=2:[((x+k)/2048,(y+h-k)/2048),((x+w-k)/2048,(y+h-k)/2048),((x+w-k)/2048,(y+k)/2048),((x+k)/2048,(y+k)/2048)]   # atlas yeri: sol alt, sağ alt, sağ üst, sol üst
Lx=X1-X0;N=5
duvar(X0,X1,N,lambda x,t:(x,YL,H*(1-t)),lambda x,t:((x-X0)/3.04,t),'KR_Duvar',1);duvar(X0,X1,N,lambda x,t:(x,YR,H*t),lambda x,t:(-(x-X0+.8)/3.04,1-t),'KR_Duvar',1)
duvar(X0,X1,N,lambda x,t:(x,YR+(YL-YR)*t,0),lambda x,t:((x-X0)/5.72,1-t),'KR_Yol',1);duvar(X0,X1,N,lambda x,t:(x,YL-(YL-YR)*t,H),lambda x,t:((x-X0)/3.9,t*.8),'KR_Esya',1);TV_=len(U)
for k_ in range(TV_-N,TV_):
    P_=V[4*k_:4*k_+4] if 0 else [V[j] for j in F[k_]];x_=min(p[0] for p in P_);U[k_]=[((1722+312*(YL-p[1])/(YL-YR))/2048,(8 if p[0]<=x_+1e-6 else 888)/2048) for p in P_]
for i in range(11): kutu((X0+.8+i*1.62,YC,H-.09),(.16,YL-YR,.18),'KR_Esya',I,[(1730/2048,20/2048),(1730/2048,880/2048),(1790/2048,880/2048),(1790/2048,20/2048)])
# uçlar: arkada kapalı duvar ve kapı; önde kapı boşluğu y .56..1.64, z 0..2.16 (tünelin arka duvarı da burada)
KY0,KY1,KH=.56,1.64,2.16
def delik(x,n,m,y0,y1,h,uvk=3.04,c=I):
    for a,b,z0,z1 in((y0,KY0,0,KH),(KY1,y1,0,KH),(y0,y1,KH,h)):
        ny=nz=1
        for i in range(ny):
            for j in range(nz):
                p=[(x,a+(b-a)*(i+u)/ny,z0+(z1-z0)*(j+v)/nz) for u,v in((0,0),(1,0),(1,1),(0,1))];p=p if n>0 else p[::-1];q(p,[(v[1]/uvk,1-v[2]/2.88) for v in p],m,c)
delik(X1,-1,'KR_Duvar',YR,YL,H)
g=[[(X1,KY0,0),(X1+.32,KY0,0),(X1+.32,KY0,KH),(X1,KY0,KH)],[(X1+.32,KY1,0),(X1,KY1,0),(X1,KY1,KH),(X1+.32,KY1,KH)],[(X1,KY0,KH),(X1+.32,KY0,KH),(X1+.32,KY1,KH),(X1,KY1,KH)],[(X1,KY0,.004),(X1,KY1,.004),(X1+.32,KY1,.004),(X1+.32,KY0,.004)]]
for P in g: q(P[::-1] if P is not g[3] else P[::-1],[(0,0),(.1,0),(.1,.6),(0,.6)],'KR_Celik',.7)
q([(X0,YL,0),(X0,YR,0),(X0,YR,H),(X0,YL,H)][::-1],[(1.05,0),(0,0),(0,1),(1.05,1)],'KR_Duvar',.45)
# yan kapılar: 3 kapılık doku; sac kasa duvardan 5 cm çıkar
DU=lambda i:[((i+u)/3,v) for u,v in((.004,.998),(.996,.998),(.996,.002),(.004,.002))]
def yankapi(x,y,n,i):                                                    # n: +1 sağ duvar (yüzü +y), -1 sol duvar
    w,h,d=1.12,2.24,.05;a=[(x+n*w/2,y+n*d,0),(x-n*w/2,y+n*d,0),(x-n*w/2,y+n*d,h),(x+n*w/2,y+n*d,h)];q(a,DU(i),'KR_Kapi',I)
    for k in(-1,1): xx=x+k*w/2;P=[(xx,y,0),(xx,y+n*d,0),(xx,y+n*d,h),(xx,y,h)];q(P if k*n>0 else P[::-1],[(0,1),(.02,1),(.02,0),(0,0)],'KR_Celik',I)
    q([(x-w/2,y,h),(x+w/2,y,h),(x+w/2,y+n*d,h),(x-w/2,y+n*d,h)][::1 if n>0 else -1],[(0,1),(.02,1),(.02,0),(0,0)],'KR_Celik',I)
yankapi(-43.6,YL,-1,1);yankapi(-46.2,YR,1,2);yankapi(-38.6,YR,1,1)
b_=len(V);q([(X0+.05,YC-.56,0),(X0+.05,YC+.56,0),(X0+.05,YC+.56,2.24),(X0+.05,YC-.56,2.24)],[(u,v) for u,v in[((1+.996)/3,.998),((1+.004)/3,.998),((1+.004)/3,.002),((1+.996)/3,.002)]][::-1] if 0 else [((2-.004)/3-.0,.998) if 0 else (1.004/3,.998),(1.996/3,.998),(1.996/3,.002),(1.004/3,.002)],'KR_Kapi',I)
# levhalar: sol duvar, oyuncu +x'e yürürken okur
def levha(c,w,h,uv,n,d=.018,m='KR_Esya'):
    x,y,z=c;p=lambda k,l,o:(x+n*k*w/2,y+n*o,z+l*h/2);q([p(1,-1,d),p(-1,-1,d),p(-1,1,d),p(1,1,d)],uv,m,I)
    q([p(1,1,d),p(-1,1,d),p(-1,1,0),p(1,1,0)],[(.6,.2)]*4,'KR_Celik',I);q([p(-1,-1,d),p(-1,-1,0),p(-1,1,0),p(-1,1,d)],[(.6,.2)]*4,'KR_Celik',I);q([p(1,-1,0),p(1,-1,d),p(1,1,d),p(1,1,0)],[(.6,.2)]*4,'KR_Celik',I);q([p(1,-1,0),p(-1,-1,0),p(-1,-1,d),p(1,-1,d)],[(.6,.2)]*4,'KR_Celik',I)
for i in range(3): levha((-47.6,YL,1.86-i*.275),.98,.255,A(0,i*270,1000,265),-1)
# sarı şablon yön yazısı: duvarın kendi parçasıdır, derzleri oturur; kırmızı telefon
y_=YL-.003;x_=X0+3*3.04;q([(x_,y_,1.42),(x_+1.2,y_,1.42),(x_+1.2,y_,2.10),(x_,y_,2.10)],A(884,1364,440,263,1),'KR_Esya',I)
levha((-45.3,YL,1.80),.34,.20,A(884,1630,200,120),-1);kutu((-45.3,YL-.045,1.42),(.19,.09,.27),'KR_Kirmizi');kutu((-45.3,YL-.10,1.36),(.10,.02,.10),'KR_Koyu');boru((-45.37,YL-.125,1.50),(-45.23,YL-.125,1.50),.020,'KR_Kirmizi',10);[(boru((-45.3+o,YL-.125,1.50),(-45.3+o,YL-.085,1.50),.028,'KR_Kirmizi',12)) for o in(-.075,.075)]
for i in range(14): t0,t1=i/14,(i+1)/14;g_=lambda t:(-45.375+.03*math.sin(t*44),YL-.10+.0*t+.02*math.cos(t*44),1.48-.42*math.sin(t*math.pi*.86));boru(g_(t0),g_(t1),.006,'KR_Koyu',5)
kutu((-45.3,YL-.012,2.28),(.03,.024,.9),'KR_Celik')
# yangın dolabı (sağ), elektrik panosu (sol), yan yüzleriyle
def dolap(c,w,h,d,on,yan,n):
    x,y,z=c;p=lambda k,l,o:(x+n*k*w/2,y+n*o*d,z+l*h);q([p(1,0,1),p(-1,0,1),p(-1,1,1),p(1,1,1)],on,'KR_Esya',I)
    q([p(1,0,0),p(1,0,1),p(1,1,1),p(1,1,0)],yan,'KR_Esya',I);q([p(-1,0,1),p(-1,0,0),p(-1,1,0),p(-1,1,1)],yan,'KR_Esya',I);r=[yan[0]]*4;q([p(1,1,1),p(-1,1,1),p(-1,1,0),p(1,1,0)],r,'KR_Esya',I);q([p(1,0,0),p(-1,0,0),p(-1,0,1),p(1,0,1)],r,'KR_Esya',.35)
dolap((-49.0,YR,1.02),.50,.86,.20,A(1010,0,520,900),A(1535,0,170,900),1);dolap((-40.6,YL,.12),1.05,1.92,.38,A(0,820,620,1130),A(630,820,230,1130),-1);kutu((-40.6,YL-.18,.06),(1.0,.34,.12),'KR_Celik')
for k in(-.3,-.12,.2): boru((-40.6+k,YL-.16,2.04),(-40.6+k,YL-.16,H),.026,'KR_Celik',8)
# saat: sağ duvardan çıkan kola asılı, yüzü -x'e bakar (oyuncuya)
SX,SY,SZ,SR=-44.6,YR+.42,2.16,.19;SD=48
for i in range(SD):
    f0,f1=2*math.pi*i/SD,2*math.pi*(i+1)/SD;u=lambda f,r,x:(x,SY-math.sin(f)*r,SZ+math.cos(f)*r);T=lambda f:((880+220+math.sin(f)*216)/2048,(910+220-math.cos(f)*216)/2048);c0=((880+220)/2048,(910+220)/2048)
    q([(SX,SY,SZ),u(f1,SR,SX),u(f0,SR,SX)],[c0,T(f1),T(f0)],'KR_Saat',1.25)
    for (r0,x0),(r1,x1) in(((SR,SX),(SR,SX-.018)),((SR,SX-.018),(SR+.014,SX-.026)),((SR+.014,SX-.026),(SR+.028,SX-.014)),((SR+.028,SX-.014),(SR+.028,SX+.075)),((SR+.028,SX+.075),(0.001,SX+.085))): q([u(f0,r0,x0),u(f1,r0,x0),u(f1,r1,x1),u(f0,r1,x1)],[(0,0),(.05,0),(.05,.05),(0,.05)],'KR_Koyu',I)
kutu((SX+.03,YR+.10,SZ),(.04,.22,.05),'KR_Koyu');kutu((SX+.03,YR+.01,SZ),(.10,.02,.16),'KR_Koyu')
# tavan hatları: yeşil soğutma suyu, sarı azot, beyaz hava; flanşlar, kelepçeler; sağda havalandırma kanalı
def hat(y,z,r,sat):
    n=14;kk=12;b=1.26
    for i in range(int(Lx/b)):
        for j in range(kk):
            f0,f1=2*math.pi*j/kk,2*math.pi*(j+1)/kk;p=lambda x,f:(x,y+math.cos(f)*r,z+math.sin(f)*r);x0,x1=X0+i*Lx/int(Lx/b),X0+(i+1)*Lx/int(Lx/b);y0=910+sat*210
            yz=lambda k:(y0+3+194*(((k/kk)+.62)%1.0001))/2048;a,c=yz(j),yz(j+1);c=c if c>a else a+194/2048/kk
            u0,u1=((1343)/2048,(2017)/2048) if i%3==1 else (1343/2048,1500/2048);q([p(x0,f0),p(x0,f1),p(x1,f1),p(x1,f0)],[(u1,a),(u1,c),(u0,c),(u0,a)],'KR_Esya',lambda v:I(v)*(.75+.35*(v[2]<z)))
    for i in range(6): x=X0+1.5+i*3.24;boru((x-.02,y,z),(x+.02,y,z),r*1.55,'KR_Celik',16);x+1.6<X1 and(kutu((x+1.5,y,(z+H)/2+r/2),(.03,.02,H-z-r),'KR_Koyu'),boru((x+1.47,y,z),(x+1.53,y,z),r*1.10,'KR_Koyu',14))
for y,z,r,sa in((2.44,2.56,.085,2),(2.17,2.52,.115,0),(1.86,2.58,.080,1)): hat(y,z,r,sa)
for y,z in((2.62,2.30),(1.66,2.66),(1.60,2.60),(-.44,2.70),(-.44,2.64)): boru((X0,y,z),(X1,y,z),.017,'KR_Celik',7)
KN=A(1340,1624,700,420)
for i in range(10):
    x0,x1=X0+i*Lx/10,X0+(i+1)*Lx/10;y0,y1,z0,z1=-.34,.26,2.42,2.82
    q([(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)],KN,'KR_Esya',I);yu=[(1348/2048,1680/2048),(1470/2048,1680/2048),(1470/2048,2036/2048),(1348/2048,2036/2048)]
    q([(x0,y0,z0),(x0,y1,z0),(x1,y1,z0),(x1,y0,z0)],yu,'KR_Esya',I);kutu((x1-.02,(y0+y1)/2,(z0+z1)/2),(.045,y1-y0+.05,z1-z0+.05),'KR_Celik')
# floresan: sac gövde, iki tüp, zincir, tel kafes
for lx in LX:
    y=YC;z=2.52;kutu((lx,y,z+.055),(1.24,.10,.06),'TN_Boya');
    for s in(-1,1):
        q([(lx-.62,y+s*.05,z+.045),(lx+.62,y+s*.05,z+.045),(lx+.62,y+s*.15,z-.005),(lx-.62,y+s*.15,z-.005)][::-s],[(0,0)]*4,'TN_Boya',1.2);boru((lx-.59,y+s*.055,z),(lx+.59,y+s*.055,z),.019,'TN_Tup',8,1.);boru((lx+s*.45,y,z+.08),(lx+s*.45,y,H),.008,'KR_Koyu',5)
        boru((lx-.62,y+s*.10,z-.05),(lx+.62,y+s*.10,z-.05),.0035,'KR_Koyu',4)
    for i in range(9): x=lx-.58+i*.145;[boru(a,b,.003,'KR_Koyu',4) for a,b in(((x,y-.15,z),(x,y-.10,z-.05)),((x,y-.10,z-.05),(x,y+.10,z-.05)),((x,y+.10,z-.05),(x,y+.15,z)))]
def bitir(ad): 
    global V,F,U,M,R;PARCA[ad]=(V,F,U,M,R);V,F,U,M,R=[],[],[],[],[]
bitir('SM_KR_Koridor')
# kanat: menteşe y=0'da (kapının sağ kenarı, y .56), kapı +y'ye uzanır; iki yüzü de aynı doku
w=KY1-KY0-.012;h=KH-.006;t=.05;uvk=[(.052,.972),(.905,.972),(.905,.062),(.052,.062)];uk=[(u/3,v) for u,v in uvk]
q([(0,w,.004),(0,0,.004),(0,0,h),(0,w,h)],uk,'KR_Kapi',.95);q([(t,0,.004),(t,w,.004),(t,w,h),(t,0,h)],[((1+u)/3 if 0 else (u/3),v) for u,v in[(.70,.80),(.30,.80),(.30,.70),(.70,.70)]],'KR_Kapi',.8)
for y in(0,w): q([(0,y,0),(t,y,0),(t,y,h),(0,y,h)],[(0,0)]*4,'KR_Celik',.7)
q([(0,0,h),(t,0,h),(t,w,h),(0,w,h)],[(0,0)]*4,'KR_Celik',.7);kutu((-.035,w*.48,.985),(.035,w*.80,.055),'KR_Celik',.95);kutu((t+.02,w*.48,.985),(.02,w*.80,.05),'KR_Celik',.8);bitir('SM_KR_Kanat')
# akrep, yelkovan, saniye: 12'yi (+z) gösterir, -x'e bakar
def ibre(ad,b,g,kuy,x,m): q([(x,g/2,-kuy),(x,-g/2,-kuy),(x,-g*.32,b),(x,g*.32,b)][::1],[(0,0)]*4,m,1.);bitir(ad)
ibre('SM_KR_Akrep',.105,.016,.03,-.004,'KR_Koyu');ibre('SM_KR_Yelkovan',.160,.011,.035,-.007,'KR_Koyu');ibre('SM_KR_Saniye',.168,.0045,.045,-.010,'KR_Kirmizi')
bpy.ops.wm.read_factory_settings(use_empty=True);T='/home/claude/aether9/Kaynak_Varliklar/Paket/Tunel/T_TN_%s.png'
DK=dict(KR_Duvar=K+'T_KR_Duvar.png',KR_Yol=K+'T_KR_Yol.png',KR_Kapi=K+'T_KR_Kapi.png',KR_Esya=K+'T_KR_Esya.png',KR_Saat=K+'T_KR_Esya.png',TN_Tavan=T%'Tavan');RK=dict(KR_Celik=(.22,.23,.24),KR_Koyu=(.045,.047,.052),KR_Kirmizi=(.5,.02,.015),TN_Boya=(.5,.5,.46),TN_Tup=(3,3.2,2.9))
def malz(n):
    m=bpy.data.materials.get(n)
    if m: return m
    m=bpy.data.materials.new(n);m.use_nodes=True;m.use_backface_culling=False;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');c=t.nodes.new('ShaderNodeVertexColor');c.layer_name='R';mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1.;t.links.new(c.outputs[0],mx.inputs[7]);t.links.new(mx.outputs[2],e.inputs[0]);e.inputs[1].default_value=1.6
    gm=t.nodes.new('ShaderNodeNewGeometry');sh=t.nodes.new('ShaderNodeMixShader');ko=t.nodes.new('ShaderNodeEmission');ko.inputs[0].default_value=(1,0,1,1);t.links.new(gm.outputs['Backfacing'],sh.inputs[0]);t.links.new(e.outputs[0],sh.inputs[1]);t.links.new(ko.outputs[0],sh.inputs[2]);t.links.new(sh.outputs[0],o.inputs[0])
    if n in RK: mx.inputs[6].default_value=(*RK[n],1)
    else: x=t.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(DK[n]);t.links.new(x.outputs[0],mx.inputs[6])
    return m
sc=bpy.context.scene;OB={}
for ad,(v,f,u,m,r) in PARCA.items():
    me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*c for c in p) for p in v],[],f);ml=sorted(set(m));[me.materials.append(malz(x)) for x in ml];me.polygons.foreach_set('material_index',[ml.index(x) for x in m])
    l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for k in u for (a,b) in k for c in(a,1-b)]));c=me.color_attributes.new('R','BYTE_COLOR','CORNER');c.data.foreach_set('color',np.float32([[min(x/1.6,1)]*3+[1] for k in r for x in k]).ravel());me.update();o=bpy.data.objects.new(ad,me);sc.collection.objects.link(o);OB[ad]=o
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',colors_type='LINEAR',bake_anim=False,path_mode='STRIP');print(ad,'üçgen',sum(len(k)-2 for k in f))
OB['SM_KR_Kanat'].location=(100*(X1+.10),100*(KY0+.006),0)
for n,a in(('Akrep',-(5+42/60)*30),('Yelkovan',-42*6),('Saniye',-110)): o=OB['SM_KR_'+n];o.location=(100*SX,100*SY,100*SZ);o.rotation_euler=(math.radians(-a),0,0)
cd=bpy.data.cameras.new('c');cm=bpy.data.objects.new('c',cd);sc.collection.objects.link(cm);sc.camera=cm;cd.clip_end=90000;cd.angle=math.radians(81);sc.world=bpy.data.worlds.new('w');sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.use_denoising=False;sc.render.resolution_x,sc.render.resolution_y=800,450;sc.view_settings.view_transform='Standard';J=[]
for i,(lo,z) in enumerate((((-51,1.1,1.68),(-40,1.0,1.55)),((-46.8,1.6,1.68),(-44,-.3,1.95)),((-49.5,.6,1.68),(-46.6,2.7,1.5)),((-42.8,.3,1.68),(-35,1.6,1.4)))):
    cm.location=[100*v for v in lo];cm.rotation_euler=(Vector([100*v for v in z])-cm.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/kr%d.png'%i;bpy.ops.render.render(write_still=True);J.append(cv2.imread('/tmp/kr%d.png'%i))
cv2.imwrite('/tmp/kr.jpg',np.vstack([np.hstack(J[:2]),np.hstack(J[2:])]))
