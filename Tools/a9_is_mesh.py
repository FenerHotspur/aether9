# Sanayi makineleri (sahibin resimleri, 2026-12-24): Mars paletli kepçe, Ay tamburlu kazıcı ISRU-1, Mars cevher tesisi. python3 Tools/a9_is_mesh.py [önizleme.jpg]
# cm, Unreal ekseni, +X ön, pivot yerde ya da mafsalda. Oynayan parçalar ayrı model: kol, dirsek, kova, tambur, teker.
import os,sys
_d=os.path.dirname(os.path.abspath(__file__));_a=sys.argv;_arg=_a[1] if len(_a)>1 else '';_s=open(_d+'/a9_mus_mesh.py',encoding='utf-8').read();exec(_s.split('def pist():')[0]);exec(open(_d+'/a9_is_yer.py',encoding='utf-8').read())
ZEYTIN=4;TOZ=7                                          # palet: 0 beyaz 1 çelik 2 koyu 3 altın 4 zeytin 5 siyah 6 sarı 7 toz
SIYAH,SARI=5,6
OB=[]
def bitir(m,ad):
    bpy.ops.object.select_all(action='DESELECT');o=m.yaz(ad);o.name=ad;o.data.materials[0]=bpy.data.materials.new('M_MR_Is');o.select_set(True);OB.append(o)
    bpy.ops.export_scene.fbx(filepath=D+'Modeller/%s.fbx'%ad,use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False);o.data.materials[0].name='bitti_'+ad
def yy(m,P,R,o): yuz(m,P,[px(R,0,0),px(R,1,0),px(R,1,1),px(R,0,1)],o)
def tup(m,P,r,rk=SIYAH,n=8): m.yol([V(p) for p in P],r,rk,n)
def mil(m,x,z,y0,y1,r,rk=KOYU,n=20): m.sil((x,y0,z),(x,y1,z),r,None,rk,n)
def piston(m,a,b,r=5): a,b=V(a),V(b);o=a.lerp(b,.55);m.sil(a,o,r,None,ZEYTIN,14);m.sil(o,b,r*.55,None,CELIK,12);m.sil(o-(b-a).normalized()*3,o+(b-a).normalized()*2,r*1.15,None,KOYU,14)
def plaka(m,K,y0,y1,R,rk=ZEYTIN):                        # XZ düzleminde çokgen, kalınlık y
    o=V((sum(p[0] for p in K)/len(K),(y0+y1)/2,sum(p[1] for p in K)/len(K)));xs=[p[0] for p in K];zs=[p[1] for p in K];u=lambda p:((p[0]-min(xs))/(max(xs)-min(xs)),(p[1]-min(zs))/(max(zs)-min(zs)))
    for y in(y0,y1): yuz(m,[(p[0],y,p[1]) for p in K],[px(R,*u(p)) if R else pal(rk,p[0]*.01) for p in K],o)
    for a,b in zip(K,K[1:]+K[:1]): yuz(m,[(a[0],y0,a[1]),(b[0],y0,b[1]),(b[0],y1,b[1]),(a[0],y1,a[1])],[pal(rk,.2),pal(rk,.3),pal(rk,.5),pal(rk,.4)],o)
# ---------------------------------------------------------------- Mars paletli kepçe: 4,2 m gövde
def palet(m,s):
    y0,y1=s*118-30*1,s*118+30;L=138.;r=40.;zc=43.;K=[(L*t,zc-r) for t in(-1,1)]
    for i in range(3): a,b=-L+i*2*L/3,-L+(i+1)*2*L/3;[yuz(m,[(a,y0,z),(b,y0,z),(b,y1,z),(a,y1,z)],[px('PALET',0,1),px('PALET',0,0),px('PALET',1,0),px('PALET',1,1)],(0,s*118,zc)) for z in(zc-r,zc+r)]
    for e in(-1,1):
        n=10
        for k in range(n):
            t0,t1=[-pi/2+pi*q/n for q in(k,k+1)];P=[(e*(L+r*c_(t)),y,zc+r*s_(t)) for t,y in((t0,y0),(t1,y0),(t1,y1),(t0,y1))];yuz(m,P,[px('PALET',0,k/n),px('PALET',0,(k+1)/n),px('PALET',1,(k+1)/n),px('PALET',1,k/n)],(e*L,s*118,zc),yum=True)
    n=44;tl=4*L+2*pi*r                                    # tırnaklar
    for k in range(n):
        q=k*tl/n
        if q<2*L: p=(-L+q,zc-r);d=(0,-1)
        elif q<2*L+pi*r: t=-pi/2+(q-2*L)/r;p=(L+r*c_(t),zc+r*s_(t));d=(c_(t),s_(t))
        elif q<4*L+pi*r: p=(L-(q-2*L-pi*r),zc+r);d=(0,1)
        else: t=pi/2+(q-4*L-pi*r)/r;p=(-L+r*c_(t),zc+r*s_(t));d=(c_(t),s_(t))
        if d[1]>-.99: a=V((p[0]+d[0]*2.5,y0+1,p[1]+d[1]*2.5));kiris(m,a,a+V((0,58,0)),5 if abs(d[0])<.7 else 5,5,KOYU if k%3 else PAS)
    yo=y1+1 if s>0 else y0-1;yi=y1-9 if s>0 else y0+9
    for y in(yo,): yuz(m,[(-104,y-s*3,24),(104,y-s*3,24),(112,y-s*3,58),(-112,y-s*3,58)],[px('SASI',0 if s>0 else 1,0),px('SASI',1 if s>0 else 0,0),px('SASI',1 if s>0 else 0,1),px('SASI',0 if s>0 else 1,1)],(0,s*90,40))
    for y in(y0+2,y1-2):
        for x in(-L,L): donel(m,(x,y,zc),(0,s,0) if (y-s*118)*s>0 else (0,-s,0),[(-4,32),(0,32),(2,25),(2,0)],lambda a,t:px('DISLI',.5+.46*(1-t)*c_(a*2*pi),.5+.46*(1-t)*s_(a*2*pi)),24)
        for k in range(5): mil(m,-88+k*44,zc-r+11,y-3,y+3,11,KOYU,14)
def kepce():
    m=N();[palet(m,s) for s in(-1,1)]
    kutuR(m,-118,118,-86,86,34,66,{},KOYU);kutuR(m,-150,150,-128,128,86,112,{},ZEYTIN);kiris(m,(-60,-90,60),(-60,90,60),26,20,KOYU);kiris(m,(60,-90,60),(60,90,60),26,20,KOYU);kutuR(m,-110,110,-80,80,64,88,{},KOYU)
    kutuR(m,-152,-40,-126,126,112,206,dict(y='KAPI',Y='KAPI',x='KAPI2'),ZEYTIN)                                  # arka: güç ve elektronik dolabı
    for s in(-1,1): kutuR(m,-34,66,s*126 if s<0 else 34,-34 if s<0 else 126,112,172,dict(x='FOLYO',X='FOLYO',y='FOLYO',Y='FOLYO',Z='FOLYO'),BEYAZ)      # folyolu batarya kutuları
    kutuR(m,-40,96,-34,34,112,164,{},ZEYTIN);kutuR(m,66,148,-120,-52,112,146,{},ZEYTIN);kutuR(m,66,148,52,120,112,146,{},ZEYTIN)
    for s in(-1,1): m.sil((-120,s*70,206),(-120,s*70,238),7,None,CELIK,10);m.sil((-120,s*70,238),(-120,s*70,262),13,None,BEYAZ,18) if s<0 else tup(m,[(-120,70,238),(-120,70,310)],1.1)
    m.sil((-70,40,206),(-70,40,330),7,6,BEYAZ,14);[m.sil((-70+a,40+b,206),(-70,40,250),2.2,None,BEYAZ,8) for a,b in((-26,0),(16,26),(16,-26))]
    kutuR(m,-84,-50,8,72,330,356,dict(X='GOZ'),BEYAZ);m.sil((-50,56,343),(-44,56,343),8,None,SIYAH,16);m.sil((-50,26,343),(-44,26,343),8,None,SIYAH,16)
    for s in(-1,1):
        for z in(182,206): kutuR(m,56,68,s*92-17,s*92+17,z,z+21,dict(X='LAMBA'),KOYU)
        m.sil((62,s*92,172),(62,s*92,184),3,None,CELIK,8);m.sil((150,s*104,99),(154,s*104,99),7,None,BEYAZ,14)
        tup(m,[(-60,s*128,150),(-52,s*140,120),(-20,s*142,104),(12,s*134,110),(24,s*127,126)],4.5,PAS,10)
    for k in range(5): m.sil((-140+k*20,-20,206),(-140+k*20,-20,216+k%2*8),6,None,KOYU if k%2 else CELIK,12)
    tup(m,[(-60,-30,168),(-20,-30,186),(30,-20,184),(80,-24,150)],3.4,PAS,8);tup(m,[(-60,-18,168),(-10,-14,180),(40,-10,176),(84,-12,150)],2.6,SIYAH,8)
    donel(m,(138,0,96),(0,0,1),[(0,38),(18,38),(22,32),(26,0)],lambda a,t:pal(KOYU,a*9),32)                          # kolun döner tablası
    return m
def kol1():                                               # bom: 190 cm, pivot arka mafsal
    m=N();P=[(-6,-14),(60,8),(126,14),(196,-12),(196,12),(120,48),(52,38),(-12,16)]
    plaka(m,P,-13,13,'KOL');mil(m,0,0,-20,20,15);mil(m,190,0,-19,19,13);mil(m,0,0,-24,24,8,CELIK);mil(m,190,0,-22,22,7,CELIK)
    for s in(-1,1): piston(m,(16,s*18,-22),(104,s*18,6),6)
    piston(m,(70,0,54),(168,0,34),6);tup(m,[(0,16,18),(50,18,44),(110,18,52),(176,17,18)],2.6,SIYAH);tup(m,[(0,-16,18),(54,-18,46),(112,-18,54),(178,-17,20)],2.2,PAS);return m
def kol2():                                               # dirsek: 150 cm
    m=N();P=[(-26,10),(0,-13),(150,-9),(158,0),(150,9),(20,22),(-22,26)]
    plaka(m,P,-11,11,'KOL');mil(m,150,0,-18,18,11);mil(m,150,0,-21,21,6,CELIK);piston(m,(24,0,30),(112,0,24),5);m.sil((112,-14,24),(112,14,24),5,None,KOYU,12)
    for s in(-1,1): kiris(m,(112,s*12,24),(150,s*12,30),4,9,CELIK)
    kutuR(m,60,84,11,16,-6,8,{},BEYAZ);return m
def kova():                                               # kova: 84 cm geniş; pivot mafsal
    m=N();n=9;A=[(0+58*c_(t)+14,-44+44*s_(t)) for t in[pi*.62-pi*1.12*k/n for k in range(n+1)]]
    for (x0,z0),(x1,z1),k in zip(A,A[1:],range(n)):
        for ic in(False,True): d=1.4 if ic else 0;yuz(m,[(x0*(1-d*.02),-42+d,z0),(x1*(1-d*.02),-42+d,z1),(x1*(1-d*.02),42-d,z1),(x0*(1-d*.02),42-d,z0)],[px('NERVUR',0,k/n),px('NERVUR',0,(k+1)/n),px('NERVUR',1,(k+1)/n),px('NERVUR',1,k/n)],(14,0,-44),ic,True)
    for s in(-1,1): [plaka(m,A,s*42-1.2*(s>0),s*42+1.2*(s<0),'KOVA',CELIK)]
    x,z=A[-1]
    for k in range(5): y=-36+k*18;kiris(m,(x,y,z),(x-18,y,z-11),7,4,CELIK)
    for s in(-1,1): plaka(m,[(-10,-6),(14,-4),(40,-6),(26,12),(0,12)],s*15-2,s*15+2,None,KOYU)
    mil(m,0,0,-20,20,8);mil(m,22,4,-20,20,6,CELIK);return m
def matkap():                                             # sondaj direği: gövdeye sabit, geriye yatık durur
    m=N();kutuR(m,-13,13,-15,15,0,250,dict(X='RAY'),ZEYTIN);kutuR(m,-19,19,-20,20,244,262,{},ZEYTIN);kutuR(m,-19,19,-20,20,-10,6,{},ZEYTIN)
    m.sil((26,0,112),(26,0,150),13,None,ZEYTIN,20);m.sil((26,0,150),(26,0,176),9,None,CELIK,16);m.sil((26,0,112),(26,0,-4),4.5,None,CELIK,14);m.sil((26,0,-4),(26,0,-20),5,1.,KOYU,12);kutuR(m,10,30,-17,17,120,142,{},KOYU)
    tup(m,[(30,8,176),(40,24,196),(20,34,190),(0,28,150),(-8,18,90)],3.2,PAS,10);return m
# ---------------------------------------------------------------- Ay kazıcısı ISRU-1: tekerler ±114, ±92, 41 (AA9BaseSite::PoseBot)
def isru():
    m=N();kutuR(m,-86,96,-46,46,74,112,dict(y='ISRU',Y='ISRU'),BEYAZ);kutuR(m,-86,96,-46,46,112,114,{},BEYAZ)
    P=[(-70,74),(90,74),(60,46),(-40,46)];plaka(m,P,-38,38,None,BEYAZ);kutuR(m,96,110,-44,-6,72,108,dict(X='MLI',y='MLI',Y='MLI',Z='MLI2'),ALTIN);kutuR(m,96,110,6,44,72,108,dict(X='MLI',y='MLI',Y='MLI',Z='MLI2'),ALTIN)
    kutuR(m,-46,30,-26,26,114,140,dict(X='MLI',x='MLI',y='MLI',Y='MLI',Z='MLI'),ALTIN)
    for s in(-1,1):
        for x in(-114,114):
            e=1 if x>0 else -1;m.sil((x*.62,s*46,92),(x,s*70,41),5,4,CELIK,12);m.sil((x*.92,s*46,66),(x,s*70,41),3.5,None,CELIK,10);piston(m,(x*.45,s*48,104),(x*.93,s*66,52),4);m.sil((x,s*62,41),(x,s*78,41),14,None,KOYU,20);m.sil((x*.55,s*44,92),(x*.55,s*50,92),12,None,CELIK,20)
        A=[(-80,72),(-80,40),(-30,70),(-30,42),(30,70),(30,42),(80,72)];[kiris(m,(A[i][0],s*50,A[i][1]),(A[i+1][0],s*50,A[i+1][1]),3.4,3.4,CELIK) for i in range(6)];kiris(m,(-84,s*50,74),(84,s*50,74),4,4,CELIK);kiris(m,(-84,s*50,40),(84,s*50,40),4,4,CELIK)
        kutuR(m,88,98,s*36-9,s*36+9,116,128,{},CELIK);m.sil((98,s*36,122),(99.5,s*36,122),5,None,BEYAZ,12)
        m.sil((86,s*9,96),(86,s*24,96),15,None,KOYU,24);m.sil((-80,s*9,100),(-80,s*24,100),15,None,KOYU,24)
        tup(m,[(80,s*20,112),(96,s*20,124),(112,s*18,112),(122,s*14,92)],1.5,3,6)
    m.sil((62,0,114),(62,0,178),5,None,BEYAZ,16);kutuR(m,54,72,-9,9,164,182,{},BEYAZ);kutuR(m,50,76,-34,34,184,200,dict(X='GOZ2'),BEYAZ);m.sil((62,0,200),(62,0,212),9,None,CELIK,20);m.sil((62,0,212),(62,0,222),8,None,SIYAH,20);m.sil((62,0,222),(62,0,226),8.5,None,CELIK,20)
    for y in(-22,22): m.sil((76,y,192),(80,y,192),5,None,SIYAH,14)
    m.sil((-10,34,114),(-10,34,250),1.,None,SIYAH,6);m.sil((-58,-20,114),(-58,-20,166),3,None,BEYAZ,10);e=V((.4,-.5,.76)).normalized();donel(m,V((-58,-20,170)),e,[(0,3),(4,16),(12,28)],lambda a,t:pal(BEYAZ,a*3),28,ic=True);donel(m,V((-58,-20,169)),e,[(0,3),(4,16),(12,28)],lambda a,t:pal(CELIK,a*3),28);m.sil(V((-58,-20,170)),V((-58,-20,170))+e*22,1,None,KOYU,6)
    m.sil((-76,30,114),(-76,30,160),2,None,BEYAZ,8);return m
def isrukol():                                            # tambur kolu, pivot omuz, ucu +X 124
    m=N();plaka(m,[(-10,-13),(40,-9),(124,-9),(132,0),(124,9),(40,13),(-10,13)],-7,7,None,BEYAZ);mil(m,0,0,-9,9,17,KOYU,24);mil(m,0,0,-10.5,10.5,9,CELIK);mil(m,124,0,-13,13,13,KOYU,24)
    for s in(-1,1): piston(m,(4,s*10,18),(90,s*10,10),3.6)
    tup(m,[(0,0,18),(40,0,24),(90,0,16),(120,0,12)],1.6,3,6);return m
def tambur():                                             # iki yarım tambur, mil boyunca y; yarıçap 40
    m=N()
    for s in(-1,1):
        Y0,Y1=(16,66);donel(m,(0,0,0),(0,s,0),[(Y0,37),(Y1,37)],lambda a,t:px('TAMBUR',tk(a*4),t*.96+.02),36)
        for y in(Y0,28.5,41,53.5,Y1): donel(m,(0,0,0),(0,s,0),[(y-.8,36.5),(y-.8,40.5),(y+.8,40.5),(y+.8,36.5)],lambda a,t:pal(CELIK,a*7),36)
        donel(m,(0,0,0),(0,s,0),[(Y1+.9,40),(Y1+2.2,39),(Y1+2.2,0)],lambda a,t:px('TKAPAK',.5+.49*min(1,(1-t)*1.03)*c_(a*2*pi),.5+.49*min(1,(1-t)*1.03)*s_(a*2*pi)),36);donel(m,(0,0,0),(0,-s,0),[(-Y0,37),(-Y0,0)],lambda a,t:pal(KOYU,a*5),30)
        for j in range(4):                                # kepçe ağızları ve dişler, helis
            for k in range(3):
                a=k*2*pi/3+j*.52+(0 if s>0 else .3);y=s*(22+j*12.5);r=V((c_(a),0,s_(a)));t=V((-s_(a),0,c_(a)));o=V((0,y,0));kiris(m,o+r*37+V((0,-5.5,0)),o+r*37+V((0,5.5,0)),12,3,KOYU);[m.sil(o+r*38+t*3+V((0,q,0)),o+r*46+t*9+V((0,q,0)),1.6,.7,CELIK,6) for q in(-4,0,4)]
    mil(m,0,0,-17,17,8,CELIK);return m
def isruteker():                                          # elek örgülü metal teker, yarıçap 41, eni 26
    m=N();donel(m,(0,-13,0),(0,1,0),[(0,38),(0,41),(26,41),(26,38)],lambda a,t:px('LASTIK',t*.72+.02,tk(a*6)),40)
    for s in(-1,1): donel(m,(0,0,0),(0,s,0),[(13,41),(13.2,39),(11,0)],lambda a,t:px('TEKER',.5+.485*(1-t)*c_(a*2*pi),.5+.485*(1-t)*s_(a*2*pi)),36)
    for k in range(20): a=k*pi/10;r=V((c_(a),0,s_(a)));kiris(m,r*41.5+V((0,-12,0)),r*41.5+V((0,12,0)),2.5,2.5,CELIK)
    mil(m,0,0,-15,15,9,KOYU);return m
# ---------------------------------------------------------------- Mars cevher tesisi: kırıcı, kapalı bant, silolar, çadır atölye
def tesis():
    m=N()
    kutuR(m,-1010,-770,-110,110,190,200,{},CELIK);[kiris(m,(x,y,-30),(x,y,195),16,16,KOYU) for x in(-1000,-780) for y in(-100,100)];[kiris(m,(-1000,y,10),(-780,y,190),8,8,CELIK) for y in(-100,100)]
    P=[V(p) for p in((-1000,-100,420),(-780,-100,420),(-780,100,420),(-1000,100,420))];Q=[V(p) for p in((-930,-40,230),(-850,-40,230),(-850,40,230),(-930,40,230))]
    for i in range(4): q=[Q[i],Q[(i+1)%4],P[(i+1)%4],P[i]];yy(m,q,'HUNI',(-890,0,330));yuz(m,q,[px('HUNI',.1,.1),px('HUNI',.9,.1),px('HUNI',.9,.9),px('HUNI',.1,.9)],(-890,0,330),True)
    kutuR(m,-960,-820,-70,70,200,240,{},SARI);m.sil((-890,-90,218),(-890,-74,218),44,None,KOYU,26);m.sil((-890,-94,218),(-890,-90,218),14,None,CELIK,14)
    for y in(-108,108): tup(m,[(-1006,y,200),(-1006,y,290),(-774,y,290),(-774,y,200)],2.4,SARI)
    a,b=V((-800,0,150)),V((0,0,560));d=(b-a).normalized();y=V((0,1,0));z=d.cross(y)*-1                            # kapalı bant
    donel(m,a,d,[(0,34),((b-a).length,34)],lambda q,t:px('BANT',tk(t*6),.45+.5*tk(q*2)),20)
    for s in(-1,1): p=y*s*36-V((0,0,46));kiris(m,a+p,b+p,7,7,KOYU);[kiris(m,a.lerp(b,k/14)+y*s*36-V((0,0,46)),a.lerp(b,(k+.5)/14)+y*s*34,4,4,CELIK) for k in range(14)]
    for t in(.28,.55,.80):
        q=a.lerp(b,t);[kiris(m,(q.x,s*44,-30),(q.x,s*36,q.z-40),10,10,KOYU) for s in(-1,1)];n=int((q.z-60)//110)
        for k in range(n): kiris(m,(q.x,-43,k*110),(q.x,43,k*110+110),5,5,CELIK)
    kutuR(m,-70,70,-70,70,500,630,dict(x='KASA',X='KASA',y='KASA',Y='KASA'),BEYAZ);[kiris(m,(x,yq,-30),(x,yq,500),14,14,KOYU) for x in(-62,62) for yq in(-62,62)];[kiris(m,(-62,yq,20+k*160),(62,yq,180+k*160),6,6,CELIK) for yq in(-62,62) for k in range(3)]
    for i,(x,yq,r,h) in enumerate(((230,-70,78,620),(230,110,78,620),(410,-60,58,430),(410,90,58,430))):            # silolar
        donel(m,(x,yq,0),(0,0,1),[(90,16),(170,r),(170+h*.72,r)],lambda q,t:px('SILO',tk(q*4+.1)*.62+.02,t),32);donel(m,(x,yq,0),(0,0,1),[(170+h*.72,r),(170+h*.72+26,r*.72),(170+h*.72+34,0)],lambda q,t:pal(CELIK,q*6),32)
        for k in range(4): an=k*pi/2+pi/4;e=V((c_(an),s_(an),0))*r*.95;kiris(m,V((x,yq,-30))+e,V((x,yq,190))+e,10,10,KOYU)
        zt=170+h*.72+30;tup(m,[(x,yq,zt-6),(x,yq,zt+46),(x+18,yq,zt+66),(x+r+4,yq,zt+66),(x+r+22,yq,zt+46),(x+r+22,yq,110)],9,CELIK,12)
        for s in(-1,1): m.sil((x-r-8,yq+s*14,60),(x-r-8,yq+s*14,170+h*.72+40),1.8,None,SARI,6)
        for k in range(int(h*.72/34)): m.sil((x-r-8,yq-14,170+k*34),(x-r-8,yq+14,170+k*34),1.4,None,SARI,6)
    donel(m,(66,0,560),V((164,-70,40)).normalized(),[(0,22),(176,22)],lambda q,t:pal(CELIK,q*5),16);donel(m,(66,0,560),V((164,110,40)).normalized(),[(0,22),(200,22)],lambda q,t:pal(CELIK,q*5),16)
    for yq in(-420,-760):                                # folyolu atölyeler
        X0,X1=(-420,260);hw=130;Pq=[(-hw,20),(-hw,190),(-hw+52,262),(hw-52,262),(hw,190),(hw,20)]
        for k in range(4):
            xa,xb=X0+(X1-X0)*k/4,X0+(X1-X0)*(k+1)/4
            for (ya,za),(yb,zb),R in((Pq[0],Pq[1],'CADIR' if k%2==0 else 'FOLYO'),(Pq[1],Pq[2],'FOLYO'),(Pq[2],Pq[3],'FOLYO'),(Pq[3],Pq[4],'FOLYO'),(Pq[4],Pq[5],'FOLYO' if k%2==0 else 'CADIR')): yuz(m,[(xa,yq+ya,za),(xb,yq+ya,za),(xb,yq+yb,zb),(xa,yq+yb,zb)],[px(R,0,0),px(R,1,0),px(R,1,1),px(R,0,1)] if ya<0 or ya==yb else [px(R,0,1),px(R,1,1),px(R,1,0),px(R,0,0)],((X0+X1)/2,yq,140))
        for k in range(5): xa=X0+(X1-X0)*k/4;[kiris(m,(xa,yq+p[0],p[1]),(xa,yq+q[0],q[1]),9,9,KOYU) for p,q in zip(Pq,Pq[1:])];[m.sil((xa,yq+s*hw*.9,-30),(xa,yq+s*hw*.9,24),9,None,KOYU,10) for s in(-1,1)]
        for x in(X0,X1): yuz(m,[(x,yq+p[0],p[1]) for p in Pq],[px('FOLYO',(p[0]+hw)/2/hw,(p[1]-20)/242) for p in Pq],((X0+X1)/2,yq,140))
        kutuR(m,X0-60,X0,yq-52,yq+52,20,226,dict(x='KAPI'),BEYAZ);[kutuR(m,X0-60-(k+1)*28,X0-60-k*28,yq-40,yq+40,10-k*9-4,14-k*9,{},CELIK) for k in range(4)]
    donel(m,(-80,-630,120),(0,1,0),[(0,62),(80,62)],lambda q,t:px('FOLYO',tk(q*3),t),20)
    for k in range(6):                                    # güneş sırası
        x=700+k*0;yq=-900+k*330;q0,q1=V((620,yq,60)),V((760,yq,190));w=V((0,150,0));yuz(m,[q0-w,q0+w,q1+w,q1-w],[px('PANO',0,.35),px('PANO',1,.35),px('PANO',1,1),px('PANO',0,1)],(690,yq,-300));yuz(m,[q0-w,q0+w,q1+w,q1-w],[pal(KOYU,.3)]*4,(690,yq,500));[kiris(m,(700,yq+s*120,-30),(700,yq+s*120,132),7,7,CELIK) for s in(-1,1)]
    for yq in(330,430): kutuR(m,-300,-60,yq-45,yq+45,2,96,dict(x='KASA',X='KASA',y='KASA',Y='KASA'),PAS)
    return m
def siper():                                              # kazı yerinin çevresindeki toprak seti: at nalı, ağzı -X'e
    m=N();n=30;rg=__import__('random').Random(4);H=[]
    for k in range(n+1):
        a=-pi*.78+pi*1.56*k/n;q=min(1,min(k,n-k)/5);h=(26+rg.uniform(-5,7))*q;H.append([V((c_(a)*r,s_(a)*r*1.15,z)) for r,z in((92,-22),(112,h*.45),(128+rg.uniform(-5,5),h),(150,h*.55),(186+rg.uniform(-10,10),-22))])
    for k in range(n):
        for j in range(4): yuz(m,[H[k][j],H[k+1][j],H[k+1][j+1],H[k][j+1]],[(p.x/200,p.y/200) for p in(H[k][j],H[k+1][j],H[k+1][j+1],H[k][j+1])],(V((H[k][2].x*.99,H[k][2].y*.99,-60))),False,True)
    return m
for ad,f in dict(Kepce=kepce,KepceKol1=kol1,KepceKol2=kol2,Kova=kova,Matkap=matkap,Isru=isru,IsruKol=isrukol,IsruTambur=tambur,IsruTeker=isruteker,Tesis=tesis).items(): bitir(f(),'SM_IS_'+ad)
m=siper();bpy.ops.object.select_all(action='DESELECT');o=m.yaz('SM_IS_Siper');o.name='SM_IS_Siper';o.data.materials[0]=bpy.data.materials.new('M_MR_Toprak');o.select_set(True);bpy.ops.export_scene.fbx(filepath=D+'Modeller/SM_IS_Siper.fbx',use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False);OB.append(o)
for o in OB: print(o.name,sum(len(p.vertices)-2 for p in o.data.polygons),[round(v) for v in o.dimensions])
if _arg:
    a=bpy.data.materials.new('goster');a.use_nodes=True;Nn=a.node_tree;t=Nn.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(D+'Doku/T_MU_Is.png');B=Nn.nodes['Principled BSDF'];Nn.links.new(t.outputs[0],B.inputs['Base Color']);B.inputs['Roughness'].default_value=.55
    O={o.name[6:]:o for o in OB};E=__import__('mathutils').Euler
    for o in OB:
        if o.name!='SM_IS_Siper': o.data.materials[0]=a
    def yer(o,p,r=(0,0,0)): o.location=p;o.rotation_euler=E(r)
    def kop(n,p,r=(0,0,0)): q=O[n].copy();bpy.context.scene.collection.objects.link(q);yer(q,p,r)
    b,d2,kv=-.62,.72,-.2;p0=V((138,0,138));p1=p0+V((190*c_(-b),0,190*s_(-b)));p2=p1+V((150*c_(d2),0,-150*s_(d2)));yer(O['KepceKol1'],p0,(0,b,0));yer(O['KepceKol2'],p1,(0,d2,0));yer(O['Kova'],p2,(0,kv,0));yer(O['Matkap'],(100,-62,146),(0,-.5,0))
    q=V((0,700,0));yer(O['Isru'],q);yer(O['IsruKol'],q+V((86,0,96)),(0,.46,0));yer(O['IsruTambur'],q+V((86+124*c_(.46),0,96-124*s_(.46))));kop('IsruKol',q+V((-80,0,100)),(0,.15,pi));kop('IsruTambur',q+V((-80-124*c_(.15),0,100-124*s_(.15)+38)));yer(O['IsruTeker'],q+V((114,92,41)));[kop('IsruTeker',q+V((x,y,41))) for x,y in((-114,92),(114,-92),(-114,-92))]
    yer(O['Tesis'],(-2600,400,0),(0,0,1.0));yer(O['Siper'],(500,0,0))
    S=bpy.context.scene;bpy.ops.mesh.primitive_plane_add(size=30000);g=bpy.context.object;gm=bpy.data.materials.new('g');gm.use_nodes=True;gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.34,.18,.10,1);g.data.materials.append(gm)
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.38,.32,1)
    l=bpy.data.lights.new('l','SUN');l.energy=3.2;lo=bpy.data.objects.new('l',l);lo.rotation_euler=(math.radians(50),0,math.radians(35));S.collection.objects.link(lo)
    c=bpy.data.cameras.new('c');c.clip_end=99999;co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;S.render.engine='CYCLES';S.cycles.samples=20;S.cycles.use_denoising=False;S.render.resolution_x=1100;S.render.resolution_y=700;S.view_settings.view_transform='Standard'
    for i,(p,h,f) in enumerate((((620,-560,260),(110,0,150),36),((480,1120,230),(0,700,95),38),((-1300,2400,900),(-2600,300,260),34))): c.lens=f;co.location=p;co.rotation_euler=(V(h)-V(p)).to_track_quat('-Z','Y').to_euler();S.render.filepath=_arg.replace('.jpg','%d.jpg'%i);S.render.image_settings.file_format='JPEG';bpy.ops.render.render(write_still=True)
