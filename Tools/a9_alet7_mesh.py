# Tamir aletleri, gerçek hacimle. Önü -X (el aletleri Y boyunca yatar). python3 Tools/a9_alet7_mesh.py [önizleme.jpg]
import os,sys
_d=os.path.dirname(os.path.abspath(__file__));_s=open(_d+'/a9_alet_mesh.py',encoding='utf-8').read();exec(_s.split('# --- osiloskop')[0]);exec('def bolge'+open(_d+'/a9_alet2_mesh.py',encoding='utf-8').read().split("def bolge")[1].split('# --- AETHER-9 CORE')[0]);exec('def levha'+open(_d+'/a9_alet3_mesh.py',encoding='utf-8').read().split('def levha')[1].split('# --- üçlü')[0])
def donel(m,P,c,eks,uv,n=28,duz=True):                    # P: (eksen boyu, yarıçap); eks 'z' ya da 'y'
    b=bmesh.new();H=[]
    for q,r in P: H.append([b.verts.new(Vector(c)+(Vector((r*math.cos(2*math.pi*k/n),r*math.sin(2*math.pi*k/n),q)) if eks=='z' else Vector((r*math.cos(2*math.pi*k/n),q,r*math.sin(2*math.pi*k/n))))) for k in range(n)])
    for A,C in zip(H,H[1:]):
        for k in range(n): b.faces.new((A[k],A[(k+1)%n],C[(k+1)%n],C[k])).smooth=duz
    b.faces.new(H[0]);b.faces.new(H[-1]);b.normal_update();bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);m.ekle(b,uv)
px=lambda x,y:(x/1024,1-y/1024)
# --- ölçü aleti 9.6 x 14.9 x 4.6; ibre ve düğme ayrı model (döner)
m=M();F=(0,0,612,950);m.kutu(-2.3,2.3,-4.8,4.8,0,14.9,.45,dict(on=F,yan=(620,0,200,900)),2);Y=lambda x,y:yer(x,y,F,-4.8,4.8,0,14.9)
a,z=Y(30,42);c,q=Y(558,480)
for u in((-2.75,-2.2,a-.25,a+.05,q,z+.2),(-2.75,-2.2,c-.05,c+.25,q,z+.2),(-2.75,-2.2,a-.25,c+.25,z,z+.25),(-2.75,-2.2,a-.25,c+.25,q-.1,q+.55)): m.kutu(*u,.1,dict(rk=BAK),2)
for x,y,rk in((80,866,BAK),(502,866,KIRMIZI)): a,z=Y(x,y);m.sil((-2.3,a,z),(-3.0,a,z),.72,.62,rk,18);m.sil((-3.0,a,z),(-3.02,a,z),.34,None,PIRINC,14)
O.append(m.yaz('Olcer'))
m=M();m.kutu(-.03,.03,-.03,.03,-.2,4.3,.005,dict(rk=BAK),1);O.append(m.yaz('OlcerIbre'))
m=M();m.sil((0,0,0),(-.9,0,0),1.9,1.75,BAK,30,.05);m.kutu(-1.6,-.8,-.42,.42,-1.7,1.7,.15,dict(rk=BAK),2);m.kutu(-1.64,-1.5,-.06,.06,.7,1.5,.01,dict(rk=KREM),1);O.append(m.yaz('OlcerDugme'))
# --- uç (prob): kırmızı sap, çelik iğne; iğne -X'te
for ad,rk in(('ProbK',KIRMIZI),('ProbS',KAUCUK)):
    m=M();m.sil((0,0,0),(-2.6,0,0),.09,.02,CELIK,8);m.sil((0,0,0),(.6,0,0),.28,.42,rk,14);m.sil((.6,0,0),(.85,0,0),.85,None,rk,18);m.sil((.85,0,0),(8,0,0),.46,.36,rk,14);[m.sil((1.4+k*.5,0,0),(1.6+k*.5,0,0),.53,None,rk,14) for k in range(7)];m.yol([(8,0,0),(10,0,-.6),(13,.6,-3),(16,1.5,-8),(18,2.5,-16)],.16,rk,8);O.append(m.yaz(ad))
# --- sigorta: sağlam (cam içinde teli görünen); Y boyunca
m=M();uv=lambda p,n:px(321+min(max((p.x+.95)/1.9 if n.x<.99 else .5,0),1)*58,401+min(max(p.y/17,0),1)*254);donel(m,[(0,1.9),(4,1.9),(4.1,1.75),(12.9,1.75),(13,1.9),(17,1.9)],(0,0,0),'y',lambda p,n:px(321+(.5+max(-1,min(1,p.z/1.9))*.48)*58,401+p.y/17*254),18);O.append(m.yaz('Sigort'))
# --- yangın tüpü: boy 62, yarıçap 8.2; askısıyla duvara (+X) yaslanır
m=M();R_=8.2;gv=lambda p,n:px(3+454*(.5+.5*max(-1,min(1,(p.y if p.x<=.01 else (2*R_-abs(p.y))*(1 if p.y>0 else -1)*.5)/R_))),2+(1-p.z/50)*856)
donel(m,[(0,5.4),(.9,7.2),(2.8,8.2),(42,8.2),(45,7.6),(47.6,6.0),(49.2,4.0),(50,3.0)],(0,0,0),'z',gv,36)
donel(m,[(49.6,2.5),(52.4,2.5),(52.4,2.1),(55,2.1)],(0,0,0),'z',m.renk(PIRINC),20);m.kutu(-1.6,1.6,-2.0,2.0,54.6,58.6,.4,dict(rk=PIRINC),2);m.sil((-1.2,0,55.6),(-3.4,0,55.6),1.75,None,PIRINC,22);m.sil((-3.4,0,55.6),(-3.45,0,55.6),1.6,None,KREM,22,uv=lambda p,n:px(540+p.y/1.6*58,220-(p.z-55.6)/1.6*58))
for P in([(0,-2.4,57.8),(0,.5,60.2),(0,5,61.8),(0,10,62.8)],[(0,-1,57.4),(0,3,57.6),(0,7,56.6),(0,10.5,54.8)]):
    for d in(-.55,0,.55): m.yol([(x+d,y,z) for x,y,z in P],.5,PIRINC,6)
m.yol([(0,-2,56.6),(-.5,-6,56.8),(-2,-10,54),(-3,-12.2,47),(-3,-11.4,39),(-3,-10.4,33)],1.0,KAUCUK,10);m.sil((-3,-10.4,33),(-3,-10.4,30),1.15,None,PIRINC,12);m.sil((-3,-10.4,30),(-3,-10.4,20),1.4,1.3,KAUCUK,14);m.sil((-3,-10.4,20),(-3,-10.4,18),1.3,2.9,KAUCUK,18);m.sil((-3,-10.4,18),(-3,-10.4,9),2.9,3.5,KAUCUK,20)
donel(m,[(17.6,8.34),(17.6,8.62),(21.2,8.62),(21.2,8.34)],(0,0,0),'z',lambda p,n:px(482+456*(.5+.5*max(-1,min(1,p.y/8.7))),340+(21.2-p.z)/3.6*60),36);m.kutu(8.1,9.4,-4,4,10,40,.3,dict(rk=CELIK),1);m.kutu(5,9,-3,3,-1.4,-.2,.2,dict(rk=CELIK),1);O.append(m.yaz('Tup9'))
# --- tripod lamba: yükseklik 156, kafa 30 x 34 x 26
m=M();Z0=122.;F=(0,0,560,680);m.kutu(-13,13,-15,15,Z0,Z0+34,2.2,dict(on=F,yan=(570,0,300,680)),4);Y=lambda x,y:yer(x,y,F,-15,15,Z0,Z0+34)
for d in(-6,-2,2,6,10,-10):
    m.yol([(-13,d,Z0+3),(-15.6,d,Z0+4.5),(-16.6,d,Z0+17),(-15.6,d,Z0+29.5),(-13,d,Z0+31)],.22,CELIK,6);m.yol([(-13,-13.5,Z0+17+d),(-15.4,-12.5,Z0+17+d),(-16.3,0,Z0+17+d),(-15.4,12.5,Z0+17+d),(-13,13.5,Z0+17+d)],.22,CELIK,6)
m.yol([(0,-6,Z0+34),(0,-5.4,Z0+38),(0,5.4,Z0+38),(0,6,Z0+34)],.8,KREM,8)
for s in(-1,1): m.kutu(-2,2,s*16.3-.35,s*16.3+.35,Z0-7,Z0+19,.15,{},1);m.sil((0,s*15,Z0+17),(0,s*19,Z0+17),1.1,None,CELIK,12);m.kutu(-2.6,2.6,s*19.2-.3,s*19.2+.3,Z0+16.2,Z0+17.8,.2,dict(rk=CELIK),1)
m.kutu(-2,2,-16.6,16.6,Z0-7.6,Z0-6.9,.15,{},1);m.sil((0,0,Z0-7),(0,0,104),2.4,None,CELIK,18);m.sil((0,0,106),(0,0,100),4.0,None,CELIK,18);m.sil((0,0,100),(0,0,62),1.5,None,CELIK,12);m.sil((0,0,64),(0,0,60),2.6,None,CELIK,14)
for a in(math.radians(180),math.radians(60),math.radians(-60)):
    c=Vector((math.cos(a),math.sin(a),0));A=c*3.6+Vector((0,0,102));B=c*42+Vector((0,0,2));D_2=A.lerp(B,.62);m.sil(A,D_2,1.7,None,CELIK,14);m.sil(D_2,B,1.2,None,CELIK,14);m.sil(D_2-(B-A).normalized()*3,D_2+(B-A).normalized()*1.5,2.2,None,CELIK,14);m.sil(D_2,c*2+Vector((0,0,62)),.55,None,CELIK,8);m.sil(c*42+Vector((0,0,0)),c*42+Vector((0,0,2.4)),3.4,2.2,KAUCUK,14)
import random;rr=random.Random(4);P=[(8,3,Z0+2),(7,4,Z0-8)]
for k in range(100): t=k*.42;P.append((7.0+.35*math.sin(k*.9)+k*.012,4+(7.5+.3*math.sin(k*.37))*math.sin(t),88+(13+.4*math.cos(k*.31))*math.cos(t)))
m.yol(P,.42,KEHRI,6);O.append(m.yaz('Tripod'))
# --- tork anahtarı 40 cm, tornavida 26 cm, havya, bant
def yat(m,P,Y0,hh,L,z=0,uvz=None): donel(m,P,(0,0,z),'y',lambda p,n:px(2+(1-min(max(p.y/L,0),1))*996,Y0+hh*(.5-.46*max(-1,min(1,(p.x if abs(p.x)>1e-6 else 0)/max(uvz or 1,1e-6))))),18)
m=M();L=40.;q=L/936*64;m.sil((-1.5,L-2.8,0),(1.5,L-2.8,0),2.75,None,CELIK,28,uv=lambda p,n:px(2+(1-p.y/L)*996,68-p.z/2.75*62));m.sil((1.5,L-2.8,0),(3.4,L-2.8,0),.65,None,CELIK,4)
donel(m,[(0,1.15),(.3,1.45),(5,1.45),(5.1,1.3),(5.4,1.3),(5.5,1.45),(12.5,1.45),(12.8,1.15),(16,1.0),(22,.95),(27,1.05),(33,1.05),(35.4,1.05)],(0,0,0),'y',lambda p,n:px(2+(1-p.y/L)*996,68-p.z/2.75*60),20);O.append(m.yaz('Tork'))
m=M();L=26.;donel(m,[(0,.7),(.5,1.25),(1.5,1.35),(6.5,1.3),(8.4,1.05),(9.4,1.25),(10.4,1.2),(10.6,.38),(22.5,.38),(23.6,.62),(26,.55)],(0,0,0),'y',lambda p,n:px(2+(1-p.y/L)*996,203-p.z/1.4*50),18);O.append(m.yaz('Tornavida'))
_t=_s.split("m.ekle(b,et)")[1].split("O.append(m.yaz('Tup'))\n")[1]
_t=_t.replace("((20,0,0,0),(4,-38,0,-18),(-8,30,0,22),(-16,-14,0,-12),(0,49,0,24),(-24,8,0,70))","((-90,-26,0,-10),(-92.9,-26.2,8.0,-10),(-92.6,-26,4.0,-10),(-95,-14,4,-10),(-95,-14,6,-10),(-95,-8,2,0),(-30,-8,0,-8),(40,52,0,10),(-80,2,3,0),(-88,4,1.4,0))").replace("cm.location=(-120,-8,52)","cm.location=(-135,-10,34)").replace("(0,4,12)","(-88,-8,4)").replace("cd.lens=42","cd.lens=38").replace("energy=260000","energy=900000").replace("(-80,-110,130)","(-180,-140,240)").replace("a.name[5:]","{'OlcerIbre':'Olcer','OlcerDugme':'Olcer','ProbK':'Olcer','ProbS':'Olcer','Sigort':'Aletler','Tork':'Aletler','Tornavida':'Aletler'}.get(a.name[5:],a.name[5:])")
exec(_t)
