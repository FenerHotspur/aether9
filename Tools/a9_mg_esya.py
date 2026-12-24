# Ay mağarasının eşyaları: folyo ayna, güneş pilli akü kutusu, kamp lambası, ağızdaki lav setinin üstünde üç ayak ve ip. Atlas: a9_pk_mesh.py. python3 Tools/a9_mg_esya.py
import sys,os
_s=open('Tools/a9_pk_mesh.py',encoding='utf-8').read();exec(_s.split("if __name__=='__main__':")[0]);A.clear()
@var('SM_MG_Folyo')
def _(p):                                                          # 60x60 cm çerçeveye gerilmiş folyo; +X aynanın yüzü
    p.kutu((0,0,0),(.5,60,60),'FOLYO',None,.1)
    for q in(-1,1): p.sil((0,q*31,-32),(0,q*31,32),1.1,'CELIK',10);p.sil((0,-32,q*31),(0,32,q*31),1.1,'CELIK',10)
    for y in(-31,31):
        for z in(-31,31): p.kutu((0,y,z),(3,4,4),'KIRMIZI',None,.4)
    p.boru([(-1,-14,-30),(-9,-14,-22),(-9,14,-22),(-1,14,-30)],.8,'SIYAH',8);p.k=[((0,0,0),(3,64,64))]
@var('SM_MG_Aku')
def _(p):                                                          # akü kutusu: üstünde yatık güneş gözeleri, ölçü saati, lamba yuvası
    p.kutu((0,0,13),(34,46,26),'KUTU',None,1.6);p.kutu((0,0,1),(30,42,2),'LASTIK',None,.5);m=Ry(-38)
    c=V((-3,0,40));p.kutu(c,(2.4,50,50),'CELIK',m,.5)
    for i in range(5):
        for j in range(5): p.kutu(c+m@V((1.35,-19.2+i*9.6,-19.2+j*9.6)),(.3,9.,9.),'MAVI',m,.1)
    for q in(-1,1): p.boru([(0,q*20,26),(-4,q*22,32),c+m@V((-1.2,q*22,0))],.9,'CELIK',8)
    p.gos(2,(17.4,-10,14),(1,0,0),6);p.lamba((17.2,8,18),(1,0,0),1.1);p.boru([(17,16,8),(24,18,4),(26,10,2)],.8,'SIYAH',8);p.boru([(-4,-23,22),(-4,-27,22),(4,-27,22),(4,-23,22)],.9,'SIYAH',8);p.k=[((0,0,13),(34,46,26)),((-3,0,42),(28,50,34))]
@var('SM_MG_Lamba')
def _(p):                                                          # kamp lambası
    p.don((0,0,0),(0,0,1),[(0,8),(1.5,8),(3,6.4),(6,6.2),(6.4,4)],'KIRMIZI',18);p.e.don((0,0,6.4),(0,0,1),[(0,3.8),(9,3.8),(10,2.4)],'BOYA',14)
    for f_ in p.e.f: pass
    p.e.u=[[(.5,.25)]*len(f) for f in p.e.f]
    for k in range(6): a=k*pi/3;p.boru([(5.4*math.cos(a),5.4*math.sin(a),6),(5.6*math.cos(a),5.6*math.sin(a),12),(4.6*math.cos(a),4.6*math.sin(a),17.5)],.28,'CELIK',5)
    p.don((0,0,17),(0,0,1),[(0,5.2),(1.6,5.2),(3,2.4),(3.4,0)],'KIRMIZI',18);p.boru([(0,-5,18),(0,-6,24),(0,6,24),(0,5,18)],.4,'CELIK',6);p.k=[((0,0,10),(15,15,21))]
@var('SM_MG_Ayak')
def _(p):                                                          # ağızda üç ayak, makara, vinç, aşağı inen halat; z=0 zemin
    T=V((0,0,310))
    for k in range(3): a=k*2*pi/3+.5;b=V((190*math.cos(a),190*math.sin(a),-20));p.sil(b,T,4.2,'SARI',10);p.kutu(b+V((0,0,-2)),(30,30,4),'CELIK',None,.8);p.sil(b.lerp(T,.45),V((190*math.cos(a+2*pi/3),190*math.sin(a+2*pi/3),-20)).lerp(T,.45),1.6,'CELIK',8)
    p.kutu(T,(22,22,14),'CELIK',None,1.5);p.don(T+V((0,-3,-26)),(0,1,0),[(0,14),(1.4,14),(1.8,11),(4.2,11),(4.6,14),(6,14)],'CELIK',22);p.sil(T-V((0,0,7)),T-V((0,0,26)),1.6,'CELIK',8)
    p.sil(T+V((11,0,-26)),V((11,0,-140)),1.1,'TURUNCU',8);p.boru([tuple(T+V((-11,0,-26))),(-70,-40,150),(-112,-70,74)],1.1,'TURUNCU',8);p.sil((-104,-86,66),(-120,-54,66),14,'KIRMIZI',18);p.kutu((-112,-70,52),(40,44,20),'GRI',M.Rotation(.46,3,'Z'),1.)
    p.k=[((0,0,150),(20,20,320))]
@var('SM_MG_Agiz')
def _(p):                                                          # lav seti: 11 m ağız, dışa yatan sırt, içeride dibi görünmeyen karanlık huni (arazi delinmez)
    import random as r_;Q=r_.Random(4);n=56;gu=[sum(Q.uniform(-1,1)*math.cos(k*2*pi*i/n+Q.random()*0) for k in(2,3,5,8))*.25 for i in range(n)];w=[Q.uniform(-1,1) for _ in range(n)]
    def hal(r,z,g=0.,i_=1.): return [V(((r+g*gu[i]*60)*math.cos(2*pi*i/n),(r+g*gu[i]*60)*math.sin(2*pi*i/n),z*(1+i_*.32*gu[i]+.10*i_*w[i]))) for i in range(n)]
    H=[hal(1180,-60,.6,0),hal(1010,18,.8),hal(860,74,.9),hal(745,128,.9),hal(668,150,1.),hal(606,132,1.),hal(566,70,.9),hal(540,10,.8,0)]
    for a,b in zip(H,H[1:]):
        for i in range(n): j=(i+1)%n;p.yuz([a[i],a[j],b[j],b[i]],'GRI')
    ic=G();
    for a,b in zip([H[-1]],[hal(500,9,.6,0)]):
        for i in range(n): j=(i+1)%n;p.c.yuz([a[i],a[j],b[j],b[i]],'SIYAH')
    p.c.yuz(hal(502,9.2,.6,0),'SIYAH')
    for k in range(26):
        a=Q.uniform(0,2*pi);r=Q.uniform(690,1080);s=Q.uniform(14,52);p.kutu((r*math.cos(a),r*math.sin(a),max(6,150-(r-668)*.33)),(s,s*Q.uniform(.6,.95),s*Q.uniform(.5,.8)),'GRI',M.Rotation(Q.uniform(0,3),3,'Z')@M.Rotation(Q.uniform(-.5,.5),3,'X'),s*.14)
D='Kaynak_Varliklar/Magara/';_w=_s.split("if __name__=='__main__':")[1].replace("D+'Modeller/%s.fbx'","D+'Esya/%s.fbx'").replace("Belge/uretilen.json","esya.json")
import textwrap;os.makedirs(D+'Esya',exist_ok=True);sys.argv=['x','yaz'];exec(textwrap.dedent(_w))
