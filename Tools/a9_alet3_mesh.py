# Üç kişilik yaşam alanı, gerçek hacimle. python3 Tools/a9_alet3_mesh.py [önizleme.jpg]
import os,sys
_d=os.path.dirname(os.path.abspath(__file__));_s=open(_d+'/a9_alet_mesh.py',encoding='utf-8').read();exec(_s.split('# --- osiloskop')[0]);_s2=open(_d+'/a9_alet2_mesh.py',encoding='utf-8').read();exec(_s2.split("def bolge")[1].join(["def bolge",""]).split('# --- AETHER-9 CORE')[0])
def levha(m,P,uv):                                       # tek dörtgen; P saat yönünde değilse çevrilir, -X'e bakar
    b=bmesh.new();v=[b.verts.new(p) for p in P];f=b.faces.new(v);b.normal_update()
    if f.normal.x>0: f.normal_flip()
    m.ekle(b,uv)
# --- üçlü dolap: çerçeve önde, içi 30 cm geride (gözler sahibin resminden)
m=M();W,H,F=150.,170.,(0,0,1000,800);on=lambda p,n=None:((1.5+(p.y/W+.5)*997)/1024,1-(1.5+(1-p.z/H)*797)/1024);X=lambda u:(u/1000-.5)*W;Z=lambda v:(1-v/800)*H
G=[(44,344),(396,652),(702,934)];U,A_=150,738
def dik(u0,u1,v0,v1,x=-27.):                             # ön çerçevenin bir parçası
    levha(m,[(x,X(u0),Z(v1)),(x,X(u1),Z(v1)),(x,X(u1),Z(v0)),(x,X(u0),Z(v0))],on)
dik(0,1000,0,U);dik(0,1000,A_,800);dik(0,G[0][0],U,A_);dik(G[0][1],G[1][0],U,A_);dik(G[1][1],G[2][0],U,A_);dik(G[2][1],1000,U,A_)
YN=(0,805,200,150);kk=m.renk(KREM)
m.kutu(-27.5,27.5,-W/2-.8,-W/2+.2,0,H,.3,dict(on=YN,yan=YN,ust=None),1);m.kutu(-27.5,27.5,W/2-.2,W/2+.8,0,H,.3,dict(on=YN,yan=YN,ust=None),1);m.kutu(-27.5,27.5,-W/2,W/2,H-.2,H+.8,.3,{},1);m.kutu(-27,27,-W/2,W/2,0,1,.3,{},1)
DV,RF=bolge((210,805,380,150)),bolge((600,805,380,150));ic=lambda p,n:RF((p.y-y0)/(y1-y0),(p.x+27.)/35.) if abs(n.z)>.5 else DV((p.x+27.)/35.,(p.z-z0)/(z1-z0))
for a,b_ in G:
    y0,y1,z0,z1=X(a),X(b_),Z(A_),Z(U);Ar=8.
    b=bmesh.new();H_=[[b.verts.new((x,y0+(y1-y0)*q[0],z0+(z1-z0)*q[1])) for q in((0,0),(1,0),(1,1),(0,1))] for x in(-27,Ar)]
    for k in range(4): b.faces.new((H_[0][k],H_[0][(k+1)%4],H_[1][(k+1)%4],H_[1][k]))
    b.normal_update();c=Vector((0,(y0+y1)/2,(z0+z1)/2))
    for f in b.faces:
        if f.normal.dot(c-f.calc_center_median())<0: f.normal_flip()
    m.ekle(b,ic);levha(m,[(Ar,y0,z0),(Ar,y1,z0),(Ar,y1,z1),(Ar,y0,z1)],on)
for (a,b_),v in zip(G*2,(258,258,262,652,628,610)): m.kutu(-25,Ar,X(a),X(b_),Z(v)-.6,Z(v)+.6,.2,dict(ust=(600,805,380,150),on=(50,840,110,24)),1)
for s in(-1,1):
    for z in(6,H-6): m.kutu(-28.4,-22,s*(W/2-5)-5.5,s*(W/2-5)+5.5,z-6,z+6,.5,dict(on=(0 if s<0 else 926,2 if z>50 else 744,74,54),yan=(60,840,60,50),ust=(60,840,60,50)),1)
O.append(m.yaz('Dolap'))
# --- yemek ünitesi: üç çekmece dışarı çekili
m=M();U_=(0,0,560,560);Y_=(764,0,260,860);m.kutu(-17,17,-30,30,56,120,.9,dict(on=U_,yan=Y_,ust=None),2);m.kutu(16,17,-30,30,0,56,.2,{},1)
for s in(-1,1): m.kutu(-17,17,s*29-1,s*29+1,0,56.5,.2,dict(yan=Y_,on=None,ust=None),1)
m.kutu(-17,17,-30,30,0,3,.4,{},1)
for q,(z,o_) in enumerate(((38,6.),(20.5,11.),(3.5,17.))):
    R=(0 if q<2 else 430,565+(q%2)*135,420,130);x0=-17-o_;m.kutu(x0-1,x0+.4,-27.5,27.5,z,z+16,.4,dict(on=R),1);m.kutu(x0,14,-26,-25.2,z+1,z+13,.1,{},1);m.kutu(x0,14,25.2,26,z+1,z+13,.1,{},1);m.kutu(x0,14,-26,26,z+1,z+1.8,.1,{},1)
    for y in(-13,13):                                    # folyo paketler
        b=bmesh.new();bmesh.ops.create_grid(b,x_segments=8,y_segments=8,size=1.)
        for v in b.verts: a,c=v.co.x,v.co.y;v.co=Vector((x0+9.5+a*8.5,y+c*11.5,z+7+4.2*(1-a**4)*(1-c**4)+.5*math.sin(a*7+c*5+q)))
        for f in b.faces: f.smooth=True
        b.normal_update();m.ekle(b,lambda p,n,y=y,x0=x0:((432+(p.y-y+11.5)/23*196)/1024,1-(702+(p.x-x0-1)/17*116)/1024) if p.z>z+9 else m.renk(CELIK)(p,n))
    m.yol([(x0-1,-5,z+6),(x0-2.6,-5,z+5),(x0-2.8,-4.4,z+3.6),(x0-2.8,4.4,z+3.6),(x0-2.6,5,z+5),(x0-1,5,z+6)],.4,CELIK,8)
fz=lambda px,py:yer(px,py,U_,-30,30,56,120)
for px,py in((374,99),(468,100)): a,z=fz(px,py);simit(m,(-17.3,a,z),3.7,.35,PIRINC,28,6)
a,z=fz(262,165);m.sil((-17,a,z),(-19,a,z),1.9,1.7,CELIK,20,.05);a,z=fz(475,196);m.sil((-17,a,z),(-19,a,z),1.9,1.7,CELIK,20,.05)
O.append(m.yaz('Yemek'))
# --- bitki dolabı
m=M();F=(0,0,600,950);Y_=(605,0,300,950);m.kutu(-25,25,-34,34,4,149,.9,dict(on=F,yan=Y_,ust=None),2);fb=lambda px,py:yer(px,py,F,-34,34,4,149)
def ekse(px,py):
    from numpy import array,linalg
    s=[(140,142),(603,86),(597,1078),(147,1000)];d=[(0,0),(600,0),(600,950),(0,950)];A=[];B=[]
    for (x,y),(u,v) in zip(s,d): A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];B+=[u,v]
    h=linalg.solve(array(A,float),array(B,float));w=h[6]*px+h[7]*py+1;return fb((h[0]*px+h[1]*py+h[2])/w,(h[3]*px+h[4]*py+h[5])/w)
(y0,z1),(y1,z0)=ekse(190,276),ekse(441,950)              # cam çıtası dışarı
for a,b_ in((( y0-1.5,z0-1.5),(y0-1.5,z1+1.5)),((y1+1.5,z0-1.5),(y1+1.5,z1+1.5)),((y0-1.5,z0-1.5),(y1+1.5,z0-1.5)),((y0-1.5,z1+1.5),(y1+1.5,z1+1.5))): m.yol([(-25.3,*a),(-25.3,*b_)],1.0,KREM,8)
a,z=ekse(533,423);simit(m,(-25.4,a,z),5.3,.6,CELIK,32,8)
for q in((500,318),(495,908)): a,z=ekse(*q);m.kutu(-27.6,-25,a-3.6,a+3.6,z-.9,z+.9,.3,{},1)
(a,z),(c,d)=ekse(462,575),ekse(462,660);m.yol([(-25,a,z),(-27.6,a,z-1),(-27.6,c,d+1),(-25,c,d)],.45,CELIK,8)
for x in(-19,19):
    for y in(-34,34): m.kutu(x-3,x+3,y-3,y+3,3,4.4,.2,{},1)
for x,zz in((-16,(20,60,70,128)),(-4,(30,120))): m.yol([(x,-34,zz[0]),(x,-36.4,zz[0]+2),(x,-36.4,zz[-1]-2),(x,-34,zz[-1])],.9,PIRINC,10)
for z in(52,90): m.yol([(-16,-36.4,z),(-4,-36.4,z)],.9,PIRINC,10);m.sil((-10,-36.4,z),(-10,-39,z),1.1,None,PIRINC,8)
O.append(m.yaz('Bitki'))
# --- ilk yardım
m=M();m.kutu(-11,11,-30,30,0,82,.8,dict(on=(0,0,640,860),yan=(645,0,200,860),ust=None),2);F=(0,0,640,860);fm=lambda px,py:yer(px,py,F,-30,30,0,82)
for py in(200,662): a,z=fm(52,py);m.sil((-11.6,a,z-4.4),(-11.6,a,z+4.4),.9,None,CELIK,12)
a,z=fm(540,452);m.kutu(-13.4,-11,a-1,a+5,z-2.6,z+2.6,.3,{},1);m.yol([(-13,a+2,z),(-13.6,a-2,z),(-13.3,a-9,z-.6)],.7,CELIK,8)
for y in(-26,26):
    for z in(-3,85): m.kutu(9.5,11,y-3,y+3,z-4,z+4,.6,{},1)
O.append(m.yaz('Medikal'))
# --- sandık
m=M();F=(0,0,900,400);m.kutu(-23,23,-46,46,0,41,1.6,dict(on=F,yan=(0,405,440,400),ust=(450,405,500,440)),2);fs=lambda px,py:yer(px,py,F,-46,46,0,41)
m.kutu(-23.7,23.7,-46.7,46.7,29.2,33.4,.4,dict(rk=CELIK),1)
for px in(215,762): a,z=fs(px,92);m.kutu(-25.4,-23,a-3,a+3,z-6.5,z+3,.5,dict(rk=CELIK),1);simit(m,(-25.6,a,z-5.5),1.7,.25,CELIK,16,6)
for s in(-1,1): m.yol([(-9,s*46,24),(-8,s*48,23),(-5,s*50,18),(0,s*50.6,16.4),(5,s*50,18),(8,s*48,23),(9,s*46,24)],1.0,HAKI,6)
O.append(m.yaz('Sandik'))
_t=_s.split("m.ekle(b,et)")[1].split("O.append(m.yaz('Tup'))\n")[1]
_t=_t.replace("((20,0,0,0),(4,-38,0,-18),(-8,30,0,22),(-16,-14,0,-12),(0,49,0,24),(-24,8,0,70))","((40,0,0,0),(0,-125,0,-12),(0,128,0,14),(-60,30,60,8),(-90,-40,0,-14))").replace("cm.location=(-120,-8,52)","cm.location=(-470,-30,150)").replace("(0,4,12)","(0,0,78)").replace("cd.lens=42","cd.lens=46").replace("energy=260000","energy=3400000").replace("(-80,-110,130)","(-330,-200,330)")
exec(_t)
