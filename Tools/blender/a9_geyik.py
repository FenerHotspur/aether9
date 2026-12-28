# GEYİK (ak kuyruklu, dişi: temmuzda boynuz kadifedir, dişide yoktur). Sahibin levhasından A9-WLD-002: yan görünüşün ölçüleriyle kesit kesit örülür, resim yandan giydirilir.   python3 Tools/blender/a9_geyik.py [cik] [bak]
# Tek model; bacak, boyun ve kuyruk köşe verisiyle döner (malzeme): UV1 = (parça no, kalça payı), UV2 = (diz payı, bilek payı). Parça: 1 ön sol 2 ön sağ 3 arka sol 4 arka sağ 5 boyun 6 kuyruk 7 kulak
import bpy,os,sys,math,numpy as np,cv2
from mathutils import Matrix as Mx
_d=os.path.dirname(os.path.abspath(__file__));K=_d+'/../../Kaynak_Varliklar/Florida/Hayvanlar/';C=K+'Geyik/';os.makedirs(C,exist_ok=True)
PX=.0015;X0,Y0=430.,922.      # 1,5 mm/piksel: omuz 0,86 m; sıfır, gövdenin ortasının altında yer
D3=lambda x,y,s:(-(x-X0)*PX,s*PX,(Y0-y)*PX)
EKL=dict(on=((320,515),(328,738),(322,862)),arka=((650,470),(714,690),(716,865)),boyun=(262,430),kuyruk=(712,402))
# ---- resim: hayvan dışı, kenarın rengiyle doldurulur; boynuz silinir
i=cv2.imread(K+'sahip/A9-WLD-002_geyik.jpg')[300:1240,405:1165];g=cv2.cvtColor(i,cv2.COLOR_BGR2HSV);m=np.full(i.shape[:2],cv2.GC_BGD,np.uint8);m[10:930,10:750]=cv2.GC_PR_BGD;m[g[...,1]>70]=cv2.GC_PR_FGD;m[g[...,1]>95]=cv2.GC_FGD
cv2.grabCut(i,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK);M=((m==1)|(m==3)).astype(np.uint8);n,l,s,_=cv2.connectedComponentsWithStats(M);M=(l==1+np.argmax(s[1:,4])).astype(np.uint8)
M[325:372,140:170]=1;M[:205,:192]=0;M[:165]=0;M[165:226,150:192]=0;M[165:215,90:150]=0
Me=cv2.erode(M,np.ones((3,3),np.uint8),iterations=3);_,lb=cv2.distanceTransformWithLabels(1-Me,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);ys,xs=np.nonzero(Me);tab=np.zeros((lb.max()+1,3),np.uint8);tab[lb[ys,xs]]=i[ys,xs];T=tab[lb];b=cv2.GaussianBlur(T,(0,0),5);T=np.where(cv2.dilate(Me,np.ones((3,3),np.uint8))[...,None]>0,T,b)
# alın: boynuzun dibi, çevre tüyün rengiyle
al=T[228:246,120:176].reshape(-1,3).mean(0);a_=np.zeros(M.shape,np.float32);cv2.ellipse(a_,(160,205),(38,26),0,0,360,1,-1);a_=cv2.GaussianBlur(a_,(0,0),7)[...,None];rg=np.random.default_rng(2);T=(T*(1-a_)+(al+rg.normal(0,7,T.shape))*a_).clip(0,255).astype(np.uint8)
H,W=T.shape[:2];cv2.imwrite(C+'T_GY_Dis.png',cv2.resize(T,(1024,1024),interpolation=cv2.INTER_CUBIC))
P,F,UV,A1,A2=[],[],[],[],[];ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def ara(L,n):      # kesitlerin arası: yumuşak (Catmull-Rom)
    L=np.array(L,float);t=np.linspace(0,len(L)-1,n);o=[]
    for u in t:
        k=min(int(u),len(L)-2);f=u-k;p=[L[max(k-1,0)],L[k],L[k+1],L[min(k+2,len(L)-1)]];o.append(.5*((2*p[1])+(-p[0]+p[2])*f+(2*p[0]-5*p[1]+4*p[2]-p[3])*f*f+(-p[0]+3*p[1]-3*p[2]+p[3])*f**3))
    return np.array(o)
def tup(L,n,seg,yan,veri,us=2.2,ic=.93):      # L: (cx,cy, yarı eksen vektörü (ax,ay), yarı genişlik)
    b0=len(P);S=ara(L,n)
    for k,(cx,cy,ax,ay,hw) in enumerate(S):
        for j in range(seg):
            a=2*math.pi*j/seg;c,s_=math.cos(a),math.sin(a);u=math.copysign(abs(c)**(2/us),c);v=math.copysign(abs(s_)**(2/us),s_);x,y=cx+ax*u,cy+ay*u;P.append(D3(x,y,yan+hw*v));UV.append(((cx+ax*u*ic)/W,1-(cy+ay*u*ic)/H));q=veri(x,y);A1.append(q[:2]);A2.append(q[2:])
    for k in range(len(S)-1):
        for j in range(seg): F.append((b0+k*seg+j,b0+k*seg+(j+1)%seg,b0+(k+1)*seg+(j+1)%seg,b0+(k+1)*seg+j))
    for k,ters in((0,1),(len(S)-1,0)):
        cx,cy=S[k][:2];P.append(D3(cx,cy,yan));UV.append((cx/W,1-cy/H));q=veri(cx,cy);A1.append(q[:2]);A2.append(q[2:]);z=len(P)-1
        for j in range(seg): f=(z,b0+k*seg+j,b0+k*seg+(j+1)%seg);F.append(f[::-1] if ters else f)
def ust(x,t,b,hw): return (x,(t+b)/2,0,-(b-t)/2,hw)
def eg(x1,y1,x2,y2,hw): return ((x1+x2)/2,(y1+y2)/2,(x1-x2)/2,(y1-y2)/2,hw)      # üst nokta, alt nokta
def gv(x,y):
    w=float(ss(300,205,x)) if y<560 else 0.;return (5,w,0,0) if w>0 else (0,0,0,0)
tup([ust(718,412,520,14),ust(710,392,552,42),ust(692,375,580,66),ust(655,360,592,84),ust(610,350,580,94),ust(555,346,556,98),ust(500,348,572,103),ust(440,353,585,107),ust(380,354,590,107),ust(330,352,594,102),eg(292,350,280,596,95),eg(268,342,236,572,82),eg(248,322,196,505,64),eg(232,290,163,428,51),eg(218,250,150,362,44),eg(203,214,155,328,45),eg(172,204,132,325,48),eg(138,216,110,325,46),eg(100,238,86,326,35),eg(72,262,64,330,27),eg(46,284,42,330,22),eg(27,300,28,328,17),eg(18,307,19,322,9)],62,22,0,gv)
def bacak(L,ekl,no,yan,ic):
    y1,y2=ekl[1][1],ekl[2][1];f=lambda x,y:(no,float(ss(ekl[0][1]-30,ekl[0][1]+58,y)),float(ss(y1-22,y1+22,y)),float(ss(y2-12,y2+12,y)))
    tup([((a+b)/2,y,(a-b)/2,0,hw) for y,a,b,hw in L],34,12,0,f,2.1,.86)
    for q in range(len(P)-34*12-2,len(P)):      # bacak dışa kayar: üstte gövdeye gömülü, altta içeri
        x,y,z=P[q];h=(Y0-z/PX);P[q]=(x,y+yan*(ic[0]+(ic[1]-ic[0])*float(ss(450,900,h)))*PX,z)
ON=[(470,262,368,22),(520,272,376,30),(565,290,376,31),(605,302,364,27),(650,306,357,22),(700,307,349,19),(738,311,346,18),(770,314,338,13),(820,313,334,11.5),(852,310,336,14),(868,306,335,14.5),(885,296,328,14),(898,287,324,17),(921,283,326,18)]
AR=[(440,590,706,24),(490,592,714,40),(545,596,702,42),(590,612,694,34),(630,640,706,25),(662,664,732,19),(692,692,735,16),(720,702,733,13),(775,706,732,11.5),(830,706,730,11.5),(858,703,732,14),(872,698,731,14.5),(886,688,721,14),(896,683,719,17),(906,681,721,17.5)]
AR=[(y+(16*float(ss(840,906,y)) if 0 else 16*(y-440)/466),a,b,h) for y,a,b,h in AR]      # yakın arka ayak resimde 16 piksel yukarıda biter (bakış açısı): yere iner
for no,L,e,yan in((1,ON,'on',1),(2,ON,'on',-1),(3,AR,'arka',1),(4,AR,'arka',-1)): bacak(L,EKL[e],no,yan,(66,52) if e=='on' else (58,50))
def yaprak(kok,uc,en,no,yuz,kav,n=7,m_=5,cift=True,w0=0.,resim=None,arka=None):      # kulak, kuyruk: kavisli ince yaprak. kok, uc: 3B piksel (x,y,yan)
    kok,uc=np.array(kok,float),np.array(uc,float);d=uc-kok;L_=np.linalg.norm(d);d/=L_;yuz=np.array(yuz,float);yuz-=d*(yuz@d);yuz/=np.linalg.norm(yuz);s_=np.cross(d,yuz)
    for ters in((0,1) if cift else (0,)):
        b0=len(P)
        for k in range(n+1):
            t=k/n;g_=en*(math.sin(math.pi*min(t*.86+.10,1))**.8)
            for j in range(m_+1):
                q=(j/m_-.5)*2;p=kok+d*L_*t+s_*g_*q+yuz*(kav*(q*q)*g_-(.6+1.4*(1-q*q))*(1 if ters else -1)*.6);P.append(D3(p[0],p[1],p[2]));r=(arka if ters else resim);UV.append(((r[0]+(r[2]*(t-.5)*2+r[4]*q))/W,1-(r[1]+(r[3]*(t-.5)*2+r[5]*q))/H));A1.append((no,1. if no==7 else float(ss(-.05,.25,t))));A2.append((0,0))
        for k in range(n):
            for j in range(m_): f=(b0+k*(m_+1)+j,b0+(k+1)*(m_+1)+j,b0+(k+1)*(m_+1)+j+1,b0+k*(m_+1)+j+1);F.append(f if ters else f[::-1])
for y in(1,-1): yaprak((203,222,34*y),(243,166,74*y),21,7,(-.75,.1,.65*y),.55,resim=(224,205,12,-27,11,8),arka=(262,330,14,8,8,-10))
yaprak((708,398,0),(736,545,0),17,6,(1,0,0),-.35,n=9,resim=(729,482,4,42,4,0),arka=(556,582,10,6,8,4))
for y in(1,-1):      # göz: parlak küre dilimi
    b0=len(P);c=np.array((129,252,43*y))
    for a in range(5):
        for j in range(9): e=a/4*1.35;t=j/9*2*math.pi;q=c+np.array((9.5*math.sin(e)*math.cos(t),8.5*math.sin(e)*math.sin(t),y*(7*math.cos(e)-3)));P.append(D3(*q));UV.append((126/W,1-252/H));A1.append((5,1.));A2.append((1.,0))
    for a in range(4):
        for j in range(9): f=(b0+a*9+j,b0+a*9+(j+1)%9,b0+(a+1)*9+(j+1)%9,b0+(a+1)*9+j);F.append(f if y<0 else f[::-1])
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('Geyik');me.from_pydata(P,[],F);me.update()
import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=[f for f in bm.faces]) if 0 else None;bm.free()
u0,u1,u2=[me.uv_layers.new(name=k) for k in('UVMap','Parca','Pay')]
for lp in me.loops: v=lp.vertex_index;u0.data[lp.index].uv=UV[v];u1.data[lp.index].uv=A1[v];u2.data[lp.index].uv=A2[v]
for p in me.polygons: p.use_smooth=True
o=bpy.data.objects.new('Geyik',me);bpy.context.collection.objects.link(o);mt=bpy.data.materials.new('GY_Geyik');me.materials.append(mt);V=np.array(P);print('köşe',len(P),'üçgen',sum(len(p.vertices)-2 for p in me.polygons),V.min(0).round(3),V.max(0).round(3))
J={k:([list(np.round(D3(*q,0),4))[::2] for q in v] if k in('on','arka') else list(np.round(D3(*v,0),4))[::2]) for k,v in EKL.items()};print(J)
import json;json.dump(dict(eklem=J,olcu=[V.min(0).tolist(),V.max(0).tolist()]),open(C+'geyik.json','w'),indent=0)
def poz(V,faz,guc,boyun,kuy):      # malzemedeki dönüşün aynısı (sınama): z-x düzleminde, ileri +x
    Q=V.copy();don=lambda p,c,a:np.stack([c[0]+(p[:,0]-c[0])*np.cos(a)+(p[:,1]-c[1])*np.sin(a),c[1]-(p[:,0]-c[0])*np.sin(a)+(p[:,1]-c[1])*np.cos(a)],1);a1,a2=np.array(A1),np.array(A2);xz=Q[:,[0,2]]
    for no in(1,2,3,4):
        s_=a1[:,0]==no;h,k,b=J['on' if no<3 else 'arka'];f=faz+(0,.10,.52,.60)[no-1];w=2*math.pi*f;on=no<3
        hip=guc*((.62 if on else .70)*math.sin(w)+(.05 if on else -.10));kal=max(0,math.cos(w));diz=guc*(-1.55*kal if on else 1.25*kal)*(1 if on else 1);bil=guc*(.9*kal*(1 if on else -1)-(0.)); 
        p=xz[s_];p=don(p,b,-bil*a2[s_,1]);p=don(p,k,-diz*a2[s_,0]*(1));p=don(p,h,-hip*a1[s_,1]);xz[s_]=p
    s_=a1[:,0]==5;xz[s_]=don(xz[s_],J['boyun'],-boyun*a1[s_,1]);s_=a1[:,0]==7;xz[s_]=don(xz[s_],J['boyun'],-boyun);s_=a1[:,0]==6;xz[s_]=don(xz[s_],J['kuyruk'],kuy*a1[s_,1]);Q[:,[0,2]]=xz;return Q
if 'cik' in sys.argv:
    e=o.copy();e.data=me.copy();e.data.transform(Mx.Scale(100,4));bpy.context.collection.objects.link(e);bpy.ops.object.select_all(action='DESELECT');e.select_set(True);bpy.context.view_layer.objects.active=e;bpy.ops.export_scene.fbx(filepath=C+'SM_GY_Geyik.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');bpy.data.objects.remove(e)
if 'bak' in sys.argv:
    mt.use_nodes=True;bs=mt.node_tree.nodes['Principled BSDF'];bs.inputs['Roughness'].default_value=.75;tx=mt.node_tree.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(os.path.abspath(C+'T_GY_Dis.png'));mt.node_tree.links.new(tx.outputs[0],bs.inputs['Base Color'])
    s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.6,.68,1);L=[(0,0,0,.0),(.0,1,.10,2.2),(.25,1,.10,2.2),(.5,1,.05,2.2),(.75,1,.05,2.2),(0,0,-1.45,.0)]
    for k,(f,gu,by,ku) in enumerate(L):
        q=o.copy();q.data=me.copy();bpy.context.collection.objects.link(q)
        for v,p in zip(q.data.vertices,poz(V,f,gu,by,ku)): v.co=p
        q.location=((k%3-1)*1.75,0 if k<3 else -1.6,0);q.rotation_euler[2]=(0,0,0,0,0,.0)[k]-(.6 if k in(0,5) else 0)
    o.hide_render=True;l=bpy.data.lights.new('l','SUN');l.energy=3;q=bpy.data.objects.new('l',l);q.rotation_euler=(.6,.3,.5);s.collection.objects.link(q);bpy.ops.mesh.primitive_plane_add(size=30)
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;co.location=(.3,-8.5,2.6);from mathutils import Vector as Vv;co.rotation_euler=(Vv((0,-.8,.45))-co.location).to_track_quat('-Z','Y').to_euler();c.lens=52;s.render.engine='CYCLES';s.cycles.samples=16;s.render.resolution_x=1400;s.render.resolution_y=800;s.render.filepath='/tmp/gy/bak.png';bpy.ops.render.render(write_still=True)
