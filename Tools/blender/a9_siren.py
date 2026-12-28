"""UYARI SİRENİ, sahibin resminden (Kaynak_Varliklar/Florida/Siren/sahip/01_siren.jpg): kare ağızlı huni, davul gövde, kanatçıklı motor, döner tabla; galvaniz direk ve tek merdiven.
Ölçek: huninin ağzı 1,22 m kabul edildi, öteki ölçüler resimdeki orandan. İki parça: SM_SR_Govde (duran) ve SM_SR_Bas (kendi ekseninde döner; ağzı +x). -> Kaynak_Varliklar/Florida/Siren/fbx    python3 Tools/blender/a9_siren.py"""
import os
_b=os.path.dirname(os.path.abspath(__file__))+'/..';_s=open(_b+'/a9_ks_mesh.py',encoding='utf-8').read().split('Z=28.5;KX,KY')[0]
exec(_s.replace("'..','Kaynak_Varliklar','EarthSide','Yuruyus'","'..','Kaynak_Varliklar','Florida','Siren','fbx'").replace("BURA=os.path.dirname(os.path.abspath(__file__))","BURA=_b"))
S_,G_,K_='SR_Sari','SR_Galvaniz','SR_Koyu';H=12.2      # direk boyu, m
def vida(p,c,n,r=.017): c=Vector(c);n=Vector(n).normalized();p.boru(c,c+n*.02,r,S_,6);p.boru(c+n*.0,c+n*.026,r*.62,K_,6)
def disk(p,a,b,r,n,k=40):      # iki ucu kapalı silindir
    a,b=Vector(a),Vector(b);p.boru(a,b,r,n,k);d=(b-a).normalized();x=d.orthogonal().normalized();y=d.cross(x);L=[(x*C(2*pi*i/k)+y*S(2*pi*i/k))*r for i in range(k)];p.yuz([b+q for q in L],n,[(0,0)]*k);p.yuz([a+q for q in L[::-1]],n,[(0,0)]*k)
# ---- duran parça
p=P();disk(p,(0,0,-.6),(0,0,H-.36),.145,G_,24);p.kutu((0,0,.06),(.62,.62,.05),G_);[p.boru((x*.24,y*.24,.04),(x*.24,y*.24,.17),.018,K_,6) for x in(-1,1) for y in(-1,1)];p.kutu((0,0,-.1),(1.3,1.3,.3),'SR_Beton')
for z in(H-.36,H-.325): p.kutu((0,0,z),(.50,.50,.03),G_ if z<H-.34 else S_)
for x in(-1,1):
    for y in(-1,1): p.boru((x*.2,y*.2,H-.42),(x*.2,y*.2,H-.29),.014,K_,6)
disk(p,(0,0,H-.31),(0,0,H-.27),.21,S_,28);disk(p,(0,0,H-.27),(0,0,H-.02),.345,S_,44)
for z in(H-.27,H-.03): disk(p,(0,0,z-.012),(0,0,z+.012),.372,S_,44);[vida(p,(.358*C(i*pi/6),.358*S(i*pi/6),z+.012),(0,0,1)) for i in range(12)]
p.kutu((0,-.40,H-.15),(.36,.19,.21),S_);[vida(p,(x*.15,-.495,H-.15+z*.08),(0,-1,0),.011) for x in(-1,1) for z in(-1,1)]      # klemens kutusu
p.hat([(.06,-.43,H-.25),(.06,-.43,H-.42),(.10,-.24,H-.72),(.10,-.20,H-1.0)],.026,G_,10);p.boru((.10,-.20,H-1.0),(.10,-.20,.9),.026,G_,10);p.kutu((.10,-.24,1.2),(.26,.14,.40),G_)
for z in range(1,12): p.kutu((.10,-.175,z+.1),(.09,.05,.03),G_)
for s in(-1,1): p.kutu((-.32,s*.20,(H-.75+2.6)/2),(.055,.012,H-.75-2.6),G_)      # merdiven, yerden 2,6 m'de başlar: izinsiz çıkılmasın
for i in range(int((H-3.5)/.32)): p.boru((-.32,-.20,2.75+i*.32),(-.32,.20,2.75+i*.32),.013,G_,8)
for z in(3.,5.4,7.8,10.2): [p.kutu((-.23,s*.165,z),(.20,.012,.05),G_) for s in(-1,1)];p.kutu((-.13,0,z),(.03,.36,.05),G_)
p.yaz('SM_SR_Govde')
# ---- dönen baş: ekseni tablanın ortası, z=0 tablanın üstü
p=P();z0=.62;p.kutu((0,0,.03),(.46,.46,.05),S_);p.kutu((0,0,.10),(.40,.34,.05),S_)
for x in(-1,1):
    for y in(-1,1): vida(p,(x*.19,y*.19,.055),(0,0,1))
p.kutu((0,0,.24),(.27,.30,.28),S_);p.kutu((0,-.155,.22),(.20,.02,.20),S_);p.kutu((0,.155,.22),(.20,.02,.20),S_)
disk(p,(-.135,0,z0),(.135,0,z0),.44,S_,56)
for x in(-.135,.135): disk(p,(x-.014,0,z0),(x+.014,0,z0),.468,S_,56);[vida(p,(x+.014,.452*C(i*pi/8),z0+.452*S(i*pi/8)),(1,0,0),.013) for i in range(16)];[vida(p,(x-.014,.452*C(i*pi/8),z0+.452*S(i*pi/8)),(-1,0,0),.013) for i in range(16)]
p.kutu((0,-.445,z0+.02),(.16,.02,.16),S_)
disk(p,(.149,0,z0),(.20,0,z0),.30,S_,40)
# huni: boğazdan ağza üstel açılır, dört yüz; içi görünür
B0,B1,X0,X1=.16,.61,.19,1.0;n=12;pr=[(X0+(X1-X0)*i/n,B0*(B1/B0)**((i/n)**1.18)) for i in range(n+1)]
for (xa,a),(xb,b) in zip(pr,pr[1:]):
    for q in range(4):
        R=lambda x,h,s,o=0.:[(x,(h+o)*u,z0+(h+o)*v) for u,v in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1)))[q]];A,B=R(xa,a,0),R(xb,b,0);A2,B2=R(xa,a,0,.012),R(xb,b,0,.012);p.yuz([A[0],B[0],B[1],A[1]],S_);p.yuz([A2[1],B2[1],B2[0],A2[0]],S_)
for u,v,w,h in((0,-1,2*B1+.06,.045),(0,1,2*B1+.06,.045)): p.kutu((X1,0,z0+v*(B1+.012)),(.05,w,h),S_)
for v in(-1,1): p.kutu((X1,v*(B1+.012),z0),(.05,.045,2*B1+.06),S_)
for (xa,a),(xb,b) in zip(pr,pr[1:]):      # dış kaburga
    for u,v in((1,0),(-1,0),(0,1),(0,-1)): A,B=Vector((xa,u*(a+.012),z0+v*(a+.012))),Vector((xb,u*(b+.012),z0+v*(b+.012)));o=Vector((0,u,v))*.035;t=Vector((0,-v,u))*.006;[p.yuz(q,S_) for q in([A+t,B+t,B+t+o,A+t+o],[A-t+o,B-t+o,B-t,A-t],[A+t+o,B+t+o,B-t+o,A-t+o])]
disk(p,(.19,0,z0),(.24,0,z0),.155,K_,28);disk(p,(.24,0,z0),(.30,0,z0),.085,S_,20);[p.kutu((.23,.12*C(i*2*pi/9),z0+.12*S(i*2*pi/9)),(.10,.035,.012),S_,0,0,i*2*pi/9) for i in range(9)]      # çark: 9 kanat (sesin 9 deliği)
# motor
disk(p,(-.149,0,z0),(-.20,0,z0),.27,S_,36);disk(p,(-.20,0,z0),(-.44,0,z0),.185,S_,28);disk(p,(-.44,0,z0),(-.56,0,z0),.215,S_,32);disk(p,(-.56,0,z0),(-.575,0,z0),.10,S_,20)
for i in range(28): a=i*2*pi/28;p.kutu((-.32,.200*C(a),z0+.200*S(a)),(.23,.034,.006),S_,0,0,a)
p.kutu((-.33,-.235,z0+.02),(.13,.09,.13),S_);p.halka((-.32,0,z0+.262),.030,.008,S_,16,6,'y');p.hat([(-.33,-.24,z0-.05),(-.33,-.26,z0-.22),(-.24,-.27,z0-.42),(-.20,-.20,.08)],.019,G_,8)
p.yaz('SM_SR_Bas')
