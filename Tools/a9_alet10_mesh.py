# Yiyecek ve kişisel eşya, gerçek hacimle; pivot ağırlık merkezinde (ağırlıksızlıkta döner). python3 Tools/a9_alet10_mesh.py [önizleme.jpg]
import os,sys
_d=os.path.dirname(os.path.abspath(__file__));_s=open(_d+'/a9_alet_mesh.py',encoding='utf-8').read();exec(_s.split('# --- osiloskop')[0]);exec('def bolge'+open(_d+'/a9_alet2_mesh.py',encoding='utf-8').read().split("def bolge")[1].split('# --- AETHER-9 CORE')[0]);exec('def donel'+open(_d+'/a9_alet7_mesh.py',encoding='utf-8').read().split('def donel')[1].split('px=lambda')[0])
px=lambda x,y:(x/1024,1-y/1024)
def poset(ad,X,Y,W,H,w,h,sis,dip=None):                  # iki yüzü şişkin poşet
    m=M()
    for yan in(-1,1):
        b=bmesh.new();NU,NV=10,14;V=[[None]*(NU+1) for _ in range(NV+1)]
        for i in range(NV+1):
            for j in range(NU+1):
                u,v=-1+2*j/NU,-1+2*i/NV;k=max(0,(1-abs(u/.90)**3))*max(0,(1-abs(v/.86)**3));V[i][j]=b.verts.new((yan*(sis*k**.6+.05+.05*math.sin(u*9+v*7)*k),u*w/2*(1-.03*k*abs(v)),v*h/2))
        for i in range(NV):
            for j in range(NU): b.faces.new((V[i][j],V[i][j+1],V[i+1][j+1],V[i+1][j])).smooth=True
        b.normal_update()
        if sum(f.normal.x for f in b.faces)*yan<0: bmesh.ops.reverse_faces(b,faces=b.faces[:])
        m.ekle(b,lambda p,n,yan=yan:px(X+3+(.5-yan*-p.y/w if yan>0 else p.y/w+.5)*(W-6),Y+3+(.5-p.z/h)*(H-6)))
    return m
for n,ad in enumerate(('Guvec','Yumurta','Seftali','Kahve')):
    m=poset(ad,n*216,0,212,324,11,16.8,1.15);m.sil((0,5.2,3.2),(0,6.4,3.2),.42,None,KREM,10);O.append(m.yaz('Y_'+ad))
for ad,(X,Y,W,H),(w,h) in(('Tavuk',(866,0,128,328),(5.2,13.4)),('Elma',(884,330,82,256),(5.2,13.4))):
    m=M();b=bmesh.new();HK=[]
    for i in range(11):
        t=i/10;z=-h/2+t*(h-2.0);wx=.10+1.35*math.sin(min(1,t*1.12)*math.pi/2);wy=w/2*(1-.30*t);HK.append([b.verts.new((wx*math.sin(k/16*2*math.pi),wy*math.cos(k/16*2*math.pi),z)) for k in range(16)])
    for A,C in zip(HK,HK[1:]):
        for k in range(16): b.faces.new((A[k],A[(k+1)%16],C[(k+1)%16],C[k])).smooth=True
    b.faces.new(HK[0]);b.faces.new(HK[-1]);b.normal_update();bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);m.ekle(b,lambda p,n,X=X,Y=Y,W=W,H=H:px(X+W*(.5+p.y/w*.92),Y+H*(.99-(p.z+h/2)/h*.97)));m.sil((0,0,h/2-2),(0,0,h/2-1.2),.75,None,CELIK,14);m.sil((0,0,h/2-1.2),(0,0,h/2),.95,.9,CELIK,16,.05);O.append(m.yaz('Y_'+ad))
for n,ad in enumerate(('KupA','KupB')): O.append(poset(ad,n*174,328,170,264,9,14,1.1).yaz('Y_'+ad))
# içecek balonu: körüklü, üstünde pipet ve kapak
for n,(ad,kp) in enumerate((('Su',CELIK),('Portakal',KIRMIZI),('KahveB',KREM))):
    X=348+n*128;P=[(-7.6,.6),(-7.5,2.2),(-6.6,3.1)]+[(-6+q*.62,3.55+(.22 if q%2 else -.10)) for q in range(12)]+[(2.0,3.4),(3.4,2.9),(4.6,2.0),(5.4,1.25),(6.0,1.2)]
    m=M();donel(m,P,(0,0,0),'z',lambda p,n_,X=X:px(X+62+58*max(-1,min(1,p.y/3.9)),328+264*(1-(p.z+7.6)/13.6*.94)),24)
    m.sil((0,0,6.0),(0,0,7.0),1.45,None,CELIK,20,.05);m.sil((0,0,7),(0,0,8.6),.7,None,CELIK,12);m.sil((0,0,8.6),(0,0,11.4),.42,None,KREM,10);m.sil((0,0,10),(0,0,12.6),.72,.55,kp,12);O.append(m.yaz('Y_'+ad))
m=M();donel(m,[(-12,.1),(-12,5.4),(-11.4,5.7),(-5.2,5.7),(-5.0,5.5),(-4.8,5.7),(3.6,5.7),(3.8,5.5),(4.0,5.7),(6.0,5.7),(8.2,4.7),(9.0,3.9)],(0,0,0),'z',lambda p,n:px(846+34*max(-1,min(1,p.y/5.75)),624-(p.z+12)/21*225),32);m.sil((0,0,8.8),(0,0,11.4),4.1,None,CELIK,24,.07);m.sil((0,0,11.4),(0,0,13.2),1.0,.7,CELIK,8);m.sil((0,0,13.2),(0,0,14.4),.8,None,CELIK,12)
m.kutu(-.9,.9,5.4,9.2,3.2,4.6,.25,dict(rk=CELIK),1);m.kutu(-.9,.9,8.4,9.4,-7.0,4.6,.3,dict(rk=CELIK),1);m.kutu(-.9,.9,5.4,9.2,-7.4,-6.4,.25,dict(rk=CELIK),1);O.append(m.yaz('Y_Termos'))
# defter, fotoğraf, kronometre, teyp, çanta
m=M();m.kutu(-1.1,-.85,-7,7,-10,10,.1,dict(on=(0,600,190,270),rk=KAUCUK),1);m.kutu(.85,1.1,-7,7,-10,10,.1,dict(rk=KAUCUK),1);m.kutu(-.85,.85,-6.6,6.7,-9.7,9.7,.05,dict(rk=KREM),1);m.kutu(-1.1,1.1,-7.2,-6.8,-10,10,.1,dict(rk=KAUCUK),1);O.append(m.yaz('K_Defter'))
m=M();m.kutu(-.35,.35,-6.8,6.8,-9.1,9.1,.15,dict(on=(196,600,210,280)),1);m.kutu(.35,.7,-1.4,1.4,-9,3,.1,dict(rk=BAK),1);O.append(m.yaz('K_Foto'))
m=M();donel(m,[(-.9,.1),(-.9,2.6),(-.6,2.9),(.5,2.9),(.8,2.7),(.8,.1)],(0,0,0),'y',m.renk(CELIK),32)
b=bmesh.new();v=[b.verts.new((2.62*math.sin(2*math.pi*k/36),-.92,2.62*math.cos(2*math.pi*k/36))) for k in range(36)];f=b.faces.new(v);b.normal_update();f.normal.y>0 and f.normal_flip();m.ekle(b,lambda p,n:px(520-p.x/2.62*-101,735-p.z/2.62*110))
m.sil((0,0,2.8),(0,0,3.7),.45,None,CELIK,14,.06);simit(m,(0,0,4.5),.9,.12,CELIK,20,6) if 1 else 0;m.sil((1.7,0,2.2),(2.1,0,2.8),.3,None,CELIK,10);bmesh.ops.rotate(m.b,verts=m.b.verts[:],cent=(0,0,0),matrix=Matrix.Rotation(math.radians(-90),3,'Z'));O.append(m.yaz('K_Kronometre'))
m=M();m.kutu(-2.2,2.2,-12,12,-9,9,.5,dict(on=(648,636,300,230)),2)
for q in range(5): m.kutu(-2.9,-2.1,1.5+q*1.9,3.1+q*1.9,-8,-5.6,.12,dict(rk=KIRMIZI if q==4 else CELIK),1)
for z in(-4,-1): m.sil((-2.2,-9,z),(-3.1,-9,z),.8,None,CELIK,16,.06)
O.append(m.yaz('K_Teyp'))
m=M();m.kutu(-4,4,-10.5,10.5,-6.5,6.5,2.2,dict(on=(414,858,176,102),yan=(560,870,28,80),ust=(430,860,100,18)),4);m.sil((-1,2,6),(-2.5,5.5,10.5),.35,None,KREM,8);m.kutu(-3.2,-1.9,5.0,6.4,9.6,11.6,.15,dict(rk=KREM),1);O.append(m.yaz('K_Canta'))
_t=_s.split("m.ekle(b,et)")[1].split("O.append(m.yaz('Tup'))\n")[1]
_t=_t.replace("((20,0,0,0),(4,-38,0,-18),(-8,30,0,22),(-16,-14,0,-12),(0,49,0,24),(-24,8,0,70))","((0,-42,9,12),(4,-29,12,-8),(0,-16,9,5),(3,-3,12,-14),(0,9,8,0),(2,17,9,8),(0,28,8,-10),(3,39,10,10),(-14,-40,30,0),(-10,-29,31,8),(-14,-18,30,-6),(-4,-3,33,60),(0,14,32,-12),(0,30,31,8),(-8,41,28,-6),(0,54,26,-14),(0,56,7,14))").replace("cm.location=(-120,-8,52)","cm.location=(-118,0,34)").replace("(0,4,12)","(0,6,20)").replace("cd.lens=42","cd.lens=36").replace("a.name[5:]","'Yiyecek'")
exec(_t)
