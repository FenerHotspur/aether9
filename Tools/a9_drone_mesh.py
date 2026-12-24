# Drone modelleri, sahibin paftalarından: Ay iticili (DRN-01), Mars pervaneli (DRN-02). python3 Tools/a9_drone_mesh.py [önizleme.jpg]
# cm, Unreal ekseni, +X ön; pivot iniş ayaklarının değdiği düzlemin ortası. Dönen/oynayan parçalar ayrı: Kamera (yunuslama ekseni pivotta), Ust, Alt pervane.
import os,sys
_d=os.path.dirname(os.path.abspath(__file__));_arg=sys.argv[1] if len(sys.argv)>1 else ''
exec(open(_d+'/a9_alet_mesh.py',encoding='utf-8').read().split('# --- osiloskop')[0]);import random
D=os.path.dirname(_d)+'/Kaynak_Varliklar/Mars/';V=Vector
BEYAZ,GUMUS,SIYAH,ALTIN,BAKIR,KARA,AMBER,KIRMIZI=range(8)
YAN,UST,LEVHA,BURUN,PANEL,KANAT,TOP,GOZ,FOLYO=(0,0,400,352),(0,356,400,400),(404,0,340,320),(748,0,260,220),(404,324,512,216),(404,544,512,64),(748,224,200,180),(404,612,200,180),(608,612,240,240)
def px(R,u,v): return ((R[0]+2+u*(R[2]-4))/1024,1-(R[1]+2+(1-v)*(R[3]-4))/1024)
def yuz(m,P,uv,bak,duz=False):                            # bak: yüz bu noktadan uzağa bakar
    f=m.b.faces.new([m.b.verts.new(p) for p in P]);f.normal_update();t=f.normal.dot(f.calc_center_median()-V(bak))<0;f.smooth=duz
    for l,u in zip(f.loops,uv): l[m.uv].uv=u
    if t: f.normal_flip()
def cubuk(m,a,c,r,rk): m.kutu(0,0,0,0,0,0,0,{}) if 0 else m.sil(a,c,r,r*.92,rk,10)
def kiris(m,a,c,w,h,rk):                                  # dikdörtgen kesitli çerçeve parçası
    a,c=V(a),V(c);d=(c-a).normalized();y=(V((0,0,1)).cross(d)).normalized() if abs(d.z)<.95 else V((0,1,0)).cross(d).normalized();z=d.cross(y);b=bmesh.new();H=[[b.verts.new(p+y*s*w/2+z*t*h/2) for s,t in((-1,-1),(1,-1),(1,1),(-1,1))] for p in(a,c)]
    for i in range(4): b.faces.new((H[0][i],H[0][(i+1)%4],H[1][(i+1)%4],H[1][i]))
    b.faces.new(H[0]);b.faces.new(H[1]);b.normal_update();bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);bmesh.ops.bevel(b,geom=b.edges[:],offset=min(w,h)*.16,segments=1,affect='EDGES');b.normal_update();m.ekle(b,m.renk(rk))
def bacak(m,ust,ayak,yan,r,rk,ayakr=0,pad=None):          # amortisörlü bacak: kalın üst, ince alt, iki destek
    u,a=V(ust),V(ayak);o=u.lerp(a,.56);m.sil(u,o,r*1.25,r*1.15,rk,14);m.sil(o,a,r*.75,r*.7,GUMUS,12)
    for t in(.0,.30,.56): p=u.lerp(a,t);d=(a-u).normalized();m.sil(p-d*r*.7,p+d*r*.7,r*1.55,None,GUMUS if t else SIYAH,14)
    for y in yan: m.sil(V(y),u.lerp(a,.60),r*.55,r*.5,SIYAH,8);m.sil(V(y)-V((0,0,r)),V(y)+V((0,0,r)),r*.9,None,GUMUS,8)
    if ayakr: m.sil(a+V((0,0,1.2)),a,ayakr*.86,ayakr,GUMUS,28);m.sil(a+V((0,0,1.2)),a+V((0,0,3.6)),r*1.3,r*.9,SIYAH,12)
def luleler(m,c,e,k=1.):                                  # dört iticili köşe kutusu: yukarı, aşağı, dışa, yana
    c,e=V(c),V(e).normalized();t=V((-e.y,e.x,0));b=4.6*k;q=bmesh.new();bmesh.ops.create_cube(q,size=2*b);q.transform(Matrix.Translation(c)@Matrix.Rotation(math.atan2(e.y,e.x),4,'Z'));bmesh.ops.bevel(q,geom=q.edges[:],offset=b*.22,segments=2,affect='EDGES');q.normal_update();m.ekle(q,m.renk(GUMUS))
    for d in(V((0,0,1)),V((0,0,-1)),t,-t,e): p=c+d*b;m.sil(p,p+d*2.2*k,1.7*k,1.7*k,SIYAH,12);m.sil(p+d*2.2*k,p+d*8.6*k,1.6*k,3.7*k,GUMUS,18);m.sil(p+d*8.55*k,p+d*8.7*k,3.1*k,None,KARA,18)
    for s in(-1,1): m.yol([c-e*b*1+t*s*2,c-e*b*2+t*s*3+V((0,0,-1.5)),c-e*b*3.4+t*s*2],.35*k,BAKIR,6)
rg=random.Random(5)
def ay():
    m=M();B=26.;z0,z1=26.,66.                              # gövde: 52 x 52 x 40
    for q in range(4):
        a=q*math.pi/2;c,s=math.cos(a),math.sin(a);r=lambda x,y,z:V((x*c-y*s,x*s+y*c,z));N=10
        for i in range(N):                                # kırışık folyo yan yüz, sahibin resmi
            for j in range(8):
                g=lambda i,j:r(B-1.2+1.6*(1-(2*i/N-1)**6)*(1-(2*j/8-1)**6)+.35*math.sin(i*2.7+q)*math.sin(j*3.1),-B+2*B*i/N,z0+(z1-z0)*j/8);yuz(m,[g(i,j),g(i+1,j),g(i+1,j+1),g(i,j+1)],[px(YAN,i/N,j/8),px(YAN,(i+1)/N,j/8),px(YAN,(i+1)/N,(j+1)/8),px(YAN,i/N,(j+1)/8)],(0,0,46),True)
        for z in(z0,z1): kiris(m,r(B,-B,z),r(B,B,z),2.6,2.6,SIYAH)
        kiris(m,r(B,-B,z0),r(B,-B,z1),2.8,2.8,SIYAH)
        e=r(1,1,0).normalized();k=e*66+V((0,0,64));luleler(m,k,e)
        for u in((B,B*.45,z1),(B*.45,B,z1),(B,B*.75,z0+16),(B*.75,B,z0+16)): kiris(m,r(*u),k-e*4,1.7,1.7,SIYAH)
        w=r(1,1,0).normalized();bacak(m,w*36+V((0,0,47)),w*76+V((0,0,0)),[r(B,B*.35,z0+1),r(B*.35,B,z0+1)],2.0,SIYAH,9.)
    P=[V((-B,-B,z1+1.3)),V((B,-B,z1+1.3)),V((B,B,z1+1.3)),V((-B,B,z1+1.3))];yuz(m,P,[px(UST,0,0),px(UST,0,1),px(UST,1,1),px(UST,1,0)],(0,0,0))
    yuz(m,[V((p.x,p.y,z0)) for p in P],[((KARA+.5)/8,30/1024)]*4,(0,0,99));m.sil((0,0,z0),(0,0,z0-5),15,13,SIYAH,28);m.sil((0,0,z0-5),(0,0,z0-9),4,7,GUMUS,20)
    m.kutu(B,B+7,-24,-10,28,41,.8,dict(rk=SIYAH),2)
    m.sil((-14,15,z1),(-14,15,z1+3),4.5,None,SIYAH,14);m.kutu(-16.5,-11.5,12.5,17.5,z1+3,z1+17,.8,dict(rk=GUMUS),1)     # çanak anten
    b=bmesh.new();n=28;H=[]
    for j in range(6): t=j/5;H.append([b.verts.new((14*t*math.cos(q*2*math.pi/n),14*t*math.sin(q*2*math.pi/n),4.2*t*t)) for q in range(n)] if j else [b.verts.new((0,0,0))])
    for j in range(5):
        for q in range(n): b.faces.new((H[0][0],H[1][q],H[1][(q+1)%n]) if j==0 else (H[j][q],H[j+1][q],H[j+1][(q+1)%n],H[j][(q+1)%n])).smooth=True
    b2=b.copy();bmesh.ops.reverse_faces(b2,faces=b2.faces[:])
    for x in(b,b2): x.transform(Matrix.Translation((-13,15,z1+22))@Matrix.Rotation(math.radians(52),4,'Y')@Matrix.Rotation(0,4,'Z'));x.normal_update();m.ekle(x,m.renk(GUMUS))
    d=Matrix.Rotation(math.radians(52),4,'Y')@V((0,0,1));o=V((-13,15,z1+22));m.sil(o,o+d*9,.5,.4,SIYAH,6);m.sil(o+d*8.5,o+d*11,1.3,1.0,GUMUS,10)
    m.sil((16,0,z0),(16,0,z0-3),8,7.4,SIYAH,24);k=M();KB=(16,0,z0-11)
    for s in(-1,1): m.kutu(12.5,19.5,s*8.6-1,s*8.6+1,z0-13,z0-2,.6,dict(rk=SIYAH),1)
    b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=28,v_segments=16,radius=7.6);b.normal_update();[setattr(f,'smooth',True) for f in b.faces]                      # kamera küresi: +X yüzü resim
    k.ekle(b,lambda p,n:px(TOP,.12+.80*(p.y/7.6*.5+.5),p.z/7.6*.5+.5) if p.x>1.2 else m.renk(SIYAH)(p,n));return m,k,KB,[]
def mars():
    m=M();G=lambda x,y,z:V((x,y,z));KS=(BEYAZ+.4)/8
    # gövde: orta kasa, burun ve kuyruk konisi; ayak açıklığı 100, yükseklik 98
    S=[(-34,9,37,56),(-15,13,31,58),(15,13,31,58),(33,10,37,52)]
    for (xa,ya,za,zb),(xc,yc,zc,zd) in zip(S,S[1:]):
        for s in(-1,1): R=LEVHA if xa==-15 else BURUN;yuz(m,[G(xa,s*ya,za),G(xc,s*yc,zc),G(xc,s*yc,zd),G(xa,s*ya,zb)],[px(R,.02,.02),px(R,.98,.02),px(R,.98,.98),px(R,.02,.98)] if xa==-15 else [px(BURUN,.03,.35),px(BURUN,.97,.35),px(BURUN,.97,.97),px(BURUN,.03,.97)],(0,0,45))
        yuz(m,[G(xa,-ya,zb),G(xc,-yc,zd),G(xc,yc,zd),G(xa,ya,zb)],[px(BURUN,0,0),px(BURUN,0,1),px(BURUN,1,1),px(BURUN,1,0)] if xa!=-15 else [(KS+.05,.03)]*4,(0,0,0));yuz(m,[G(xa,-ya,za),G(xc,-yc,zc),G(xc,yc,zc),G(xa,ya,za)],[((SIYAH+.5)/8,.03)]*4,(0,0,99))
    for i,s in((0,-1),(3,1)): x,y,a,b_=S[i];yuz(m,[G(x,-y,a),G(x,y,a),G(x,y,b_),G(x,-y,b_)],[px(BURUN,.05,.4),px(BURUN,.95,.4),px(BURUN,.95,.95),px(BURUN,.05,.95)],(0,0,45))
    for x in(-15,15):
        for s in(-1,1): kiris(m,(x,s*13.4,30),(x,s*13.4,59),2.2,2.2,GUMUS)
        for z in(30.5,58.6): kiris(m,(x,-13.4,z),(x,13.4,z),2.2,2.2,GUMUS)
    for s in(-1,1):
        for z in(30.5,58.6): kiris(m,(-15,s*13.4,z),(15,s*13.4,z),2.2,2.2,GUMUS)
        for x in(-15,15):
            e=1 if x>0 else -1;u=V((x+e*1.5,s*14.5,57));a=V((e*44,s*42,1));m.sil(u,a,1.35,1.05,SIYAH,12)
            for t in(0,.30,.62,.96): p=u.lerp(a,t);d=(a-u).normalized();m.sil(p-d*1.3,p+d*1.3,1.8,None,GUMUS,12)
            m.sil((x,s*13.6,38),u.lerp(a,.62),.3,None,GUMUS,6);q=bmesh.new();bmesh.ops.create_cube(q,size=1);q.transform(Matrix.Translation(a+V((e*1.5,s*1.4,-.4)))@Matrix.Rotation(math.atan2(s*42,e*44),4,'Z')@Matrix.Diagonal((10,4.6,1.2,1)));bmesh.ops.bevel(q,geom=q.edges[:],offset=.45,segments=1,affect='EDGES');q.normal_update();m.ekle(q,m.renk(GUMUS))
    m.sil((0,0,58),(0,0,62),10,8.5,SIYAH,24)
    for z,r,rk in((62,4.6,SIYAH),(66,3.2,GUMUS),(70,4.2,SIYAH),(79,3.0,GUMUS),(83,4.4,SIYAH),(88,3.4,GUMUS),(96,3.0,SIYAH)): m.sil((0,0,z),(0,0,z+3.4),r,r*.94,rk,18)
    m.sil((0,0,58),(0,0,104),1.9,None,SIYAH,14)
    for q in range(4): a=q*math.pi/2+.6;m.yol([(9*math.cos(a),9*math.sin(a),59),(7*math.cos(a),7*math.sin(a),64),(3.4*math.cos(a),3.4*math.sin(a),68)],.35,BAKIR,6)
    W,H=20.,46.;zp=104.;P=[G(-W,-H,zp),G(W,-H,zp),G(W,H,zp),G(-W,H,zp)];Q=[px(PANEL,0,0),px(PANEL,0,1),px(PANEL,1,1),px(PANEL,1,0)];yuz(m,P,Q,(0,0,0));yuz(m,[p-V((0,0,1)) for p in P],[((GUMUS+.5)/8,.03)]*4,(0,0,200))
    for a,b_ in zip(P,P[1:]+P[:1]): kiris(m,a-V((0,0,.5)),b_-V((0,0,.5)),1.2,1.3,BAKIR)
    m.sil((0,0,zp),(0,0,zp+.8),3.6,3,GUMUS,16);m.sil((0,0,zp),(0,0,zp+13),.25,.12,GUMUS,6)
    KB=(31,0,30)
    for s in(-1,1): m.kutu(28,34,s*7.2-.7,s*7.2+.7,27,39,.5,dict(rk=GUMUS),1)
    m.kutu(27.5,34.5,-7.6,7.6,37.5,39.5,.5,dict(rk=SIYAH),1);kam=M();kam.kutu(-5,6,-6,6,-6,6,1.2,dict(rk=SIYAH),2);yuz(kam,[G(6.06,-5.4,-5.4),G(6.06,5.4,-5.4),G(6.06,5.4,5.4),G(6.06,-5.4,5.4)],[px(GOZ,.05,.03),px(GOZ,.97,.03),px(GOZ,.97,.97),px(GOZ,.05,.97)],(0,0,0))
    L=[]
    for ad,yon in(('Ust',1),('Alt',-1)):                 # 180 cm çaplı, burulan iki kanat; UV resimdeki karbon dokudan
        p=M();p.sil((0,0,-2),(0,0,2),3.6,None,SIYAH,18)
        for s in(-1,1):
            p.sil((0,s*3,0),(0,s*13,0),1.8,1.5,SIYAH,12);p.sil((0,s*9,0),(0,s*10.2,0),2.4,None,GUMUS,12);n=16;U=[]
            for i in range(n+1):
                t=i/n;y=s*(13+77*t);c=(3.2+9.6*min(1,t/.22)**.8*(1-.62*max(0,(t-.22)/.78)))*(1 if t<.96 else .72);tw=math.radians(26-19*t)*s*yon;U.append([V((c*(q-.35)*math.cos(tw),y,c*(q-.35)*math.sin(tw)+(.45*(1-t*.6) if k else -.2)*(1 if 0<q<1 else 0))) for k in(1,0) for q in(0,.35,1)])
            for i in range(n):
                for k in(0,3):
                    for j in(0,1): q=[(.0,.35,1)[j],(.0,.35,1)[j+1]];yuz(p,[U[i][k+j],U[i+1][k+j],U[i+1][k+j+1],U[i][k+j+1]],[px(KANAT,i/n,q[0]),px(KANAT,(i+1)/n,q[0]),px(KANAT,(i+1)/n,q[1]),px(KANAT,i/n,q[1])],sum(U[i],V())/6+V((0,0,-60 if k==0 else 60)),True)
            yuz(p,[U[n][0],U[n][1],U[n][2],U[n][4]],[((GUMUS+.5)/8,.03)]*4,(0,0,0))
        L.append((ad,p,(0,0,91 if ad=='Ust' else 74)))
    return m,kam,KB,L
sc=bpy.context.scene;PV={}
for ad,f in(('Ay',ay),('Mars',mars)):
    m,k,KB,L=f();PV[ad]=dict(Kamera=KB,**{a:p for a,_,p in L});T=[(ad,m,(0,0,0)),(ad+'_Kamera',k,KB)]+[(ad+'_'+a,p,o) for a,p,o in L]
    for a,x,o in T:
        ob=x.yaz(a);ob.name=ob.data.name='SM_DR_'+a;ob.data.materials[0]=bpy.data.materials.get('M_DR_Govde') or bpy.data.materials.new('M_DR_Govde');bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
        bpy.ops.export_scene.fbx(filepath=D+'Modeller/SM_DR_%s.fbx'%a,use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False);ob.location=(o[0]+(0 if ad=='Ay' else 260),-o[1],o[2])
print(PV)
if _arg:
    a=bpy.data.materials['M_DR_Govde'];a.use_nodes=True;N=a.node_tree;bs=N.nodes['Principled BSDF'];t=N.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(D+'Doku/T_DR_Govde.png');t.image.alpha_mode='CHANNEL_PACKED';N.links.new(t.outputs[0],bs.inputs[0]);bs.inputs['Roughness'].default_value=.5;bs.inputs['Metallic'].default_value=.25
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.11,.13,1);l=bpy.data.lights.new('s','SUN');l.energy=4;l.angle=.02;q=bpy.data.objects.new('s',l);q.rotation_euler=(.7,.35,.6);sc.collection.objects.link(q);l=bpy.data.lights.new('a','AREA');l.energy=300000;l.size=200;q=bpy.data.objects.new('a',l);q.location=(400,-300,200);q.rotation_euler=(1.2,0,.9);sc.collection.objects.link(q)
    bpy.ops.mesh.primitive_plane_add(size=3000);sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.render.resolution_x=1500;sc.render.resolution_y=640;sc.view_settings.view_transform='AgX';sc.render.image_settings.file_format='JPEG'
    cd=bpy.data.cameras.new('c');cm=bpy.data.objects.new('c',cd);e,t_=V((330,-330,150)),V((135,0,46));cm.location=e;cm.rotation_euler=(t_-e).to_track_quat('-Z','Y').to_euler();cd.lens=34;cd.clip_end=9999;sc.collection.objects.link(cm);sc.camera=cm;sc.render.filepath=_arg;bpy.ops.render.render(write_still=True)
