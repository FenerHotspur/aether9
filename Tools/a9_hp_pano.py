# AY HAZIRLIK PANOSU (HP): sahibin 01_pano resminden (yüzü resimden, derinliği gerçek geometri) -> Florida/Hazirlik/{SM_HP_Pano,SM_HP_Lamba,SM_HP_Klips,SM_HP_K<satır><durum>}.fbx + T_HP_Esya.png, T_HP_Kabart.png     python3 Tools/a9_hp_pano.py [on]
# Eksen: x sağ, -y öne, z yukarı; sıfır noktası panonun ortası. Ölçü 92 x 121 cm (KABUL: göz hizasında okunan duvar panosu). Durum: 0 bekliyor, 1 tamam, 2 yeniden, 3 henüz açılmadı. Yazılar ve koşullar Source/.../A9Ready.cpp ile aynıdır.
import cv2,numpy as np,math,sys,bpy
from PIL import Image,ImageDraw,ImageFont
K='/home/claude/aether9/Kaynak_Varliklar/Florida/';S=K+'AyHazirlik/sahip/';OUT=K+'Hazirlik/';rg=np.random.default_rng(1969)
fo=lambda b,ad='/tmp/font/CourierPrime-Bold.ttf':ImageFont.truetype(ad,b)
import os
if not os.path.exists('/tmp/font/CourierPrime-Bold.ttf'): fo=lambda b,ad=None:ImageFont.truetype(ad or '/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf',b)
EL='/root/.fonts/Caveat.ttf'
# resim: çerçevenin içi, özgün pikselde (70 + x/1,8 , 40 + y/1,8)
im=cv2.imread(S+'01_pano.jpg');x0,y0,x1,y1=[a/1.8+b for a,b in((46,70),(48,40),(912,70),(1186,40))];BW,BH=1300,1708;src=np.float32([[x0,y0],[x1,y0],[x1,y1],[x0,y1]]);M=cv2.getPerspectiveTransform(src,np.float32([[0,0],[BW,0],[BW,BH],[0,BH]]));P=cv2.warpPerspective(im,M,(BW,BH),flags=cv2.INTER_LANCZOS4).astype('f')
P=P+ .55*(P-cv2.GaussianBlur(P,(0,0),2.2))+cv2.GaussianBlur(rg.normal(0,1,(BH,BW)).astype('f'),(0,0),.8)[...,None]*5.      # büyütmenin yumuşaklığı gider, boya dokusu gelir
px=lambda x,y:((x-46)*BW/866,(y-48)*BH/1138);SAT=[183,329,476,622,769,915,1061];LX=(175,294,416);AD=('ENGINEERING','PHYSICS','BIOLOGY','TRAINING','LOGISTICS','SAFETY','OPERATIONS')
yy,xx=np.mgrid[0:BH,0:BW].astype('f')
for r,y in enumerate(SAT):      # resimdeki kâğıt ve klips gerçek parçadır: yerleri panonun boyasıyla dolar; lambanın yeri koyu yuva olur
    a,b=px(622,y-98),px(842,y+64);X0,Y0,X1,Y1=int(a[0]),int(a[1]),int(b[0]),int(b[1]);Y1=min(Y1,int(px(0,y+66)[1]));Y0=max(Y0,int(px(0,y-84 if r else y-86)[1]));w=X1-X0;h=Y1-Y0;k=P[Y0:Y1,int(px(455,0)[0]):int(px(484,0)[0])];z=cv2.resize(cv2.GaussianBlur(k,(0,0),6),(w,h))+cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),1.2)[...,None]*7.;m=np.zeros((h,w),'f');m[10:-10,10:-10]=1;m=cv2.GaussianBlur(m,(0,0),5)[...,None];sol=P[Y0:Y1,X0:X0+3].mean((0,1));z*=sol/z.mean((0,1));P[Y0:Y1,X0:X1]=P[Y0:Y1,X0:X1]*(1-m)+z*m
    for x in LX: c=px(x,y);rr=33*BW/866;d=np.hypot(xx-c[0],yy-c[1]);P[d<rr]=np.float32((26,28,30))
im9=Image.fromarray(np.clip(P,0,255).astype('uint8')[:,:,::-1]);d=ImageDraw.Draw(im9)
for r,y in enumerate(SAT): c=px(547,y);[d.text((c[0]+o,c[1]+o),AD[r],font=fo(20),fill=f,anchor='mm') for o,f in((1.4,(206,206,204)),(0,(44,46,48)))]
A=np.full((2048,4096,3),40,np.uint8);A[:BH,:BW]=np.asarray(im9)[:,:,::-1]
# klips (boş gri fonu olmayan bölgeden): düz çelik, gölgeli
g=cv2.GaussianBlur(rg.normal(0,1,(300,700)).astype('f'),(0,0),1.2);g2=cv2.GaussianBlur(rg.normal(0,1,(300,700)).astype('f'),(0,0),22);A[1740:2040,0:700]=np.clip(np.float32((92,98,102))*(1+.07*g/g.std()+.06*g2/g2.std())[...,None],0,255);A[1740:2040,720:1300]=np.clip(np.float32((58,60,62))*(1+.05*g[:,:580]/g.std())[...,None],0,255)
KW,KH=540,268;KG=[
 (('MAIN ENGINE','On the road. Ask for Eddie.',''),('MAIN ENGINE','Received, opened, read.','Evi Alia'),('MAIN ENGINE','On hold. One more day.','Evi Alia')),
 (('WINDS ALOFT','No balloon, no wind,\nno launch.',''),('WINDS ALOFT','Read all the way up.','Dot'),('WINDS ALOFT','Two readings is a rumor.\nFly another.','Dot')),
 (None,None,None,('CREW MEDICAL','The doctor is hired.\nHis chair is not here yet.','')),
 (None,None,None,('LANDING PRACTICE','Simulator on order\nsince March.','')),
 (('NOSE CONE','Last seen under\na helicopter.',''),('NOSE CONE','In the ring.\nNobody felt it.','Nora'),('NOSE CONE','In the ring.\nThe ring felt it.','Nora')),
 (('WARNING SIREN','Not tested. The dogs\nare grateful.',''),('WARNING SIREN','Heard in three counties.','Ray')),
 (None,None,None,('COUNTDOWN REHEARSAL','Needs the six above.',''))]
kag=P[int(px(0,SAT[3]-8)[1]):int(px(0,SAT[3]+50)[1]),int(px(640,0)[0]):int(px(826,0)[0])];HUC={}
kd=cv2.imread(S+'01_pano.jpg').astype('f');kd=cv2.warpPerspective(kd,M,(BW,BH))[int(px(0,622-2)[1]):int(px(0,622+50)[1]),int(px(636,0)[0]):int(px(828,0)[0])];kd=cv2.resize(kd,(KW,KH),interpolation=cv2.INTER_CUBIC)
n=0
for r,L in enumerate(KG):
    for s,t in enumerate(L):
        if not t: continue
        X,Y=1320+(n%5)*(KW+8),4+(n//5)*(KH+8);n+=1;z=np.clip(cv2.GaussianBlur(kd,(0,0),3)*rg.uniform(.97,1.03)+cv2.GaussianBlur(rg.normal(0,1,(KH,KW)).astype('f'),(0,0),1.)[...,None]*5,0,255).astype('uint8');z=z[:,::-1] if n%2 else z;i=Image.fromarray(z[:,:,::-1].copy());d=ImageDraw.Draw(i);d.text((KW/2,98),t[0],font=fo(34),fill=(38,36,40),anchor='mm');d.line((40,120,KW-40,120),fill=(120,60,52),width=2)
        d.multiline_text((36,130),t[1],font=fo(25),fill=(52,50,56),spacing=6)
        if t[2]: d.text((KW-40,KH-34),t[2],font=fo(50,EL),fill=(36,52,120),anchor='rm')
        if s==1: q9=Image.new('RGBA',(190,66),(0,0,0,0));e=ImageDraw.Draw(q9);e.rectangle((3,3,186,62),outline=(34,92,60,210),width=4);e.text((95,33),'READY',font=fo(38),fill=(34,92,60,210),anchor='mm');q9=q9.rotate(9,expand=True,resample=Image.BICUBIC);i.paste(q9,(34,KH-92),q9)
        if s==2: q9=Image.new('RGBA',(190,66),(0,0,0,0));e=ImageDraw.Draw(q9);e.rectangle((3,3,186,62),outline=(150,40,34,210),width=4);e.text((95,33),'AGAIN',font=fo(38),fill=(150,40,34,210),anchor='mm');q9=q9.rotate(-7,expand=True,resample=Image.BICUBIC);i.paste(q9,(34,KH-92),q9)
        A[Y:Y+KH,X:X+KW]=np.asarray(i)[:,:,::-1];HUC[r,s]=(X,Y)
# alfa: pürüz ve metal payı (odaların kuralı): boya 128, kâğıt 210, çelik 64
AL=np.full(A.shape[:2],132,np.uint8);AL[:BH,1310:]=212;AL[1740:2040,:1300]=64
for y in SAT: a,b=px(487,y-22),px(607,y+22);AL[int(a[1]):int(b[1]),int(a[0]):int(b[0])]=66
cv2.imwrite(OUT+'T_HP_Esya.png',np.dstack([A,AL]))
gr=cv2.GaussianBlur(A[...,:3].mean(2).astype('f'),(0,0),1.6);gx,gy=cv2.Sobel(gr,cv2.CV_32F,1,0)*.010,cv2.Sobel(gr,cv2.CV_32F,0,1)*.010;N=np.dstack([np.full_like(gx,.5),np.clip(.5+gy*.35,.15,.85),np.clip(.5-gx*.35,.15,.85)]);cv2.imwrite(OUT+'T_HP_Kabart.png',(N*255).astype('uint8'))      # B,G,R = pürüz çarpanı, y, x
# ------------------------------------------------ geometri
m=.92/866;V=[];F=[];U=[]
def q(P,uv): n=len(V);V.extend(P);F.append(tuple(range(n,n+len(P))));U.append(uv)
W3=lambda x,y,on=0.:((x-479)*m,-on,(617-y)*m);uvp=lambda x,y:((px(x,y)[0]+.5)/4096,(px(x,y)[1]+.5)/2048)
def yuz(x0,y0,x1,y1,on):      # öne bakan yüz, resmin aynı yerinden
    q([W3(x0,y1,on),W3(x1,y1,on),W3(x1,y0,on),W3(x0,y0,on)],[uvp(x0,y1),uvp(x1,y1),uvp(x1,y0),uvp(x0,y0)])
def yan(x0,y0,x1,y1,a,b,ic=2):      # iki derinlik arasında yan yüz; doku kenarın hemen içinden
    q([W3(x0,y0,a),W3(x1,y1,a),W3(x1,y1,b),W3(x0,y0,b)],[uvp(x0,y0),uvp(x1,y1),uvp(x1,y1),uvp(x0,y0)])
fx0,fy0,fx1,fy1=46.5,48.5,911.5,1185.5;ix0,iy0,ix1,iy1=88,92,870,1142;ON=.034;ARK=-.062
for a in((fx0,fy0,fx1,iy0),(fx0,iy1,fx1,fy1),(fx0,iy0,ix0,iy1),(ix1,iy0,fx1,iy1)): yuz(*a,ON)
yan(ix0,iy0,ix1,iy0,0,ON);yan(ix1,iy1,ix0,iy1,0,ON);yan(ix0,iy1,ix0,iy0,0,ON);yan(ix1,iy0,ix1,iy1,0,ON)
yan(fx1,fy0,fx0,fy0,ARK,ON);yan(fx0,fy1,fx1,fy1,ARK,ON);yan(fx0,fy0,fx0,fy1,ARK,ON);yan(fx1,fy1,fx1,fy0,ARK,ON)
YB=[iy0]+[(a+b)/2 for a,b in zip(SAT,SAT[1:])]+[iy1]
for a,b in zip(YB,YB[1:]):      # yedi göz: aralarında gerçek derz
    g=1.6;yuz(ix0,a+g,ix1,b-g,.004);yan(ix0,a+g,ix1,a+g,.004,-.004);yan(ix1,b-g,ix0,b-g,.004,-.004);yuz(ix0,b-g,ix1,b+g,-.004) if b<iy1-5 else None
def halka(cx,cy,L,n=28):      # öne dönük torna; doku resimden
    for (h0,r0),(h1,r1) in zip(L,L[1:]):
        for k in range(n):
            a,b=2*math.pi*k/n,2*math.pi*(k+1)/n;p=lambda r,t,h:(cx+r*math.cos(t),cy-r*math.sin(t),h);A9=[p(r0,a,h0),p(r0,b,h0),p(r1,b,h1),p(r1,a,h1)];q([W3(*v) for v in A9],[uvp(v[0],v[1]) for v in A9])
for y in SAT:
    for x in LX: halka(x,y,[(.004,45.5),(.014,45),(.018,42),(.019,36),(.013,33.5),(.002,33)]);yuz(x-24,y-24,x+24,y+24,.003)
    ax,ay,bx,by=488,y-21,606,y+21;yuz(ax,ay,bx,by,.0065);yan(bx,ay,ax,ay,.004,.0065);yan(ax,by,bx,by,.004,.0065);yan(ax,ay,ax,by,.004,.0065);yan(bx,by,bx,ay,.004,.0065)
VI=[(66,68),(171,67),(479,67),(786,67),(893,67),(65,616),(893,616),(66,1166),(171,1166),(479,1166),(786,1166),(893,1166),(108,113),(851,113),(108,1121),(851,1121)]
for i,(x,y) in enumerate(VI): h=ON if i<12 else .004;halka(x,y,[(h,10),(h+.003,9),(h+.0045,5),(h+.005,0)],10)
def kulak(s,y):      # duvara bağlayan iki kulak
    x=fx0 if s<0 else fx1;X=x+s*36;t=[(700*.5/4096,(1740+100)/2048)]*4;a,b=sorted((x,X));q([W3(a,y+25,ARK+.012),W3(b,y+25,ARK+.012),W3(b,y-25,ARK+.012),W3(a,y-25,ARK+.012)],[((60+u*200)/4096,(1760+v*200)/2048) for u,v in((0,1),(1,1),(1,0),(0,0))])
[kulak(s,y) for s in(-1,1) for y in(187,1046)]
def yaz(ad):
    global V,F,U
    bpy.ops.wm.read_factory_settings(use_empty=True) if 'on' not in sys.argv else None;me=bpy.data.meshes.new(ad);me.from_pydata([[c*100 for c in v] for v in V],[],F);l=me.uv_layers.new(name='UV0');i=0
    for u in U:
        for a in u: l.data[i].uv=(a[0],1-a[1]);i+=1
    l=me.uv_layers.new(name='UV1');[setattr(d,'uv',(.5,.5)) for d in l.data];import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.004);bm.to_mesh(me);bm.free();me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(35));me.materials.append(bpy.data.materials.new('M_HP'))
    o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=OUT+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='OFF',bake_anim=False,path_mode='STRIP');n=sum(len(f)-2 for f in F);V,F,U=[],[],[];print(ad,n);return o
if 'on' in sys.argv: bpy.ops.wm.read_factory_settings(use_empty=True)
OB={};OB['Pano']=yaz('SM_HP_Pano')
# lamba camı: yarım küre, içinde halkalı mercek; rengi oyun verir. Sıfırı yuvanın ağzı
uvc=lambda a,b:((720+20+a*500)/4096,(1740+20+b*250)/2048);R9=32*m;n=26;PR=[(.012*0+R9*.78*math.sin(t),R9*math.cos(t)*(1+.022*math.sin(t*26))) for t in np.linspace(0,math.pi/2,13)]
for (h0,r0),(h1,r1) in zip(PR,PR[1:]):
    for k in range(n): a,b=2*math.pi*k/n,2*math.pi*(k+1)/n;q([(r0*math.cos(a),-h0,r0*math.sin(a)),(r0*math.cos(b),-h0,r0*math.sin(b)),(r1*math.cos(b),-h1,r1*math.sin(b)),(r1*math.cos(a),-h1,r1*math.sin(a))],[(.5+.5*r*math.cos(t)/R9,.5+.5*r*math.sin(t)/R9) for r,t in((r0,a),(r0,b),(r1,b),(r1,a))])
OB['Lamba']=yaz('SM_HP_Lamba')
# klips: sıfırı kâğıdın üst kenarının ortası. Çelik çene, yay kolu, delik
def kutu(cx,cy,cz,w,d,h,u0=0.):
    x,X,y,Y,z,Z=cx-w/2,cx+w/2,cy-d/2,cy+d/2,cz-h/2,cz+h/2;t=[((30+u0+a*300)/4096,(1770+b*200)/2048) for a,b in((0,1),(1,1),(1,0),(0,0))]
    for f in([(x,y,z),(X,y,z),(X,y,Z),(x,y,Z)],[(X,Y,z),(x,Y,z),(x,Y,Z),(X,Y,Z)],[(X,y,z),(X,Y,z),(X,Y,Z),(X,y,Z)],[(x,Y,z),(x,y,z),(x,y,Z),(x,Y,Z)],[(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)],[(x,Y,z),(X,Y,z),(X,y,z),(x,y,z)]): q(f,t)
def levha(pts,y0,y1):      # x,z çokgeni, iki derinlik arasında
    c=[((330+p[0]*3000)/4096,(1890-p[1]*2000)/2048) for p in pts];q([(p[0],y1,p[1]) for p in pts],c);k=len(pts)
    for i in range(k): a,b=pts[i],pts[(i+1)%k];q([(a[0],y0,a[1]),(b[0],y0,b[1]),(b[0],y1,b[1]),(a[0],y1,a[1])],[c[i],c[(i+1)%k],c[(i+1)%k],c[i]])
levha([(-.072,-.026),(.072,-.026),(.070,-.016),(.050,-.006),(.030,.012),(.018,.030),(.014,.046),(.006,.052),(-.006,.052),(-.014,.046),(-.018,.030),(-.030,.012),(-.050,-.006),(-.070,-.016)],-.008,-.015)
def boru(P,r,k=8):
    P=[np.array(p,float) for p in P];X=[]
    for i,p in enumerate(P): d=P[min(i+1,len(P)-1)]-P[max(i-1,0)];d/=np.linalg.norm(d);a=np.cross(d,(.1,1,.2));a/=np.linalg.norm(a);b=np.cross(d,a);X.append([tuple(p+r*(a*math.cos(t)+b*math.sin(t))) for t in np.linspace(0,2*math.pi,k+1)])
    for A9,B9 in zip(X,X[1:]):
        for j in range(k): q([A9[j],A9[j+1],B9[j+1],B9[j]],[((60+j*8)/4096,1800/2048)]*4)
boru([(-.056,-.017,.004),(.056,-.017,.004)],.0045);boru([(-.060,-.014,-.012),(-.060,-.022,.002),(-.052,-.022,.016),(-.030,-.016,.020)],.003);boru([(.060,-.014,-.012),(.060,-.022,.002),(.052,-.022,.016),(.030,-.016,.020)],.003);kutu(0,-.004,.004,.120,.008,.016)
OB['Klips']=yaz('SM_HP_Klips')
KX,KZ=.2178,.1081
for (r,s),(X,Y) in HUC.items():      # kâğıt: sıfırı üst kenarının ortası; alt köşesi hafif kalkık, altında iki yaprak daha
    for kat,(dx,dz) in enumerate(((0,0),(.0014,-.0016),(-.0010,-.0026))):
        nx,nz=8,5
        for i in range(nx):
            for j in range(nz):
                f=lambda a,b:((a/nx-.5)*KX+dx,-.0062+.0011*kat-.0075*(b/nz)**2.2*(1+.8*math.sin(a/nx*2.2+r))*(1-.25*kat),-(b/nz)*KZ+dz);t=lambda a,b:((X+2+a/nx*(KW-4))/4096,(Y+2+b/nz*(KH-4))/2048);K9=((i,j+1),(i+1,j+1),(i+1,j),(i,j));q([f(*k) for k in K9],[t(*k) for k in K9] if kat==0 else [((X+8+a*2)/4096,(Y+KH-9+b)/2048) for a,b in K9])
    OB['K%d%d'%(r,s)]=yaz('SM_HP_K%d%d'%(r,s))
import json;json.dump(dict(satir=[round((617-y)*m*100,2) for y in SAT],lamba=[round((x-479)*m*100,2) for x in LX],kagit=[round((731.5-479)*m*100,2),round(38*m*100,2)]),open(OUT+'pano.json','w'));print(open(OUT+'pano.json').read())
if 'on' in sys.argv:
    sc=bpy.context.scene;J=json.load(open(OUT+'pano.json'));mt=bpy.data.materials.new('x');mt.use_nodes=True;t=mt.node_tree;tx=t.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(OUT+'T_HP_Esya.png');tx.image.alpha_mode='CHANNEL_PACKED';p=t.nodes['Principled BSDF'];t.links.new(tx.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.55
    def cam(c,e): g=bpy.data.materials.new('g');g.use_nodes=True;b=g.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.12;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return g
    for k,o in OB.items(): o.scale=(.01,)*3;o.data.materials[0]=mt;o.hide_render=k not in('Pano',)
    DR=[1,2,3,3,0,1,3]
    for r,z in enumerate(J['satir']):
        for i,x in enumerate(J['lamba']): o=OB['Lamba'].copy();o.data=OB['Lamba'].data.copy();sc.collection.objects.link(o);o.hide_render=False;o.location=(x/100,-.012,z/100);yan_=(DR[r]==1 and i==0) or (DR[r]==0 and i==1) or (DR[r]==2 and i==2);o.data.materials[0]=cam([(.01,.35,.08),(.75,.22,.01),(.45,.01,.012)][i],7. if yan_ else 0.)
        for k in('Klips','K%d%d'%(r,DR[r])): o=OB[k].copy();sc.collection.objects.link(o);o.hide_render=False;o.location=(J['kagit'][0]/100,0,(z+J['kagit'][1])/100)
    sc.render.engine='CYCLES';sc.cycles.samples=40;sc.render.resolution_x,sc.render.resolution_y=1100,900;w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.38,.42,1);l=bpy.data.objects.new('s',bpy.data.lights.new('s','AREA'));l.data.energy=60;l.data.size=1.4;l.location=(-1.2,-2.,1.8);sc.collection.objects.link(l);from mathutils import Vector;l.rotation_euler=(-l.location).to_track_quat('-Z','Y').to_euler()
    c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(c);sc.camera=c;c.location=(.45,-1.75,.12);c.rotation_euler=(Vector((.0,0,0))-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=42;sc.render.filepath='/tmp/pano.png';bpy.ops.render.render(write_still=True)
