# Mars iniş aracı MHLV (sahibin paketi, 2026-12-24): ölçüler teknik çizimden, doku resminden. python3 Tools/a9_mhlv_mesh.py [önizleme.jpg]
# cm, Unreal ekseni; +X resimde bize bakan yüz; pivot ayakların altı. Resmin 1 pikseli = 1,76 cm.
import os,sys
_d=os.path.dirname(os.path.abspath(__file__));_a=sys.argv;_arg=_a[1] if len(_a)>1 else '';_s=open(_d+'/a9_mus_mesh.py',encoding='utf-8').read();exec(_s.split('def pist():')[0]);exec(open(_d+'/a9_mhlv_yer.py',encoding='utf-8').read())
m=N();cap=278.;H0,H1,H2,H3=520.,544.,752.,966.;KAPI=34.             # KAPI: resimdeki kapının açısı; araçta +X'e, iki ayağın arasına gelir
def gv(a,z): return px('GOVDE',min(.9995,max(.0005,1-a)),(z-H0)/(H3-H0))
P=[(H0,270),(H1,cap),(H1+100,cap),(H2,cap+2),(754,281),(775,273),(822,240),(870,212),(920,180),(H3,151)]
b0=sys.modules['__main__'];Z=[0]
L=[0]
for a,b in zip(P,P[1:]): L.append(L[-1]+math.dist(a,b))
ZT=lambda t:float(__import__('numpy').interp(t*L[-1],L,[p[0] for p in P]))
donel(m,(0,0,0),(0,0,1),P,lambda a,t:gv(a,ZT(t)),64,pi+math.radians(KAPI),3*pi+math.radians(KAPI))
donel(m,(0,0,0),(0,0,1),[(H3-4,151),(H3+12,147),(H3+18,112),(H3+26,104),(H3+26,0)],lambda a,t:pal(KOYU,a*9),40)          # kenetlenme halkası
donel(m,(0,0,0),(0,0,1),[(478,150),(486,215),(500,250),(H0+1,271)],lambda a,t:pal(CELIK,a*13),56)
for k in range(8):                                       # iki kademeyi tutan sekiz ayak
    a=k*pi/4+.2;e=V((c_(a),s_(a),0));t=V((-e.y,e.x,0));kutuR(m,-1,1,-1,1,0,.5,{}) if 0 else m.sil(e*274+V((0,0,556)),e*280+V((0,0,528)),13,11,KOYU,6)
    for s in(-1,1): m.sil(e*278+V((0,0,530)),e*300+t*s*34+V((0,0,486)),4.5,None,CELIK,8)
for k in range(3): a=k*2*pi/3+.9;e=V((c_(a),s_(a),0));t=V((-e.y,e.x,0));m.yol([e*118+t*-26+V((0,0,986)),e*118+t*-24+V((0,0,1004)),e*118+t*24+V((0,0,1004)),e*118+t*26+V((0,0,986))],1.8,CELIK,8)
# iniş kademesi: sekizgen, folyo ve borulu yüzler sırayla
R8=322.;Q=[V((R8*c_((k+.5)*pi/4),R8*s_((k+.5)*pi/4),0)) for k in range(8)];z0,z1=186.,484.
for k in range(8):
    a,b=Q[k],Q[(k+1)%8];r='FOLYO2' if k in(1,4,6) else 'FOLYO';yuz(m,[a+V((0,0,z0)),b+V((0,0,z0)),b+V((0,0,z1)),a+V((0,0,z1))],[px(r,1,0),px(r,0,0),px(r,0,1),px(r,1,1)],(0,0,330))
    for z in(z0,z1): kiris(m,a+V((0,0,z)),b+V((0,0,z)),9,10,CELIK)
    kiris(m,a+V((0,0,z0)),a+V((0,0,z1)),9,9,CELIK)
yuz(m,[q+V((0,0,z1)) for q in Q],[px('FOLYO',.5+q.x/700,.5+q.y/700) for q in Q],(0,0,0));yuz(m,[q+V((0,0,z0)) for q in Q],[px('FOLYO',.5+q.x/700,.5+q.y/700) for q in Q],(0,0,400));m.sil((0,0,z0-3),(0,0,z0),182,None,KOYU,40)
for k in range(8): a=k*pi/4;e=V((c_(a),s_(a),0));m.sil(e*150+V((0,0,z0)),e*150+V((0,0,z0-16)),12,None,KOYU,10)
# dört ana motor, dört ayak, dört çift tank
for k in range(4):
    a=k*pi/2;e=V((c_(a),s_(a),0));o=e*104;m.sil(o+V((0,0,200)),o+V((0,0,168)),24,20,KOYU,20)
    donel(m,o+V((0,0,172)),(0,0,-1),[(0,20),(10,26),(34,40),(66,52),(104,58)],lambda q,t:px('CAN',tk(q*4),1-t),32);donel(m,o+V((0,0,172)),(0,0,-1),[(8,18),(40,38),(104,56)],lambda q,t:px('CANIC',tk(q*6),1-t),24,ic=True)
    for zz,rr2 in((146,34.5),(112,49.5)): donel(m,o+V((0,0,zz)),(0,0,-1),[(-3,rr2),(0,rr2+3),(3,rr2)],lambda q,t:pal(CELIK,q*5),28)
    donel(m,o+V((0,0,168)),(0,0,-1),[(-9,20),(-5,30),(0,33),(5,30),(9,22)],lambda q,t:pal(CELIK,q*5),28)
    donel(m,o+V((0,0,68)),(0,0,-1),[(-3,57),(0,60),(3,57)],lambda q,t:pal(KOYU,q*5),32)
    for j in range(5): b=j*2*pi/5;m.yol([o+V((22*c_(b),22*s_(b),196)),o+V((30*c_(b),30*s_(b),176)),o+V((32*c_(b),32*s_(b),158))],2.2,CELIK,6)
    a=k*pi/2+pi/4;e=V((c_(a),s_(a),0));t=V((-e.y,e.x,0));dz=e*372+V((0,0,452));ay=e*604+V((0,0,16))
    for s in(-1,1):
        m.sil(e*300+t*s*96+V((0,0,480)),dz,8,7,CELIK,12);m.sil(e*300+t*s*96+V((0,0,200)),dz,7.5,7,CELIK,12);m.sil(e*300+t*s*96+V((0,0,200)),dz.lerp(ay,.60),7.5,7,CELIK,12);m.sil(e*300+t*s*96+V((0,0,488)),e*300+t*s*96+V((0,0,470)),13,None,KOYU,8)
    m.sil(dz,dz,1,None,KOYU,4) if 0 else m.sil(dz-t*15,dz+t*15,14,None,KOYU,18)
    A=[dz.lerp(ay,q) for q in(0,.34,.36,.60,.62,1)];rr=(15,14.5,16.5,16.5,10.5,9.5)
    for i in range(5): m.sil(A[i],A[i+1],rr[i],rr[i+1] if i not in(1,3) else rr[i],CELIK,18)
    for q in(.10,.33,.60): p=dz.lerp(ay,q);d=(ay-dz).normalized();m.sil(p-d*2.5,p+d*2.5,18,None,KOYU,18)
    donel(m,(ay.x,ay.y,0),(0,0,1),[(0,0),(0,48),(5,68),(17,84),(20,85),(18,80),(8,60),(6,0)],lambda q,t:pal(KOYU,q*4),32);m.sil(ay-V((0,0,10)),ay+V((0,0,10)),17,12,KOYU,16);[m.sil(ay,V((ay.x+46*c_(b),ay.y+46*s_(b),8)),3,None,CELIK,6) for b in(0,pi/2,pi,1.5*pi)]
    a=k*pi/2+.02;e=V((c_(a),s_(a),0));t=V((-e.y,e.x,0))
    for s in(-1,1):
        o=e*350+t*s*82;pr=[(228,6),(234,28),(246,44),(262,52),(276,55),(384,55),(400,52),(416,42),(428,26),(433,6)] if s<0 else None
        if pr:
            donel(m,(o.x,o.y,0),(0,0,1),pr,lambda q,u:px('TANK',tk(q*2+.2),.03+.94*u),32)
            for z in(290,372): donel(m,(o.x,o.y,0),(0,0,1),[(z-3,55),(z-3,57.5),(z+3,57.5),(z+3,55)],lambda q,u:pal(CELIK,q*6),28);m.sil(V((o.x,o.y,z))-e*56,V((o.x,o.y,z))-e*80,5,None,CELIK,8)
            m.yol([o+V((0,0,432)),o+V((0,0,448)),o-e*30+V((0,0,456)),o-e*66+V((0,0,456))],3.2,CELIK,8);m.yol([o+V((0,0,230)),o+V((0,0,214)),o-e*30+V((0,0,208)),o-e*62+V((0,0,208))],3.2,CELIK,8)
        elif k%2==0: donel(m,o+V((0,0,262)),(0,0,1),[(-44*c_(u*pi/9),max(.0,44*s_(u*pi/9))) for u in range(10)],lambda q,u:px('TANK',tk(q*2),.2+.6*u),24)
        else: kutuR(m,o.x-26,o.x+26,o.y-26,o.y+26,330,404,{'*':'KUTU'},CELIK)
# itici öbekleri, gerçek hacim (resimdekilerin üstüne)
def yon(d): a=-math.radians(d-KAPI);return V((c_(a),s_(a),0))
for d in(-15.7,74.3,164.3,254.3):
    e=yon(d);t=V((-e.y,e.x,0));o=e*(cap+14)+V((0,0,709));m.sil(o-e*18,o+e*10,23,17,BEYAZ,4)
    for q in(t,-t,V((0,0,1)),V((0,0,-1))): m.sil(o+q*14,o+q*22,5,6,KOYU,12);m.sil(o+q*22,o+q*38,6,11,KOYU,14)
# kapak çerçevesi, tutamaklar, merdiven, pencere çerçeveleri
def yuzde(d,z,o=0.):                                     # gövde yüzünde nokta
    r=float(__import__('numpy').interp(z,[p[0] for p in P],[p[1] for p in P]))+o;e=yon(d);return V((e.x*r,e.y*r,z))
K=[(22,570),(22,700),(25,718),(43,718),(46,700),(46,570),(43,553),(25,553),(22,570)];m.yol([yuzde(d,z,2.5) for d,z in K],3.2,CELIK,10)
for d in(18.5,51.): m.yol([yuzde(d,592,1),yuzde(d,592,9),yuzde(d,684,9),yuzde(d,684,1)],1.9,SARI,8)
for z in(592,684):
    for d in(20,48): m.sil(yuzde(d-1.5,z,6),yuzde(d+1.5,z,6),3.4,None,KOYU,8)
# kapıdan yere merdiven (sahibin gün doğumu resmi): basamaklar ve korkuluk
q0,q1=V((cap+8,0,548)),V((cap+356,0,4))
for s in(-1,1):
    t=V((0,s*29,0));kiris(m,q0+t,q1+t,5,11,CELIK);m.yol([q0+t+V((-4,0,0)),q0+t+V((-2,0,88)),q0+t+V((22,0,92)),q0.lerp(q1,.5)+t+V((26,0,52)),q0.lerp(q1,.82)+t+V((20,0,40)),q0.lerp(q1,.86)+t],2.0,CELIK,8)
    for v in(.25,.5,.7): m.sil(q0.lerp(q1,v)+t,q0.lerp(q1,v)+t+V((26,0,52-10*v)),1.5,None,CELIK,6)
for k in range(17): p=q0.lerp(q1,(k+.6)/17.4);kiris(m,p+V((0,-29,0)),p+V((0,29,0)),13,3,CELIK)
kiris(m,q0+V((-14,-34,0)),q0+V((-14,34,0)),30,5,CELIK)
# direk: kamera ve LiDAR; çanak
q=yuzde(-86,930);m.yol([q,q+V((10,10,60)),q+V((14,6,118))],3,CELIK,8);m.yol([yuzde(-66,944),q+V((10,10,60))],2,CELIK,8);kutuR(m,q.x-8,q.x+40,q.y-16,q.y+16,q.z+112,q.z+140,{},BEYAZ);m.sil(q+V((40,-6,128)),q+V((52,-6,128)),8,9,SIYAH,16);m.sil(q+V((40,8,126)),q+V((46,8,126)),5,None,KOYU,12);m.sil(q+V((0,0,140)),q+V((0,0,196)),1.2,.6,CELIK,6)
q=yuzde(120,930);m.sil(q-V((0,0,20)),q+V((0,0,52)),9,7,BEYAZ,12);e=V((.55,-.45,.70)).normalized();o=q+V((0,0,60));m.sil(o-e*6,o+e*6,12,10,KOYU,16);pr=[(6,3),(10,34),(20,64),(32,86)]
donel(m,o,e,pr,lambda a,t:px('CANAK',.1+.5*t,.3+.3*tk(a*4)),36,ic=True);donel(m,o-e*1.5,e,pr,lambda a,t:pal(BEYAZ,a*5),36)
w=V((0,0,1)).cross(e).normalized();u=e.cross(w)
for k in range(3): a=k*2*pi/3;m.sil(o+e*30+(w*c_(a)+u*s_(a))*82,o+e*78,1.6,None,CELIK,6)
m.sil(o+e*70,o+e*86,7,9,BEYAZ,12)
bpy.ops.object.select_all(action='DESELECT');o=m.yaz('Mhlv');o.name='SM_MU_Mhlv';o.data.materials[0]=bpy.data.materials.new('M_MR_Mhlv');o.select_set(True)
bpy.ops.export_scene.fbx(filepath=D+'Modeller/SM_MU_Mhlv.fbx',use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False)
if _arg:
    a=o.data.materials[0];a.use_nodes=True;Nn=a.node_tree;t=Nn.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(D+'Doku/T_MU_Mhlv.png');B=Nn.nodes['Principled BSDF'];Nn.links.new(t.outputs[0],B.inputs['Base Color']);B.inputs['Roughness'].default_value=.5
    S=bpy.context.scene;bpy.ops.mesh.primitive_plane_add(size=20000);g=bpy.context.object;gm=bpy.data.materials.new('g');gm.use_nodes=True;gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.36,.17,.08,1);g.data.materials.append(gm)
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.36,.28,1)
    l=bpy.data.lights.new('l','SUN');l.energy=3.4;lo=bpy.data.objects.new('l',l);lo.rotation_euler=(math.radians(52),0,math.radians(25));S.collection.objects.link(lo)
    c=bpy.data.cameras.new('c');c.lens=42;c.clip_end=99999;co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=False;S.render.resolution_x=1000;S.render.resolution_y=820;S.view_settings.view_transform='Standard';S.render.image_settings.file_format='JPEG'
    for i,p in enumerate(((1650,620,360),(-1000,1350,700))):
        co.location=p;co.rotation_euler=(V((0,0,480))-V(p)).to_track_quat('-Z','Y').to_euler();S.render.filepath=_arg.replace('.jpg','%d.jpg'%i);bpy.ops.render.render(write_still=True)
