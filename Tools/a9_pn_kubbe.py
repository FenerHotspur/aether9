# Meridian'ın kubbesi: altı eğik yan pencere ve altta yuvarlak pencere. Sahibin A9-CAS-REF resmindeki pencere bir kubbe dilimidir; tutamakların ekseni dilimlerin birleştiği yerdir.
# Resimden ölçülen: birleşim çizgileri ±12,9 derece yakınsar -> yüz eksenle 23,3 derece yapar, altı dilim boşluksuz kapanır. Aynalama yoktur.
#   önce Tools/pencere/hazir.py (/tmp/pen dokuları), sonra: python3 Tools/a9_pn_kubbe.py [onizle]
import os,sys,math
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';D=K+'Kaynak_Varliklar/Paket/Pencere/'
s=open(K+'Tools/pencere/bak.py',encoding='utf-8').read();exec(s[:s.index('# dışarısı')])
import bmesh
from mathutils import Matrix,Quaternion
sys.argv=[a for a in sys.argv];ON='onizle' in sys.argv
def dokular():                                      # kubbenin düz sacı: koyu boya, ek çizgileri, resimden alınmış perçinler
    S=1024;r=np.random.default_rng(5);g=np.full((S,S),0.,np.float32)
    for sx,a in((300,3.),(60,1.6),(9,.9),(1,.9)):
        q=r.standard_normal((max(2,S//sx),max(2,S//sx))).astype(np.float32);g+=cv2.resize(q,(S,S),interpolation=cv2.INTER_CUBIC)*a
    tam=cv2.resize(cv2.imread(D+'T_PN_Tam.png'),(2048,1152));ks=2048/1500.
    kes=lambda x,y,n:tam[int(y*ks*1.125)-n:int(y*ks*1.125)+n,int(x*ks)-n:int(x*ks)+n].astype(np.float32)
    ref=np.median(tam[int(776*ks):int(788*ks),int(1000*ks):int(1150*ks)].reshape(-1,3),0);R=ref[None,None]*(1+g[...,None]*.035)
    for y in(0,512):
        for k,v in((0,.35),(1,.35),(2,.6),(3,1.35),(4,1.2)): R[(y+k)%S]*=v
    for x in(0,512):
        for k,v in((0,.35),(1,.35),(2,.6),(3,1.3)): R[:,(x+k)%S]*=v
    n=16;yy,xx=np.mgrid[-n:n,-n:n];mk=np.clip((13.5-np.hypot(xx,yy))/2.5,0,1)[...,None]
    P_=[kes(183,125,n),kes(163,352,n),kes(209,479,n),kes(290,244,n)]
    for a in range(32,S,64):
        for b in(26,486,538,998):
            for y,x in((b,a),(a,b)):
                q=P_[int(r.integers(4))];Z=R[y-n:y+n,x-n:x+n]
                if Z.shape[:2]==(2*n,2*n): R[y-n:y+n,x-n:x+n]=Z*(1-mk)+q*mk
    R*=.82;cv2.imwrite(D+'T_PN_Sac.png',np.clip(R,0,255).astype(np.uint8))
dokular();cv2.imwrite('/tmp/pen/sac.png',cv2.imread(D+'T_PN_Sac.png'))
ms=mat('s','/tmp/pen/sac.png');[setattr(q,'extension','REPEAT') for q in ms.node_tree.nodes if q.type=='TEX_IMAGE'];mtam=mat('u','/tmp/pen/tam.png')
# ---- resim düzleminden kubbe eksenine
cm=2*Z0*math.tan(math.radians(39))/1500;YK=750*1./(1500*H/W);YK=1/YK;TA=.257/YK;BETA=math.asin(TA/math.tan(math.pi/6));Xt=766.;Yt=2473.
tepe=Vector(((Xt-750)*cm,-(Yt-375)*cm*YK,-Z0))         # yüzlerin uzantısının buluştuğu nokta (x sağ, y yukarı, z arka)
eks=Vector((0,math.cos(BETA),math.sin(BETA)));dis_=Vector((0,math.sin(BETA),-math.cos(BETA)));san=dis_.cross(eks)        # eksen yukarı, dış yön, yan
goz=-tepe;h0=goz.dot(eks);O=tepe+eks*h0             # merkez: gözün eksendeki izi
M=Matrix((dis_,-dis_.cross(eks)*1,eks))             # x dış, y sol, z yukarı (sağ el)
if M.determinant()<0: M=Matrix((dis_,dis_.cross(eks),eks))
top=lambda p:M@(Vector(p)-O)
GOZ=top((0,0,0))
yuz=lambda z:(z+h0)*math.tan(BETA)                  # o yükseklikte yüzün eksene uzaklığı
grup={'pervaz':'C','taban':'C','boru':'T','blok':'T','cam':'G'};PAR={'C':[],'T':[],'G':[],'S':[]}
c30,s30=math.cos(math.pi/6),math.sin(math.pi/6)
def al(o):
    b=bmesh.new();b.from_mesh(o.data)
    for v in b.verts: v.co=top(v.co)
    return b
for o in list(bpy.data.objects):
    t=o.name.split('.')[0]
    if t not in grup or o.type!='MESH': continue
    b=al(o)
    if t in('taban','pervaz','cam'):
        for sg in(1,-1): bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,0,0),plane_no=(-s30,sg*c30,0),clear_outer=True)
    if t in('boru','blok'):                          # tutamak: birleşimin üstünde durur, iki yüzün ortasına bakar
        c=sum((v.co for v in b.verts),Vector())/len(b.verts);sg=1 if c.y>0 else -1
        k=Vector((c30,sg*s30,0));e=(k*yuz(0)/c30+Vector((0,0,h0))).normalized();p0=k*yuz(0)/c30
        dih=math.acos(max(-1,min(1,(math.cos(BETA)**2)*.5+math.sin(BETA)**2)));q=Quaternion(e,-sg*dih/2).to_matrix()
        for v in b.verts: v.co=p0+q@(v.co-p0)-k*1.6
        PAR['T'].append((b,'sol' if c.y>0 else 'sag'))
    else: PAR[grup[t]].append((b,''))
    bpy.data.objects.remove(o)
def yeni(ad,V,F,U,m):
    b=nesne(ad,V,F,U,m);return b
def kat(ad,m,L):                                    # L: (bmesh, açı derece)
    son=bmesh.new()
    for b,a in L:
        me=bpy.data.meshes.new('g');q=b.copy();q.transform(Matrix.Rotation(math.radians(a),4,'Z'));q.to_mesh(me);son.from_mesh(me);q.free();bpy.data.meshes.remove(me)
    me=bpy.data.meshes.new(ad);son.to_mesh(me);me.materials.clear();me.materials.append(m)
    for p in me.polygons: p.material_index=0
    o=bpy.data.objects.new(ad,me);bpy.context.collection.objects.link(o);return o
ALTI=[60*i for i in range(6)]
C=kat('SM_PN_Cerceve',mc,[(b,a) for b,_ in PAR['C'] for a in ALTI])
T=kat('SM_PN_Tutamak',mtam,[(b,a) for b,_ in PAR['T'] for a in(0,120,240)])
G=kat('SM_PN_Cam',mat('e','/tmp/pen/ek.png',add=True),[(b,0) for b,_ in PAR['G']])
# ---- sac parçaları: birleşim kapakları, üst kuşak, tavan, alt levha
zU=(Yt)*cm*YK*math.cos(BETA)-h0;zA=(Yt-750)*cm*YK*math.cos(BETA)-h0;V,F,U=[],[],[]
def dort(p,uv_): n=len(V);V.extend(p);U.extend(uv_);F.append(tuple(range(n,n+len(p))))
OL=1/60.                                            # sac dokusu 60 cm'de bir yinelenir
kose=lambda i,r,z,tk=0:Vector((r/c30*math.cos(math.radians(30+60*i)),r/c30*math.sin(math.radians(30+60*i)),z))
for i in range(6):
    k=Vector((math.cos(math.radians(30+60*i)),math.sin(math.radians(30+60*i)),0));n=Vector((-k.y,k.x,0))
    a,b_=kose(i,yuz(zU),zU),kose(i,yuz(zA),zA);w=2.5
    pr=[(-w,-.9),(-w+.5,-2.0),(w-.5,-2.0),(w,-.9)]
    pa=[a+n*x+k*d for x,d in pr];pb=[b_+n*x+k*d for x,d in pr];L=(a-b_).length
    for j in range(3): dort([pa[j],pa[j+1],pb[j+1],pb[j]],[(.02+x*OL+w*OL,y) for x,y in((pr[j][0],0),(pr[j+1][0],0),(pr[j+1][0],-L*OL),(pr[j][0],-L*OL))])
    j=i+1;r=yuz(zU);en=r/c30
    dort([kose(i,r,zU),kose(j,r,zU),kose(j,r+2,zU+44),kose(i,r+2,zU+44)],[(0,.0),(en*OL,0),(en*OL,44*OL),(0,44*OL)])
    dort([kose(i,r-1.6,zU+2.2),kose(j,r-1.6,zU+2.2),kose(j,r+.4,zU+3.4),kose(i,r+.4,zU+3.4)],[(0,.03),(en*OL,.03),(en*OL,.05),(0,.05)])
    dort([kose(j,r-1.6,zU+2.2),kose(i,r-1.6,zU+2.2),kose(i,r-1.0,zU-1.4),kose(j,r-1.0,zU-1.4)],[(0,.03),(en*OL,.03),(en*OL,.09),(0,.09)])
    dort([kose(i,r+2,zU+44),kose(j,r+2,zU+44),Vector((0,0,zU+44))],[(p.x*OL,p.y*OL) for p in(kose(i,r,0),kose(j,r,0),Vector((0,0,0)))])
RA=yuz(zA);RC=30.;N=96
hx=[]                                               # altıgenin kenarı, eşit açıyla
for q in range(N):
    t=2*math.pi*q/N;f=(t+math.pi/6)%(math.pi/3)-math.pi/6;hx.append((RA+.4)/math.cos(f))
ck=lambda q,r,z:Vector((r*math.cos(2*math.pi*q/N),r*math.sin(2*math.pi*q/N),z))
RD=RC+9.5
for q in range(N):
    p=[ck(q,hx[q],zA),ck(q+1,hx[(q+1)%N],zA),ck(q+1,RD,zA),ck(q,RD,zA)];dort(p,[(v.x*OL+.26,v.y*OL+.26) for v in p])
Sc=yeni('SM_PN_Sac',V,F,U,ms)
# ---- alt pencerenin contaları: resimdeki pervazın kesiti (alt orta) çevreye döndürülür
V,F,U=[],[],[];KS=2048/1500.
PF=[(668,RD,.3),(660,RD-.6,-.9),(650,RD-2.,-1.0),(641,RD-3.4,.2),(634,RD-4.4,2.6),(627,RD-5.4,3.2),(622,RD-6.2,5.4),(615,RD-7.4,6.2),(609,RC+1.2,8.4),(607.5,RC,9.2)]
n=0
for y,r,d in PF:
    for q in range(N+1):
        t=abs((q/N*6)%2-1);V.append(ck(q,r,zA-d));U.append(((560+t*330)/1500,1-y/750))
for j in range(len(PF)-1):
    for q in range(N): a=j*(N+1)+q;F.append((a,a+1,a+N+2,a+N+1))
Al=yeni('AltPervaz',V,F,U,mtam)
# hepsi tek yüzlü değil (malzeme çift yüzlü); tutamak malzemesi opak resimdir: alt pervaz ona katılır
bpy.ops.object.select_all(action='DESELECT');T.select_set(True);Al.select_set(True);bpy.context.view_layer.objects.active=T;bpy.ops.object.join();T.name='SM_PN_Tutamak'
print('eğim %.1f derece, göz %s, üst %.1f alt %.1f, alt yarıçap %.1f'%(math.degrees(BETA),[round(v,1) for v in GOZ],zU,zA,RA))
if ON:
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=False;s.cycles.transparent_max_bounces=16;s.cycles.max_bounces=0;s.view_settings.view_transform='Standard';s.render.resolution_x,s.render.resolution_y=1280,720
    # sınama gökyüzü: 400 km yükseklikten Dünya (ufuk 19,8 derece aşağıda)
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();g=t.nodes.new('ShaderNodeNewGeometry');x=t.nodes.new('ShaderNodeSeparateXYZ');r=t.nodes.new('ShaderNodeValToRGB');bg=t.nodes.new('ShaderNodeBackground');ou=t.nodes.new('ShaderNodeOutputWorld');mp=t.nodes.new('ShaderNodeMapRange');mp.inputs[1].default_value=-1;mp.inputs[2].default_value=1
    nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=9;nz.inputs['Detail'].default_value=9;mx=t.nodes.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.75;hs=t.nodes.new('ShaderNodeTexCoord')
    e=r.color_ramp;e.elements[0].position=0;e.elements[0].color=(.35,.5,.8,1);e.elements[1].position=1;e.elements[1].color=(0,0,0,1)
    for p,c in((.325,(.55,.75,1,1)),(.3305,(.2,.45,1,1)),(.337,(0,0,.01,1))): q=e.elements.new(p);q.color=c
    for a,b in((hs.outputs['Generated'],x.inputs[0]),(x.outputs[2],mp.inputs[0]),(mp.outputs[0],r.inputs[0]),(hs.outputs['Generated'],nz.inputs['Vector']),(r.outputs[0],mx.inputs[1]),(nz.outputs[0],mx.inputs[2]),(mx.outputs[0],bg.inputs[0]),(bg.outputs[0],ou.inputs[0])): t.links.new(a,b)
    c=bpy.data.cameras.new('c');c.angle=math.radians(74);c.clip_start=.5;co=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(co);s.camera=co
    for ad,(yaw,pit,rol) in dict(on=(0,-23.3,0),sol=(32,-24,0),sag=(-62,-30,0),alt=(10,-78,0),genis=(-25,-48,0)).items():
        yb=math.radians(yaw);R_=Matrix.Rotation(yb,3,'Z');co.location=R_@Vector(GOZ);dn=R_@Vector((math.cos(math.radians(pit)),0,math.sin(math.radians(pit))));co.rotation_mode='QUATERNION';co.rotation_quaternion=dn.to_track_quat('-Z','Y');s.render.filepath='/tmp/pen/kb_%s.png'%ad;bpy.ops.render.render(write_still=True)
else:
    for o,ad in((C,'SM_PN_Cerceve'),(T,'SM_PN_Tutamak'),(G,'SM_PN_Cam'),(Sc,'SM_PN_Sac')):
        o.data.uv_layers[0].name='UV0';o.name=ad;m=bpy.data.materials.get('PN_'+ad[6:]) or bpy.data.materials.new('PN_'+ad[6:]);o.data.materials.clear();o.data.materials.append(m)
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
        bpy.ops.export_scene.fbx(filepath=D+ad+'.fbx',use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False);print(ad,len(o.data.polygons),[round(v,1) for v in o.dimensions])
