# Rampada yürüyüş: güverte ayrıntıları, asansör kulesi, kafes, erişim kolunun içi ve beyaz oda. Ölçüler metre. SM_KS_Rampa saha, SM_KS_Kol kol menteşesi, SM_KS_Kabin kafes tabanı çerçevesindedir.
#   python3 Tools/a9_ks_mesh.py [onizle]
import sys,os,math,random
BURA=os.path.dirname(os.path.abspath(__file__));CIK=os.path.join(BURA,'..','Kaynak_Varliklar','EarthSide','Yuruyus');os.makedirs(CIK,exist_ok=True)
ON='onizle' in sys.argv;PIS='pisir' in sys.argv;sys.argv=['x',CIK,'-']
import bpy,bmesh
exec(open(os.path.join(BURA,'a9_er_mesh_uret.py'),encoding='utf-8').read().split('# ---- Komuta modulu')[0])
from mathutils import Matrix
random.seed(12);C,S=math.cos,math.sin;PARCA={}
class P:                                                            # tek örgü biriktirici: küçük parçalar için hızlı
    def __init__(s): s.v=[];s.f=[];s.u=[];s.m=[];s.k=[];s.M=Matrix()
    def mat(s,n):
        if n not in s.k: s.k.append(n)
        return s.k.index(n)
    def yuz(s,L,n,uv=None):
        a=len(s.v);s.v+=[tuple(s.M@Vector(q)) for q in L];s.f.append(tuple(range(a,a+len(L))));s.u.append(uv or [(0,0),(1,0),(1,1),(0,1)][:len(L)]);s.m.append(s.mat(n))
    def kutu(s,c,b,n,rz=0.,ry=0.,rx=0.):
        R=Matrix.Translation(c)@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(ry,4,'Y')@Matrix.Rotation(rx,4,'X');h=[q/2 for q in b];k=lambda x,y,z:tuple(R@Vector((x*h[0],y*h[1],z*h[2])))
        for a in(((-1,-1,-1),(-1,1,-1),(1,1,-1),(1,-1,-1)),((-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)),((-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)),((1,1,-1),(-1,1,-1),(-1,1,1),(1,1,1)),((-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1)),((1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1))): s.yuz([k(*q) for q in a],n)
    def boru(s,a,b,r,n,k=8,r2=None):
        a,b=Vector(a),Vector(b);d=(b-a).normalized();x=d.orthogonal().normalized();y=d.cross(x);r2=r if r2 is None else r2;q=[(x*C(2*pi*i/k)+y*S(2*pi*i/k)) for i in range(k)]
        for i in range(k): j=(i+1)%k;s.yuz([a+q[i]*r,a+q[j]*r,b+q[j]*r2,b+q[i]*r2],n)
    def hat(s,L,r,n,k=8):
        for a,b in zip(L,L[1:]): s.boru(a,b,r,n,k)
        for q in L[1:-1]: s.top(q,r*1.18,n)
    def top(s,c,r,n,k=8,h=5):
        for j in range(h):
            for i in range(k):
                q=lambda i,j:(c[0]+r*S(pi*j/h)*C(2*pi*i/k),c[1]+r*S(pi*j/h)*S(2*pi*i/k),c[2]+r*C(pi*j/h));s.yuz([q(i,j+1),q(i+1,j+1),q(i+1,j),q(i,j)],n)
    def halka(s,c,R,r,n,a=20,b=6,ax='z'):
        for i in range(a):
            for j in range(b):
                def q(i,j):
                    A,B=2*pi*i/a,2*pi*j/b;x,y,z=(R+r*C(B))*C(A),(R+r*C(B))*S(A),r*S(B);return (c[0]+x,c[1]+y,c[2]+z) if ax=='z' else (c[0]+x,c[1]+z,c[2]+y)
                s.yuz([q(i,j),q(i+1,j),q(i+1,j+1),q(i,j+1)],n)
    def kart(s,c,sag,yuk,w,h,n,uv):                                  # resimli düz levha: uv=(x0,y0,x1,y1) resim pikseli/2048, y aşağı
        c,a,b=Vector(c),Vector(sag).normalized()*w/2,Vector(yuk).normalized()*h/2;x0,y0,x1,y1=uv
        s.yuz([c-a-b,c+a-b,c+a+b,c-a+b],n,[(x0,1-y1),(x1,1-y1),(x1,1-y0),(x0,1-y0)])
    def yaz(s,ad):
        me=bpy.data.meshes.new(ad);me.from_pydata(s.v,[],s.f)
        for m in s.k: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        l=me.uv_layers.new(name='UV0');k=0
        for i,p in enumerate(me.polygons):
            p.material_index=s.m[i]
            for j in range(len(p.vertices)): l.data[k].uv=s.u[i][j];k+=1
        if ad!='SM_KS_Kol':                                                    # yuvarlak borular yumuşak gölgelenir (Kol pişmiş ışık taşır, dokunulmaz)
            b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0004);b.to_mesh(me);b.free();[setattr(q,'use_smooth',True) for q in me.polygons];me.set_sharp_from_angle(angle=.62)
        o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);PARCA[ad]=o
        for q in bpy.context.selected_objects: q.select_set(False)
        o.select_set(True);bpy.context.view_layer.objects.active=o
        if not ON: bpy.ops.export_scene.fbx(filepath=CIK+'/'+ad+'.fbx',use_selection=True,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False)
        print(ad,'ucgen',sum(len(p.vertices)-2 for p in me.polygons),[round(q,1) for q in o.dimensions],s.k)
        return o
ET={k:((a-800)/800,b/800,(c-800)/800,d/800) for k,(a,b,c,d) in dict(volt=(840,106,1058,254),oksijen=(1091,90,1309,270),basinc=(1342,106,1560,254),basma=(840,328,1058,485),kanca=(1095,300,1305,505),toprak=(1342,323,1560,485),uzak=(840,590,1058,701),yanici=(1091,582,1309,710),boyama=(1342,595,1560,696)).items()}
IZ={k:(a/800,b/800,c/800,d/800) for k,(a,b,c,d) in dict(pas=(38,38,246,212),is_=(280,20,520,215),su=(550,36,766,206),civata=(550,225,765,405),ayak=(35,415,235,595),yag=(285,425,510,590),cizik=(45,612,250,775),tuz=(300,612,495,778)).items()}
def etiket(p,k,c,normal,w,yuk=(0,0,1),arka=True):
    x0,y0,x1,y1=ET[k];n=Vector(normal).normalized();u=Vector(yuk);sag=u.cross(n);h=w*(y1-y0)/(x1-x0);p.kart(Vector(c)+n*.012,sag,u,w,h,'ED_Etiket',ET[k])
    if arka: R=Matrix((tuple(sag.normalized()),tuple(u.normalized()),tuple(n))).transposed().to_euler();p.kutu(Vector(c),(w*.985,h*.98,.016),'ED_Gri',R.z,R.y,R.x)
def iz(p,k,c,normal,w,yuk=(0,0,1),do=1.): n=Vector(normal).normalized();u=Vector(yuk);x0,y0,x1,y1=IZ[k];p.kart(Vector(c)+n*.006,u.cross(n),u,w,w*(y1-y0)/(x1-x0)*do,'ED_Iz',IZ[k])
def lamba(p,c,yon=(0,0,-1),r=.075):                                 # tel kafesli ampul
    c=Vector(c);d=Vector(yon).normalized();p.boru(c-d*.10,c,.055,'ED_Gri');p.top(c+d*.09,r,'ED_Lamba');x=d.orthogonal().normalized();y=d.cross(x)
    for i in range(6):
        e=x*C(i*pi/3)+y*S(i*pi/3);p.boru(c+e*.075,c+e*.105+d*.12,.004,'ED_Gri',4);p.boru(c+e*.105+d*.12,c+d*.235,.004,'ED_Gri',4)
def korkuluk(p,a,b,z,h=1.07,n='ED_KuleKorkuluk'):
    a,b=Vector((*a,z)),Vector((*b,z));L=(b-a).length;k=max(1,round(L/1.6))
    for i in range(k+1): q=a.lerp(b,i/k);p.boru(q,q+Vector((0,0,h)),.024,n,6)
    for f in(.52,1.): p.boru(a+Vector((0,0,h*f)),b+Vector((0,0,h*f)),.024,n,6)
    c=(a+b)/2;p.kutu((c.x,c.y,z+.07),(L,.012,.14),n,math.atan2(b.y-a.y,b.x-a.x))
Z=28.5;KX,KY=13.5,-12.2;UST=124.5
# ================================================= güverte + asansör kulesi + üst sahanlık
p=P()
# yürüme yolu: ızgara döşeme, yanlarında korkuluk
p.kutu((-.5,-19.6,Z+.06),(20.,2.3,.05),'ED_Izgara');p.kutu((9.9,-15.9,Z+.06),(2.3,9.7,.05),'ED_Izgara');p.kutu((11.75,-12.2,Z+.06),(1.4,2.3,.05),'ED_Izgara')
for y in(-20.78,-18.42): p.kutu((-.5 if y<-19 else -.9,y,Z+.06),(20. if y<-19 else 19.2,.05,.12),'ED_Kule')
for x in(8.72,11.08): p.kutu((x,-15.9 if x<9 else -16.9,Z+.06),(.05,5.1+4.6 if x<9 else 7.2,.12),'ED_Kule')
korkuluk(p,(-10.4,-20.85),(11.1,-20.85),Z+.05);korkuluk(p,(11.15,-20.85),(11.15,-13.5),Z+.05);korkuluk(p,(-8.6,-18.35),(-3.2,-18.35),Z+.05);korkuluk(p,(3.4,-18.35),(8.6,-18.35),Z+.05);korkuluk(p,(8.65,-18.35),(8.65,-11.),Z+.05)
# çalışma lambaları: sehpalı projektör ve direk lambaları
for x,y in((-9.6,-18.3),(-.2,-21.),(8.2,-18.),(11.4,-14.)):
    p.boru((x,y,Z),(x,y,Z+2.9),.038,'ED_Gri');p.kutu((x,y,Z+.03),(.42,.42,.06),'ED_Koyu');p.boru((x,y,Z+2.9),(x,y+.38,Z+3.02),.026,'ED_Gri',6);lamba(p,(x,y+.38,Z+2.94));p.kutu((x,y-.05,Z+1.35),(.16,.10,.26),'ED_Gri')
# soğuk hatlar: kırağılı iki ana boru, askıları, vanaları; altında buz ve su izi
for i,(y,r) in enumerate(((-16.9,.21),(-16.2,.14))):
    p.hat([(-13.5,y,Z+.62),(-2.8+i*.6,y,Z+.62),(-2.8+i*.6,-10.4-i*.4,Z+.62),(-2.8+i*.6,-10.4-i*.4,Z+3.0),(-2.3+i*.5,-8.2,Z+4.2)],r,'ED_BuzBoru',14)
    for x in(-12.6,-9.8,-7.,-4.4): p.kutu((x,y,Z+.24),(.14,r*2.4,.48),'ED_Kule');p.halka((x+.05,y,Z+.62),r+.012,.018,'ED_Gri',14,5,'x') if False else p.kutu((x,y,Z+.62+r+.01),(.09,r*1.4,.02),'ED_Gri')
    for x in(-11.2,-5.6):
        p.boru((x-.09,y,Z+.62),(x+.09,y,Z+.62),r+.07,'ED_Gri',14);p.boru((x,y,Z+.62),(x,y,Z+1.35),.035,'ED_Gri');p.halka((x,y,Z+1.35),.20,.017,'ED_Kirmizi',22,6)
        for k in range(3): p.boru((x,y,Z+1.35),(x+.2*C(k*2.094),y+.2*S(k*2.094),Z+1.35),.010,'ED_Kirmizi',5)
etiket(p,'oksijen',(-8.4,-17.30,Z+1.02),(0,-1,0),.62);p.boru((-8.62,-17.28,Z),(-8.62,-17.28,Z+1.2),.018,'ED_Gri',6);p.boru((-8.18,-17.28,Z),(-8.18,-17.28,Z+1.2),.018,'ED_Gri',6)
etiket(p,'basinc',(-3.62,-17.25,Z+1.05),(0,-1,0),.50);p.boru((-3.62,-17.23,Z),(-3.62,-17.23,Z+.95),.02,'ED_Gri',6)
iz(p,'su',(-6.4,-17.45,Z+.002),(0,0,1),1.8,(0,1,0));iz(p,'su',(-10.4,-17.5,Z+.002),(0,0,1),1.5,(.3,1,0));iz(p,'yag',(4.6,-17.2,Z+.004),(0,0,1),1.3,(.2,1,0));iz(p,'yag',(-1.,-15.,Z+.004),(0,0,1),1.7,(1,.3,0))
# zemine basılmış izler, kablo kanalı, hortumlar, variller, takım dolabı
for i,(x,y,a) in enumerate(((-8.2,-17.9,.2),(1.4,-17.6,1.2),(7.6,-14.,1.6),(12.1,-14.1,.1),(2.8,-15.6,2.2))): iz(p,'ayak',(x,y,Z+.008),(0,0,1),.42,(S(a),C(a),0))
for x,y,w in((-4.,-14.2,2.6),(5.6,-13.2,3.4),(-10.6,-13.,3.)): iz(p,'is_',(x,y,Z+.003),(0,0,1),w,(0,1,0))
p.kutu((-.5,-21.35,Z+.16),(20.6,.42,.05),'ED_Gri')
for i in range(5): p.hat([(-10.7,-21.5+i*.075,Z+.21),(-4,-21.5+i*.075+.02*S(i),Z+.21),(3,-21.5+i*.075,Z+.21),(9.8,-21.5+i*.075,Z+.21)],.024,('ED_Koyu','ED_Koyu','ED_Turuncu','ED_Koyu','ED_Gri')[i],6)
for x,y,n in((4.4,-16.9,'ED_Gri'),(5.1,-16.6,'ED_Turuncu'),(4.7,-16.1,'ED_Gri')):
    p.boru((x,y,Z),(x,y,Z+.88),.29,n,18);p.kart((x,y,Z+.881),(1,0,0),(0,1,0),.02,.02,n,(0,0,1,1))
    for h in(.02,.31,.58,.87): p.halka((x,y,Z+h),.292,.012,n,18,5)
    q=[(x+.285*C(2*pi*i/18),y+.285*S(2*pi*i/18),Z+.868) for i in range(18)];p.yuz(q,n,[(0,0)]*18)
etiket(p,'yanici',(4.4,-17.2,Z+.52),(0,-1,0),.34,arka=False)
for k in range(4): p.halka((6.6,-16.7,Z+.05+k*.085),.42-.02*(k%2),.043,'ED_Koyu',26,7)
p.kutu((1.5,-21.9,Z+.62),(1.7,.6,1.24),'ED_Gri');p.kutu((1.5,-21.58,Z+.66),(1.6,.03,1.06),'ED_Krem');[p.kutu((1.5+s*.40,-21.555,Z+.66),(.74,.02,.98),'ED_Gri') for s in(-1,1)];etiket(p,'volt',(1.12,-21.54,Z+.86),(0,1,0),.36,arka=False);etiket(p,'toprak',(1.9,-21.54,Z+.86),(0,1,0),.36,arka=False)
p.kutu((1.5,-21.55,Z+1.62),(1.9,.05,.70),'ED_Koyu')                      # ilan tahtası
# tutucu ayaklar: roketi bırakana dek tutan dört kol
for a in(pi/4,3*pi/4,5*pi/4,7*pi/4):
    e=Vector((C(a),S(a),0));o=Vector((0,0,Z));t=e.cross(Vector((0,0,1)))
    for s in(-1,1): p.kutu(o+e*7.9+t*s*.55+Vector((0,0,1.1)),(2.3,.16,2.2),'ED_Kule',a);p.boru(o+e*8.9+t*s*.55+Vector((0,0,.1)),o+e*6.9+t*s*.55+Vector((0,0,2.3)),.11,'ED_Gri',8)
    p.boru(o+e*7.6-t*.7+Vector((0,0,1.9)),o+e*7.6+t*.7+Vector((0,0,1.9)),.17,'ED_Gri',14);p.kutu(o+e*6.6+Vector((0,0,2.35)),(1.5,.7,.42),'ED_Kule',a,.25)
# asansör kulesi
for sx in(-1,1):
    for sy in(-1,1): p.kutu((KX+sx*1.28,KY+sy*1.28,(Z+UST+4)/2),(.17,.17,UST+4-Z),'ED_Kule')
h=Z+3.2;k=0
while h<UST-2.4:
    for a,b in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))): p.boru((KX+a[0]*1.28,KY+a[1]*1.28,h),(KX+b[0]*1.28,KY+b[1]*1.28,h),.05,'ED_Kule',6)
    p.boru((KX+1.28,KY-1.28,h),(KX+1.28,KY+1.28,h+3.4),.035,'ED_Kule',6)
    if k%2==0: lamba(p,(KX+1.16,KY+.5,h+.4),(-1,0,-.2))
    if k%5==1: iz(p,'pas',(KX+1.28-.088,KY-1.28,h-.4),(-1,0,0),.16,do=3.)
    if k%5==2: p.boru((KX+1.28,KY+1.28,h),(16.4,-7.6,h),.075,'ED_Kule',8)
    h+=3.4;k+=1
for x in(-.55,.55): p.boru((KX+1.12,KY+x,Z),(KX+1.12,KY+x,UST+4),.03,'ED_Gri',6)
p.boru((KX,KY,Z+.5),(KX,KY,UST+3.8),.012,'ED_Koyu',5) if False else None
p.kutu((KX,KY,UST+4.1),(3.,3.,.25),'ED_Kule');p.boru((KX-.5,KY,UST+4.55),(KX+.5,KY,UST+4.55),.34,'ED_Gri',18)
for i in range(9): etiket(p,'uzak' if i%3==0 else 'basma' if i%3==1 else 'kanca',(KX+1.15,KY-.95,Z+9+i*10.4),(-1,0,0),.42)
etiket(p,'uzak',(KX-1.37,KY-1.28,Z+1.75),(-1,0,0),.40);p.kutu((KX-1.40,KY+1.28,Z+1.3),(.10,.20,.30),'ED_Gri');p.top((KX-1.47,KY+1.28,Z+1.36),.028,'ED_Kirmizi')
# üst sahanlık: kafesten kola
p.kutu((KX,-10.15,UST-.03),(2.7,2.0,.05),'ED_Izgara');[p.kutu((KX+s*1.33,-10.15,UST-.14),(.10,2.0,.24),'ED_Kule') for s in(-1,1)];korkuluk(p,(KX-1.33,-11.05),(KX-1.33,-9.3),UST);korkuluk(p,(KX+1.33,-11.05),(KX+1.33,-9.3),UST)
p.boru((KX+1.33,-9.5,UST),(KX+1.33,-9.5,UST+2.6),.035,'ED_Gri');lamba(p,(KX+1.05,-9.5,UST+2.55));p.boru((KX+1.33,-9.5,UST+2.6),(KX+1.05,-9.5,UST+2.65),.025,'ED_Gri',6);etiket(p,'boyama',(KX+1.30,-10.3,UST+.82),(-1,0,0),.40)
p.yaz('SM_KS_Rampa')
# ================================================= kafes
q=P()
q.kutu((0,0,.03),(2.2,2.2,.06),'ED_Izgara');[q.kutu((s*1.07,0,.05),(.08,2.2,.12),'ED_Turuncu') for s in(-1,1)];[q.kutu((0,s*1.07,.05),(2.2,.08,.12),'ED_Turuncu') for s in(-1,1)]
for a in(-1,1):
    for b in(-1,1): q.kutu((a*1.06,b*1.06,1.2),(.07,.07,2.4),'ED_Turuncu')
[q.kutu((s*1.07,0,2.42),(.07,2.2,.07),'ED_Turuncu') for s in(-1,0,1)];[q.kutu((0,s*1.07,2.42),(2.2,.07,.07),'ED_Turuncu') for s in(-1,1)];q.yuz([(-1.07,-1.07,2.42),(1.07,-1.07,2.42),(1.07,1.07,2.42),(-1.07,1.07,2.42)],'ED_TelTavan')
for a,b,rz in((1.06,0,pi/2),(0,-1.06,0)):                             # arka ve yan: tel örgü; roket yönü ve kapı açık kafes
    c,s=C(rz),S(rz);q.yuz([(a-c*1.03,b-s*1.03,.1),(a+c*1.03,b+s*1.03,.1),(a+c*1.03,b+s*1.03,2.38),(a-c*1.03,b-s*1.03,2.38)],'ED_Tel')
for h in(.55,1.08): q.boru((-1.06,-1.06,h),(-1.06,1.06,h),.024,'ED_KuleKorkuluk',8);q.boru((-1.06,1.06,h),(1.06,1.06,h),.024,'ED_KuleKorkuluk',8)
q.kutu((.96,.55,1.28),(.12,.34,.46),'ED_Gri');q.boru((.90,.62,1.34),(.72,.62,1.42),.014,'ED_Koyu',6);q.top((.70,.62,1.43),.035,'ED_Kirmizi');q.top((.892,.46,1.42),.02,'ED_Lamba');lamba(q,(.3,-.3,2.36))
etiket(q,'uzak',(1.03,-.35,1.55),(-1,0,0),.44);iz(q,'ayak',(.1,-.1,.064),(0,0,1),.40,(1,.3,0));iz(q,'cizik',(.895,.55,1.15),(-1,0,0),.22)
q.yaz('SM_KS_Kabin')
# ================================================= kolun içi (menteşe çerçevesi): yerel s ekseni kol boyunca kapsüle
MX,MY,MZ=.245*56,-.12*56,123.8;U=Vector((-1,.2667,0)).normalized();N=Vector((-U.y,U.x,0));P0=Vector((15.-MX,-8.5-MY,UST-MZ))   # N: kapsül yönü
r=P();r.M=Matrix((( U.x,N.x,0,P0.x),(U.y,N.y,0,P0.y),(0,0,1,P0.z),(0,0,0,1)))
if r.M.determinant()<0: print('AYNA')
O=Vector((-15.,8.5,0));SH=O.dot(U);DK=O.dot(N);print('kapsul ekseni s=%.2f uzaklik=%.2f'%(SH,DK))
A,B=-.8,9.4;r.kutu(((A+B)/2,0,-.03),(B-A,1.50,.05),'ED_Izgara')
for s in(-1,1): r.kutu(((A+B)/2,s*.80,-.05),(B-A,.09,.20),'ED_Kule')
for s in(-1,1):
    for i in range(7):
        x=A+.2+i*1.62
        if s*DK<0 and .6<x<2.9: continue                              # sahanlıktan giriş
        r.boru((x,s*.80,0),(x,s*.80,2.35),.03,'ED_Kule',6)
    for h in(.55,1.07):
        if s*DK<0: r.boru((A,s*.80,h),(.55,s*.80,h),.022,'ED_KuleKorkuluk',6);r.boru((2.95,s*.80,h),(B,s*.80,h),.022,'ED_KuleKorkuluk',6)
        else: r.boru((A,s*.80,h),(B,s*.80,h),.022,'ED_KuleKorkuluk',6)
    r.boru((A,s*.80,2.35),(B,s*.80,2.35),.03,'ED_Kule',6)
for i in range(5): x=.4+i*2.1;r.boru((x,-.8,2.35),(x,.8,2.35),.025,'ED_Kule',6);lamba(r,(x,.35,2.30)) if i%2==0 else None
r.hat([(A,-.62,2.22),(4,-.62,2.20),(B,-.62,2.22)],.035,'ED_Koyu',7);r.hat([(A,-.52,2.22),(4,-.52,2.19),(B,-.52,2.22)],.02,'ED_Turuncu',6)
# beyaz oda
R0,R1,YA,YU=9.4,17.6,1.62,2.42;kap=1 if DK>0 else -1
def panel(a,b,n,k=1.0):
    r.yuz([a,b,(b[0],b[1],YU),(a[0],a[1],YU)],n)
r.kutu(((R0+R1)/2,0,-.02),(R1-R0,YA*2,.04),'ED_Doseme');r.yuz([(R0,-YA,YU),(R0,YA,YU),(R1,YA,YU),(R1,-YA,YU)],'ED_Panel')
r.yuz([(R0-.09,-YA-.09,YU+.1),(R1+.09,-YA-.09,YU+.1),(R1+.09,YA+.09,YU+.1),(R0-.09,YA+.09,YU+.1)],'ED_Beyaz');[r.kutu(((R0+R1)/2,q,YU+.06),(R1-R0+.2,.06,.14),'ED_Beyaz') for q in(-YA-.08,YA+.08)];[r.kutu((q,0,YU+.06),(.06,YA*2+.2,.14),'ED_Beyaz') for q in(R0-.08,R1+.08)];r.kutu(((R0+R1)/2,0,-.12),(R1-R0+.2,YA*2+.2,.16),'ED_Kule')
TA,TB=SH-.66,SH+.66                                                    # kapsüle açılan ağız
def duvar(a,b,z0,z1,n,ic):                                              # iki yüzlü ince duvar
    r.yuz([(a[0],a[1],z0),(b[0],b[1],z0),(b[0],b[1],z1),(a[0],a[1],z1)],n);d=Vector((b[1]-a[1],a[0]-b[0],0)).normalized()*.09;mo=Vector((a[0]+b[0],a[1]+b[1],0))/2-Vector(((R0+R1)/2,0,0));d=d if d.dot(mo)>0 else -d;r.yuz([(b[0]+d.x,b[1]+d.y,z0),(a[0]+d.x,a[1]+d.y,z0),(a[0]+d.x,a[1]+d.y,z1),(b[0]+d.x,b[1]+d.y,z1)],'ED_Beyaz')
yk=kap*YA
for a,b in(((R0,-yk),(R1,-yk)),): duvar(a,b,0,YU,'ED_Kapitone',1)
duvar((R0,yk),(TA,yk),0,YU,'ED_Kapitone',1);duvar((TB,yk),(R1,yk),0,YU,'ED_Kapitone',1);duvar((TA,yk),(TB,yk),0,.46,'ED_Panel',1);duvar((TA,yk),(TB,yk),1.78,YU,'ED_Panel',1)
duvar((R1,-YA),(R1,YA),0,YU,'ED_Panel',1);duvar((R0,-YA),(R0,-.52),0,YU,'ED_Panel',1);duvar((R0,.52),(R0,YA),0,YU,'ED_Panel',1);duvar((R0,-.52),(R0,.52),2.08,YU,'ED_Panel',1)
for i in range(6):                                                    # çıtalar
    x=R0+.02+i*(R1-R0-.04)/5
    for s in(-1,1):
        if s==kap and TA<x<TB: continue
        r.kutu((x,s*(YA-.02),YU/2),(.07,.05,YU),'ED_Aluminyum')
for s in(-1,1): r.kutu(((R0+R1)/2,s*(YA-.03),.10),(R1-R0,.05,.20),'ED_Aluminyum') if s!=kap else [r.kutu(((a+b)/2,s*(YA-.03),.10),(b-a,.05,.20),'ED_Aluminyum') for a,b in((R0,TA),(TB,R1))]
for i in range(3): x=R0+1.4+i*2.6;r.kutu((x,0,YU-.05),(1.5,.24,.08),'ED_Aluminyum');r.kutu((x,0,YU-.10),(1.4,.15,.03),'ED_LambaBeyaz')
# körük ve kapak: içeride kapsülün sıcak ışığı
D=abs(DK)-1.42;zc=1.12
for i in range(10):
    y=kap*(YA+.02+(D-YA)*i/9);rr=.62+(.03 if i%2 else 0);y2=kap*(YA+.02+(D-YA)*min(i+1,9)/9);r2=.62+(.03 if (i+1)%2 else 0)
    if i<9:
        for k in range(24):
            a,b=2*pi*k/24,2*pi*(k+1)/24;r.yuz([(SH+rr*C(a),y,zc+rr*S(a)),(SH+rr*C(b),y,zc+rr*S(b)),(SH+r2*C(b),y2,zc+r2*S(b)),(SH+r2*C(a),y2,zc+r2*S(a))],'ED_Korukk')
yh=kap*D
for k in range(48):                                                   # yuvarlak ağızlı pul: kare boşluğun köşelerini kapatır
    a,b=2*pi*k/48,2*pi*(k+1)/48;ka=lambda t:.66/max(abs(C(t)),abs(S(t)));r.yuz([(SH+.615*C(a),yk,zc+.615*S(a)),(SH+.615*C(b),yk,zc+.615*S(b)),(SH+ka(b)*C(b),yk,zc+ka(b)*S(b)),(SH+ka(a)*C(a),yk,zc+ka(a)*S(a))],'ED_Aluminyum')
for k in range(24):
    a,b=2*pi*k/24,2*pi*(k+1)/24;r.yuz([(SH+.66*C(a),yh,zc+.66*S(a)),(SH+.66*C(b),yh,zc+.66*S(b)),(SH+.42*C(b),yh,zc+.42*S(b)),(SH+.42*C(a),yh,zc+.42*S(a))],'ED_Aluminyum');r.yuz([(SH+.42*C(a),yh,zc+.42*S(a)),(SH+.42*C(b),yh,zc+.42*S(b)),(SH+.42*C(b),yh+kap*.18,zc+.42*S(b)),(SH+.42*C(a),yh+kap*.18,zc+.42*S(a))],'ED_Aluminyum')
r.yuz([(SH+.42*C(2*pi*k/24),yh+kap*.18,zc+.42*S(2*pi*k/24)) for k in range(24)],'ED_Kabin',[(.5+.5*C(2*pi*k/24),.5+.5*S(2*pi*k/24)) for k in range(24)])
for k in range(12): a=2*pi*k/12+.13;r.boru((SH+.54*C(a),yh-kap*.02,zc+.54*S(a)),(SH+.54*C(a),yh,zc+.54*S(a)),.028,'ED_Gri',6)
# açık duran kapak, basamak, ayakkabı temizleme kutusu, raf, kask, tahta, sandalye
r.boru((SH-1.15,yk-kap*.14,zc),(SH-1.15,yk-kap*.04,zc),.47,'ED_Aluminyum',28);r.yuz([(SH-1.15+.46*C(2*pi*k/28),yk-kap*.142,zc+.46*S(2*pi*k/28)) for k in range(28)],'ED_Beyaz',[(0,0)]*28);r.halka((SH-1.15,yk-kap*.17,zc),.17,.016,'ED_Gri',20,6,'x');[r.boru((SH-1.15,yk-kap*.17,zc),(SH-1.15+.17*C(k*2.09),yk-kap*.17,zc+.17*S(k*2.09)),.011,'ED_Gri',5) for k in range(3)]
r.kutu((SH,yk-kap*.42,.16),(1.0,.55,.32),'ED_Doseme');etiket(r,'basma',(SH-1.15,yk-kap*.148,zc+.30),(0,-kap,0),.26,arka=False)
r.kutu((R0+.9,-yk+kap*.32,.44),(1.3,.46,.05),'ED_Aluminyum');[r.kutu((R0+.9+s*.6,-yk+kap*.32,.22),(.05,.42,.42),'ED_Aluminyum') for s in(-1,1)]
r.kutu((R0+4.6,-yk+kap*.24,.95),(2.3,.40,.05),'ED_Aluminyum');r.kutu((R0+4.6,-yk+kap*.24,1.55),(2.3,.34,.04),'ED_Aluminyum')
for i,(w,h,n) in enumerate(((.34,.24,'ED_Gri'),(.26,.30,'ED_Beyaz'),(.40,.18,'ED_Krem'),(.22,.22,'ED_Turuncu'),(.30,.26,'ED_Gri'))): r.kutu((R0+3.7+i*.45,-yk+kap*.24,.975+h/2),(w,.28,h),n)
for i in range(3):
    x=R0+3.95+i*.62;r.top((x,-yk+kap*.24,1.73),.155,'ED_Beyaz',18,10);r.halka((x,-yk+kap*.24,1.60),.12,.018,'ED_Kirmizi' if i==0 else 'ED_Gri',20,6)
r.hat([(R1-.4,-yk+kap*.12,2.2),(R1-.4,-yk+kap*.12,.5),(R1-.9,-yk+kap*.14,.3),(R1-1.6,-yk+kap*.12,.45)],.03,'ED_Koyu',7)
etiket(r,'volt',(R1-1.2,-yk+kap*.045,1.6),(0,kap,0),.34);etiket(r,'toprak',(R0-.05,.98,1.5),(-1,0,0),.40);iz(r,'ayak',(R0+1.6,.1,.022),(0,0,1),.38,(1,.1,0));iz(r,'ayak',(R0+2.6,-.15,.022),(0,0,1),.38,(1,-.2,0))
for x,w,k in((R0+.9,.42,'pas'),(R0+2.55,.30,'su'),(R0+4.3,.36,'pas'),(R1-.55,.34,'pas')): iz(r,k,(x,yk-kap*.004,YU-.14-w*.42),(0,-kap,0),w,do=1.3)
for x,w,k in((R0+1.7,.5,'su'),(R0+3.0,.34,'pas'),(R0+6.4,.40,'pas')): iz(r,k,(x,-yk+kap*.004,YU-.16-w*.42),(0,kap,0),w,do=1.3)
for x,y,w,a in((R0+.7,.2,1.5,.3),(R0+3.4,-.35,1.8,2.1),(SH-.3,.45*kap,1.6,1.1)): iz(r,'is_',(x,y,.024),(0,0,1),w,(C(a),S(a),0))
iz(r,'yag',(R0+5.2,-.7*kap,.026),(0,0,1),.8,(1,.4,0));iz(r,'is_',(SH,yk-kap*.004,.62),(0,-kap,0),1.1)
for i in range(5): iz(r,'ayak',(R0+.8+i*1.35,(.12 if i%2 else -.10)*kap,.028),(0,0,1),.36,(1,.12*(-1)**i,0))
for x in(R0+.25,R1-.25): r.boru((x,-yk+kap*.05,0),(x,-yk+kap*.05,YU),.022,'ED_Gri',7)
r.kutu((R0+2.4,yk-kap*.06,1.45),(.34,.05,.46),'ED_Gri');r.kart((R0+2.4,yk-kap*.088,1.45),Vector((kap*-1.,0,0)) if False else (Vector((0,0,1)).cross(Vector((0,-kap,0)))),(0,0,1),.30,.40,'ED_Krem',(0,0,1,1))
for s_ in(-1,1): iz(r,'pas',(R0-.096,s_*1.2,1.7),(-1,0,0),.5,do=2.2)
r.yaz('SM_KS_Kol')
# NASA kolunun dışı: beyaz odanın kutusu ve sahanlık tarafındaki korkuluk çıkarılır (yerlerine yukarıdakiler gelir). Asıl dosya değişmez.
eski=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=os.path.join(CIK,'..','Modeller','SM_ED_Kol.fbx'),axis_forward='X',axis_up='Z');ko=[q for q in bpy.data.objects if q not in eski][0]
bm=bmesh.new();bm.from_mesh(ko.data);bm.transform(ko.matrix_world);IM=r.M.inverted()
def kes(co,no): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=r.M@Vector(co),plane_no=(r.M.to_3x3()@Vector(no)))
kes((9.38,0,0),(1,0,0));kes((.55,0,0),(1,0,0));kes((2.95,0,0),(1,0,0))
sil_=[]
for f in bm.faces:
    q=IM@f.calc_center_median()
    if (q.x>9.38 and q.z>-.35) or (.55<q.x<2.95 and q.y*kap<-.45 and q.z>.02) or (q.x<9.38 and abs(q.y)<.62 and q.z>.03 and q.z<2.0): sil_.append(f)
print('kol: silinen yüz',len(sil_),'/',len(bm.faces));bmesh.ops.delete(bm,geom=sil_,context='FACES')
yeni_me=bpy.data.meshes.new('SM_KS_KolDis');[yeni_me.materials.append(bpy.data.materials.get(m.name.split('.')[0]) or m) for m in ko.data.materials];bm.to_mesh(yeni_me);bm.free();ko.data=yeni_me;ko.matrix_world=Matrix();ko.name='SM_KS_KolDis';PARCA['SM_KS_KolDis']=ko
for q in bpy.context.selected_objects: q.select_set(False)
ko.select_set(True);bpy.context.view_layer.objects.active=ko
if not ON: bpy.ops.export_scene.fbx(filepath=CIK+'/SM_KS_KolDis.fbx',use_selection=True,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False)
open(CIK+'/yer.txt','w').write('SH %.4f DK %.4f kap %d U %s N %s P0 %s'%(SH,DK,kap,tuple(U),tuple(N),tuple(P0)))
if PIS: exec(open(os.path.join(BURA,'a9_ks_pisir.py'),encoding='utf-8').read())
if ON: KABIN=70.;GOR=lambda W:[((KX,KY-.3,KABIN+1.7),(0,0,KABIN+22),16),(W(3,0,1.75),W(9,0,1.5),20),(W(10.2,-.3*kap,1.7),W(16.5,1.1*kap,1.2),18),(W(SH-.2,-.6*kap,1.6),W(SH,3*kap,1.1),22)];exec(open('/tmp/ks_on.py').read())
