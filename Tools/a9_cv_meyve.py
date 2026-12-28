# EARL'ÜN PORTAKALLARI: altı Valencia ağacı, evin yanında iki sıra -> Florida/Ciftlik/SM_CV_Meyve.fbx + T_CV_Meyve.png       python3 Tools/a9_cv_meyve.py [on]
# Temmuz: Valencia hasadı haziranda biter; dalda birkaç geç portakal ve gelecek yılın ceviz kadar yeşil meyvesi vardır (Florida narenciye takvimi). Boy 3,4-4,2 m, taç neredeyse yere iner. Eksen a9_cv_canli.py ile aynı.
import cv2,numpy as np,math,sys,json
R0='/home/claude/aether9/Kaynak_Varliklar/Florida/';K=R0+'Ciftlik/';rg=np.random.default_rng(1914);T=1024
s_=open('/home/claude/aether9/Tools/a9_cv_canli.py',encoding='utf-8').read();exec(s_[s_.index('AR=(np.fromfile'):s_.index('B=cv2.imread')]);exec(s_[s_.index('class Ag:'):s_.index('BO=Ag()')])
# yaprak demeti: dört kare; her yaprak uzun oval, damarlı, parlak üst yüz
S=2;A=np.zeros((T*S,T*S,4),np.uint8)
def yaprak(im,x,y,a,L,ton,isik):
    t=np.linspace(0,1,15);w=L*.215*np.sin(math.pi*t**.86)**.9;c,d=math.cos(a),math.sin(a);eg=.10*L*np.sin(math.pi*t)*rg.uniform(-1,1);p=np.stack([t*L,eg],1);R=np.array([[c,-d],[d,c]]);sol=(np.stack([t*L,eg-w],1)@R.T+(x,y));sag=(np.stack([t*L,eg+w],1)@R.T+(x,y));or_=(p@R.T+(x,y))
    r=np.array(ton,float)*isik;f=lambda P:[np.round(P*16).astype(np.int32)]
    cv2.fillPoly(im,f(np.r_[sol,sag[::-1]]),(*(r*.80),255),cv2.LINE_AA,4);cv2.fillPoly(im,f(np.r_[sol,or_[::-1]]),(*np.minimum(r*1.22+6,255),255),cv2.LINE_AA,4);cv2.polylines(im,f(or_),False,(*np.minimum(r*1.55+14,255),255),max(1,int(L*.012)),cv2.LINE_AA,4)
    for k in range(3,12,2): q1=or_[k];[cv2.polylines(im,f(np.array([q1,q1*.35+ke[min(k+2,14)]*.65])),False,(*np.minimum(r*1.18+8,255),255),1,cv2.LINE_AA,4) for ke in(sol,sag)]
for n in range(4):
    H=512*S//2*2//2;im=np.zeros((512*S//1,512*S//1,4),np.uint8)[:512,:512] if 0 else np.zeros((1024,1024,4),np.uint8);C=np.array((512.,512.));D=[]
    for b in range(7):      # ince dallar ortadan çıkar
        a=b*2*math.pi/7+rg.uniform(-.3,.3);u=rg.uniform(250,390);P=[C+np.array((math.cos(a+.25*math.sin(t*3)),math.sin(a+.25*math.sin(t*3))))*u*t for t in np.linspace(0,1,9)];cv2.polylines(im,[np.round(np.array(P)*16).astype(np.int32)],False,(38,62,66,255),7,cv2.LINE_AA,4)
        for i,p in enumerate(P):
            for sg in(-1,1): D.append((p,a+sg*rg.uniform(.35,1.15),i))
        D.append((P[-1],a,9))
    D+=[(C+rg.normal(0,150,2),rg.uniform(0,6.28),0) for _ in range(46)];O_=rg.permutation(len(D))
    for j,k in enumerate(O_): p,a,_=D[k];yaprak(im,p[0],p[1],a,rg.uniform(120,178),(rg.uniform(34,50),rg.uniform(92,122),rg.uniform(52,76)),.50+.55*j/len(O_))      # alttaki yaprak karanlıkta
    X,Y=(n%2)*T//1,(n//2)*T//2*2//2;im=cv2.resize(im,(T*S//4*2//2*1,T*S//4*2//2*1),interpolation=cv2.INTER_AREA);h=im.shape[0];A[(n//2)*h:(n//2)*h+h,(n%2)*h:(n%2)*h+h]=im
h=T*S//4*2//2;KR=[(n%2*h/(T*S),(n//2)*h/(T*S),(n%2+1)*h/(T*S),(n//2+1)*h/(T*S)) for n in range(4)]
al=A[...,3]>0;dl=A[...,:3].astype('f');m=al.astype('f');bl=cv2.GaussianBlur(dl*m[...,None],(0,0),16)/np.maximum(cv2.GaussianBlur(m,(0,0),16),1e-3)[...,None];A[~al,:3]=np.clip(bl[~al],0,255) if 1 else 0
kb=cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paket/Kasaba/T_KB_Bitki.png',-1)[1532:2044,520:640,:3];kb=cv2.resize(kb,(512,1024),interpolation=cv2.INTER_CUBIC).astype('f');kb=kb*.45+np.float32((96,108,112))*.55*(kb.mean(2,keepdims=True)/max(kb.mean(),1))**.5;A[1024:2048,1024:1536,:3]=np.clip(kb,0,255);A[1024:2048,1024:1536,3]=255
def kab(x,y,c1,c2):      # kabuk: gözenekli, bir yüzü olgun
    g=cv2.GaussianBlur(rg.normal(0,1,(256,256)).astype('f'),(0,0),2.0);g/=g.std();o=cv2.GaussianBlur(rg.normal(0,1,(256,256)).astype('f'),(0,0),40);o=np.clip(o/o.std()*.35+.5,0,1)[...,None];z=(np.float32(c1)*o+np.float32(c2)*(1-o))*(1-.07*np.clip(g,0,2))[...,None];A[y:y+256,x:x+256,:3]=np.clip(z,0,255);A[y:y+256,x:x+256,3]=255
kab(1536,1024,(20,120,232),(26,150,226));kab(1536,1280,(48,120,78),(58,138,112));A=cv2.resize(A,(T,T),interpolation=cv2.INTER_AREA);cv2.imwrite(K+'T_CV_Meyve.png',A)
kare=lambda x,y,w,h_:(x/2048,y/2048,(x+w)/2048,(y+h_)/2048);KA,OL,YE=kare(1034,1034,492,1004),kare(1546,1034,236,236),kare(1546,1290,236,236)
BO=Ag();YER=[]
def boru(P,r0,r1,fz,yk=.55):
    P=np.array(P,float);n=len(P);X=[];U=[];W=[];t=0.
    for i in range(n):
        d=P[min(i+1,n-1)]-P[max(i-1,0)];d/=np.linalg.norm(d);a=np.cross(d,(0.,1.,.2));a/=np.linalg.norm(a);b=np.cross(d,a);r=r0+(r1-r0)*i/(n-1);t+=0 if i==0 else np.linalg.norm(P[i]-P[i-1]);X.append([tuple(P[i]+r*(a*math.cos(u)+b*math.sin(u))) for u in np.linspace(0,2*math.pi,9)]);U.append([(KA[0]+(KA[2]-KA[0])*j/8,1-(KA[1]+(KA[3]-KA[1])*min(t/3.2,1))) for j in range(9)]);W.append([(yk*.4,fz)]*9)
    BO.izgara(X,U,W)
def agac(x,y,boy,en):
    z=kot(x,y);fz=rg.uniform(0,1);cz=z+.42+(boy-.42)*.50;ry=(boy-.42)*.52;boru([(x,y,z-.10),(x+.02,y,z+.25),(x+.03,y+.02,z+.62)],.135,.105,fz)
    for k in range(6):
        a=k*math.pi/3+rg.uniform(-.3,.3);e=rg.uniform(.45,.8);c,d=math.cos(a),math.sin(a);boru([(x+.03,y+.02,z+.55),(x+c*.28*en,y+d*.28*en,z+.62+.26*boy),(x+c*e*en*.72,y+d*e*en*.72,z+.62+.52*boy*rg.uniform(.75,1.1))],.062,.020,fz)
    tb=lambda th,ph,q:(x+en*q*math.sin(th)*math.cos(ph)*(1+.10*math.sin(3*ph+fz*6)+.06*math.sin(5*ph+th*4)),y+en*q*math.sin(th)*math.sin(ph)*(1+.10*math.sin(3*ph+fz*6)+.06*math.sin(5*ph+th*4)),cz+ry*q*math.cos(th)*(1 if math.cos(th)>0 else .92))
    N=330
    for i in range(N):      # yaprak demetleri taçın kabuğunda; içeride az ve karanlık
        q=rg.uniform(.80,1.03) if i<N*.78 else rg.uniform(.40,.78);th=math.acos(max(-1.,1-2*((i+.5)/(N*.78)))) if i<N*.78 else math.acos(rg.uniform(-.8,1));ph=i*2.39996;p=np.array(tb(th,ph,q));n9=(p-(x,y,cz))/np.array((en,en,ry));n9/=np.linalg.norm(n9)+1e-6;n9+=rg.normal(0,.42,3);n9/=np.linalg.norm(n9);a=np.cross(n9,rg.normal(0,1,3));a/=np.linalg.norm(a);b=np.cross(n9,a);g=rg.uniform(.30,.44);kr=KR[rg.integers(4)];yk=float(np.clip((q-.25)/.75,.12,1)*np.clip(.55+.45*(p[2]-z)/boy,.3,1));P=[];U=[];W=[]
        if p[2]<z+.28: continue
        for i9 in range(3):
            P.append([]);U.append([]);W.append([])
            for j9 in range(3): s9,t9=i9-1,j9-1;P[-1].append(tuple(p+a*g*s9+b*g*t9-n9*g*.30*(s9*s9+t9*t9)*.5));U[-1].append((kr[0]+(kr[2]-kr[0])*(.03+.47*(s9+1)),1-(kr[1]+(kr[3]-kr[1])*(.03+.47*(t9+1)))));W[-1].append((yk*1.8,fz))
        BO.izgara(P,U,W)
    for k,(nm,kr,r0) in enumerate(((9,OL,.040),(34,YE,.021))):
        for _ in range(nm):
            p=np.array(tb(math.acos(rg.uniform(-.75,.75)),rg.uniform(0,6.28),rg.uniform(.93,1.04)));r=r0*rg.uniform(.85,1.12);P=[];U=[];W=[]
            for i9 in range(6): t9=math.pi*i9/5;P.append([tuple(p+r*np.array((math.sin(t9)*math.cos(u),math.sin(t9)*math.sin(u),math.cos(t9)*.96))) for u in np.linspace(0,2*math.pi,9)]);U.append([(kr[0]+(kr[2]-kr[0])*j9/8,1-(kr[1]+(kr[3]-kr[1])*i9/5)) for j9 in range(9)]);W.append([(1.35,fz)]*9)
            BO.izgara(P,U,W)
    for _ in range(3):      # yere düşen, tavukların ulaşamadığı üç portakal
        a=rg.uniform(0,6.28);q9=en*rg.uniform(.5,1.15);p=np.array((x+q9*math.cos(a),y+q9*math.sin(a),kot(x+q9*math.cos(a),y+q9*math.sin(a))+.036));r=.038;kr=OL;P=[];U=[];W=[]
        for i9 in range(6): t9=math.pi*i9/5;P.append([tuple(p+r*np.array((math.sin(t9)*math.cos(u),math.sin(t9)*math.sin(u),math.cos(t9)))) for u in np.linspace(0,2*math.pi,9)]);U.append([(kr[0]+(kr[2]-kr[0])*j9/8,1-(kr[1]+(kr[3]-kr[1])*i9/5)) for j9 in range(9)]);W.append([(0.,fz)]*9)
        BO.izgara(P,U,W)
for i,(x,y) in enumerate(((10.6,-8.6),(15.9,-8.9),(10.9,-14.0),(16.2,-14.3),(10.5,-19.5),(16.0,-19.8))): agac(x,y,3.4+.16*((i*5)%6),1.62+.06*((i*7)%5));YER.append([x,y,round(kot(x,y),3)])
json.dump(YER,open('/home/claude/aether9/Content/Data/Florida/meyve_ciftlik.json','w'))      # gövdelerin çarpışması: A9Farmhouse
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('m');me.from_pydata([[c*100 for c in v] for v in BO.V],[],BO.F);u0=me.uv_layers.new(name='UV0');u1=me.uv_layers.new(name='UV1');i=0
for f,u,w in zip(BO.F,BO.U,BO.W):
    for a,b in zip(u,w): u0.data[i].uv=a;u1.data[i].uv=b;i+=1
o=bpy.data.objects.new('m',me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o;me.shade_smooth();print('üçgen',sum(len(f)-2 for f in BO.F))
if 'on' in sys.argv:
    o.scale=(.01,)*3;mt=bpy.data.materials.new('x');mt.use_nodes=True;t=mt.node_tree;tx=t.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(K+'T_CV_Meyve.png');p=t.nodes['Principled BSDF'];t.links.new(tx.outputs[0],p.inputs['Base Color']);g=t.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.4;t.links.new(tx.outputs[1],g.inputs[0]);t.links.new(g.outputs[0],p.inputs['Alpha']);p.inputs['Roughness'].default_value=.55;me.materials.append(mt)
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=20;sc.render.resolution_x,sc.render.resolution_y=900,560;w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.65,.9,1);s=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));s.data.energy=4;s.rotation_euler=(.8,.3,.5);sc.collection.objects.link(s)
    bpy.ops.mesh.primitive_plane_add(size=80,location=(13,-14,YER[0][2]-.02));c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(c);sc.camera=c;c.location=(6,-3,YER[0][2]+1.65);from mathutils import Vector;c.rotation_euler=(Vector((13.,-13.,YER[0][2]+1.6))-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=26;sc.render.filepath='/tmp/meyve.png';bpy.ops.render.render(write_still=True)
else: bpy.ops.export_scene.fbx(filepath=K+'SM_CV_Meyve.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
