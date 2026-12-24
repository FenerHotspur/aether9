# Sahibin bilim paketindeki sekiz birim, gerçek hacimle (cm). -X ön yüz, pivot tabanın ortası. python3 Tools/a9_lab_mesh.py [önizleme.jpg]
import os,sys,json,random
_d=os.path.dirname(os.path.abspath(__file__));exec(open(_d+'/a9_alet_mesh.py',encoding='utf-8').read().split('# --- osiloskop')[0])
L=os.path.dirname(_d)+'/Kaynak_Varliklar/Lab/';YER=json.load(open(L+'Doku/yer.json'));V=Vector
def rk(R): return ((R[0]+2)/1024,(R[0]+R[2]-2)/1024,1-(R[1]+2)/1024,1-(R[1]+R[3]-2)/1024)
def lev(m,P,R):                                            # P: SolÜst, SağÜst, SağAlt, SolAlt (önden bakınca)
    u0,u1,v0,v1=rk(R);f=m.b.faces.new([m.b.verts.new(V(p)) for p in P])
    for l,uv in zip(f.loops,((u0,v0),(u1,v0),(u1,v1),(u0,v1))): l[m.uv].uv=uv
def prizma(m,K,y0,y1,yuz,yan=None,yanK=None):
    """K: kesit (x,z), ön alttan başlayıp yukarı ve arkaya; yuz[i]: i. kenarın dokusu (None = boş)"""
    n=len(K)
    for i in range(n):
        R=yuz[i] if i<len(yuz) else None
        if R is None: continue
        (x0,z0),(x1,z1)=K[i],K[(i+1)%n];lev(m,[(x1,y0,z1),(x1,y1,z1),(x0,y1,z0),(x0,y0,z0)],R)
    if yan:
        u0,u1,v0,v1=rk(yan);X=[k[0] for k in K];Z=[k[1] for k in K];a,b,c,d=min(X),max(X),min(Z),max(Z)
        for y,ters in((y1,0),(y0,1)):
            f=m.b.faces.new([m.b.verts.new((x,y,z)) for x,z in(K if ters else K[::-1])])
            for l in f.loops: q=(l.vert.co.x-a)/(b-a);l[m.uv].uv=(u0+(u1-u0)*(1-q if ters else q),v1+(v0-v1)*(l.vert.co.z-c)/(d-c))
def tup(R):                                                # silindir çevresine doku
    u0,u1,v0,v1=rk(R);return lambda z0,z1,c,rad:(lambda p,n:(u0+(u1-u0)*(.5+.5*math.sin(math.atan2(p.y-c[1],-(p.x-c[0]))/2*1.0)),v1+(v0-v1)*(p.z-z0)/(z1-z0)) if abs(n.z)<.7 else (u0+.4*(u1-u0),v0-.1*(v0-v1)))
def K_(m,*b,**k): m.kutu(*b,k.pop('r',.6),k,2)
def cam_kubbe(m,c,r,h,n=28):
    P=[(r,0),(r,h*.55)]+[(r*math.cos(a),h*.55+h*.45*math.sin(a)) for a in(.35,.7,1.05,1.35)]+[(0.01,h)]
    for (a,z),(b,w) in zip(P,P[1:]): m.sil((c[0],c[1],c[2]+z),(c[0],c[1],c[2]+w),a,b,CELIK,n)
def ciz(ad,m,cam=None):
    for e,x in(('',m),('Cam',cam)):
        if x is None: continue
        o=x.yaz('Lab'+ad+e);o.name='SM_LB_'+ad+e;o.data.materials[0]=bpy.data.materials.get('M_IV_Cam' if e else 'M_LB_'+ad) or bpy.data.materials.new('M_IV_Cam' if e else 'M_LB_'+ad);o['ad']=ad;O.append(o)
rg=random.Random(4)
def bacak(m,x,y,z,g=4,rkk=KREM): K_(m,x-g,x+g,y-g,y+g,0,z,rk=rkk);K_(m,x-g-3,x+g+3,y-g-3,y+g+3,0,1.6,rk=CELIK,r=.3)
def sise(m,x,y,z,r=3.2,h=11,c=KEHRI): m.sil((x,y,z),(x,y,z+h),r,None,c,14);m.sil((x,y,z+h),(x,y,z+h+2),r,r*.45,c,14);m.sil((x,y,z+h+2),(x,y,z+h+4.5),r*.5,None,BAK,12)
# ---------------- biyoloji: tezgâh + eldivenli kabin
Y=YER['Bio'];m=M()
for x in(-32,32):
    for y in(-96,34,96): bacak(m,x,y,84)
K_(m,-36,36,-100,38,84,89,ust=Y['krem'],on=Y['krem'],yan=Y['krem']);K_(m,30,36,-100,38,89,176,on=Y['krem'],ust=Y['krem'],yan=Y['krem'])
for z in(20,): K_(m,-33,33,-98,-94,z,z+5,rk=KREM);K_(m,-33,33,94,98,z,z+5,rk=KREM);K_(m,30,34,-96,96,z,z+5,rk=KREM)
K_(m,-10,33,-90,30,26,82,on=Y['yesil'],yan=Y['yesil'],ust=Y['yesil'])
for k in range(2): K_(m,-34.5,20,-84+k*44,-44+k*44,72,84,on=Y['cekmece'],yan=Y['yesil'],ust=Y['yesil'],r=.4)
K_(m,-33,33,42,98,30,86,on=Y['krem'],yan=Y['krem'],ust=Y['krem'])
prizma(m,[(-36,86),(-36,122),(-12,158),(-12,204),(36,204),(36,86)],38,100,[Y['eldiven'],Y['cam'],Y['ust'],Y['krem'],Y['krem']],Y['krem'])
for y in(38.4,99.6): m.yol([(-36.2,y,86),(-36.2,y,122),(-12.2,y,158),(-12.2,y,204),(36,y,204)],1.0,KREM,8)
K_(m,13,31,-98,36,128,130.5,rk=KREM)                       # raf
for k in range(3): y=-84+k*17;m.sil((21,y,130.5),(21,y,133.5),7,None,CELIK,20);lev(m,[(27,y-6.4,133.7),(27,y+6.4,133.7),(15,y+6.4,133.7),(15,y-6.4,133.7)],Y['petri'])
K_(m,15,27,-28,28,130.5,132,rk=CELIK);K_(m,15,27,-28,28,137,138,rk=CELIK)
for k in range(12): x=18 if k%2 else 24;y=-24+(k//2)*9.4;m.sil((x,y,131),(x,y,147),1.5,None,(KEHRI,HAKI,KREM)[k%3],10);m.sil((x,y,147),(x,y,150),1.6,None,PIRINC,10)
K_(m,8,29,-98,-58,92,122,on=Y['pano'],yan=Y['krem'],ust=Y['krem']);prizma(m,[(-14,89.2),(-3,102),(7,102),(7,89.2)],-97,-62,[Y['egik'],Y['krem'],Y['krem']],Y['krem'])
t=tup(Y['kultur2'])
for y in(-30,-4):
    m.sil((14,y,89),(14,y,97),10.5,None,CELIK,24);m.sil((14,y,97),(14,y,120),8.6,None,uv=t(97,120,(14,y),8.6),n=24);m.sil((14,y,120),(14,y,125),10,None,CELIK,24);m.sil((14,y,125),(14,y,128),4,2,CELIK,16)
K_(m,16,30,14,34,94,114,on=Y['ekran'],yan=Y['krem'],ust=Y['krem'])
# mikroskop
K_(m,-22,2,-46,-32,89,92.5,rk=BAK,r=1.2);m.yol([(-2,-39,92),(1,-39,100),(1,-39,110),(-6,-39,117)],2.6,KREM,10);K_(m,-19,-4,-45,-33,100,101.5,rk=BAK,r=.3);m.sil((-11,-39,103),(-11,-39,113),2.2,3.4,CELIK,16);m.sil((-11,-39,113),(-11,-39,118),4.4,None,KREM,18)
for s in(-1,1): m.sil((-11,-39+s*2,117),(-21,-39+s*3,125),1.8,None,BAK,12);m.sil((0,-39+s*5,97),(0,-39+s*8,97),2.6,None,BAK,16,.08)
ciz('Bio',m)
# ---------------- kimya: çeker ocak
Y=YER['Kimya'];m=M();cm=M()
K_(m,-30,38,-105,-62,8,86,on=Y['sol'],yan=Y['metal'],ust=Y['metal']);K_(m,-30,38,35,105,8,86,on=Y['sag'],yan=Y['yan'],ust=Y['metal']);K_(m,-26,36,-103,103,0,8,rk=BAK)
K_(m,-33,38,-106,-60,86,89,rk=CELIK);K_(m,-33,38,33,106,86,89,rk=CELIK);K_(m,8,36,-62,35,8,82,on=Y['diz'],yan=Y['metal'],ust=Y['metal'])
K_(m,20,38,-105,105,89,196,on=Y['metal'],yan=Y['yanust'],ust=Y['metal'],r=3);lev(m,[(19.8,40,190),(19.8,104,190),(19.8,104,92),(19.8,40,92)],Y['arka']);lev(m,[(19.8,-103,190),(19.8,-64,190),(19.8,-64,92),(19.8,-103,92)],[Y['arka'][0]+Y['arka'][2]//2,Y['arka'][1],Y['arka'][2]//2-4,Y['arka'][3]//2])
prizma(m,[(-34,80),(-34,90),(-31,104),(-18,164),(-6,180),(20,184),(20,80)],-62,35,[Y['onluk'],Y['alt'],Y['sash'],Y['metal'],Y['metal'],None],Y['metal'])
lev(m,[(-10,35.3,160),(16,35.3,160),(16,35.3,95),(-27,35.3,95)],Y['pencere']);lev(m,[(16,-62.3,160),(-10,-62.3,160),(-27,-62.3,95),(16,-62.3,95)],Y['pencere'])
for y in(-62,35): m.yol([(-34.5,y,80),(-34.5,y,90),(-31.5,y,104),(-18.5,y,164),(-6,y,181)],2.0,CELIK,8)
for y in(-56,29): m.yol([(-30,y,112),(-34,y,114),(-29,y,132),(-24.5,y,134)],1.2,CELIK,8)
m.sil((-34.6,-62,90),(-34.6,35,90),1.6,None,CELIK,10)
K_(m,-22,6,46,78,89,103,on=Y['isitici'],yan=Y['metal'],ust=Y['metal'],r=1.4);m.sil((-8,62,103),(-8,62,106),12,11,CELIK,28);m.sil((-8,62,106),(-8,62,110),2.4,None,BAK,14)
for k in range(4): sise(m,30-k*9.5,109.5,72,3.6,12,(KIRMIZI,KEHRI,HAKI,KREM)[k])
K_(m,-6,36,105,114.5,70,71.5,rk=CELIK);m.yol([(-6,114,79),(36,114,79)],.6,CELIK,6)
for k in range(3): sise(m,-8+k*10,-90+k*5,89,3.4,11,(KREM,KEHRI,HAKI)[k])
ciz('Kimya',m)
# ---------------- fizik
Y=YER['Fizik'];m=M();cm=M()
for x in(-28,28):
    for y in(-48,48): m.sil((x,y,0),(x,y,2),9,None,CELIK,20);m.sil((x,y,2),(x,y,9),5.5,None,BAK,18)
prizma(m,[(-38,9),(-38,72),(-14,112),(38,112),(38,9)],-58,58,[Y['on'],Y['egim'],Y['mavi'],Y['mavi'],Y['mavi']],Y['yan'])
for y in(-58,58): m.yol([(-38,y,9),(-38,y,72),(-14,y,112),(38,y,112)],1.0,CELIK,8)
K_(m,-10,36,6,56,112,152,on=Y['osil'],yan=Y['mavi'],ust=Y['mavi'],r=1.2)
m.sil((12,-27,112),(12,-27,116),25,24,CELIK,32);t=tup(Y['bobin'])
for y in(-37,-17): m.sil((14,y,116),(14,y,119),6,None,PIRINC,20);m.sil((14,y,119),(14,y,142),4.6,None,uv=t(119,142,(14,y),4.6),n=20);m.sil((14,y,142),(14,y,145),6,None,PIRINC,20)
m.yol([(14,-37,145),(14,-35,152),(14,-28,154)],.7,PIRINC,8);m.yol([(14,-17,145),(14,-19,152),(14,-24,154)],.7,PIRINC,8);m.sil((14,-28,154),(14,-24.8,154),1.8,None,CELIK,16)
for y in(-31,-23): m.sil((2,y,116),(2,y,128),.5,None,PIRINC,8);m.sil((2,y-.4,130),(2,y+.4,130),3.6,None,PIRINC,20)
cam_kubbe(cm,(12,-27,116),21.5,48)
ciz('Fizik',m,cm)
# ---------------- robotik tezgâhı
Y=YER['Robot'];m=M()
for x in(-40,40):
    for y in(-94,94): bacak(m,x,y,82,5,BAK)
K_(m,-46,46,-100,100,82,87,ust=Y['yag'],on=Y['yag'],yan=Y['yag']);lev(m,[(-42,-92,82),(-42,92,82),(-42,92,62),(-42,-92,62)],Y['etek'])
for s in(-1,1): K_(m,-41,41,s*92-1.5,s*92+1.5,62,82,on=Y['koyu'],yan=Y['koyu'],ust=Y['koyu'])
K_(m,40,42,-92,92,62,82,on=Y['koyu'],yan=Y['koyu'],ust=Y['koyu']);K_(m,-41,41,-92,92,20,23,on=Y['koyu'],yan=Y['koyu'],ust=Y['yag'])
for a,(x,y) in enumerate(((-18,-56),(-14,-20),(-12,30),(-10,66))): K_(m,x-14,x+14,y-13,y+13,23,(27,27,40,44)[a],rk=(KAUCUK,KAUCUK,HAKI,HAKI)[a],r=1)
for k in range(3): m.yol([(-10+(19-k*2.4)*math.cos(a),-58+(19-k*2.4)*math.sin(a),28+k*1.8) for a in[j/20*2*math.pi for j in range(21)]],1.1,KAUCUK,6)
K_(m,8,42,28,72,89,128,on=Y['ekran'],yan=Y['koyu'],ust=Y['koyu'],r=2)
prizma(m,[(-26,87),(-26,92),(4,104),(8,104),(8,87)],42,92,[Y['koyu'],Y['kumanda'],Y['koyu'],Y['koyu']],Y['koyu'])
b=(4,-52)                                                 # kol
for r,z0,z1 in((27,87,92),(23,92,99),(19,99,104)): m.sil((*b,z0),(*b,z1),r,r-1,CELIK,32)
for k in range(8): a=k*math.pi/4;m.sil((b[0]+24.5*math.cos(a),b[1]+24.5*math.sin(a),92),(b[0]+24.5*math.cos(a),b[1]+24.5*math.sin(a),93.6),1.5,None,CELIK,6)
q0,q1,q2,q3=V((4,-52,117)),V((8,-72,158)),V((-2,-22,178)),V((-8,-2,152))
for s in(-1,1): K_(m,4+s*11-1.6,4+s*11+1.6,-62,-42,103,124,rk=CELIK,r=1)
def ekl(p,r,g): m.sil(p+V((-g,0,0)),p+V((g,0,0)),r,None,CELIK,24);m.sil(p+V((-g-1.5,0,0)),p+V((g+1.5,0,0)),r*.55,None,BAK,18)
ekl(q0,10,9);ekl(q1,8.5,8);ekl(q2,6.5,6);m.sil(q0,q1,6.4,5.4,CELIK,14);m.sil(q1,q1.lerp(q2,.3),6.6,5.6,CELIK,18);m.sil(q1.lerp(q2,.3),q2,4.0,3.6,CELIK,18)
m.sil(q0+V((9,4,8)),q1+V((9,4,-14)),2.2,None,CELIK,12);m.sil(q2,q3,4.4,3.4,CELIK,16);m.sil(q3,q3+V((-2,6,-9)),5.6,None,PIRINC,18)
for s in(-1,1): c=q3+V((-2,6,-9));m.yol([c,c+V((s*6,3,-6)),c+V((s*6.5,7,-14)),c+V((s*2.2,10,-22))],1.5,CELIK,8)
m.yol([q0+V((13,-6,0)),V((18,-84,134)),V((18,-86,158)),q1+V((9,-4,8))],1.3,KAUCUK,8);m.yol([q1.lerp(q2,.5)+V((6,0,5)),q2+V((8,6,8)),q3+V((7,2,2))],1.1,KAUCUK,8)
K_(m,-30,-10,2,32,97,108,on=Y['sase'],yan=Y['sase'],ust=Y['koyu'],r=.5);
for y in(3,17,31):
    for x in(-36,-4): m.sil((x-2.6,y,92.6),(x+2.6,y,92.6),5.4,None,BAK,18,.08);m.sil((x-2.9,y,92.6),(x+2.9,y,92.6),2.6,None,CELIK,12)
for x in(-33,-7): m.yol([(x,3,93),(x,10,99),(x,17,93),(x,24,99),(x,31,93)],.9,CELIK,6)
for k in range(9): x,y=rg.uniform(-42,-32),rg.uniform(-90,-20);a=rg.random()*3;m.sil((x,y,87.6),(x+7*math.cos(a),y+7*math.sin(a),87.6),.7,None,(CELIK,KIRMIZI,PIRINC)[k%3],8)
ciz('Robot',m)
# ---------------- numune deposu: kapağı aralık
Y=YER['Depo'];m=M()
for x in(-28,28):
    for y in(-68,68): K_(m,x-7,x+7,y-8,y+8,0,7,rk=BAK)
K_(m,-38,38,-86,86,7,126,on=Y['on'],yan=Y['yan'],ust=Y['ust'],r=2.4)
for y in(-86,86):
    for x in(-38,38): m.sil((x,y,8),(x,y,125),2.2,None,CELIK,12)
for z in(8,125):
    for x in(-38,38): m.sil((x,-86,z),(x,86,z),2.0,None,CELIK,12)
    for y in(-86,86): m.sil((-38,y,z),(38,y,z),2.0,None,CELIK,12)
c,s=math.cos(1.75),math.sin(1.75);h=V((-39,-15,0));g=39                                    # menteşe solda, 100 derece açık
A=[h+V((-s*g,c*g,0)),h];W=V((-c,-s,0))*3.4
for P,R in(([A[1]+V((0,0,116)),A[0]+V((0,0,116)),A[0]+V((0,0,16)),A[1]+V((0,0,16))],Y['ust']),([A[0]-W*-1+V((0,0,116)),A[1]-W*-1+V((0,0,116)),A[1]-W*-1+V((0,0,16)),A[0]-W*-1+V((0,0,16))],Y['kapak'])): lev(m,P,R);lev(m,[P[1],P[0],P[3],P[2]],R)
for z in(16,116): m.yol([A[0]+W*.5+V((0,0,z)),A[1]+W*.5+V((0,0,z))],1.9,CELIK,8)
m.yol([A[0]+W*.5+V((0,0,16)),A[0]+W*.5+V((0,0,116))],1.9,CELIK,8)
for x in(-26,26):
    for y in(-70,70): m.yol([(x,y+4.5*math.cos(a),132+4.5*math.sin(a)) for a in[k/16*2*math.pi for k in range(17)]],1.0,CELIK,8);m.sil((x,y,125),(x,y,128),3,None,CELIK,14)
m.yol([(22,40,126),(22,40,136),(22,48,140),(34,60,140),(38,64,132)],2.6,PIRINC,10)
ciz('Depo',m)
# ---------------- mikro yerçekimi dolabı (gemide, sıfır ağırlıkta)
Y=YER['Mikro'];m=M();K_(m,-35,35,-43,43,4,190,on=Y['on'],yan=Y['yan'],ust=Y['ust'],r=1)
for s in(-1,1):
    for x in(-34,34): K_(m,x-5,x+5,s*46-3,s*46+3,0,14,rk=CELIK)
ciz('Mikro',m)
# ---------------- botanik kapsülü
Y=YER['Botanik'];m=M();cm=M();K_(m,-46,46,-96,96,5,52,on=Y['yan'],yan=Y['uc'],ust=Y['krem'],r=7);K_(m,-42,42,-92,92,0,6,rk=BAK)
def kesit(t,r=40,h=66): a=math.pi*t;return (-r*math.cos(a),54+(h*math.sin(a)**.8))
N=14
for y in(-80,-27,27,80): m.yol([(kesit(k/N)[0]*1.01,y,kesit(k/N)[1]+.6) for k in range(N+1)],1.7,CELIK,8)
for y in(-80,80): m.yol([(-41,y,54),(41,y,54)],1.7,CELIK,8)
m.yol([(0,-80,120.6),(0,80,120.6)],1.6,CELIK,8)
for x in(-41,41): m.yol([(x,-80,54),(x,80,54)],1.8,CELIK,8)
for k in range(N):
    (x0,z0),(x1,z1)=kesit(k/N),kesit((k+1)/N);cm.b.faces.new([cm.b.verts.new(p) for p in((x1,-80,z1),(x1,80,z1),(x0,80,z0),(x0,-80,z0))])
for s in(-1,1):                                           # kapalı uçlar: solda gösterge levhası, sağda düz
    f=m.b.faces.new([m.b.verts.new((kesit(k/N)[0],s*80,kesit(k/N)[1])) for k in(range(N+1) if s<0 else range(N,-1,-1))]);u0,u1,v0,v1=rk(Y['gosterge'] if s<0 else Y['krem'])
    for l in f.loops: q=(l.vert.co.x+40)/80;l[m.uv].uv=(u0+(u1-u0)*(1-q if s<0 else q),v1+(v0-v1)*(l.vert.co.z-54)/66)
def yaprak(m,o,yon,boy,en,eg,t):
    x,y,w,h=Y['yaprak'];u0=(x+t*100+1)/1024;du=98/1024;v0,v1=1-(y+2)/1024,1-(y+h-2)/1024;d=V((math.cos(yon),math.sin(yon),0));k=V((-d.y,d.x,0));Pp=[];a=eg
    p=V(o)
    for i in range(4): e=en*(.35,1,.8,.05)[i];Pp.append((p-k*e,p+k*e));p=p+(d*math.cos(a)+V((0,0,1))*math.sin(a))*boy/3;a-=.45
    for i in range(3):
        q=[Pp[i][0],Pp[i][1],Pp[i+1][1],Pp[i+1][0]];uv=[(u0,v1+(v0-v1)*i/3),(u0+du,v1+(v0-v1)*i/3),(u0+du,v1+(v0-v1)*(i+1)/3),(u0,v1+(v0-v1)*(i+1)/3)]
        for z in(0,1):
            f=m.b.faces.new([m.b.verts.new(c) for c in(q if z else q[::-1])])
            for l,c in zip(f.loops,uv if z else uv[::-1]): l[m.uv].uv=c
for x in(-22,14):
    for y0 in(-74,-22,30):
        z=58 if x<0 else 66;K_(m,x-13,x+13,y0,y0+46,z-6,z,rk=KREM,ust=Y['toprak'],r=1)
        for k in range(8): px,py=x+rg.uniform(-9,9),y0+4+k*5.2;[yaprak(m,(px,py,z),j*1.26+rg.random(),rg.uniform(9,15),rg.uniform(2.4,3.8),rg.uniform(.7,1.3),(y0//50+k//5)%2) for j in range(5)]
for x in(-14,14): m.sil((x,-76,104),(x,76,104),2.2,None,KEHRI,10);m.sil((x,-78,104),(x,-74,104),3,None,CELIK,12);m.sil((x,74,104),(x,78,104),3,None,CELIK,12)
m.yol([(-10,-97,44),(-10,-103,40),(-10,-103,20),(4,-103,16),(4,-97,16)],2.2,PIRINC,10);m.yol([(18,-97,40),(18,-105,34),(20,-104,14),(20,-97,12)],1.8,KAUCUK,10)
ciz('Botanik',m,cm)
# ---------------- teleskop: kaide ve boru ayrı (boru hedefe döner)
Y=YER['Teleskop'];m=M();t=tup(Y['kaide']);m.sil((0,0,0),(0,0,4),48,47,KREM,40);m.sil((0,0,4),(0,0,8),36,35,KREM,36)
for k in range(12): a=k*math.pi/6;m.sil((42*math.cos(a),42*math.sin(a),4),(42*math.cos(a),42*math.sin(a),6.4),2.4,None,CELIK,6)
m.sil((0,0,8),(0,0,74),26,None,uv=t(8,74,(0,0),26),n=32)
for k in range(6): a=k*math.pi/3+.3;K=[(26*math.cos(a),26*math.sin(a),24),(35*math.cos(a),35*math.sin(a),8)];m.yol(K,1.6,KREM,6)
m.sil((0,0,74),(0,0,82),31,None,KREM,32);m.sil((0,0,82),(0,0,86),27,None,CELIK,32)
for s in(-1,1): K_(m,-10,10,s*15-3,s*15+3,86,126,rk=KREM,r=2);m.sil((0,s*18,120),(0,s*23,120),9,None,CELIK,24)
m.yol([(-24,16,70),(-34,24,80),(-40,30,88)],2.4,KREM,10)
o_=[(-62,88),(-58,98),(-40,122),(-34,122),(-34,88)];prizma(m,o_,8,58,[Y['celik'],Y['tus'],None,None],None);prizma(m,[(-62,88),(-58,96),(-40,124),(-32,124),(-32,88)],8,58,[Y['tus'],Y['konsol'],Y['krem'],Y['krem'],Y['krem']],Y['krem'])
m.yol([(-34,50,92),(-28,56,60),(-14,40,30),(0,28,24)],1.4,KAUCUK,8);ciz('Teleskop',m)
m=M();bt=tup(Y['boru']);u0,u1,v0,v1=rk(Y['boru'])
def bo(x0,x1,r,R=None,c=KREM):                             # x ekseni boyunca; pivot muylu ekseni
    if R is None: m.sil((x0,0,0),(x1,0,0),r,None,c,32);return
    a0,a1,b0,b1=rk(R);m.sil((x0,0,0),(x1,0,0),r,None,n=32,uv=lambda p,n:(a0+(a1-a0)*((p.x-x0)/(x1-x0) if n.y>0 else (x1-p.x)/(x1-x0)),b1+(b0-b1)*(.5+.5*math.sin(math.atan2(p.z,abs(p.y)+1e-6)))) if abs(n.x)<.7 else (a0,b1))
bo(-70,-24,14,Y['govde']);bo(-24,24,14.5,None,CELIK);bo(24,96,14,Y['boru']);bo(94,100,15.5,None,CELIK);bo(100,130,18);bo(130,133,20,None,KREM);bo(-74,-68,15.5,None,CELIK);bo(-98,-74,9,None,CELIK);bo(-101,-96,10,None,PIRINC);bo(-116,-101,5,None,CELIK);bo(133,133.3,16,None,BAK)
for x in(-24,24): bo(x-4,x+4,17,None,KREM);K_(m,x-4,x+4,-6,6,15,20,rk=KREM)
K_(m,-124,-114,-6,6,-6,6,rk=KREM);m.sil((-119,0,6),(-119,0,18),3.6,None,CELIK,18);m.sil((-119,0,18),(-119,0,22),4.6,4.2,BAK,18)
m.sil((-60,0,24),(-12,0,24),4.4,None,KREM,20);m.sil((-12,0,24),(0,0,24),6,None,BAK,20);m.sil((-72,0,24),(-60,0,24),3.4,None,BAK,18)
for x in(-52,-22): m.sil((x,0,13),(x,0,20),1.6,None,CELIK,10)
for s in(-1,1): m.sil((0,s*12,0),(0,s*18,0),8,None,PIRINC,24)
m.sil((-86,0,-9),(-86,0,-16),1.4,None,CELIK,10);m.sil((-86,-3,-18),(-86,3,-18),6,None,PIRINC,24,.06)
ciz('Teleskop2',m);O[-1].data.materials[0]=bpy.data.materials['M_LB_Teleskop']
for o in O:
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.export_scene.fbx(filepath=L+'Modeller/%s.fbx'%o.name,use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False)
if len(sys.argv)>1 and sys.argv[-1].endswith('.jpg'):
    for a in bpy.data.materials:
        a.use_nodes=True;N=a.node_tree
        if a.name=='M_IV_Cam': a.blend_method='BLEND' if hasattr(a,'blend_method') else 0;B=N.nodes['Principled BSDF'];B.inputs['Alpha'].default_value=.12;continue
        if not a.name.startswith('M_LB_'): continue
        t=N.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(L+'Doku/T_LB_%s.png'%a.name[5:].rstrip('2'));t.image.alpha_mode='CHANNEL_PACKED';B=N.nodes['Principled BSDF'];N.links.new(t.outputs[0],B.inputs['Base Color']);B.inputs['Roughness'].default_value=.55
    yr={'Bio':(0,-330),'Kimya':(0,-90),'Fizik':(0,120),'Robot':(0,330),'Depo':(260,-330),'Mikro':(260,-150),'Botanik':(260,50),'Teleskop':(260,290),'Teleskop2':(260,290)}
    S=bpy.context.scene
    for o in O: x,y=yr[o['ad']];o.location=(x,-y,120 if o['ad']=='Teleskop2' else 0);o.rotation_euler=(0,-.5 if o['ad']=='Teleskop2' else 0,math.pi/2 if 0 else 0)
    bpy.ops.mesh.primitive_plane_add(size=4000);w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,.5,1);w.node_tree.nodes['Background'].inputs[1].default_value=.6
    l=bpy.data.lights.new('l','AREA');l.energy=6e6;l.size=300;lo=bpy.data.objects.new('l',l);lo.location=(-400,200,600);lo.rotation_euler=(V((0,0,0))-V(lo.location)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(lo)
    c=bpy.data.cameras.new('c');c.lens=34;c.clip_end=9999;co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=False;S.render.resolution_x=1700;S.render.resolution_y=800;S.view_settings.view_transform='Standard';S.render.image_settings.file_format='JPEG'
    for i,(p,h) in enumerate((((-560,130,260),(0,20,80)),((-170,20,250),(270,20,70)))):
        if i:
            for o in O:
                if o['ad'] in('Bio','Kimya','Fizik','Robot'): o.hide_render=True
            p=(-300,120,260)
        co.location=p;co.rotation_euler=(V(h)-V(p)).to_track_quat('-Z','Y').to_euler();S.render.filepath=sys.argv[-1].replace('.jpg','%d.jpg'%i);bpy.ops.render.render(write_still=True)
