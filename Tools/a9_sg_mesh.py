# Sigorta panosu, seramik sigorta (sağlam, yanmış) ve köprü teli. a9_pk_mesh.py'nin atlası ve yazıcısıyla; yazılan klasör: Kaynak_Varliklar/Paket/Sigorta. python3 Tools/a9_sg_mesh.py
import sys,os
_s=open('Tools/a9_pk_mesh.py',encoding='utf-8').read();exec(_s.split("if __name__=='__main__':")[0]);A.clear()
YA=(-24.,-8.,8.,24.)                                              # dört göz; hücre merkezleri (y, cm)
def simge(p,k,y,z,x):                                             # boyayla basılmış resim: lamba, çekiç, damla, yaprak
    def D(cy,cz,r,u='BEYAZ',a=0,b=2*pi,n=16): p.yuz([(x,y+cy,z+cz)]+[(x,y+cy+r*math.sin(a+(b-a)*i/n),z+cz+r*math.cos(a+(b-a)*i/n)) for i in range(n+1)],u);p.yn.append((V((x,y+cy,z+cz)),V((1,0,0))))
    K=lambda cy,cz,w,h,r=0.: p.kutu((x-.02,y+cy,z+cz),(.12,w,h),'BEYAZ',M.Rotation(r,3,'X'),0)
    if k==0: D(0,.6,1.9);K(0,-1.7,1.5,.9);K(0,-2.6,1.1,.4);[K(3.*math.sin(t),.6+3.*math.cos(t),.3,.9,-t) for t in(-1.1,-.55,0,.55,1.1)]
    if k==1: K(.55,-1.1,.8,4.2,.5);K(-1.2,1.6,4.,1.6,.5)
    if k==2: p.yuz([(x,y,z+3.1)]+[(x,y+1.95*math.sin(t),z-.7+1.95*math.cos(t)) for t in [.95+(2*pi-1.9)*i/14 for i in range(15)]],'BEYAZ');p.yn.append((V((x,y,z+.22)),V((1,0,0))))
    if k==3: p.yuz([(x,y-2.2,z-1.8),(x,y-.2,z-1.6),(x,y+1.7,z+.4),(x,y+2.2,z+2.6),(x,y-.2,z+2.),(x,y-2.,z+.2)],'BEYAZ');p.yn.append((V((x,y,z+.4)),V((1,0,0))));K(-2.1,-2.3,.35,2.,-.8)
@var('SM_A9_SG_Pano')
def _(p):
    p.kutu((0,0,0),(8,74,50),'GRI',None,1.);p.kutu((4.2,0,0),(.8,68,44),'KOYU',None,.3)
    for x,y in((4.4,-35),(4.4,35)): [p.viz((x-.4,y,z),(1,0,0),1.) for z in(-22,22)]
    for k,y in enumerate(YA):
        p.kutu((5.,y,-4),(1.6,11,25),'SIYAH',None,.5);simge(p,k,y,14.6,4.68)
        for q in(-1,1):                                              # yaylı pirinç yuva
            z=-4+q*6.6
            for s in(-1,1): p.kutu((7.6,y+s*2.35,z),(3.6,.35,2.6),'PIRINC',None,.1);p.kutu((9.5,y+s*2.6,z),(.8,.35,2.6),'PIRINC',Rz(s*22),.1)
            p.kutu((5.95,y,z),(.4,5.2,3.4),'PIRINC',None,.1);p.viz((6.1,y,z+q*2.6),(1,0,0),.7,'PIRINC')
    for y in YA: p.boru([(1,y,25),(1,y,30),(0,y,46),(-2,y,64)],1.1,'SIYAH',8)
    p.boru([(0,-30,25),(0,-30,34),(-3,-30,42)],1.9,'CELIK',10);p.kutu((3,0,26.4),(3,30,2.),'CELIK',None,.4)
@var('SM_A9_SG_Lamba')
def _(p): p.kutu((0,0,0),(.4,2.8,2.8),'CELIK',None,.2);p.lamba((.2,0,0),(1,0,0),.9)
def sig(p,yanik):
    p.don((0,0,-4.2),(0,0,1),[(0,1.7),(.3,1.95),(8.1,1.95),(8.4,1.7)],'BEYAZ',20)
    for q in(-1,1): p.don((0,0,q*4.1),(0,0,q),[(-.9,1.98),(-.9,2.12),(1.5,2.12),(1.8,1.8),(1.8,0)],'PIRINC',20);p.kutu((0,0,q*6.6),(.5,2.6,1.8),'PIRINC',None,.15)
    p.don((1.9,0,0),(1,0,0),[(0,.75),(.12,.75),(.12,.55)],'CELIK',12);p.don((1.88,0,0),(1,0,0),[(0,.55),(1.1 if yanik else .1,.45),(1.25 if yanik else .14,0)],'KIRMIZI' if yanik else 'CELIK',10)   # gösterge pimi: tel eriyince yay dışarı iter
    for z in(-2.2,2.2): p.don((0,0,z-.35),(0,0,1),[(0,1.97),(0,1.985),(.7,1.985),(.7,1.97)],'KOYU' if yanik else 'MAVI',20)
    if yanik: p.don((0,0,2.6),(0,0,1),[(0,1.96),(.1,1.99),(.75,1.99),(.8,1.96)],'SIYAH',20)
    p.k=[((0,0,0),(4.2,4.2,15))]
@var('SM_A9_SG_Sigorta')
def _(p): sig(p,False)
@var('SM_A9_SG_SigortaYanik')
def _(p): sig(p,True)
@var('SM_A9_SG_Tel')
def _(p):
    p.boru([(0,0,-7.4),(0,0,-5.4),(.9,.3,-3.6),(1.5,-.2,0),(.9,.2,3.6),(0,0,5.4),(0,0,7.4)],.32,'BAKIR',8)
    for q in(-1,1): p.boru([(.35*math.cos(t*1.7),.35*math.sin(t*1.7),q*(5.2+t*.28)) for t in range(8)],.16,'BAKIR',6)
    p.k=[((.6,0,0),(2.4,1.4,15))]
@var('SM_A9_SG_Kagit')
def _(p):                                                         # el çizimi plan: krater, rota, üç durak. İki yüzlü, 15x21 cm
    p.kutu((0,0,0),(.12,15,21),'BEYAZ',None,0);L=lambda a,b,w=.16,u='KOYU':p.kutu((.08,(a[0]+b[0])/2,(a[1]+b[1])/2),(.05,w,math.dist(a,b)+w),u,M.Rotation(-math.atan2(b[0]-a[0],b[1]-a[1]),3,'X'),0)
    C=lambda y,z,r,n=14,u='KOYU':[L((y+r*math.cos(2*pi*i/n),z+r*math.sin(2*pi*i/n)),(y+r*math.cos(2*pi*(i+1)/n),z+r*math.sin(2*pi*(i+1)/n)),.13,u) for i in range(n)]
    C(-2.5,3,3.1);C(-2.5,3,2.5,12);C(4.2,-3.4,1.3,9);R_=[(5.6,8.4),(3.4,6.6),(2.6,3.2),(3.6,-.6),(1.2,-4.2),(-3.6,-5.6)];[L(a,b,.2,'KIRMIZI') for a,b in zip(R_,R_[1:])];[C(y,z,.55,7,'MAVI') for y,z in(R_[0],R_[2],R_[5])]
    [L((-6,-7.6-k*.95),(-6+(9.,6.5,7.8)[k],-7.6-k*.95),.12) for k in range(3)];L((-6,9.2),(1.5,9.2),.2);p.k=[((0,0,0),(1.2,15,21))]
@var('SM_A9_SG_Delik')
def _(p):                                                         # içe kıvrılmış sac, çevresinde buz
    import random as r_;Q=r_.Random(7);n=13;I=[(1.5*Q.uniform(.8,1.15)) for _ in range(n)];pt=lambda r,i,x:(x,r*math.cos(2*pi*i/n),r*math.sin(2*pi*i/n))
    p.yuz([pt(1.75,i,.15) for i in range(n)],'SIYAH');p.yn.append((V((.15,0,0)),V((1,0,0))))
    for i in range(n): j=(i+1)%n;p.yuz([pt(I[i],i,1.1*I[i]/1.5),pt(I[j],j,1.1*I[j]/1.5),pt(2.7,j,.1),pt(2.7,i,.1)],'CELIK')
    for i in range(26): a=Q.uniform(0,2*pi);d=Q.uniform(2.8,7.5);l=Q.uniform(.5,1.7)*(1-d/10);p.kutu((.12,d*math.cos(a),d*math.sin(a)),(.12,l*.35,l*2.4),'BEYAZ',M.Rotation(a+pi/2,3,'X'),0)
@var('SM_A9_SG_Yama')
def _(p):
    p.kutu((.25,0,0),(.5,15,13),'FIRCA',M.Rotation(.12,3,'X'),.15);[p.viz(M.Rotation(.12,3,'X')@V((.5,y,z)),(1,0,0),.55) for y in(-6,0,6) for z in(-5,5)];p.kutu((.05,0,0),(.2,17,15),'LASTIK',M.Rotation(.10,3,'X'),.05)
D='Kaynak_Varliklar/Paket/';_w=_s.split("if __name__=='__main__':")[1].replace("D+'Modeller/%s.fbx'","D+'Sigorta/%s.fbx'").replace("uretilen.json","sigorta.json")
import textwrap;os.makedirs(D+'Sigorta',exist_ok=True);sys.argv=['x','yaz'];exec(textwrap.dedent(_w))
