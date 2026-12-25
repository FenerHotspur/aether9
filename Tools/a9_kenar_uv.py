# Bağlantı levhaları: oyuncunun yürüdüğü yerlerin çevresinde (asansör dibi, üst sahanlık, köprü) her çelik elemanın ucuna 12 mm'lik levha, altıgen cıvata ve pul konur.
# Kenar bilgisi: düz çelik yüzlerin her birine UV2 = yüzdeki yer (cm), UV3 = yüzün boyu (cm) yazılır. Malzeme bununla kenara uzaklığı kesin bilir:
# yuvarlatılmış kenar, kenardan soyulan boya, altından çıkan astar ve pas (a9_yz_kur.py, KENAR). Boru ve eğri yüzlerde 0'dır (kenar yok).
#   python3 Tools/a9_kenar_uv.py         Yuruyus/SM_KS_{Kule,KolDis,Kol,Rampa}.fbx yerinde; a9_kule_kapi.py'den sonra
import bpy,bmesh,math,os,sys
from mathutils import Vector
K=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','Kaynak_Varliklar','EarthSide','Yuruyus','');MZ={'ED_Kule','ED_Beyaz','ED_Gri','ED_Koyu','ED_Turuncu','ED_Krem','ED_Kirmizi','ED_Aluminyum'}|{'ED_Ic'+k for k in('Beyaz','Gri','Krem','Kirmizi','Turuncu','Sari','Celik')}
def yakin(p,ad):                                                     # ağ yerleşimi sahada 12 m yukarıdadır
    p=p+Vector((0,0,12))
    if ad=='SM_KS_KolDis': return True
    if math.hypot(p.x-13.5,p.y+11.5)<9 and(p.z<24 or 119<p.z<131): return True
    t=max(0,min(9.5,(p.x-15)*-.96623+(p.y+8.5)*.25769));return math.hypot(p.x-(15-.96623*t),p.y-(-8.5+.25769*t))<5 and 119<p.z<131
def adalar(bm):
    gor=set();A=[]
    for f in bm.faces:
        if f in gor: continue
        y=[f];gor.add(f);L=[]
        while y:
            g=y.pop();L.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in gor: gor.add(h);y.append(h)
        A.append(L)
    return A
def boru_yenile(bm,ad,ks=20):                                               # yakındaki köşeli borular 20 kenarlı, yumuşak ve uçları kapalı kurulur; kutu profillerin açık ucu kapanır
    nb=nk=0;yeni=[]
    for L in adalar(bm):
        V=list({v for f in L for v in f.verts})
        if len(V)<6 or len(V)>80: continue
        E=max((e for f in L for e in f.edges),key=lambda e:e.calc_length());x=(E.verts[1].co-E.verts[0].co)
        if x.length<.12: continue
        x.normalize();c=sum((v.co for v in V),Vector())/len(V)
        if not yakin(c,ad) and not any(yakin(v.co,ad) for v in V): continue
        yan=[f for f in L if abs(f.normal.dot(x))<.05];uc=[f for f in L if abs(f.normal.dot(x))>.95]
        if len(yan)+len(uc)!=len(L): continue
        t=[(v.co-c).dot(x) for v in V];R=[((v.co-c)-x*(v.co-c).dot(x)).length for v in V];r=sum(R)/len(R);N={tuple(round(q,2) for q in f.normal) for f in yan}
        if 6<=len(N)<=24 and max(R)-min(R)<.12*r+.004 and .012<r<.6:
            yeni.append((c+x*min(t),c+x*max(t),x,r,L[0].material_index,L));nb+=1
    for a,b,x,r,m,L in yeni:
        bmesh.ops.delete(bm,geom=L,context='FACES');u=x.orthogonal().normalized();w=x.cross(u);h=lambda p,q:[p+u*(q*math.cos(k*2*math.pi/ks))+w*(q*math.sin(k*2*math.pi/ks)) for k in range(ks)];pah=min(r*.18,.006)
        H=[[bm.verts.new(p) for p in h(q,z)] for q,z in((a,r-pah),(a+x*pah,r),(b-x*pah,r),(b,r-pah))]
        for i in range(3):
            for k in range(ks): j=(k+1)%ks;f=bm.faces.new((H[i][k],H[i][j],H[i+1][j],H[i+1][k]));f.smooth=True;f.material_index=m
        f=bm.faces.new(H[0][::-1]);f.material_index=m;f=bm.faces.new(H[3]);f.material_index=m
    s0=len(bm.faces);K_=[e for e in bm.edges if e.is_boundary and yakin((e.verts[0].co+e.verts[1].co)/2,ad)]
    if ad=='SM_KS_KolDis':                                                   # girişi açmak için yarıda kesilmiş uç çapraz havada kalıyordu: kaldırılır
        ç=[f for f in bm.faces if f.calc_center_median().y<-1.2 and 1.2<min(v.co.z for v in f.verts)<2.3 and max(v.co.z for v in f.verts)>2.9 and .25<abs(max(f.edges,key=lambda e:e.calc_length()).verts[0].co.z-max(f.edges,key=lambda e:e.calc_length()).verts[1].co.z)/max(e.calc_length() for e in f.edges)<.93]
        print('  kesik çapraz',[([round(q,1) for q in f.calc_center_median()],round(f.calc_area(),2)) for f in ç]);bmesh.ops.delete(bm,geom=ç,context='FACES');K_=[e for e in K_ if e.is_valid]
    bm.normal_update();bmesh.ops.holes_fill(bm,edges=K_,sides=0);bm.normal_update();print(ad,'boru',nb,'kapanan uç',len(bm.faces)-s0)
def bosta(bm,ad):                                                           # bir ucu hiçbir şeye değmeyen çubuklar
    from mathutils.bvhtree import BVHTree
    A=adalar(bm);kut=[]
    for L in A:
        V=[v.co for f in L for v in f.verts];kut.append((Vector([min(v[i] for v in V) for i in range(3)]),Vector([max(v[i] for v in V) for i in range(3)])))
    sil=[]
    for i,L in enumerate(A):
        E=max((e for f in L for e in f.edges),key=lambda e:e.calc_length());x=E.verts[1].co-E.verts[0].co
        if x.length<.8: continue
        x.normalize();V=list({v for f in L for v in f.verts});c=sum((v.co for v in V),Vector())/len(V);t=sorted(V,key=lambda v:(v.co-c).dot(x));T=(t[-1].co-t[0].co).dot(x)
        for uc in(t[:max(4,len(V)//2)],t[-max(4,len(V)//2):]):
            uc=[v for v in uc if abs((v.co-(uc[0].co if uc[0] is t[0] else uc[-1].co)).dot(x))<.3*T];p=sum((v.co for v in uc),Vector())/len(uc);r=max((v.co-p).length for v in uc)+.10
            if not any(j!=i and all(kut[j][0][k]-r<p[k]<kut[j][1][k]+r for k in range(3)) for j in range(len(A))): sil.append((i,p,x,T))
    return A,sil
def baglanti(bm,o,ad):
    mi=[i for i,m in enumerate(o.data.materials) if m.name.split('.')[0]=='ED_Kule'][0];mk=[i for i,m in enumerate(o.data.materials) if m.name.split('.')[0]=='ED_KuleKorkuluk'];mk=mk[0] if mk else mi;say=0;L=[]
    for f in bm.faces:
        if f.material_index!=mi or len(f.verts)!=4: continue
        P=[v.co for v in f.verts];E=[P[(i+1)%4]-P[i] for i in range(4)];i=max(range(4),key=lambda k:E[k].length);x=E[i].normalized();y=f.normal.cross(x).normalized();a=[p.dot(x) for p in P];b=[p.dot(y) for p in P];W,H=max(a)-min(a),max(b)-min(b)
        if not(.09<H<.75 and W>.9 and W>2.2*H) or f.calc_area()<.93*W*H: continue
        O=f.normal*P[0].dot(f.normal);L.append((O+x*min(a)+y*min(b),x,y,f.normal.copy(),W,H))
    def yuz(P,m): bm.faces.new([bm.verts.new(p) for p in P]).material_index=m
    for q,x,y,n,W,H in L:
        en=H*.80;boy=min(max(en*1.25,.16),.42,W*.3);kal=.012;sut=2 if en<.34 else 3;sat=2 if boy<.24 else 3;r=min(.017,en*.10)
        for uc in(0,1):
            c=q+x*((.035+boy/2) if uc==0 else W-.035-boy/2)+y*(H/2)
            if not yakin(c,ad) or say>=420: continue
            say+=1;K8=[c+x*(sx*boy/2)+y*(sy*en/2) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))];U=[k+n*kal for k in K8];yuz(U,mi)
            for k in range(4): j=(k+1)%4;yuz([K8[k],K8[j],U[j],U[k]],mi)
            for i in range(sut):
                for j in range(sat):
                    m=c+n*kal+y*(en*(i/(sut-1)-.5)*.66)+x*(boy*(j/(sat-1)-.5)*.66);don=(i*2.1+j*1.3+say)%1.05
                    hk=lambda R,h,ofs=0.,ks=6:[m+n*h+x*(R*math.cos(ofs+k*2*math.pi/ks))+y*(R*math.sin(ofs+k*2*math.pi/ks)) for k in range(ks)]
                    for R,h0,h1,ks in((r*1.45,0,.003,10),(r,.003,.003+r*.75,6)):
                        A,B=hk(R,h0,don,ks),hk(R,h1,don,ks);yuz(B,mk)
                        for k in range(ks): g=(k+1)%ks;yuz([A[k],A[g],B[g],B[k]],mk)
    bm.normal_update();print(ad,'levha',say)
for ad in sys.argv[1:] or('SM_KS_Kule','SM_KS_KolDis','SM_KS_Kol','SM_KS_Rampa'):
    if not os.path.exists(K+ad+'.fbx'): print('yok',ad);continue
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=K+ad+'.fbx');o=[q for q in bpy.context.selected_objects if q.type=='MESH'][0]
    bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world);n0=len(bm.faces);kl=[bm.loops.layers.uv[i] for i in range(len(bm.loops.layers.uv))];print(ad,'uv',[k.name for k in kl])
    ix={i for i,m in enumerate(o.data.materials) if m.name.split('.')[0] in MZ}
    duz=[f for f in bm.faces if f.material_index in ix and len(f.verts)==3]
    if duz and len(kl)<2:                                                                     # NASA modeli üçgenlidir: aynı düzlemdeki çiftler birleşir (ışık haritalı ağlara dokunulmaz)
        bmesh.ops.remove_doubles(bm,verts=list({v for f in duz for v in f.verts}),dist=.0005);duz=[f for f in bm.faces if f.material_index in ix and len(f.verts)==3]
        bmesh.ops.join_triangles(bm,faces=duz,angle_face_threshold=math.radians(.6),angle_shape_threshold=math.radians(25))
    if ad in('SM_KS_Kule','SM_KS_KolDis'):
        boru_yenile(bm,ad)
        if ad=='SM_KS_KolDis':
            for i,p,x,T in bosta(bm,ad)[1]: print('  boşta uç',i,[round(q,2) for q in p],[round(q,2) for q in x],round(T,2))
        baglanti(bm,o,ad)
    if ad not in('SM_KS_Kule','SM_KS_KolDis'): bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0002);bm.normal_update()
    while len(bm.loops.layers.uv)<2: bm.loops.layers.uv.new('UV%d'%len(bm.loops.layers.uv))
    u2=bm.loops.layers.uv.new('KenarYer');u3=bm.loops.layers.uv.new('KenarBoy');s=0;al=0
    for f in bm.faces:
        if f.material_index not in ix or len(f.verts)!=4: continue
        # komşu yüzle açı küçükse (boru dilimi) kenar değildir
        yum=0
        for e in f.edges:
            for g in e.link_faces:
                if g is not f and 2<math.degrees(f.normal.angle(g.normal,0))<50: yum+=1
        if yum>=2: f.smooth=True;continue
        P=[v.co for v in f.verts];E=[P[(i+1)%4]-P[i] for i in range(4)];i=max(range(4),key=lambda k:E[k].length);x=E[i].normalized();y=f.normal.cross(x).normalized();a=[p.dot(x) for p in P];b=[p.dot(y) for p in P];W,H=max(a)-min(a),max(b)-min(b)
        if W<.004 or H<.004: continue
        for l in f.loops: p=l.vert.co;l[u2].uv=((p.dot(x)-min(a))*100,(p.dot(y)-min(b))*100);l[u3].uv=(W*100,H*100)
        s+=1;al+=f.calc_area()
    for f in bm.faces:                                                        # eğri yüzey yumuşak, köşe keskin
        if len(f.verts) in(3,4) and sum(1 for e in f.edges for g in e.link_faces if g is not f and 1<math.degrees(f.normal.angle(g.normal,0))<50)>=2: f.smooth=True
    for e in bm.edges:
        if len(e.link_faces)==2 and math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal,0))>50: e.smooth=False
    me=bpy.data.meshes.new(ad);[me.materials.append(m) for m in o.data.materials];bm.to_mesh(me);o2=bpy.data.objects.new(ad,me);bpy.context.collection.objects.link(o2);bpy.data.objects.remove(o);o2.name=ad
    bpy.ops.object.select_all(action='DESELECT');o2.select_set(True);bpy.context.view_layer.objects.active=o2;bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False)
    print(ad,'yüz',n0,'->',len(me.polygons),'kenarlı',s,'%.0f m2'%al,[u.name for u in me.uv_layers])
