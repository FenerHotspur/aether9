# Aether9 UE5 Asset Pack: listedeki her sabit model. python3 Tools/a9_pk_mesh.py [bak|yaz] [ad süzgeci]
# cm, +X ön (oyuncuya bakan yüz), +Y sağ, pivot tabanın ortası. Yuva 0 = gövde (atlas), 1 = ekran ve lamba, 2 = cam/sıvı.
import sys,os,math,csv,json,bpy
from mathutils import Vector as V,Matrix as M
from mathutils.bvhtree import BVHTree
sys.path.insert(0,'Tools');import a9_pk_doku as DK
pi=math.pi;NN=2048;D='Kaynak_Varliklar/Paket/'
def px(x,y): return(x/NN,1-y/NN)
def pal(a): return DK.PX[a]
exec(open('Tools/a9_geo.py').read())
Rz=lambda d:M.Rotation(math.radians(d),3,'Z');Ry=lambda d:M.Rotation(math.radians(d),3,'Y')
class P(G):
    """Bir varlık: gövde (kendisi), ekran, cam, soketler, çarpışma kutuları."""
    def __init__(s): super().__init__();s.e=G();s.c=G();s.s={};s.k=[];s.n=0;s.yn=[];s.g={}
    def sok(s,ad,p,yaw=0): s.s[ad]=(V(p),yaw)
    def res(s,ad,c,yon,ust,w,h,kal=.25,g=None):          # atlastan dikdörtgen levha; yon: baktığı yön
        g=g or s;yon=V(yon).normalized();ust=V(ust).normalized();r=yon.cross(ust);s.yn.append((V(c)+yon*kal,yon));c=V(c)+yon*kal;x,y,a,b=DK.AT[ad];Q=[c-r*w/2-ust*h/2,c+r*w/2-ust*h/2,c+r*w/2+ust*h/2,c-r*w/2+ust*h/2];g.yuz(Q,[px(x+1,y+b-1),px(x+a-1,y+b-1),px(x+a-1,y+1),px(x+1,y+1)])
    def ekr(s,i,c,yon,ust,w,h,cer=1.2):                  # ekran: çerçeve + ışıyan yüz
        yon=V(yon).normalized();ust=V(ust).normalized();r=yon.cross(ust);c=V(c);s.yn.append((c+yon*.2,yon));Q=[c-r*w/2-ust*h/2,c+r*w/2-ust*h/2,c+r*w/2+ust*h/2,c-r*w/2+ust*h/2];s.e.yuz([q+yon*.2 for q in Q],[(i/4+.002,.552),(i/4+.248,.552),(i/4+.248,.998),(i/4+.002,.998)])
        m=M((yon,r,ust)).transposed()
        for z in(-1,1): s.kutu(c+r*z*(w/2+cer/2)+yon*.3,(1.6,cer,h+2*cer),'SIYAH',m,.3);s.kutu(c+ust*z*(h/2+cer/2)+yon*.3,(1.6,w,cer),'SIYAH',m,.3)
    def lamba(s,p,yon,r=.9):                               # durum lambası: rengi oyun verir
        yon=V(yon).normalized();s.don(p,yon,[(0,r+.35),(.5,r+.3),(.5,r)],'KOYU',10);n0=len(s.e.f);s.e.don(V(p)+yon*.4,yon,[(0,r),(.5,r*.7),(.65,0)],'BOYA',10)
        for q in range(n0,len(s.e.f)): s.e.u[q]=[(.5,.25)]*len(s.e.f[q])
    def gos(s,i,p,yon,r=5.,ust=(0,0,1)):                   # ölçü saati; ibre ayrı parça, soketi burada
        p,yon,ust=V(p),V(yon).normalized(),V(ust);ust=(ust-yon*ust.dot(yon)).normalized();rt=yon.cross(ust);s.yn.append((p+yon,yon));x,y,w,h=DK.AT['GOS%d'%i];n=18;s.don(p,yon,[(-2,r*.9),(0,r+.5),(1.4,r+.5),(1.6,r),(1.0,r*.94)],'CELIK',n)
        s.yuz([p+yon*1.0+(rt*math.cos(t)+ust*math.sin(t))*r*.94 for t in[2*pi*k/n for k in range(n)]],[px(x+w/2+math.cos(t)*w*.48,y+h/2-math.sin(t)*h*.48) for t in[2*pi*k/n for k in range(n)]])
        s.n+=1;s.g['Socket_Gauge_%02d'%s.n]=(r,i,math.degrees(math.asin(max(-1,min(1,yon.z)))));s.sok('Socket_Gauge_%02d'%s.n,p+yon*1.3,math.degrees(math.atan2(yon.y,yon.x)))
    def viz(s,p,yon,r=.8,u='CELIK'): yon=V(yon).normalized();s.don(p,yon,[(0,r),(r*.5,r*.85),(r*.6,0)],u,6)
    def dirsek(s,Pn,r,u,n=10,b=None):                      # köşeleri yuvarlatılmış boru
        Pn=[V(q) for q in Pn];b=b or r*2.2;O=[Pn[0]]
        for a,q,c in zip(Pn,Pn[1:],Pn[2:]):
            d1,d2=(a-q),(c-q);t=min(b,d1.length*.45,d2.length*.45);A=q+d1.normalized()*t;C=q+d2.normalized()*t
            for f in(0,.33,.67,1): O.append((A*(1-f)+q*f)*(1-f)+(q*(1-f)+C*f)*f)
        s.boru(O+[Pn[-1]],r,u,n)
    def bilezik(s,p,yon,r,u='CELIK',l=3.): yon=V(yon).normalized();p=V(p);s.don(p-yon*l/2,yon,[(0,r),(0,r*1.35),(l,r*1.35),(l,r)],u,10)
    def vana(s,p,yon,r=5.,u='MAVI'):                         # çark
        yon=V(yon).normalized();a=yon.orthogonal().normalized();b=yon.cross(a);p=V(p);s.sil(p-yon*4,p+yon*.5,r*.16,'PIRINC',8);O=[p+(a*math.cos(t)+b*math.sin(t))*r for t in[2*pi*k/14 for k in range(15)]];s.boru(O,r*.13,u,6,False)
        for k in range(3): t=2*pi*k/3;s.boru([p,p+(a*math.cos(t)+b*math.sin(t))*r],r*.09,u,5,False)
    def kol(s,p,yon,l=9.,u='SARI'): yon=V(yon).normalized();p=V(p);s.don(p,yon,[(-3,1.6),(0,1.6),(.4,0)],'PIRINC',8);s.kutu(p+yon*.9+V((0,0,-l/2+1)),(1.2,2.2,l),u,Rz(math.degrees(math.atan2(yon.y,yon.x))),.4)
    def tank(s,o,r,h,u='FIRCA',n=22,kub=.28,kus=2):          # bombeli dik tank
        k=r*kub;Q=[(0,0)]+[(k*(1-math.cos(t)),r*math.sin(t)) for t in(.3*pi/2,.55*pi/2,.8*pi/2)]+[(k,r),(h-k,r)]+[(h-k+k*math.sin(t),r*math.cos(t)) for t in(.2*pi/2,.45*pi/2,.7*pi/2)]+[(h,0)];s.don(o,(0,0,1),Q,u,n)
        for q in range(kus): z=h*(q+1)/(kus+1);s.don(V(o)+V((0,0,z-1.5)),(0,0,1),[(0,r),(0,r+.7),(3,r+.7),(3,r)],'KOYU',n)
    def cer(s,o,b,k=4.,u='KOYU',alt=True,kos=True):          # kare borudan çatı; o: taban ortası
        x,y,z=b[0]/2-k/2,b[1]/2-k/2,b[2];o=V(o)
        for a in(-1,1):
            for c in(-1,1): s.kutu(o+V((a*x,c*y,z/2)),(k,k,z),u,None,.4)
            for zz in((k/2,z-k/2) if alt else(z-k/2,)): s.kutu(o+V((a*x,0,zz)),(k*.92,b[1]-2*k,k*.92),u,None,.35);s.kutu(o+V((0,a*y,zz)),(b[0]-2*k,k*.92,k*.92),u,None,.35)
        if kos:
            for a in(-1,1):
                for c in(-1,1):
                    for zz in(k*1.6,z-k*1.6): s.kutu(o+V((a*(x+k/2+.2),c*(y-k*.5),zz)),(.5,k*2,k*2.6),u,None,.15);[s.viz(o+V((a*(x+k/2+.45),c*(y-k*.5)+q*k*.6,zz)),(a,0,0),.7) for q in(-1,1)]
    def govde(s,o,b,u='BOYA',r=1.2,cv=True):                 # dolap gövdesi: panel yüzleri, köşe vidaları
        o=V(o);s.kutu(o+V((0,0,b[2]/2)),b,u,None,r)
        if cv: [s.viz(o+V((b[0]/2,y*(b[1]/2-3.5),z)),(1,0,0)) for y in(-1,1) for z in(3.5,b[2]-3.5)]
    def cek(s,o,w,h,u='BOYA',ku=None):                       # çekmece önü: yüz, kulp, etiket
        o=V(o);s.kutu(o+V((.8,0,0)),(1.8,w-.8,h-.8),u,None,.4);s.boru([o+V((1.6,-w*.16,h*.12)),o+V((4.2,-w*.16,h*.12)),o+V((4.2,w*.16,h*.12)),o+V((1.6,w*.16,h*.12))],.6,'CELIK',6)
    def izg(s,c,yon,ust,w,h,ad='IZGARA'): s.res(ad,c,yon,ust,w,h,.3)
    def ayak(s,x,y,h=6,r=2.2): s.sil((x,y,0),(x,y,1.4),r*1.7,'LASTIK',10);s.sil((x,y,1.2),(x,y,h),r*.7,'CELIK',8)
    def teker(s,x,y,r=5.): s.sil((x,y-1.8,r),(x,y+1.8,r),r,'LASTIK',14,.5);s.sil((x,y-2.1,r),(x,y+2.1,r),r*.45,'CELIK',8);s.kutu((x,y,r*1.9),(3,5.4,1),'CELIK');[s.kutu((x,y+q*2.5,r*1.4),(2.4,.5,r*1.1),'CELIK') for q in(-1,1)]
    def dug(s,p,yon,r=1.3,u='SIYAH'): s.don(p,yon,[(0,r*1.2),(.4,r*1.2),(.5,r),(1.8,r*.85),(1.9,0)],u,10)
    def pano(s,c,w,h,ust=(0,0,1),yon=(1,0,0),g=3,d=5,la=3):  # kumanda yüzü: göstergeler, düğmeler, lambalar
        c=V(c);yon=V(yon).normalized();ust=V(ust).normalized();r=ust.cross(yon);m=M((yon,r,ust)).transposed();s.kutu(c,(2.4,w,h),'GRI',m,.6)
        for i in range(g): s.gos(s.n%6,c+yon*1.3+r*(-w/2+w*(i+.5)/g)+ust*h*.18,yon,min(w/g*.36,h*.26),ust)
        for i in range(d): s.dug(c+yon*1.2+r*(-w/2+w*(i+.7)/(d+la+.6))-ust*h*.30,yon,min(1.5,h*.07),('SIYAH','SIYAH','KIRMIZI','SIYAH','MAVI')[i%5])
        for i in range(la): s.lamba(c+yon*1.2+r*(-w/2+w*(i+d+1.)/(d+la+.6))-ust*h*.30,yon,min(1.,h*.05))
A={}
def var(ad,**kw):
    def d(f): A[ad]=f;return f
    return d
def tezgah(p,w,d,h,u='BOYA',cek=True):                     # ağır çelik tezgâh
    p.kutu((0,0,h-2.2),(d,w,4.4),'FIRCA',None,.7);[p.kutu((x*(d/2-4),y*(w/2-4),(h-4.4)/2),(6,6,h-4.4),u,None,.6) for x in(-1,1) for y in(-1,1)];p.kutu((-d/2+4,0,18),(3,w-12,5),u);[p.kutu((0,y*(w/2-4),18),(d-12,3,5),u) for y in(-1,1)]
IP=lambda p,x,z=100: (p.sok('Socket_Interact_Player',(x,0,0),180))
@var('SM_A9_WS_Workbench_Core')
def _(p):
    tezgah(p,220,80,90);p.govde((-2,-72,22),(68,58,62),'BOYA',1);[p.cek((32,-72,34+k*18.5),54,17) for k in range(3)]
    p.kutu((-37,0,140),(3,220,96),'GRI',None,.5);[p.izg((-35.4,y,136),(1,0,0),(0,0,1),68,76,'DELIK') for y in(-72,0,72)];p.kutu((-26,0,190),(24,220,3),'BOYA',None,.6);[p.kutu((-30,y,183),(14,2,12),'BOYA') for y in(-100,0,100)]
    for i in range(9): y=-96+i*11;p.sil((-33,y,150),(-33,y,162),1.3,('SARI','KIRMIZI','TURUNCU')[i%3],8);p.sil((-33,y,136),(-33,y,150),.5,'CELIK',6)
    for i in range(6): y=20+i*13;l=16+i*2;p.kutu((-33,y,160-l/2),(.7,2.2,l),'CELIK');p.sil((-33.4,y,160),(-32.6,y,160),2.4,'CELIK',8);p.sil((-33.4,y,160-l),(-32.6,y,160-l),2.1,'CELIK',8)
    p.kutu((26,78,94),(18,12,5),'MAVI',None,.8);p.kutu((30,78,101),(8,13,10),'MAVI',None,1);p.kutu((41,78,101),(4,13,10),'MAVI',None,.8);p.sil((28,78,98),(54,78,98),1.4,'CELIK',8);p.boru([(54,71,98),(54,85,98)],.7,'CELIK',6)
    p.kutu((-24,0,180),(12,180,5),'KOYU',None,.8);p.e.yuz([(-29,88,177.3),(-19,88,177.3),(-19,-88,177.3),(-29,-88,177.3)],[(.5,.25)]*4);p.res('WORKSHOP 01',(-24+12.2,0,190),(1,0,0),(0,0,1),40,4)
    IP(p,75);p.sok('Socket_Interact_Bot',(75,70,0),180);p.sok('Socket_Snap_ToolLeft',(10,-60,90));p.sok('Socket_Snap_ToolRight',(10,40,90));p.k=[((0,0,45),(80,220,90)),((-32,0,140),(16,220,100))]
@var('SM_A9_WS_ToolDrawer_Stack')
def _(p):
    p.govde((0,0,12),(48,64,72),'BOYA',1.4);[p.cek((24,0,20+k*11.2),58,10.4,'BOYA') for k in range(5)];p.kutu((23,0,76),(1,56,9.6),'SIYAH');p.kutu((0,0,85.2),(50,66,2.6),'KOYU',None,.6);[p.kutu((x*23.5,y*31.5,48),(2.6,2.6,72),'GRI',None,.5) for x in(-1,1) for y in(-1,1)];[p.teker(x*18,y*24) for x in(-1,1) for y in(-1,1)];p.boru([(-14,32,74),(-14,39,74),(14,39,74),(14,32,74)],1.2,'CELIK',8)
    p.res('SPARE PARTS',(24.9,0,12+74),(1,0,0),(0,0,1),1,1) if 0 else None;IP(p,60);[p.sok('Socket_Drawer_%02d'%(k+1),(24,0,76-k*22.4)) for k in range(3)];p.k=[((0,0,44),(52,66,88))]
@var('SM_A9_WS_HandTools_Kit')
def _(p):
    p.kutu((0,0,1),(34,56,2),'SIYAH',None,.5)
    for i in range(5): y=-23+i*6;p.sil((-13,y,3.1),(-2,y,3.1),1.3,('SARI','KIRMIZI')[i%2],8);p.sil((-2,y,3.1),(9+i,y,3.1),.4,'CELIK',6)
    for i in range(4): y=9+i*5.4;l=15+i*3;p.kutu((-12+l/2,y,2.7),(l,2.,.7),'CELIK',None,.2);p.sil((-12,y,2.3),(-12,y,3.2),2.1,'CELIK',8);p.sil((-12+l,y,2.3),(-12+l,y,3.2),2.,'CELIK',8)
    p.kutu((13,18,2.7),(1.6,16,.6),'CELIK');p.kutu((15,11,2.7),(5,1.2,.6),'CELIK');p.kutu((15,16,2.7),(5,1.2,.6),'CELIK');[p.sil((-14,y,3),(-2,y+q,3),.7,'KIRMIZI',6) for y,q in((-27,1.2),(-24,-1.2))]
    p.sok('Socket_Grip_Hand',(-8,-23,3))
@var('SM_A9_WS_ElectronicsStation')
def _(p):
    tezgah(p,180,75,88);p.govde((-4,62,20),(60,46,62),'BOYA',1);[p.cek((26,62,30+k*14),42,13) for k in range(4)];p.kutu((-30,0,140),(24,180,3),'BOYA',None,.6);[p.kutu((-34,y,115),(3,3,50),'BOYA') for y in(-86,86)];p.kutu((-35,0,115),(2,176,48),'GRI');p.izg((-33.8,30,114),(1,0,0),(0,0,1),60,40,'DELIK')
    p.govde((-28,-56,141.6),(24,40,30),'BOYA',2);p.ekr(0,(-15.6,-62,158),(1,0,0),(0,0,1),22,18);[p.dug((-15.8,-42,164-k*5),(1,0,0),1.2) for k in range(4)];p.gos(5,(-16,-42,146.5),(1,0,0),3.2)
    p.govde((-28,-8,141.6),(22,38,20),'GRI',1.4);p.ekr(1,(-16.6,-14,152),(1,0,0),(0,0,1),16,11);[p.dug((-16.8,2+(k%2)*5,156-(k//2)*5),(1,0,0),1) for k in range(6)]
    p.govde((-8,-62,88.4),(34,44,26),'KOYU',2);[p.gos(5,(9.2,-72+k*20,106),(1,0,0),5) for k in range(2)];[p.dug((9.2,-76+k*7,94),(1,0,0),1.3,('KIRMIZI','SIYAH','SIYAH','SIYAH','MAVI')[k]) for k in range(5)];p.boru([(-14,-74,114),(-14,-74,119),(-14,-50,119),(-14,-50,114)],.9,'CELIK',6)
    p.kutu((10,6,89.4),(14,8,2),'MAVI',None,.4);[p.sil((10,y,90),(10,y,102),.8,'CELIK',8) for y in(-4,24)];p.kutu((10,24,89.4),(14,8,2),'MAVI');p.sil((10,-6,101),(10,26,101),.5,'CELIK',6);p.res('DEVRE',(10,10,101),(.55,0,.83),(-.83,0,.55),24,16,.5);p.kutu((9.8,10,100.7),(.5,24,16),'YESIL',Ry(-56))
    [p.boru([(8,-60,96),(20,-50+k*3,90),(14,-20+k*4,89),(10,2,96)],.35,('KIRMIZI','SIYAH')[k],5) for k in range(2)];p.izg((-33.8,-38,112),(1,0,0),(0,0,1),60,40,'KUTULAR')
    p.kutu((-24,0,137.4),(10,150,3),'KOYU');p.e.yuz([(-28,74,135.7),(-20,74,135.7),(-20,-74,135.7),(-28,-74,135.7)],[(.5,.25)]*4)
    IP(p,72);p.sok('Socket_VFX_Spark',(10,10,103));p.sok('Socket_Cable_In',(-37,-80,30));p.k=[((0,0,44),(75,180,88)),((-26,0,128),(26,180,80))]
@var('SM_A9_WS_SolderingRig')
def _(p):
    p.govde((0,-9,0),(18,16,11),'TURKUAZ',1.4);p.dug((9.2,-13,5),(1,0,0),1.6);p.lamba((9.2,-7,7.5),(1,0,0),.6);p.kutu((2,8,1),(16,12,2),'SIYAH',None,.5)
    for k in range(4): t=k*.7;p.don((-2+math.cos(t*2)*.1,8,2+k*1.6),(-.5,0,1),[(0,2.6),(.5,2.6),(.5,2.2),(0,2.2)],'CELIK',10)
    p.sil((-3,8,4),(6,8,15),1.5,'MAVI',10);p.sil((-6,8,.5),(-3,8,4),.6,'CELIK',8);p.sil((-7.5,8,-1+.2),(-6,8,.5),.3,'BAKIR',6);p.boru([(6,8,15),(12,10,17),(12,2,9),(8,-3,4),(2,-2,3)],.45,'SIYAH',6);p.don((8,12,2),(0,0,1),[(0,3.4),(2.4,3.6),(2.4,3.2),(1.6,0)],'PIRINC',12)
    p.sok('Socket_VFX_Smoke',(-7,8,2));p.sok('Socket_Interact_Player',(40,0,0),180);p.k=[((0,0,7),(20,34,14))]
@var('SM_A9_WS_CRT_Diagnostic')
def _(p):
    p.govde((-4,0,2),(30,42,34),'BOYA',2);p.kutu((-22,0,18),(12,30,24),'BOYA',None,3);p.ekr(0,(11.4,-4,21),(1,0,0),(0,0,1),27,21,1.8);[p.dug((11.2,15.6,29-k*5.4),(1,0,0),1.3) for k in range(4)];p.lamba((11.2,15.6,6),(1,0,0),.7);[p.izg((-6,q*21.05,19),(0,q,0),(0,0,1),18,14,'KANAT') for q in(-1,1)];[p.kutu((x,y,1),(4,4,2),'LASTIK') for x in(-15,8) for y in(-16,16)];p.boru([(-28,8,10),(-34,8,8),(-36,8,1),(-46,12,.6)],.6,'SIYAH',6)
    p.sok('Socket_Cable_In',(-28,8,10));p.k=[((-8,0,18),(40,44,36))]
@var('SM_A9_WS_BatteryTester')
def _(p):
    p.govde((0,0,6),(50,70,84),'BOYA',1.4);[p.ayak(x*20,y*30) for x in(-1,1) for y in(-1,1)];p.pano((24.8,0,76),62,22,g=2,d=4,la=3);p.ekr(1,(25.4,0,56),(1,0,0),(0,0,1),24,13)
    for k,y in enumerate((-17,17)): p.kutu((25.6,y,28),(1.2,28,30),'SIYAH',None,.3);p.kutu((27,y,26),(9,22,22),'KOYU',None,1);p.kutu((27,y,38.4),(8,20,2.6),'SARI',None,.5);[p.sil((28,y+q*6,39.6),(28,y+q*6,42),1.2,'PIRINC',8) for q in(-1,1)];p.boru([(28,y-6,42),(30,y-6,47),(26,y-4,49)],.7,'KIRMIZI',6);p.boru([(28,y+6,42),(30,y+6,47),(26,y+4,49)],.7,'SIYAH',6);p.sok('Socket_Battery_Slot%02d'%(k+1),(32,y,15))
    [p.lamba((25.2,-24+k*6,46.5),(1,0,0),.7) for k in range(9)];p.res('BATTERY TESTER',(25,0,10),(1,0,0),(0,0,1),30,5.6);[p.izg((0,q*35.1,40),(0,q,0),(0,0,1),34,34) for q in(-1,1)];IP(p,65);p.k=[((3,0,45),(56,70,90))]
@var('SM_A9_WS_MetalFab_Station')
def _(p):
    p.govde((0,0,8),(90,170,74),'BOYA',2);[p.ayak(x*38,y*76,8) for x in(-1,1) for y in(-1,1)];p.kutu((0,0,84),(92,172,5),'FIRCA',None,.8);[p.izg((45.2,y,30),(1,0,0),(0,0,1),36,30) for y in(-52,52)];p.cek((45,0,60),50,20)
    for y in(-62,-18): p.kutu((-20,y,140),(16,12,108),'GRI',None,1.4)                                                              # pres
    p.kutu((-14,-40,188),(40,58,20),'GRI',None,2);p.kutu((-6,-40,91),(34,40,9),'KOYU',None,1);p.sil((-6,-40,198),(-6,-40,214),9,'KOYU',16);p.dirsek([(-6,-31,206),(-6,-10,206),(-34,-10,206),(-34,-10,90)],2,'SIYAH',8)
    p.kutu((-22,42,138),(20,22,104),'YESIL',None,2);p.kutu((-2,42,178),(48,24,24),'YESIL',None,2.5);p.sil((10,42,150),(10,42,168),4.6,'CELIK',14);p.sil((10,42,138),(10,42,150),1.6,'CELIK',10);p.kutu((8,42,104),(36,40,5),'FIRCA',None,.8);p.sil((-10,42,104),(-10,42,104.1),1,'CELIK',6);p.kutu((8,42,95),(12,12,14),'KOYU',None,1)       # matkap
    [p.boru([(10,54,172),(10+math.cos(t)*17,58,172+math.sin(t)*17)],.8,'CELIK',6) or p.don((10+math.cos(t)*17,58,172+math.sin(t)*17),(0,1,0),[(-1,0),(-1,1.8),(1.5,1.8),(1.6,0)],'SIYAH',8) for t in(.6,2.7,4.8)]
    p.pano((38,76,112),22,34,yon=(.9,-.3,.2),ust=(-.2,0,1),g=1,d=3,la=2);p.kutu((26,76,96),(5,5,22),'GRI');p.kutu((38,-40,90),(20,40,4),'KOYU',None,.8);p.res('METAL SHOP',(-3.6+10,-40,190),(1,0,0),(0,0,1),40,8);p.res('HAZ',(46.4,0,84.5),(1,0,0),(0,0,1),60,4,.2);p.res('CAUTION  HIGH VOLTAGE',(45.2,-52,54),(1,0,0),(0,0,1),32,6)
    IP(p,85);p.sok('Socket_VFX_Spark',(10,42,108));p.sok('Socket_Output_Tray',(38,-40,93));p.k=[((0,0,44),(92,172,88)),((-8,-40,150),(56,60,130)),((-4,42,146),(56,46,120))]
@var('SM_A9_WS_3DPrinter_Gen4')
def _(p):
    p.govde((0,0,8),(80,90,72),'BOYA',2.2);[p.ayak(x*34,y*38,8) for x in(-1,1) for y in(-1,1)];[p.kutu((40.4,q*22.5,40),(1.4,43,58),'BOYA',None,.6) or p.boru([(41,q*6,30),(44,q*6,30),(44,q*6,52),(41,q*6,52)],.8,'CELIK',6) for q in(-1,1)]
    for x in(-1,1):
        for y in(-1,1): p.kutu((x*37,y*42,132),(6,6,104),'BOYA',None,.8)
    p.kutu((0,0,187),(80,90,8),'BOYA',None,1.6);p.kutu((-39,0,132),(2,78,104),'GRI');p.kutu((0,0,82),(74,84,4),'KOYU',None,.5)
    [p.sil((x,34*q,84),(x,34*q,182),1.4,'CELIK',8) for x in(-28,) for q in(-1,1)];[p.sil((-28+q*0,-36,150+q*5),(-28,36,150+q*5),1.3,'CELIK',8) for q in(0,1)];p.boru([(-18,6,158),(-20,10,172),(-30,14,178),(-34,14,184)],1.2,'SIYAH',8)
    p.kutu((0,0,98),(52,60,3),'FIRCA',None,.4);p.sil((0,0,86),(0,0,97),3,'CELIK',10);p.don((0,0,99.5),(0,0,1),[(0,9),(2,9),(3,6),(9,5),(10,8),(12,8),(12,0)],'PLASTIK',16)
    for q in(-1,1): p.c.kutu((0,q*43,132),(66,.8,96),'SIVI' if 0 else 'BEYAZ')
    p.c.kutu((38,0,132),(.8,76,96),'BEYAZ');p.kutu((39.2,-36,132),(1.6,2.4,20),'CELIK');p.kutu((-20,0,182),(8,60,2),'KOYU');p.e.yuz([(-23,29,180.8),(-17,29,180.8),(-17,-29,180.8),(-23,-29,180.8)],[(.5,.25)]*4)
    p.ekr(1,(41.6,30,72),(1,0,0),(0,0,1),14,9,.8);p.lamba((41.2,18,72),(1,0,0),.9);p.res('3D PRINTER',(40.4,0,187),(1,0,0),(0,0,1),30,5.6);[p.sil((-44,y,120),(-41,y,120),11,'TURUNCU' if y<0 else 'GRI',18) for y in(-22,22)]
    IP(p,80);p.sok('Socket_PrintBed',(0,0,99.6));p.sok('Socket_VFX_Heat',(-14,6,134));p.k=[((0,0,95),(84,92,190))]
@var('SM_A9_WS_RoboticsBay')
def _(p):
    p.kutu((0,0,6),(150,170,12),'KOYU',None,1.4);p.res('HAZ',(75.2,0,6),(1,0,0),(0,0,1),150,9,.2);p.kutu((6,0,30),(110,96,5),'FIRCA',None,1)
    for y in(-38,38): [p.kutu((6+q*0,y,21),(74,3,4),'SARI',Ry(q*13),.6) for q in(-1,1)];p.sil((6,y-2,21),(6,y+2,21),2.4,'CELIK',10)
    [p.sil((-20,y,12),(4,y,27),2.6,'CELIK',10) for y in(-18,18)]
    for y in(-1,1): p.kutu((-66,y*76,110),(10,10,196),'BOYA',None,1.2);p.kutu((-20,y*76,205),(92,8,10),'BOYA',None,1.2);[p.sil((-60,y*76,z),(-60,y*70,z),4,'KOYU',10) for z in(60,110)]
    p.kutu((-66,0,205),(10,142,10),'BOYA',None,1.2);p.kutu((20,0,205),(8,142,8),'SARI',None,1);p.kutu((20,10,196),(16,18,12),'KOYU',None,1.4);p.sil((20,10,150),(20,10,190),.6,'CELIK',6);p.don((20,10,150),(0,0,-1),[(0,1.6),(3,2.6),(6,1.4),(6,0)],'SARI',10)
    [p.govde((-62,y,12),(22,44,90),'BOYA',1.2) for y in(-40,40)];p.pano((-50.6,-40,80),40,26,g=2,d=4,la=3);p.ekr(2,(-50.6,40,80),(1,0,0),(0,0,1),26,19);[p.izg((-50.8,y,40),(1,0,0),(0,0,1),34,34) for y in(-40,40)]
    for k in range(3): p.boru([(-50,-14+k*10,120),(-36,-14+k*10,132),(-22,-16+k*12,100),(-30,-16+k*12,60),(-34,-14+k*10,34)],1.1,('SARI','SIYAH','MAVI')[k],7)
    p.res('LOCK OUT BEFORE SERVICE',(-15,76,205),(0,1,0),(0,0,1),50,8,4.2);IP(p,100);p.sok('Socket_Dock_Bot',(6,0,33));p.k=[((0,0,17),(150,170,34)),((-62,0,105),(24,170,210))]
@var('SM_A9_WS_SparePartsRack')
def _(p):
    p.cer((0,0,0),(46,150,190),4,'GRI')
    for k in range(4): z=22+k*44;p.kutu((0,0,z),(42,144,2.4),'FIRCA',None,.4)
    for k in range(2):
        for j in range(3): p.izg((19,-48+j*48,44+k*44),(1,0,0),(0,0,1),45,39,'KUTULAR');p.kutu((0,-48+j*48,44+k*44),(37,45.4,39.4),'KUTU',None,.6)
    for j in range(3): p.kutu((0,-48+j*48,31),(34,40,14),'KOYU',None,1.6);p.boru([(17,-56+j*48,31),(20,-56+j*48,31),(20,-40+j*48,31),(17,-40+j*48,31)],.7,'CELIK',6)
    for j in range(5): p.sil((-14,-60+j*13,157),(16,-60+j*13,157),2.6+.6*(j%3),'CELIK',10)
    p.kutu((0,40,166),(34,46,22),'PLASTIK',None,1.6);p.res('SPARE PARTS',(21,0,187),(1,0,0),(0,0,1),40,3.4,2.3);IP(p,65);p.k=[((0,0,95),(46,150,190))]
def konsol(p,w,h,d=52):                                    # eğik yüzlü kumanda masası; dönüş: eğik yüz merkezi, yön, üst
    p.govde((-4,0,0),(d,w,h),'BOYA',1.6);a=math.radians(38);yon=V((math.sin(a),0,math.cos(a)));ust=V((-math.cos(a),0,math.sin(a)));c=V((8,0,h+9));m=M((yon,ust.cross(yon),ust)).transposed();p.kutu(c,(4,w,34),'GRI',m,.8);[p.yuz([(q0,s*w/2*.99,q1) for q0,q1 in((-28,h-1),(22,h-1),(22,h+.5),(-6,h+20),(-28,h+20))][::s],'BOYA') for s in(-1,1)];p.kutu((-22,0,h+12),(12,w,24),'BOYA',None,1.2);return c+yon*2,yon,ust
@var('SM_A9_WS_Terminal_Blueprint')
def _(p):
    c,y,u=konsol(p,70,78);r=u.cross(y)
    for i in range(5):
        for j in range(12): p.kutu(c+r*(-19+j*3.45)+u*(4-i*3.1),(1.4,2.8,2.5),'SIYAH' if (i*12+j)%11 else 'GRI',M((y,r,u)).transposed(),.3)
    p.dug(c+r*28+u*2,y,2.2,'KIRMIZI');p.lamba(c+r*28-u*6,y,.9);p.govde((-24,0,102),(20,64,46),'BOYA',2);p.ekr(2,(-13.6,0,126),(1,0,0),(0,0,1),50,34,2);p.izg((22.2,0,40),(1,0,0),(0,0,1),40,26);p.res('AETHER9',(22.1,0,66),(1,0,0),(0,0,1),24,4.5);IP(p,70);p.k=[((-4,0,50),(54,70,100)),((-24,0,126),(22,66,50))]
@var('SM_A9_WS_3DPrinter_Gen4_Kafa')
def _(p): p.kutu((-18,6,150),(18,14,16),'KOYU',None,1);p.don((-14,6,142),(0,0,-1),[(0,2.4),(4,2),(7,.6),(7,0)],'PIRINC',12)
@var('SM_A9_WT_CondensationUnit_Pervane')
def _(p): [p.kutu((0,0,0),(36,2.6,.8),'GRI',Rz(k*45)@M.Rotation(.3,3,'X')) for k in range(4)];p.sil((0,0,-1.4),(0,0,1.6),3,'KOYU',12)
@var('SM_A9_WS_MetalFab_Station_Baski')
def _(p): p.sil((-6,-40,150),(-6,-40,196),7,'CELIK',18);p.kutu((-6,-40,146),(26,34,8),'KOYU',None,1)
@var('SM_A9_WS_ToolDrawer_Stack_Cekmece')
def _(p):
    p.cek((24,0,76),58,10.4,'BOYA');p.kutu((0,0,72),(46,54,1),'GRI');[p.kutu((0,q*27,75),(46,1,7),'GRI') for q in(-1,1)];[p.sil((-14+k*7,-20,73.5),(-14+k*7,-4,73.5),1.1,('SARI','KIRMIZI')[k%2],7) for k in range(5)];[p.kutu((-14+k*8,12,73.2),(2,20,.8),'CELIK') for k in range(5)]
# ================= sera
@var('SM_A9_HY_VerticalRack_4Tier')
def _(p):
    p.cer((0,0,0),(64,180,215),4,'CELIK')
    for k in range(4):
        z=32+k*48;p.kutu((0,0,z),(56,168,2),'CELIK',None,.3);[p.kutu((x*27,0,z+8),(1.4,168,14),'PLASTIK',None,.4) for x in(-1,1)];[p.kutu((0,y*83.3,z+8),(55,1.4,14),'PLASTIK',None,.4) for y in(-1,1)];p.kutu((0,0,z+11),(52,165,1),'TOPRAK' if 0 else 'BEYAZ',None,.2)
        for i in range(6):
            for j in range(2): p.don((-13+j*26,-68+i*27.2,z+11.4),(0,0,1),[(0,4.6),(.6,4.4),(.6,3.6),(-.6,3.4),(-.6,0)],'SIYAH',10)
        for j in(-13,13): p.kutu((j,0,z+44.5),(7,160,3),'ALU',None,.6);p.e.yuz([(j-2.4,78,z+42.9),(j+2.4,78,z+42.9),(j+2.4,-78,z+42.9),(j-2.4,-78,z+42.9)],[(.5,.25)]*4)
        p.dirsek([(-30,86,z+6),(-36,86,z+6),(-36,86,z-34 if k else z-14)],1.6,'PLASTIK',8);p.kol((29,-80,z+4),(1,0,0),7,'MAVI') if k%2 else None
        for i in range(2): p.sok('Socket_Tray_%d%d'%(k+1,i+1),(0,-41+i*82,z+12))
    [p.sil((-6+q*20,-60+q*40,4),(-6+q*20,-60+q*40,24),9,'PLASTIK',16) for q in(0,1)];p.govde((0,40,4),(34,40,20),'GRI',1.6);p.gos(1,(34,-86,120),(1,0,0),4);p.res('AGRO-BAY 02',(32.2,0,213),(1,0,0),(0,0,1),34,3.8,.2)
    IP(p,75);p.sok('Socket_Interact_Bot',(75,70,0),180);p.sok('Socket_Pipe_In',(-36,86,18),180);p.sok('Socket_Pipe_Out',(-36,86,162),180);p.k=[((0,0,108),(68,180,216))]
@var('SM_A9_HY_NutrientTank')
def _(p):
    p.tank((0,0,14),30,104,'PLASTIK',26);[p.kutu((math.cos(a)*27,math.sin(a)*27,10),(7,5,20),'CELIK',Rz(math.degrees(a)),.6) for a in(.6,2.2,3.8,5.4)];p.don((0,0,116),(0,0,1),[(0,8),(5,8),(6,7),(6,0)],'SIYAH',16)
    p.kutu((29.6,0,64),(3,9,70),'CELIK',None,.8);p.c.kutu((31.2,0,64),(1.2,5,62),'BEYAZ');p.sil((33,-14,30),(26,-14,30),3,'PIRINC',10);p.kol((36,-14,30),(1,0,0),9,'YESIL');p.kutu((0,40,24),(26,18,18),'GRI',None,1.6);p.sil((0,40,33),(0,40,52),7,'MAVI',16);p.dirsek([(0,40,52),(0,40,70),(0,26,70)],2,'YESIL',10);p.dirsek([(0,26,112),(0,44,112),(0,44,150)],2,'YESIL',10);p.gos(4,(14,40,24),(1,0,0),4)
    p.res('NUTRIENTS',(30.4,-14,92),(.92,-.38,0),(0,0,1),24,4.6,.2);IP(p,70);p.sok('Socket_Pipe_In',(0,44,150),0);p.sok('Socket_Pipe_Out',(36,-14,30),0);p.sok('Socket_Level',(31.2,0,33));p.k=[((0,0,66),(62,62,132))]
@var('SM_A9_HY_PipeKit_Spline')
def _(p):
    p.don((0,0,0),(1,0,0),[(0,0),(0,3.2),(100,3.2),(100,0)],'BEYAZ',14);[p.don((x,0,0),(1,0,0),[(0,3.2),(0,4.6),(3,4.6),(3,3.2)],'CELIK',14) for x in(0,97)];[p.viz((1.5+x,math.cos(a)*4.4,math.sin(a)*4.4),(0,math.cos(a),math.sin(a)),.7) for x in(0,97) for a in(0,1.57,3.14,4.71)];p.don((50,0,0),(1,0,0),[(0,3.2),(0,3.9),(2,3.9),(2,3.2)],'KOYU',14);p.kutu((51,0,-5),(2,2,6),'KOYU')
    p.sok('Socket_Pipe_Start',(0,0,0),180);p.sok('Socket_Pipe_End',(100,0,0),0);p.k=[((50,0,0),(100,8,8))]
@var('SM_A9_HY_GrowLight_Bar')
def _(p):
    p.kutu((0,0,0),(9,120,4),'ALU',None,.8);[p.kutu((0,y,3.4),(8,.7,3),'ALU') for y in range(-54,55,9)];[p.kutu((0,q*60.5,0),(9.6,2,5),'SIYAH',None,.6) for q in(-1,1)]
    for j in(-2,2): p.e.yuz([(j-1.3,57,-2.1),(j+1.3,57,-2.1),(j+1.3,-57,-2.1),(j-1.3,-57,-2.1)],[(.5,.25)]*4)
    [p.sil((0,y,4),(0,y,14),.4,'CELIK',6) for y in(-40,40)];p.boru([(0,60,2),(0,66,6),(0,64,14)],.6,'SIYAH',6);p.sok('Socket_Mount_Top',(0,0,14));p.k=[((0,0,1),(10,122,7))]
@var('SM_A9_HY_RootMonitor_Tray')
def _(p):
    p.kutu((0,0,2),(44,84,4),'CELIK',None,.6);[p.kutu((x*21.4,0,13),(1.2,84,20),'PLASTIK',None,.4) for x in(-1,)];[p.kutu((0,q*41.4,13),(43,1.2,20),'PLASTIK',None,.4) for q in(-1,1)];p.c.kutu((21.4,0,13),(.7,82,19),'BEYAZ');p.kutu((0,0,23.4),(43,83,1.2),'BEYAZ',None,.3);p.kutu((0,0,8),(40,80,8),'TOPRAK')
    for i in range(4):
        y=-30+i*20;p.don((0,y,24),(0,0,1),[(0,4.4),(.6,4.2),(.6,3.3),(-.5,0)],'SIYAH',10);[p.boru([(14,y,22),(16+k%2,y+(k-2)*1.4,17),(17,y+(k-2)*2.8,12)],.22,'BEZ',4) for k in range(5)];p.sok('Socket_Crop_Slot%02d'%(i+1),(0,y,24.4))
    p.govde((14,48,4),(16,10,18),'KOYU',1);p.gos(3,(22.2,48,14),(1,0,0),3.6);p.boru([(14,43,14),(10,38,24),(4,30,23)],.4,'SIYAH',5);IP(p,60);p.k=[((0,2,12),(46,98,25))]
@var('SM_A9_HY_SeedVault')
def _(p):
    p.govde((0,0,8),(60,80,150),'BOYA',2.4);[p.ayak(x*24,y*34,8) for x in(-1,1) for y in(-1,1)];p.kutu((31.4,0,78),(5,70,128),'BOYA',None,1.8);[p.kutu((34.2,q*28,78),(1,2.4,120),'KOYU') for q in(-1,1)];p.vana((39,8,82),(1,0,0),11,'CELIK');[p.sil((34,37,z-7),(34,37,z+7),2.4,'CELIK',10) for z in(34,122)];[p.sil((34,-28,z),(37,-28,z),2,'CELIK',8) for z in(40,82,124)]
    p.ekr(1,(34,-10,120),(1,0,0),(0,0,1),22,13);p.lamba((34,8,120),(1,0,0),1);p.gos(3,(34,18,120),(1,0,0),5);p.res('SEED VAULT',(34,0,48),(1,0,0),(0,0,1),44,8.4);p.kutu((-4,0,161),(40,50,6),'KOYU',None,1);p.izg((-4,0,164.2),(0,0,1),(1,0,0),44,34);IP(p,85);p.k=[((2,0,82),(66,80,164))]
@var('SM_A9_HY_HarvestCounter')
def _(p):
    tezgah(p,170,70,88,'CELIK');p.kutu((0,0,22),(62,158,2.4),'FIRCA',None,.4);[p.kutu((-34,0,97),(2,170,18),'FIRCA',None,.5)]
    for y in(-44,8): [p.kutu((q,y,33),(1.4,44,18),'GRI',None,.4) for q in(-25,25)];[p.kutu((0,y+q*22,33),(50,1.4,18),'GRI',None,.4) for q in(-1,1)];p.kutu((0,y,25),(50,44,1.4),'GRI');p.izg((25.8,y,33),(1,0,0),(0,0,1),34,12)
    p.kutu((4,50,88),(40,44,1.6),'SIYAH');p.kutu((4,50,80),(38,42,14),'FIRCA',None,1.4);p.boru([(-20,50,88),(-20,50,112),(-14,50,117),(0,50,116),(3,50,110)],1.3,'CELIK',10);p.kutu((6,-50,91),(34,44,4),'PLASTIK',None,1);p.don((6,-50,93),(0,0,1),[(0,13),(1,14),(1.6,13.4),(1.6,0)],'FIRCA',20);p.pano((27,-50,95) if 0 else (24.4,-50,91),30,6,g=0,d=2,la=1)
    IP(p,70);p.sok('Socket_Cargo_Drop',(0,0,90));p.k=[((0,0,45),(70,170,92))]
# ================= su
@var('SM_A9_WT_IceExtractor_Skid')
def _(p):
    p.cer((0,0,0),(120,240,20),8,'SARI',False,False);p.kutu((0,0,21),(116,236,2),'KOYU',None,.3);p.tank((-10,60,24),36,110,'FIRCA',26);[p.kutu((-10+math.cos(a)*32,60+math.sin(a)*32,27),(8,6,10),'KOYU',Rz(math.degrees(a))) for a in(.8,2.4,4.,5.5)]
    p.don((-10,60,134),(0,0,1),[(0,14),(3,16),(5,16),(5,8),(16,8),(16,0)],'KOYU',18);[p.viz((-10+math.cos(a)*13.5,60+math.sin(a)*13.5,139),(0,0,1),1.2) for a in[k*pi/4 for k in range(8)]]
    u=V((.0,-.82,.57));o=V((-10,-104,34));e=o-u*-128;p.sil(o,o+V((0,.82*118,.57*118)),13,'BOYA',20)                                                    # burgu borusu
    a0,b0=o,o+V((0,.82*118,.57*118));d=(b0-a0).normalized();[p.don(a0+d*q,d,[(0,13),(0,15),(3,15),(3,13)],'KOYU',20) for q in(4,58,112)];p.kutu(b0+d*8,(26,26,20),'KOYU',M.Rotation(math.radians(34),3,'X'),2);p.sil(b0+d*18,b0+d*40,10,'MAVI',18);[p.don(b0+d*(20+k*3),d,[(0,10),(0,11),(1,11),(1,10)],'MAVI',18) for k in range(6)]
    p.don((-10,-104,34),(0,0,1),[(-10,10),(0,13),(22,30),(24,30),(24,28.6),(2,12)],'SARI',4);[p.kutu((-10+q*18,-60,42),(5,5,44),'KOYU') for q in(-1,1)]
    p.dirsek([(-10,60,150),(-10,60,164),(-10,104,164),(-10,104,60),(20,104,60)],3.4,'FOLYO',12);p.dirsek([(24,60,40),(44,60,40),(44,104,40),(62,104,40)],3,'MAVI',12);p.vana((44,82,48),(0,0,1),7,'MAVI');[p.bilezik(q,w,3.4) for q,w in(((-10,60,156),(0,0,1)),((-10,104,100),(0,0,1)),((44,72,40),(0,1,0)))]
    p.govde((40,-20,22),(34,50,86),'BOYA',1.6);p.pano((57.4,-20,92),46,26,g=3,d=4,la=3);p.ekr(1,(57.4,-20,66),(1,0,0),(0,0,1),24,14);p.res('ICE EXTRACTOR',(57.2,-20,46),(1,0,0),(0,0,1),40,7.6);p.izg((57.2,-20,33),(1,0,0),(0,0,1),34,12)
    p.sil((30,20,30),(30,44,30),9,'MAVI',18);[p.don((30,22+k*3,30),(0,1,0),[(0,9),(0,10.4),(1.2,10.4),(1.2,9)],'MAVI',18) for k in range(6)];p.sil((30,44,30),(30,52,30),12,'KOYU',18);p.res('HAZ',(60.2,0,10),(1,0,0),(0,0,1),200,14,.2);[p.boru([(40,-20+k*4,108),(40,-20+k*4,122),(20,20+k*3,140),(-10,46+k*3,146)],.9,('SARI','SIYAH','KIRMIZI')[k],7) for k in range(3)]
    IP(p,95);p.sok('Socket_Pipe_Out',(62,104,40),0);p.sok('Socket_VFX_Steam',(-10,60,152));p.k=[((0,0,11),(120,240,22)),((-10,60,85),(78,78,130)),((40,-20,65),(36,52,88)),((-10,-60,70),(34,110,90))]
def flans(p,a,b,r,u='CELIK',n=18):                         # iki ucu cıvatalı basınç kabı
    a,b=V(a),V(b);d=(b-a).normalized();p.don(a,d,[(0,r*.9),(0,r*1.18),(3,r*1.18),(3,r),((b-a).length-3,r),((b-a).length-3,r*1.18),((b-a).length,r*1.18),((b-a).length,0)],u,n);p.don(a,-d,[(0,r*1.18),(1.6,r*.8),(1.6,0)],'KOYU',n);q=d.orthogonal().normalized();w=d.cross(q)
    [p.viz(a+(q*math.cos(t)+w*math.sin(t))*r*1.02,-d,1.1) for t in[2*pi*k/8 for k in range(8)]]
@var('SM_A9_WT_RO_FiltrationSkid')
def _(p):
    p.cer((0,0,0),(90,170,200),6,'CELIK');p.kutu((0,0,7),(80,160,2),'KOYU')
    for k in range(6): z=28+k*27;flans(p,(38,-60,z),(-36,-60,z) if 0 else (38-74,-60,z),8.5);p.dirsek([(39.6,-60,z),(46,-60,z),(46,-48,z),(46,-48,z+13 if k%2==0 else z-13)],1.7,'CELIK',9)
    for k in range(3): x=22;y=-14+k*24;flans(p,(x,y,196),(x,y,140),7);flans(p,(x,y,72),(x,y,14),7);p.dirsek([(x,y,197.5),(x,y,206),(x-22,y,206)],1.8,'CELIK',9);p.sok('Socket_Filter_Slot%02d'%(k+1),(x,y,140))
    p.dirsek([(0,-24,206),(0,60,206),(0,60,190)],2.6,'MAVI',10);p.kutu((42,10,106),(3,92,44),'GRI',None,.8);[p.gos(k%5,(43.6,-26+k*24,117),(1,0,0),8.4) for k in range(4)];p.ekr(1,(43.8,-16,96),(1,0,0),(0,0,1),22,13);p.ekr(1,(43.8,38,96),(1,0,0),(0,0,1),22,13);[p.dug((43.6,2+k*6,96),(1,0,0),1.6,('MAVI','SIYAH','KIRMIZI')[k]) for k in range(3)];p.lamba((43.6,20,96),(1,0,0),1.1)
    p.sil((-20,58,20),(-20,20,20),12,'MAVI',20);[p.don((-20,24+k*4,20),(0,1,0),[(0,12),(0,13.6),(1.6,13.6),(1.6,12)],'MAVI',20) for k in range(7)];p.sil((-20,58,20),(-20,70,20),16,'KOYU',20);p.dirsek([(-20,64,36),(-20,64,60),(-30,30,60),(-30,-60,60) ,(-30,-60,28)],2.8,'MAVI',10);p.dirsek([(44,-78,28),(52,-78,28),(52,-78,8),(52,60,8)],3,'MAVI',12);p.dirsek([(46,-48,176),(46,-76,176),(46,-76,196),(0,-76,215)],2.6,'MOR',10);p.vana((52,-20,15),(0,0,1),6,'MAVI');p.vana((46,-62,183),(0,0,1),6,'MOR')
    p.res('WATER FILTER',(45.2,0,197),(1,0,0),(0,0,1),28,5.2,.2);p.res('BRINE',(46,-66,166),(1,0,0),(0,0,1),14,2.6,2);[p.kutu((40,q*30,134),(.6,7,12),'BEZ') for q in(-1,1)];IP(p,85);p.sok('Socket_Pipe_In',(52,60,8),90);p.sok('Socket_Pipe_Out',(0,60,190));p.k=[((2,0,104),(100,170,208))]
@var('SM_A9_WT_CondensationUnit')
def _(p):
    p.govde((-8,0,50),(46,90,90),'BOYA',2);[p.izg((-8,q*45.1,95),(0,q,0),(0,0,1),36,60,'KANAT') for q in(-1,1)];p.kutu((16,0,108),(3,80,60),'KOYU');[p.kutu((17.6,0,82+k*3.2),(1.6,76,.5),'ALU') for k in range(17)];p.dirsek([(18,38,136),(22,38,136),(22,-38,136),(22,-38,128)],1.4,'BAKIR',8);[p.dirsek([(20,-37,128-k*9),(20,37,128-k*9),(20,37,123.5-k*9),(20,-37,123.5-k*9),(20,-37,119-k*9)],1.1,'BAKIR',7) for k in range(5)]
    p.kutu((16,0,70),(16,84,3),'CELIK',None,.6);p.kutu((24,0,73),(1.4,84,6),'CELIK');p.don((16,0,68.5),(0,0,-1),[(0,9),(10,3),(14,3),(14,0)],'CELIK',14);p.c.don((16,0,24),(0,0,1),[(0,0),(0,14),(28,14),(28,12)],'BEYAZ',20);p.don((16,0,20),(0,0,1),[(0,15),(4,15),(4,0)],'KOYU',20);p.don((16,0,51),(0,0,1),[(0,15),(4,15),(4,4)],'KOYU',20);p.dirsek([(16,0,20),(16,0,10),(16,50,10)],2,'MAVI',10)
    [p.kutu((x,y*40,25),(5,5,50),'GRI') for x in(-26,8) for y in(-1,1)];p.don((-8,0,140),(0,0,1),[(0,24),(3,24),(3,20),(12,20),(12,18.8),(3,18.8)],'KOYU',22);p.pano((16.4,0,146) if 0 else (15.6,0,58),70,12,g=2,d=2,la=2);p.res('CONDENSER',(15.3,0,139 if 0 else 47.4),(1,0,0),(0,0,1),1,1) if 0 else p.res('CONDENSER',(-8,-45.2,136),(0,-1,0),(0,0,1),30,5.6)
    p.sok('Socket_Pipe_Out',(16,50,10),90);p.sok('Socket_VFX_Drip',(16,0,54));p.sok('Socket_Interact_Player',(70,0,0),180);p.k=[((-4,0,76),(60,92,152))]
@var('SM_A9_WT_StorageTank_Cyl')
def _(p):
    p.tank((0,0,16),45,150,'FIRCA',30,.26,3);[p.kutu((math.cos(a)*40,math.sin(a)*40,12),(9,7,24),'KOYU',Rz(math.degrees(a)),.8) for a in(.78,2.36,3.93,5.5)];p.don((0,0,164),(0,0,1),[(0,15),(3,17),(6,17),(6,0)],'CELIK',20);[p.viz((math.cos(a)*14.5,math.sin(a)*14.5,170),(0,0,1),1.2) for a in[k*pi/4 for k in range(8)]];p.vana((0,0,177),(0,0,1),8,'CELIK')
    p.kutu((45.4,-16,88),(3,9,96),'KOYU',None,.8);p.c.kutu((47.2,-16,88),(1.2,5,88),'BEYAZ');[p.kutu((47.4,-11.6,50+k*19),(.6,1.6,.6),'BEYAZ') for k in range(5)];p.dirsek([(0,34,150),(0,54,150),(0,54,186)],3,'MAVI',12);p.dirsek([(40,18,34),(58,18,34),(58,18,20),(58,40,20)],3,'MAVI',12);p.kol((58,18,40),(1,0,0),11,'MAVI');p.gos(4,(46,14,118),(1,0,0),7);p.gos(0,(12,-44,130),(.26,-.97,0),6)
    p.res('DRINKING WATER',(43.4,14,96),(.95,.3,0),(0,0,1),34,6.4,.6);p.sok('Socket_Pipe_In',(0,54,186));p.sok('Socket_Pipe_Out',(58,40,20),90);p.sok('Socket_Gauge_Level',(47.8,-16,44));p.sok('Socket_Interact_Player',(90,0,0),180);p.k=[((0,0,85),(92,92,170))]
@var('SM_A9_WT_Pump_Assembly')
def _(p):
    p.kutu((0,0,3),(40,80,6),'KOYU',None,1);[p.viz((x*16,y*36,6),(0,0,1),1.6) for x in(-1,1) for y in(-1,1)];p.sil((0,-34,24),(0,6,24),13,'MAVI',22);[p.don((0,-30+k*3.4,24),(0,1,0),[(0,13),(0,14.8),(1.3,14.8),(1.3,13)],'MAVI',22) for k in range(10)];p.sil((0,-39,24),(0,-34,24),12,'KOYU',20);p.kutu((0,-14,40),(14,18,9),'GRI',None,1.2);p.kutu((0,-26,9),(24,8,8),'KOYU');p.kutu((0,0,9),(24,8,8),'KOYU')
    p.sil((0,6,24),(0,14,24),7,'CELIK',14);p.don((0,14,24),(0,1,0),[(0,15),(3,18),(12,18),(15,14),(15,0)],'FIRCA',24);p.kutu((0,20,9),(22,12,10),'FIRCA',None,1);p.don((0,29,24),(0,1,0),[(0,5),(6,5),(6,8),(9,8),(9,0)],'CELIK',16);p.don((0,21,41),(0,0,1),[(0,5),(8,5),(8,8),(11,8),(11,0)],'CELIK',16);p.boru([(0,-14,44),(10,-10,50),(20,-14,30),(20,-20,6)],1,'SIYAH',7);p.gos(0,(13,21,46),(1,0,0),4.4);p.sil((4,21,46),(12,21,46),1,'PIRINC',8)
    p.sok('Socket_Pipe_In',(0,38,24),90);p.sok('Socket_Pipe_Out',(0,21,52));p.sok('Socket_VFX_Leak',(0,32,20));p.k=[((0,0,26),(42,80,52))]
# ================= yaşam desteği
@var('SM_A9_LS_O2_Electrolysis')
def _(p):
    p.cer((0,0,0),(80,130,205),6,'CELIK');p.kutu((0,0,100),(70,120,3),'KOYU',None,.4);p.kutu((36,0,184),(6,118,34),'GRI',None,1);[p.gos(k*2%5,(39.6,-42+k*22,188),(1,0,0),8) for k in range(3)];p.ekr(1,(39.6,34,188),(1,0,0),(0,0,1),24,15);[p.dug((39.4,-44+k*7,173),(1,0,0),1.4,('SIYAH','KIRMIZI','SIYAH','MAVI')[k%4]) for k in range(6)];[p.lamba((39.4,6+k*5,173),(1,0,0),1) for k in range(3)]
    for k in range(18): p.kutu((4,-46+k*2.6,136),(34,1.4,44),'CELIK' if k%2 else 'BAKIR',None,.2)                                                      # hücre yığını
    [p.kutu((4,y,136),(40,3.6,50),'KOYU',None,.8) for y in(-49.6,1.6)];[p.sil((4+a*17,-52,136+b*21),(4+a*17,4,136+b*21),1.1,'CELIK',8) for a in(-1,1) for b in(-1,1)];[p.boru([(24,-49,150-k*28),(32,-49,150-k*28),(32,-54,120),(20,-56,104)],1.4,('KIRMIZI','SIYAH')[k],7) for k in range(2)]
    [p.tank((6,20+k*20,106),8,58,'FIRCA',16,.5,1) for k in range(2)];p.dirsek([(6,20,163),(6,20,170),(6,40,170),(6,40,163)],1.5,'CELIK',8);p.dirsek([(4,1,150),(4,12,150),(4,12,160),(6,20,160)],1.5,'YESIL',8)
    [p.sil((x,-54,z),(x,20,z),11,'FIRCA',20) for x,z in((0,26),(0,60))];[p.don((x,y,z),(0,1,0),[(0,11),(0,12),(3,12),(3,11)],'KOYU',20) for x,z in((0,26),(0,60)) for y in(-44,6)];p.govde((8,42,10),(44,34,56),'KOYU',1.6);p.izg((30.2,42,38),(1,0,0),(0,0,1),28,40,'KANAT');p.dirsek([(0,20,26),(0,26,26),(34,26,26),(34,26,92),(34,-54,92),(10,-54,112)],1.8,'MAVI',9);p.dirsek([(6,40,172),(6,40,212),(6,40,232)],2.4,'YESIL',10);p.dirsek([(-20,-54,26),(-44,-54,26)],2.4,'MAVI',10)
    p.res('OXYGEN GENERATOR',(40.2,0,203),(1,0,0),(0,0,1),32,4.6,.2);p.res('LOCK OUT BEFORE SERVICE',(39.2,0,163 if 0 else 165),(1,0,0),(0,0,1),34,3) if 0 else None;IP(p,80);p.sok('Socket_Pipe_In_Water',(-44,-54,26),180);p.sok('Socket_Pipe_Out_O2',(6,40,232));p.sok('Socket_VFX_Vent',(-30,30,205));p.k=[((0,0,103),(84,130,206))]
@var('SM_A9_LS_CO2_Scrubber')
def _(p):
    p.govde((0,0,8),(70,90,150),'BOYA',2.2);[p.ayak(x*28,y*38,8) for x in(-1,1) for y in(-1,1)];p.kutu((35.4,0,56),(1.4,74,78),'SIYAH')
    for k in range(2):
        z=38+k*36;p.sil((36,-32,z),(36,32,z),14,'FIRCA',24,1);[p.don((36,y,z),(0,1,0),[(0,14),(0,15.2),(4,15.2),(4,14)],'KOYU',24) for y in(-22,18)];p.boru([(50,-6,z),(54,-6,z),(54,6,z),(50,6,z)],1,'SARI',7);p.sok('Socket_Filter_Slot%02d'%(k+1),(36,0,z))
    [p.kutu((36.6,q*41,76),(4,5,130),'GRI',None,.8) for q in(-1,1)];p.pano((36.4,0,132),72,34,g=3,d=4,la=3);p.res('CO2 SCRUBBER',(35.2,0,106),(1,0,0),(0,0,1),50,9.4);p.don((0,0,158),(0,0,1),[(0,24),(4,24),(4,19),(26,19),(26,17.6),(4,17.6)],'CELIK',24);p.kutu((0,0,163),(34,2,1),'KOYU');[p.izg((0,q*45.1,80),(0,q,0),(0,0,1),50,90) for q in(-1,1)];p.dirsek([(-20,-30,158),(-20,-30,176),(-20,-50,176)],3,'SARI',10);[p.boru([(37,q*41,150),(41,q*41,150),(41,q*41,118),(37,q*41,118)],1,'CELIK',7) for q in(-1,1)]
    IP(p,85);p.k=[((4,0,82),(84,92,162))]
@var('SM_A9_LS_EmergencyO2_Rack')
def _(p):
    p.kutu((-4,0,3),(44,112,6),'KOYU',None,1);p.kutu((-22,0,80),(5,108,150),'BOYA',None,1.2)
    for k in range(4):
        y=-39+k*26;u='SARI' if k==3 else 'YESIL';p.don((0,y,6),(0,0,1),[(0,0),(0,8),(3,10.6),(92,10.6),(100,9),(105,5),(107,3)],u,20);p.don((0,y,112),(0,0,1),[(0,3),(5,3),(5,2),(9,2),(9,0)],'PIRINC',10);p.vana((0,y,124),(0,0,1),4.4,'SIYAH');p.boru([(3,y,117),(9,y,120),(6,y,132),(-10,y,138)],.9,'CELIK',7)
    [p.kutu((3,0,z),(27,108,4),'KOYU',None,.8) if 0 else [p.don((0,-39+k*26,z),(0,0,1),[(0,10.6),(0,11.8),(4,11.8),(4,10.6)],'KOYU',20) for k in range(4)] for z in(36,86)];[p.kutu((-13,-39+k*26,z+2),(14,6,4),'KOYU') for z in(36,86) for k in range(4)];p.sil((-10,-50,138),(-10,56,138),2,'CELIK',12);[p.gos(0,(-8,y,146),(1,0,0),5) for y in(-20,20)];p.kol((-8,48,138),(1,0,0),9,'KIRMIZI');p.dirsek([(-10,56,138),(-10,62,138),(-10,62,164)],2,'YESIL',10)
    p.res('EMERGENCY OXYGEN',(-19.4,0,150),(1,0,0),(0,0,1),50,9);IP(p,65);p.sok('Socket_Pipe_Out_O2',(-10,62,164));p.k=[((-4,0,78),(46,112,156))]
@var('SM_A9_LS_ControlConsole')
def _(p):
    c,y,u=konsol(p,160,74,60);r=u.cross(y);mt=M((y,r,u)).transposed()
    for i in range(3):
        for j in range(8): p.dug(c+r*(-70+j*7)+u*(9-i*7),y,1.7,('SIYAH','SIYAH','KIRMIZI','MAVI')[(i+j)%4])
    for j in range(6): p.don(c+r*(-4+j*8)+u*8,y,[(0,2.6),(1,2.6),(3,2.2),(3.2,0)],'SIYAH',14)
    for i in range(4):
        for j in range(10): p.kutu(c+r*(0+j*3.6)+u*(-1-i*3.2),(1.4,2.9,2.6),'GRI',mt,.3)
    [p.lamba(c+r*(48+k*6)+u*8,y,1.2) for k in range(5)];p.kutu(c+r*60-u*3,(3,24,12),'KOYU',mt,.8);[p.dug(c+r*(52+k*8)-u*3+y*1.5,y,2.4,'KIRMIZI' if k==1 else 'SARI') for k in range(3)]
    p.govde((-26,0,98),(18,156,52),'BOYA',2);p.ekr(2,(-16.6,-50,126),(1,0,0),(0,0,1),40,31,2);p.ekr(3,(-16.6,0,126),(1,0,0),(0,0,1),40,31,2);[p.gos(k,(-16.8,34+(k%3)*18,138-(k//3)*22),(1,0,0),7.6) for k in range(6)];p.res('ECLSS 03',(26.2,0,60),(1,0,0),(0,0,1),40,7.6);[p.izg((26.2,q*48,30),(1,0,0),(0,0,1),50,34) for q in(-1,1)];IP(p,80);p.k=[((-4,0,48),(62,160,96)),((-26,0,124),(20,158,54))]
# ================= yemek
@var('SM_A9_FD_PrepCounter')
def _(p):
    p.govde((-2,0,10),(62,150,74),'CELIK',1.4);p.kutu((0,0,87),(70,156,4),'FIRCA',None,.8);p.kutu((-33,0,100),(3,156,24),'FIRCA',None,.6);[p.cek((29,-50+k*50,72),46,18,'CELIK') for k in range(3)];[p.kutu((29.6,-50+k*50,36),(1.6,46,48),'CELIK',None,.6) or p.boru([(30,-32+k*50,44),(33,-32+k*50,44),(33,-32+k*50,30),(30,-32+k*50,30)],.7,'KOYU',6) for k in range(3)];[p.ayak(x*24,y*68,10) for x in(-1,1) for y in(-1,1)]
    p.kutu((6,-40,90),(34,48,2.4),'AHSAP',None,.6);p.kutu((8,-30,91.8),(22,3.6,.5),'CELIK');p.sil((-9,-30,91.8),(-3,-30,91.8),1.3,'SIYAH',8);p.don((4,30,89),(0,0,1),[(0,9),(7,14),(7.6,14),(7.6,13),(1,8.4),(1,0)],'CELIK',22);p.sil((-29,-60,116),(-29,60,116),.9,'CELIK',8);[p.boru([(-28,-50+k*12,116),(-27,-50+k*12,104)],.6,'CELIK',6) or p.kutu((-27,-50+k*12,100),(.6,4,6),'CELIK') for k in range(7)]
    IP(p,75);p.sok('Socket_Crate_In',(0,30,89.4));p.k=[((0,0,46),(70,156,92))]
@var('SM_A9_FD_Fridge_Freezer')
def _(p):
    p.govde((-3,0,6),(66,100,190),'CELIK',2.4);[p.ayak(x*24,y*42,6) for x in(-1,1) for y in(-1,1)]
    for q in(-1,1): p.kutu((32.4,q*24.6,128),(5,47.6,130 if 0 else 126),'BOYA',None,1.6);p.kutu((32.4,q*24.6,36),(5,47.6,54),'BOYA',None,1.6);[p.boru([(35,q*5,z0),(40,q*5,z0),(40,q*5,z1),(35,q*5,z1)],1.3,'CELIK',8) for z0,z1 in((92,140),(44,60))];[p.sil((34,q*48.4,z-5),(34,q*48.4,z+5),1.8,'CELIK',8) for z in(20,56,74,182)]
    p.ekr(1,(35.2,-26,168),(1,0,0),(0,0,1),16,9,.8);p.lamba((35,-12,168),(1,0,0),.9);p.gos(3,(35,26,168),(1,0,0),5.4);p.res('FROZEN FOOD',(35,24.6,40),(1,0,0),(0,0,1),34,6.4);p.izg((30.2,0,199 if 0 else 193),(1,0,0),(0,0,1),80,4) if 0 else p.kutu((0,0,199),(50,84,6),'KOYU',None,1.2);IP(p,85);p.k=[((0,0,101),(76,100,202))]
@var('SM_A9_FD_Dehydrator')
def _(p):
    p.govde((-3,0,8),(54,64,120),'CELIK',2);[p.ayak(x*20,y*26,8) for x in(-1,1) for y in(-1,1)];[p.kutu((24.6,q*29,76),(4,6,86),'BOYA',None,1) for q in(-1,1)];[p.kutu((24.6,0,z),(4,64,6),'BOYA',None,1) for z in(36,116)];p.kutu((23.6,0,76),(1,52,76),'SIYAH');[p.kutu((24.4,0,42+k*8.4),(2,52,1),'CELIK') or p.kutu((24.6,0,44+k*8.4),(1.4,48,1.6),('TURUNCU','YESIL','KIRMIZI')[k%3],None,.5) for k in range(8)]
    [p.sil((26,y,38),(26,y,114),.35,'CELIK',5) for y in range(-24,25,6)];p.boru([(27,26,60),(31,26,60),(31,26,92),(27,26,92)],1.1,'CELIK',8);p.pano((24.8,0,22),56,22,g=1,d=3,la=2);p.don((-3,0,128),(0,0,1),[(0,12),(3,12),(3,8),(30,8),(30,6.8),(3,6.8)],'FOLYO',18);p.res('FOOD DRYER',(24.2,0,124),(1,0,0),(0,0,1),32,6);[p.izg((-3,q*32.1,80),(0,q,0),(0,0,1),36,50,'KANAT') for q in(-1,1)];p.res('CAUTION  HOT',(-3,-32.1,40),(0,-1,0),(0,0,1),30,5.6)
    IP(p,75);p.sok('Socket_Tray_01',(24,0,44));p.k=[((0,0,68),(60,66,132))]
@var('SM_A9_FD_VacuumPacker')
def _(p):
    p.govde((0,0,2),(48,56,22),'CELIK',2);[p.kutu((x*19,y*22,1),(5,5,2),'LASTIK') for x in(-1,1) for y in(-1,1)];p.kutu((-4,0,24.6),(34,48,1.4),'KOYU',None,.6);p.kutu((10,0,26),(3,44,1.6),'PIRINC',None,.3);p.kutu((13.6,0,25.8),(1.4,46,1.6),'LASTIK')
    m=Ry(-52);h=V((-23,0,27));f=lambda a,b,c:h+m@V((a,b,c));[p.kutu(f(20,q*24.6,4),(42,2.4,9),'CELIK',m,.6) for q in(-1,1)];[p.kutu(f(x,0,4),(2.4,51,9),'CELIK',m,.6) for x in(0,40)];p.kutu(f(20,0,8),(38,47,.8),'CELIK',m,.3);p.boru([f(41,-10,5),f(45,-10,5),f(45,10,5),f(41,10,5)],1,'SIYAH',7);[p.sil((-23,y-3,27),(-23,y+3,27),1.8,'CELIK',8) for y in(-18,18)];[p.sil((-16,y*25,23),f(16,y*25,3),.9,'CELIK',8) for y in(-1,1)]
    p.pano((24.6,0,12),50,15,g=1,d=3,la=2);p.res('VACUUM PACKER',(0,-28.2,13),(0,-1,0),(0,0,1),34,6.4);p.kutu((4,6,27.4),(16,24,3),'PLASTIK',None,1.2);IP(p,60);p.k=[((0,0,14),(52,56,28))]
@var('SM_A9_FD_NutritionTerminal')
def _(p):
    p.kutu((-6,0,2),(34,40,4),'KOYU',None,1);p.kutu((-8,0,60),(12,22,114),'BOYA',None,1.6);m=Ry(-16);c=V((2,0,128));p.kutu(c,(7,54,40),'BOYA',m,2.4);p.ekr(3,c+m@V((4,0,2)),m@V((1,0,0)),m@V((0,0,1)),42,28,1.6);[p.dug(c+m@V((3.6,-16+k*8,-16)),m@V((1,0,0)),1.4,('SIYAH','SIYAH','YESIL','SIYAH','KIRMIZI')[k]) for k in range(5)];p.lamba(c+m@V((3.6,23,-16)),m@V((1,0,0)),.9);p.kutu((2,0,96),(16,40,3),'FIRCA',None,.8);p.izg((-1.8,0,50),(1,0,0),(0,0,1),16,40,'KANAT');IP(p,60);p.k=[((-4,0,75),(36,54,150))]
# ================= bitkiler: 11 ürün, 4 aşama; yaprak = iki yüzlü eğri şerit
import random
YP=lambda i,s,t:((i%4+.5+s*.5*.96)/4,1-((i//4)+(250/256.)-t*.9375*.996)/4)
KR=lambda i:[((i%4+.5)/4,1-(i//4+.5)/4)]
def yaprak(g,o,yaw,egim,l,w,i,bk=.9,n=3):                   # o'dan çıkan yaprak; egim: ilk açı, bk: aşağı bükülme
    P=[];o=V(o);a=egim
    for q in range(n+1): P.append((V(o),q/n));o=o+V((math.cos(yaw)*math.cos(a),math.sin(yaw)*math.cos(a),math.sin(a)))*l/n;a-=bk/n
    s=V((-math.sin(yaw),math.cos(yaw),0))*w/2
    for (a1,t1),(a2,t2) in zip(P,P[1:]): g.yuz([a1-s,a1+s,a2+s,a2-s],[YP(i,-1,t1),YP(i,1,t1),YP(i,1,t2),YP(i,-1,t2)])
def ren(g,n0,i):
    for q in range(n0,len(g.f)): g.u[q]=KR(i)*len(g.f[q])
def sap(g,A_,r,i=11,n=5): n0=len(g.f);g.boru(A_,r,'BOYA',n,False);ren(g,n0,i)
def meyve(g,o,r,i,boy=1.,n=7): n0=len(g.f);g.don(V(o)-V((0,0,r*boy)),(0,0,1),[(0,0),(r*boy*.35,r*.75),(r*boy,r),(r*boy*1.65,r*.75),(r*boy*2,0)],'BOYA',n);ren(g,n0,i)
URUN={'Potato':(0,34,'cali'),'Tomato':(1,62,'sirik'),'Lettuce':(2,20,'gobek'),'Spinach':(3,20,'rozet'),'Carrot':(4,30,'rozet'),'Radish':(5,18,'rozet'),'Strawberry':(6,20,'cali'),'Pepper':(7,46,'sirik'),'Cucumber':(8,60,'sirik'),'Herbs':(9,24,'cali'),'DwarfTree':(10,95,'agac')}
def bitki(ad,s):
    i,H,tip=URUN[ad];rr=random.Random(hash(ad)%1 if 0 else sum(map(ord,ad))*7);g=P();f=(.16,.42,.75,1.)[s];h=H*f;yw=lambda:rr.uniform(0,2*pi)
    if s==0: sap(g,[(0,0,0),(0,0,h*.6)],.16);[yaprak(g,(0,0,h*.55),a,.6,3.2+H*.02,2.2,i,.7,2) for a in(0,pi)];return g
    if tip in('rozet','gobek'):
        n={'gobek':(0,10,18,26),'rozet':(0,7,11,15)}[tip][s]
        for q in range(n): t=q/n;yaprak(g,(0,0,.4+t*1.5),q*2.4+rr.uniform(-.2,.2),(.35+1.05*t) if tip=='gobek' else rr.uniform(.8,1.25),h*(1.05-.35*t)*rr.uniform(.85,1.1),h*(.62 if tip=='gobek' else .40),i,1.0 if tip=='gobek' else .8)
        if s==3 and ad in('Carrot','Radish'): meyve(g,(0,0,-.4),1.6 if ad=='Radish' else 1.4,12 if ad=='Radish' else 13,1.)
    elif tip=='cali':
        for q in range((0,4,6,8)[s]):
            a=q*2.4;e=(math.cos(a)*h*.28,math.sin(a)*h*.28,h*rr.uniform(.55,.95));sap(g,[(0,0,0),(e[0]*.5,e[1]*.5,e[2]*.6),e],.28)
            for w in range(4): t=(w+1)/4;yaprak(g,[c*t for c in e],a+rr.uniform(-1.6,1.6),rr.uniform(.0,.7),h*.36,h*.27,i,.8,2)
        if s==3 and ad=='Strawberry': [meyve(g,(math.cos(a)*h*.55,math.sin(a)*h*.55,h*.16),1.3,12,1.25) for a in[k*1.05 for k in range(6)]]
    elif tip=='sirik':
        sap(g,[(0,0,0),(h*.02,0,h*.5),(0,h*.02,h)],.42)
        for q in range((0,7,13,18)[s]): z=h*(.14+.84*q/(0,7,13,18)[s]);l=min(h*.34,15)*rr.uniform(.8,1.1);yaprak(g,(0,0,z),q*2.4,rr.uniform(.1,.6),l,l*.66,i,1.1)
        if s==3:
            for q in range(5):
                a=q*2.5+.6;z=h*(.24+.13*q)
                if ad=='Cucumber': meyve(g,(math.cos(a)*4,math.sin(a)*4,z-4),1.5,15,3.4)
                elif ad=='Pepper': meyve(g,(math.cos(a)*4.4,math.sin(a)*4.4,z),1.9,(12,13,15)[q%3],1.5)
                else: [meyve(g,(math.cos(a)*5+rr.uniform(-1,1),math.sin(a)*5+rr.uniform(-1,1),z-w*2.8),1.6,12 if w<2 else 13) for w in range(3)]
    else:
        sap(g,[(0,0,0),(1,0,h*.25),(0,1,h*.5)],1.6*f,14,7)
        for q in range((0,5,7,9)[s]):
            a=q*2.4;e=V((math.cos(a)*h*.26,math.sin(a)*h*.26,h*rr.uniform(.62,.98)));sap(g,[(0,1,h*rr.uniform(.35,.5)),e*.6+V((0,0,h*.18)),e],.5*f,14)
            for w in range(8): yaprak(g,e*rr.uniform(.72,1.02),yw(),rr.uniform(-.2,.9),h*.15,h*.075,i,.7,2)
        if s==3: [meyve(g,(math.cos(a)*h*.22,math.sin(a)*h*.22,h*rr.uniform(.5,.8)),2.6,12 if q%2 else 13) for q,a in enumerate([k*.9 for k in range(7)])]
    return g
for ad in URUN:
    for s in range(4): A['SM_A9_Crop_%s_S%d'%(ad,s+1)]=(lambda ad,s:lambda p:p.__dict__.update(bitki(ad,s).__dict__))(ad,s)
@var('SM_A9_HY_Crop_Stages_Atlas')
def _(p):                                                 # listedeki tek model: dört aşama yan yana (marul)
    for s in range(4):
        q=bitki('Lettuce',s);n=len(p.v);p.v+=[v+V((0,-30+s*20,0)) for v in q.v];p.f+=[tuple(i+n for i in f) for f in q.f];p.u+=q.u
    p.sok('Socket_Crop_Root',(0,0,0))
@var('SM_A9_Gauge_Needle')
def _(p): p.yuz([(0,-.09,-.2),(0,.09,-.2),(0,.03,.8),(0,-.03,.8)],'SIYAH');p.don((0,0,0),(1,0,0),[(0,.13),(.12,.1),(.12,0)],'SIYAH',10)
# =================================================================== yazma
SAT={r['UE5_MeshName']:r for r in csv.DictReader(open(D+'Belge/Aether9_Asset_Manifest.csv'))}
def kur(ad):
    p=P();A[ad](p);bit='Crop' in ad;O=[(p,'M_A9_Foliage_Atlas' if bit else 'M_A9_Trim_Metal')]
    if p.e.f: O.append((p.e,'M_A9_Screen_LED'))
    if p.c.f: O.append((p.c,'M_A9_Glass_Condensation'))
    if ad=='SM_A9_HY_PipeKit_Spline': O=[(p,'M_A9_Pipe_ColorCoded')]
    h=G();mi=[];ph=set()
    for k,(g,m) in enumerate(O): n=len(h.v);ph|={i+len(h.f) for i in g.__dict__.get('ph',())};h.v+=g.v;h.f+=[tuple(i+n for i in f) for f in g.f];h.u+=g.u;mi+=[k]*len(g.f)
    me=bpy.data.meshes.new(ad);me.from_pydata([(q.x,-q.y,q.z) for q in h.v],[],[f[::-1] for f in h.f]);l=me.uv_layers.new(name='UV0');i=0
    for q in h.u:
        for w in q[::-1]: l.data[i].uv=w;i+=1
    for g,m in O: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    me.polygons.foreach_set('material_index',mi);at=me.attributes.new('pah','INT','FACE');at.data.foreach_set('value',[int(i in ph) for i in range(len(h.f))]);me.update()
    import bmesh
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.004);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=.002)
    if not bit:
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);Y=[(V((a.x,-a.y,a.z)),V((b.x,-b.y,b.z))) for a,b in p.yn]
        for f in bm.faces:                                  # tek başına duran yüzler: baktığı yön bilinir (levha, ekran, saat); ışık şeritleri aşağı bakar
            if all(len(e.link_faces)==1 for e in f.edges):
                c=f.calc_center_bounds();q=min(Y,key=lambda t:(t[0]-c).length_squared,default=None);d=q[1] if q and (q[0]-c).length<.4 else V((0,0,-1)) if f.material_index==1 else None
                if d and f.normal.dot(d)<0: f.normal_flip()
    for f in bm.faces: f.smooth=True
    for e in bm.edges: e.smooth=bit or not(len(e.link_faces)!=2 or e.calc_face_angle(0)>math.radians(38))
    bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(ad,me);bpy.context.collection.objects.link(o)
    # UV1: u = çevre kapanması (AO), v = 1 düz yüz, 0 pah (kenar). Işın izleme, köşe başına.
    bv=BVHTree.FromPolygons([v.co for v in me.vertices],[tuple(q.vertices) for q in me.polygons]);R=random.Random(3);Y=[]
    while len(Y)<20: v=V((R.uniform(-1,1),R.uniform(-1,1),R.uniform(-1,1)));(.1<v.length<1) and Y.append(v.normalized())
    l1=me.uv_layers.new(name='UV1');nk=me.corner_normals;mem={}
    pa=[d.value for d in me.attributes['pah'].data]
    for q in me.polygons:
        c=q.center
        for li in q.loop_indices:
            vi=me.loops[li].vertex_index;n=V(nk[li].vector);k=(vi,round(n.x,1),round(n.y,1),round(n.z,1))
            if k not in mem:
                b=me.vertices[vi].co.lerp(c,.02)+n*.25;a=0.
                for y in Y:
                    y=y if y.dot(n)>0 else -y;hit=bv.ray_cast(b,y,45.)
                    a+=1 if hit[0] is None else min(1,(hit[3]/45.)**.7)
                mem[k]=a/len(Y)
            l1.data[li].uv=(mem[k],0. if pa[q.index] else 1.)
    return p,o,len(me.polygons)
if __name__=='__main__':
    [bpy.data.objects.remove(o,do_unlink=True) for o in list(bpy.data.objects)];mod=sys.argv[1] if len(sys.argv)>1 else 'bak';suz=sys.argv[2] if len(sys.argv)>2 else '';R_={};X=0;OB=[]
    for ad in A:
        if not __import__('re').search(suz,ad): continue
        p,o,n=kur(ad);b=int(SAT[ad]['LOD0_Tris']) if ad in SAT else 1200;R_[ad]=dict(ucgen=n,butce=b,yuva=len(o.data.materials),soket={k:[list(v[0]),v[1]]+list(p.g.get(k,(1.,-1,0.))) for k,v in p.s.items()},kutu=[[list(a),list(c)] for a,c in p.k]);eks=[q for q in SAT[ad]['RequiredSockets'].split(';') if q not in p.s] if ad in SAT else []
        if n>b or eks or(ad in SAT and len(o.data.materials)>int(SAT[ad]['MaxMaterialSlots'])): print('UYARI',ad,n,'/',b,eks,len(o.data.materials))
        if mod=='yaz':
            sec=[o]
            for i,(c,bb) in enumerate(p.k):
                m=bpy.data.meshes.new('c');x,y,z=[q/2 for q in bb];m.from_pydata([(c[0]+a*x,-c[1]+e*y,c[2]+f*z) for a in(-1,1) for e in(-1,1) for f in(-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);u=bpy.data.objects.new('UCX_%s_%02d'%(ad,i),m);bpy.context.collection.objects.link(u);sec.append(u)
            bpy.ops.object.select_all(action='DESELECT');[q.select_set(True) for q in sec];bpy.context.view_layer.objects.active=o;o.data.uv_layers.active=o.data.uv_layers['UV0'];o.data.uv_layers['UV0'].active_render=True
            bpy.ops.export_scene.fbx(filepath=D+'Modeller/%s.fbx'%ad,use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False);[bpy.data.objects.remove(q) for q in sec[1:]]
        OB.append((ad,o))
    json.dump(R_,open(D+'Belge/uretilen.json','w'),indent=0) if mod=='yaz' and not suz else None;print(len(R_),'model',sum(v['ucgen'] for v in R_.values()),'üçgen')
    if mod=='bak': exec(open('Tools/a9_pk_bak.py').read())
