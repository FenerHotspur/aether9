# Elektrik atölyesinin ayrı parçaları: osiloskobun izi, ölçü aletinin ibresi (Paket/Elektrik) ve Hangar B'nin batı yüzündeki kapı (Paket/Elektrik/SM_EL_Kapi + Paket/Dis/T_DV_Elk.png).   python3 Tools/a9_el_parca.py
import bpy,cv2,math,sys,os,numpy as np
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Elektrik/';sys.path.insert(0,R+'Tools');import a9_el_doku as eld
V=[];F=[];U=[];Y={}
def q(p,t): n=len(V);V.extend([tuple(map(float,a)) for a in p]);F.append(tuple(range(n,n+len(p))));U.append(t)
def yaz(ad,mat):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*c for c in p) for p in V],[],F);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([(u,1-v) for t in U for u,v in t]).ravel());me.materials.append(bpy.data.materials.new(mat));o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,sum(len(f)-2 for f in F));V.clear();F.clear();U.clear()
B4=[(0,1),(1,1),(1,0),(0,0)]
w,h=.0580,.0448;q([(-w,0,-h),(w,0,-h),(w,0,h),(-w,0,h)],B4);yaz('SM_EL_Iz','EL_Iz')
L=.0560;q([(-.00055,0,.006),(.00055,0,.006),(.00020,0,L),(-.00020,0,L)],B4);yaz('SM_EL_Ibre','EL_Ibre')
# ---- kapı: ortası sıfır, yüzü -X'e (dışarı). Boya sahibin dolabından, tabela ve levha bizim.
S=1024;A=np.zeros((S,S,4),'uint8');A[:]=(120,116,108,150)
def koy(ad,x,y,t,p=140): h,w=t.shape[:2];A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=p;Y[ad]=(x,y,w,h)
gb=cv2.imread(eld.AS+'05_dolap.jpg');boya=cv2.resize(gb[270:1230,744:932],(420,880),interpolation=cv2.INTER_CUBIC);I=eld.Yz(boya)
I(210,250,'ELECTRICAL',62,(226,224,212));I(210,312,'SHOP',62,(226,224,212));I(210,372,'ROOM  B-9',30,(226,224,212));koy('kapi',2,2,I.al())
I=eld.Yz(np.full((210,560,3),(40,42,40),'uint8'));I.d.rectangle([8,8,551,201],outline=(210,206,190),width=4);I(280,66,'ELECTRICAL MAINTENANCE',50,(226,224,212));I(280,122,'KNOCK.  WE MAY BE HOLDING SOMETHING.',28,(226,224,212));I(280,164,'HANGAR B, WEST SIDE',24,(206,170,90));koy('tabela',430,2,I.al())
I=eld.Yz(np.full((190,260,3),(214,218,220),'uint8'));I.d.ellipse([20,10,240,74],fill=(186,36,30),outline=(20,20,20),width=4);I(130,42,'DANGER',42,(240,240,236));I(130,112,'HIGH VOLTAGE',34);I(130,156,'INSIDE, NOT HERE',22);koy('levha',430,220,I.al())
for i,(ad,c,p) in enumerate((('celik',(150,152,150),90),('koyu',(46,48,48),150),('cam',(222,214,190),110),('gri',(104,112,118),150))): koy(ad,430+136*i,420,np.full((130,130,3),c[::-1],'f')*(1+.04*cv2.GaussianBlur(np.random.default_rng(i).normal(0,3,(130,130,1)).astype('f'),(0,0),4)[...,None]),p)
cv2.imwrite(R+'Kaynak_Varliklar/Paket/Dis/T_DV_Elk.png',A)
def bol(ad): x,y,w,h=Y[ad];return[((x+2+a*(w-4))/S,(y+2+b*(h-4))/S) for a,b in B4]
def ku(o,b,ad):
    x,y,z=o;a,c,e=(t/2 for t in b);t=bol(ad)
    for p in(((-a,c,-e),(-a,-c,-e),(-a,-c,e),(-a,c,e)),((a,-c,-e),(a,c,-e),(a,c,e),(a,-c,e)),((-a,-c,-e),(a,-c,-e),(a,-c,e),(-a,-c,e)),((a,c,-e),(-a,c,-e),(-a,c,e),(a,c,e)),((-a,-c,e),(a,-c,e),(a,c,e),(-a,c,e)),((-a,c,-e),(a,c,-e),(a,-c,-e),(-a,-c,-e))): q([(x+d[0],y+d[1],z+d[2]) for d in p],t)
def yuz(x,y0,y1,z0,z1,ad): q([(x,y1,z0),(x,y0,z0),(x,y0,z1),(x,y1,z1)],bol(ad))
ku((-.03,0,1.06),(.05,.98,2.08),'gri');yuz(-.056,-.49,.49,.02,2.10,'kapi')
for s in(-1,1): ku((-.05,s*.54,1.08),(.12,.10,2.16),'gri')
ku((-.05,0,2.17),(.12,1.18,.10),'gri');ku((-.35,0,.03),(.70,1.40,.06),'cam');[ku((-.075,-.49,z),(.03,.03,.12),'celik') for z in(.35,1.1,1.85)];ku((-.075,.40,1.02),(.04,.05,.18),'celik');ku((-.115,.36,1.05),(.03,.14,.025),'celik')
yuz(-.060,-.17,.17,.62,.87,'levha');ku((-.03,0,2.52),(.04,1.30,.50),'koyu');yuz(-.053,-.63,.63,2.29,2.75,'tabela')
ku((-.10,0,2.92),(.20,.05,.05),'koyu');ku((-.20,0,2.88),(.14,.16,.05),'koyu');ku((-.20,0,2.82),(.10,.11,.09),'cam');[ku((-.20+a,b,2.82),(.008,.008,.11),'koyu') for a in(-.055,.055) for b in(-.06,.06)]
yaz('SM_EL_Kapi','DV_Elk')
