# YAŞAYAN GÖK: eğitim jeti, dört motorlu yolcu uçağı, kurtarma helikopteri ve rotorları, kapsül ve üç halka paraşütü, uzak roket ve alevi, pelikan, yolcu uçağının izi, duman öbeği -> Paket/Gok2/SM_GK_*.fbx.  python3 Tools/a9_gk_gok.py
# Hepsi kurgusal, armasız. Ölçüler gerçek (metre): jet 14,1 m, yolcu uçağı 46,6 m, helikopter 16,7 m ve rotoru 18,9 m, kapsül 3,9 m, paraşüt 25,5 m, roket 33 m. +X ileri. uv.x renk sırası (palet, malzemede), uv.y kendi ışığı.
import bpy,math,os,numpy as np
K='/home/claude/aether9/Kaynak_Varliklar/Paket/Gok2/';os.makedirs(K,exist_ok=True);V=[];F=[];U=[]
PAL=dict(beyaz=0,koyu=1,turuncu=2,zeytin=3,gumus=4,cam=5,kirmizi=6,kahve=7,bej=8,sari=9)
def q(P,c,e=0.): b=len(V);V.extend([tuple(map(float,p)) for p in P]);F.append(tuple(range(b,b+len(P))));U.append([((PAL[c]+.5)/16,e)]*len(P))
def don(K_,c,n=12,ek=0,renk=None):                                                    # x ekseni çevresinde dönel gövde: (x, yarıçap, z kayması, en oranı)
    H=[[(x,r*w*math.cos(2*math.pi*j/n),z+r*math.sin(2*math.pi*j/n)) for j in range(n)] for x,r,z,w in K_]
    for i in range(len(H)-1):
        for j in range(n): k=(j+1)%n;q([H[i][j],H[i+1][j],H[i+1][k],H[i][k]][::-1],(renk(i,j) if renk else c))
def kanat(P,t,c,ay=True):                                                               # üstten çokgen, kalınlık t; iki yan
    for s in((1,-1) if ay else (1,)):
        A=[(x,s*y,z+t/2) for x,y,z in P];B=[(x,s*y,z-t/2) for x,y,z in P];q(A if s>0 else A[::-1],c);q(B[::-1] if s>0 else B,c)
        for i in range(len(P)): j=(i+1)%len(P);R=[A[i],B[i],B[j],A[j]];q(R if s>0 else R[::-1],c)
def dik(P,t,c):
    A=[(x,t/2,z) for x,z in P];B=[(x,-t/2,z) for x,z in P];q(A[::-1],c);q(B,c)
    for i in range(len(P)): j=(i+1)%len(P);q([A[i],A[j],B[j],B[i]],c)
def yaz(ad):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*c for c in v) for v in V],[],F);me.materials.append(bpy.data.materials.new('GK'));l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for u in U for t in u for c in t]))
    import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.3);[setattr(x,'smooth',True) for x in b.faces];[setattr(e,'smooth',e.calc_face_angle(0)<.7) for e in b.edges];b.to_mesh(me);b.free()
    o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,'üçgen',sum(len(p.vertices)-2 for p in me.polygons),o.dimensions[:]);V.clear();F.clear();U.clear()
# jet: iğne burun, tandem kokpit, kısa kanat, iki motor
don([(7.6,.03,-.05,1),(6.2,.24,-.02,1),(4.6,.46,.05,.9),(3.2,.62,.14,.85),(1.6,.70,.16,.9),(-.5,.66,.05,1.25),(-3.5,.62,0,1.35),(-5.4,.50,0,1.35),(-6.3,.38,0,1.3)],'beyaz',14);don([(4.4,.05,.55,.8),(3.5,.36,.62,.8),(2.2,.42,.72,.8),(.7,.30,.66,.8),(-.6,.04,.55,.8)],'cam',10)
for s in(-1,1): n0=len(V);don([(-6.3,.33,0,1),(-6.55,.30,0,1),(-6.4,.05,0,1)],'koyu',10);V[n0:]=[(x,y+s*.34,z) for x,y,z in V[n0:]]
kanat([(1.0,.5,-.25),(-1.2,3.85,-.25),(-2.0,3.85,-.25),(-2.2,.5,-.25)],.09,'beyaz');kanat([(-4.6,.4,-.05),(-5.7,2.1,-.05),(-6.3,2.1,-.05),(-6.4,.4,-.05)],.06,'beyaz');dik([(-3.6,.5),(-5.6,2.35),(-6.5,2.35),(-6.4,.4)],.09,'beyaz');dik([(-5.1,1.75),(-5.6,2.36),(-6.5,2.36),(-6.48,1.75)],.10,'turuncu');q([(4.3,-.3,.5),(4.3,.3,.5),(6.2,.12,.24),(6.2,-.12,.24)][::-1],'koyu');yaz('SM_GK_Jet')
# yolcu uçağı: ok kanat, dört motor
don([(23.3,.1,-.3,1),(21.6,1.05,-.1,1),(18.6,1.85,0,1),(8,1.88,0,1),(-10,1.88,0,1),(-17,1.3,.4,1),(-23.3,.25,1.0,1)],'gumus',16,renk=lambda i,j:'beyaz' if 1<=j<=6 else 'gumus')
kanat([(6.5,1.7,-.9),(-7.0,21.6,.6),(-9.2,21.6,.6),(-4.5,8,-.4),(-5.0,1.7,-.9)],.35,'gumus');kanat([(-17.5,.8,.8),(-21.7,6.3,1.0),(-23.4,6.3,1.0),(-22.0,.8,.8)],.2,'gumus');dik([(-14.5,1.6),(-20.6,9.2),(-23.2,9.2),(-21.8,1.4)],.3,'mavi' if 0 else 'kirmizi')
for y,x in((8.2,2.2),(14.,-1.8)):
    for s in(-1,1): n0=len(V);don([(2.6,.62,-1.5,1),(1.8,.72,-1.5,1),(-1.6,.60,-1.5,1),(-2.6,.38,-1.5,1)],'gumus',10);V[n0:]=[(p[0]+x,p[1]+s*y,p[2]) for p in V[n0:]]
yaz('SM_GK_Yolcu')
# kurtarma helikopteri: tekne gövde, yan kabin pencereleri, kuyruk
don([(7.4,.12,-.35,1),(6.9,.75,-.2,1),(5.8,1.08,0,1),(3.5,1.12,.05,1),(-2.5,1.12,.05,1),(-4.6,.62,.35,1),(-8.6,.26,.85,1)],'beyaz',14,renk=lambda i,j:'cam' if i in(1,) and 1<=j<=6 else 'turuncu' if i==5 else 'beyaz');don([(3.6,.10,1.45,1),(3.0,.42,1.45,1.3),(.6,.55,1.5,1.4),(-2.2,.42,1.42,1.2),(-3.2,.05,1.3,1)],'gumus',10)
for s in(-1,1): ku=None;n0=len(V);don([(1.6,.05,-.75,1),(1.1,.34,-.75,1),(-.4,.34,-.75,1),(-1.3,.05,-.75,1)],'beyaz',9);V[n0:]=[(x,y+s*1.75,z) for x,y,z in V[n0:]];[q([(x-.28,s*1.135,.15),(x+.28,s*1.135,.15),(x+.28,s*1.13,.60),(x-.28,s*1.13,.60)][::(1 if s<0 else -1)],'cam') for x in(-1.8,-.6,.6,1.8,3.0)]
kanat([(.7,1.0,-.35),(.7,1.9,-.55),(-.3,1.9,-.55),(-.3,1.0,-.35)],.12,'beyaz');dik([(-7.4,.7),(-8.9,2.9),(-9.6,2.9),(-8.9,.6)],.16,'turuncu');kanat([(-8.8,.0,2.5),(-8.8,1.7,2.5),(-9.5,1.7,2.5),(-9.5,0,2.5)],.08,'beyaz');don([(.25,.04,1.95,1),(.2,.12,2.1,1),(-.2,.12,2.1,1),(-.25,.04,1.95,1)],'koyu',8);yaz('SM_GK_Heli')
for i in range(5): a=2*math.pi*i/5;c,s=math.cos(a),math.sin(a);R=lambda x,y,z:(c*x-s*y,s*x+c*y,z);q([R(.4,-.22,0),R(9.45,-.22,.35),R(9.45,.22,.35),R(.4,.22,0)],'koyu')
yaz('SM_GK_Rotor')
for i in range(5): a=2*math.pi*i/5;c,s=math.cos(a),math.sin(a);q([(c*.1-s*-.09,0,s*.1+c*-.09),(c*1.55-s*-.09,0,s*1.55+c*-.09),(c*1.55-s*.09,0,s*1.55+c*.09),(c*.1-s*.09,0,s*.1+c*.09)],'koyu')
yaz('SM_GK_Kuyruk')
# kapsül (taban aşağıda) ve paraşütler: x ekseni yerine z ekseni
def donz(K_,c,n=16,renk=None):
    H=[[(r*math.cos(2*math.pi*j/n),r*math.sin(2*math.pi*j/n),z) for j in range(n)] for z,r in K_]
    for i in range(len(H)-1):
        for j in range(n): k=(j+1)%n;q([H[i][j],H[i][k],H[i+1][k],H[i+1][j]],(renk(i,j) if renk else c))
donz([(-1.45,.2),(-1.40,1.1),(-1.15,1.85),(-1.0,1.95),(-.8,1.92),(1.35,.62),(1.7,.55),(1.75,.02)],'kahve',18,renk=lambda i,j:'kahve' if i<3 else 'gumus')
C=[(18.*math.cos(a),18.*math.sin(a),52.) for a in(0.,2*math.pi/3,4*math.pi/3)]
for cx,cy,cz in C:
    ek=np.array((cx,cy,cz));ek/=np.linalg.norm(ek);u=np.cross(ek,(0,1,0));u/=np.linalg.norm(u);w=np.cross(ek,u);n=24;Hh=[(0.,1.0),(1.6,1.0),(4.4,.97),(7.0,.84),(8.8,.62),(9.7,.36),(9.9,.13)];H=[[tuple(np.array((cx,cy,cz))+ek*h+(u*math.cos(2*math.pi*j/n)+w*math.sin(2*math.pi*j/n))*r*11.2*(1+.035*math.cos(math.pi*j))) for j in range(n)] for h,r in Hh]
    for i in range(len(H)-1):
        for j in range(n): k=(j+1)%n;q([H[i][j],H[i][k],H[i+1][k],H[i+1][j]],'turuncu' if (j//2)%2 else 'beyaz')
    for j in range(0,n,2):
        p=np.array(H[0][j]);b=np.array((0,0,2.0));d=np.cross(p-b,(0,0,1));d/=max(np.linalg.norm(d),1e-6);d*=.045;q([b-d,p-d,p+d,b+d],'bej')
yaz('SM_GK_Kapsul')
# uzak roket ve alevi (egzoz -x yönünde)
don([(17.5,.05,0,1),(15.5,.75,0,1),(13.8,1.5,0,1),(-14.5,1.5,0,1),(-15.8,1.7,0,1),(-16.2,1.2,0,1)],'beyaz',14,renk=lambda i,j:'koyu' if (i==2 and j in(0,1,7,8)) else 'beyaz');yaz('SM_GK_Roket')
K0=[(0,1.1),(-4,2.3),(-14,3.6),(-32,3.0),(-55,1.4),(-72,.05)]
H=[[(x,r*math.cos(2*math.pi*j/12),r*math.sin(2*math.pi*j/12)) for j in range(12)] for x,r in K0]
for i in range(5):
    for j in range(12): k=(j+1)%12;b=len(V);V.extend([H[i][j],H[i+1][j],H[i+1][k],H[i][k]]);F.append((b,b+1,b+2,b+3));e=[1.,1.,.8,.5,.25,.05];U.append([((PAL['sari']+.5)/16,e[i]),((PAL['sari']+.5)/16,e[i+1]),((PAL['sari']+.5)/16,e[i+1]),((PAL['sari']+.5)/16,e[i])])
yaz('SM_GK_Alev')
# pelikan: süzülür, sırayla çırpar (kanat ucu uv.y; çırpma malzemede). 1,3 m gövde, 2,1 m kanat
def qv(P,c,e): b=len(V);V.extend([tuple(map(float,p)) for p in P]);F.append(tuple(range(b,b+len(P))));U.append([((PAL[c]+.5)/16,x) for x in e])
don([(.42,.05,.06,1),(.30,.10,.03,1),(.05,.135,0,1),(-.25,.11,0,1),(-.52,.03,.02,1)],'kahve',8);don([(.34,.05,.05,1),(.44,.055,.12,1),(.38,.065,.20,1),(.50,.05,.19,1),(.52,.012,.17,1)],'beyaz',7);q([(.50,-.03,.18),(.86,0,.10),(.50,.03,.18)],'sari');q([(.50,-.03,.15),(.84,0,.08),(.50,.03,.15)][::-1],'bej')
q([(-.50,-.04,.02),(-.50,.04,.02),(-.68,.10,.02),(-.68,-.10,.02)],'kahve')
for s in(-1,1):
    kn=[(.08,.16,-.16,0.),(.38,.22,-.12,.30),(.68,.14,-.16,.62),(1.06,-.02,-.12,1.)]
    for (y0,a0,b0,e0),(y1,a1,b1,e1) in zip(kn,kn[1:]): P=[(b0,s*y0,.05),(a0,s*y0,.05),(a1,s*y1,.05),(b1,s*y1,.05)];qv(P,'kahve' if y0<.6 else 'koyu',[e0,e0,e1,e1])
yaz('SM_GK_Pelikan')
q([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)],'beyaz');U[0]=[(0,0),(1,0),(1,1),(0,1)];yaz('SM_GK_Levha')      # 1 m kare: duman öbeği ve uçak izi (yönünü oyun verir)
