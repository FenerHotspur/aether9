# Mars kalkış aracı: ARES'in iniş kademesi üstünde iki kademe ve küçük kabin. python3 Tools/a9_kalkis_mesh.py [önizleme.jpg]
# Hacimler A9MarsAscent.h'den: oksijen 25,0 t / 1141 = 21,9 m³, metan 7,9 t / 423 = 18,7 m³; 1. kademe yakıtın %67'si. Doku: T_MU_Mhlv (sahibin resminden).
import os,sys;_cik=sys.argv[1] if len(sys.argv)>1 else ''
_a=sys.argv;_arg=_a[1] if len(_a)>1 else '';_k=open(os.path.dirname(os.path.abspath(__file__))+'/a9_mhlv_mesh.py',encoding='utf-8').read()
_ust,_r=_k.split('m=N();',1);sys.argv=[_a[0]];exec(_ust);m=N();cap=278.;KAPI=34.
exec(_r.split('# iniş kademesi')[1].split('\n',1)[1].split('# itici öbekleri')[0])
G=lambda u,v:px('GOVDE',u,v)
def panel(a,t,k=3): return G(.02+.30*tk(a*2*k),.10+.36*t)                       # boş beyaz kaplama
def hap(o,r,z0,z1,n=32):                                                       # kapsül tank
    pr=[(z0+r*(1-c_(u*pi/16)),r*s_(u*pi/16)) for u in range(9)]+[(z1-r+r*s_(u*pi/16),r*c_(u*pi/16)) for u in range(9)];pr=[(a,max(b,0)) for a,b in pr]
    donel(m,(o.x,o.y,0),(0,0,1),pr,lambda q,u:px('TANK',tk(q*2+.2),.03+.94*u),n)
def yarim(v,r): return (v*1e6-4/3*pi*r**3)/(pi*r*r)                              # silindir boyu, cm
E=lambda a:V((c_(a),s_(a),0))
# ara tabla: iniş kademesinde kalır
R1=250.;m.sil((0,0,484),(0,0,500),R1,None,KOYU,48);donel(m,(0,0,0),(0,0,1),[(496,R1-4),(500,R1+4),(508,R1+4),(512,R1-4)],lambda a,t:pal(CELIK,a*9),56)
for k in range(8): e=E(k*pi/4+.39);m.sil(e*(R1-20)+V((0,0,508)),e*(R1-20)+V((0,0,524)),9,None,SARI,10)                  # sekiz patlayıcı cıvata yuvası
# 1. kademe: ikişer oksijen ve metan tankı, ortada çekirdek boru, üç motor (3 x 100 kN) tablanın içine gömülü
Z=528.;r=92.;LO,LC=yarim(25/1.141*.669/2,r)+2*r,yarim(7.9/.423*.669/2,r)+2*r;TOP=Z+max(LO,LC)
m.sil((0,0,512),(0,0,TOP+30),46,None,BEYAZ,28)
for k in range(4):
    e=E(k*pi/2+pi/4);o=e*150;H_=LO if k%2==0 else LC;hap(o,r,Z,Z+H_)
    for z in(Z+r,Z+H_-r): donel(m,(o.x,o.y,0),(0,0,1),[(z-4,r),(z-4,r+3),(z+4,r+3),(z+4,r)],lambda q,u:pal(CELIK,q*6),32);m.sil(V((0,0,z))+e*44,V((0,0,z))+e*62,7,None,CELIK,8)
    m.yol([o+V((0,0,Z+H_)),o+V((0,0,Z+H_+14)),e*70+V((0,0,Z+H_+22)),e*48+V((0,0,Z+H_+10))],4,CELIK,8)
    f=E(k*pi/2);p=f*(R1-34);m.sil(p+V((0,0,512)),p+V((0,0,TOP+34)),7,None,CELIK,12);q=E((k+1)*pi/2)*(R1-34)                            # taşıyıcı kafes
    for z0,z1 in((512,TOP*.5+256),(TOP*.5+256,TOP+34)):
        # çapraz çubuk tankın dışından dolaşır
        w=e*(R1+8);m.sil(p+V((0,0,z0)),w+V((0,0,(z0+z1)/2)),4,None,CELIK,8);m.sil(w+V((0,0,(z0+z1)/2)),q+V((0,0,z1)),4,None,CELIK,8)
    if k%2: kutuR(m,p.x-20,p.x+20,p.y-20,p.y+20,560,622,{'*':'KUTU'},CELIK)
T1=TOP+34;donel(m,(0,0,0),(0,0,1),[(T1,60),(T1,R1-26),(T1+10,R1-26),(T1+10,60)],lambda a,t:pal(KOYU,a*7),48)                 # kademe ayrılma halkası
# 2. kademe: ikişer küre, tek motor (100 kN) ortada
RO,RC=[(v*1e6*3/(4*pi))**(1/3) for v in(25/1.141*.331/2,7.9/.423*.331/2)];ZK=T1+10+RO+6
for k in range(4):
    e=E(k*pi/2);R_=RO if k%2==0 else RC;o=e*122;donel(m,(o.x,o.y,ZK),(0,0,1),[(-R_*c_(u*pi/18),max(0.,R_*s_(u*pi/18))) for u in range(19)],lambda q,u:px('FOLYO',tk(q*2),tk(u*1.2)),28)
    f=E(k*pi/2+pi/4);p=f*(R1-40);m.sil(p+V((0,0,T1+10)),f*150+V((0,0,ZK+RO+16)),6,None,CELIK,10)
    for s in(-1,1): m.sil(p+V((0,0,T1+10)),E(k*pi/2+pi/4+s*.5)*140+V((0,0,ZK+RO+16)),3.4,None,CELIK,8)
donel(m,(0,0,T1+118),(0,0,-1),[(0,14),(10,18),(30,26),(60,36),(100,44)],lambda q,t:px('CAN',tk(q*4),1-t),28);m.sil((0,0,T1+112),(0,0,T1+150),22,16,KOYU,18)
# kabin: iki kişi değil, dört kişi oturur (Polsgrove 2017: 4 kişi, 4,2 t); çap 2,9 m
C0=ZK+RO+16;rc=145.;C1=C0+205;C2=C1+78
donel(m,(0,0,0),(0,0,1),[(C0-12,120),(C0,rc-4),(C0+10,rc)],lambda a,t:pal(CELIK,a*11),56)
donel(m,(0,0,0),(0,0,1),[(C0+10,rc),(C1,rc)],panel,56);donel(m,(0,0,0),(0,0,1),[(C1,rc),(C1+6,rc+3),(C1+12,rc)],lambda a,t:pal(CELIK,a*11),56)
donel(m,(0,0,0),(0,0,1),[(C1+12,rc),(C2,82)],lambda a,t:G(.02+.30*tk(a*4),.60+.20*t),56)
donel(m,(0,0,0),(0,0,1),[(C2,82),(C2+14,80),(C2+18,62),(C2+30,58),(C2+30,0)],lambda a,t:pal(KOYU,a*9),40)                    # kenetlenme halkası
def yama(am,gen,z0,z1,u0,u1,v0,v1,d=1.2,koni=False):                              # gövdeye saran resim parçası
    n=8;R_=lambda z:rc+d if not koni else rc+(82-rc)*(z-C1-12)/(C2-C1-12)+d
    for i in range(n):
        a0,a1=[am+gen*(j/n-.5) for j in(i,i+1)];P=[E(a)*R_(z)+V((0,0,z)) for a,z in((a0,z0),(a1,z0),(a1,z1),(a0,z1))];yuz(m,P,[G(u,v) for u,v in((u0+(u1-u0)*(1-i/n),v0),(u0+(u1-u0)*(1-(i+1)/n),v0),(u0+(u1-u0)*(1-(i+1)/n),v1),(u0+(u1-u0)*(1-i/n),v1))],(0,0,(z0+z1)/2))
yama(0,100/rc,C0+22,C0+22+145,.545,.665,.10,.49)                                 # kapak
[yama(s*.42,62/rc*1.35,C1+18,C1+62,.568,.62,.672,.79,1.4,True) for s in(-1,1)]     # iki pencere
for s in(-1,1): e=E(s*.42);[m.yol([e*(rc+2)+V((0,0,C0+34)),e*(rc+13)+V((0,0,C0+38)),e*(rc+13)+V((0,0,C0+150)),e*(rc+2)+V((0,0,C0+154))],1.9,SARI,8)]
for k in range(4):                                                               # itici öbekleri
    e=E(k*pi/2+pi/4);t=V((-e.y,e.x,0));o=e*(rc+12)+V((0,0,C1-40));m.sil(o-e*14,o+e*8,17,13,BEYAZ,4)
    for q in(t,-t,V((0,0,1)),V((0,0,-1))): m.sil(o+q*11,o+q*30,4,9,KOYU,14)
# merdiven: iniş kademesinden kapağa, tankların dışından (çekirdek boruya bağlı üç ayak)
y=V((0,1,0));A0,A1=V((R1+40,0,500)),V((rc+34,0,C0+26))
for s in(-1,1): m.sil(A0+y*s*24,A1+y*s*24+(A1-A0).normalized()*95,3,None,CELIK,8)
n=int((A1-A0).length/30)
for k in range(n+1): p=A0.lerp(A1,k/n);m.sil(p-y*24,p+y*24,2,None,CELIK,8)
for z in(560,T1+4): p=A0.lerp(A1,(z-A0.z)/(A1.z-A0.z));[m.sil(p+y*s*24,V((R1-34,0,z)) if z<T1 else V((R1-28,s*24,z)),2.4,None,CELIK,6) for s in(-1,1)]
kiris(m,V((rc+16,-34,C0+14)),V((rc+16,34,C0+14)),40,5,CELIK)
# oksijen tesisinin hortumu: tabladan yere
m.yol([V((-150,-R1+20,530)),V((-190,-R1-40,470)),V((-215,-R1-110,220)),V((-230,-R1-190,14)),V((-250,-R1-420,9))],7,KOYU,12)
q=E(2.4)*70+V((0,0,C2-6));m.yol([q,q+V((0,0,60)),q+V((-6,8,112))],2.6,CELIK,8);m.sil(q+V((-6,8,112)),q+V((-6,8,132)),5,None,BEYAZ,10)
print('YUKSEKLIK',round(C2+30),'tank',round(LO),round(LC),'kure',round(RO),round(RC),'yuz',len(m.b.faces))
bpy.ops.object.select_all(action='DESELECT');o=m.yaz('Kalkis');o.name='SM_MU_MAV';o.data.materials[0]=bpy.data.materials.new('M_MR_Mhlv');o.select_set(True)
bpy.ops.export_scene.fbx(filepath=D+'Modeller/SM_MU_MAV.fbx',use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False)
if _cik:
    _arg=_cik
    s=_k[_k.index('    a=o.data.materials[0];a.use_nodes'):];s=s.replace('(1650,620,360),(-1000,1350,700)','(2100,900,460),(-1300,1700,900)').replace('(0,0,480)','(0,0,600)').replace('c.lens=42','c.lens=38');exec('if 1:\n'+s)
