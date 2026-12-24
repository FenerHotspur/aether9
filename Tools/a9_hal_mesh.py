# Cape Halcyon, 9 numaralı fırlatma alanı: kule kolları, vinç, tank sahası, boru köprüsü, ışık kuleleri, çit, kapı, trafo, sığınak, tabela.
# Sahibin referans kareleri (25 Aralık 2026) yeniden modellendi; NASA amblemi ve bayrak kullanılmaz. Ölçü metre, çerçeve saha (Unreal'de y ters). python3 Tools/a9_hal_mesh.py
import os,sys
_b=os.path.dirname(os.path.abspath(__file__));_s=open(_b+'/a9_ks_mesh.py',encoding='utf-8').read().split('Z=28.5;KX,KY')[0]
exec(_s.replace("'EarthSide','Yuruyus'","'EarthSide','Halcyon'").replace("BURA=os.path.dirname(os.path.abspath(__file__))","BURA=_b"))
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from PIL import Image,ImageDraw,ImageFont
KIR,CEL,BET,TAN,GAL,SAR,YES,KOY,TEL,TAB,PRJ='ED_Kule','ED_Celik','ED_Beton','ED_Tank','ED_KuleKorkuluk','ED_SariBoya','ED_Yesil','ED_Koyu','ED_Tel','ED_Tabela','ED_Projektor'
bpy.ops.import_scene.fbx(filepath=_b+'/../Kaynak_Varliklar/EarthSide/Modeller/SM_ED_Zemin.fbx');_o=[o for o in bpy.data.objects if o.type=='MESH'][0]
_v=np.array([_o.matrix_world@v.co for v in _o.data.vertices]);_v=_v[(abs(_v[:,0])<1500)&(abs(_v[:,1])<1500)];_z=LinearNDInterpolator(_v[:,:2],_v[:,2],0.);bpy.data.objects.remove(_o)
zem=lambda x,y:float(_z(x,y))
# ---- tabela sayfası 2048x1024
FT=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',n)
I=Image.new('RGB',(2048,1024),(214,209,196));d=ImageDraw.Draw(I);TU={}
def yer(k,x,y,w,h,zem_,L):
    d.rectangle((x,y,x+w-1,y+h-1),fill=zem_)
    for t,yy,n,r in L: f=FT(n);d.text((x+w/2-d.textlength(t,font=f)/2,y+yy),t,font=f,fill=r)
    TU[k]=(x/2048,y/1024,(x+w)/2048,(y+h)/1024)
B_,K_,S_=(226,222,210),(150,32,24),(34,36,40)
yer('ad',0,0,1200,420,B_,[('CAPE HALCYON',60,150,S_),('LAUNCH COMPLEX 9',240,100,(40,74,104))]);d.rectangle((14,14,1186,406),outline=(40,74,104),width=10)
yer('yasak',1200,0,848,420,B_,[('RESTRICTED AREA',24,92,B_),('CAPE HALCYON LC-9',160,64,S_),('AUTHORIZED PERSONNEL ONLY',246,48,S_),('NO TRESPASSING',320,72,K_)])
d.rectangle((1200,0,2047,140),fill=K_);f=FT(92);d.text((1624-d.textlength('RESTRICTED AREA',font=f)/2,20),'RESTRICTED AREA',font=f,fill=B_);d.rectangle((1206,6,2041,413),outline=(120,110,96),width=8)
yer('lox',0,430,1000,300,(222,219,208),[('LIQUID OXYGEN',10,118,(46,58,70)),('LOX  2',130,90,(46,58,70)),('NO SMOKING',220,66,K_)])
yer('lh2',1010,430,1000,300,(222,219,208),[('LIQUID HYDROGEN',10,108,(46,58,70)),('LH2  1',130,90,(46,58,70)),('NO SMOKING',220,66,K_)])
yer('dokuz',940,740,1108,280,(150,149,143),[('AETHER 9',18,230,(38,44,54))]);yer('volt',0,740,420,280,(214,166,30),[('DANGER',20,86,S_),('13 800 VOLTS',130,54,S_),('KEEP OUT',200,54,S_)])
a=np.asarray(I).astype(np.float32);r=np.random.default_rng(9)
from scipy.ndimage import gaussian_filter as gf
n1=gf(r.standard_normal((1024,2048)),40);n1/=n1.std();n2=gf(r.standard_normal((1024,2048)),(30,2));n2/=n2.std();n3=gf(r.standard_normal((1024,2048)),3);n3/=n3.std()
kir=np.clip(.08+.10*n1+.10*n2,0,.45)[...,None];a=a*(1-kir)+np.array([112,74,42])*kir;kp=np.clip((n3+.7*n1-2.35)*4,0,1)[...,None];a=a*(1-kp)+np.array([104,62,38])*kp
Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(CIK+'/T_US_Tabela.png')
def pano(p,k,c,normal,w,ayak=0.,ar=True):
    x0,y0,x1,y1=TU[k];n=Vector(normal).normalized();u=Vector((0,0,1));sag=u.cross(n);h=w*(y1-y0)/(x1-x0)/2;c=Vector(c);p.kart(c+n*.05,sag,u,w,h,TAB,TU[k])
    if ar: p.kutu(c,(w,.08,h),CEL,math.atan2(sag.y,sag.x))
    if ayak:
        for s in(-.38,.38): q=c+sag*w*s-n*.13;p.boru((q.x,q.y,c.z-h/2-ayak),(q.x,q.y,c.z+h/2),.07,CEL,6)
def kafes(p,a,b,g,r,n,adim=None,k=5):                                    # a->b kare kafes kiriş, kenar g
    a,b=Vector(a),Vector(b);e=(b-a);L=e.length;e.normalize();y=Vector((0,0,1)).cross(e) if abs(e.z)<.9 else Vector((1,0,0));y.normalize();z=e.cross(y);m=max(1,round(L/(adim or g*1.3)));K=[(y*i+z*j)*g/2 for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
    for q in K: p.boru(a+q,b+q,r,n,k)
    for i in range(m+1):
        c=a+e*L*i/m
        for j in range(4):
            p.boru(c+K[j],c+K[(j+1)%4],r*.6,n,4)
            if i<m: s=(i+j)%2;p.boru(c+K[(j+s)%4],a+e*L*(i+1)/m+K[(j+1-s)%4],r*.6,n,4)
def merdiven(p,x,y,z0,z1,yx,yy,n=GAL):
    for s in(-.22,.22): p.boru((x+yy*s,y+yx*s,z0),(x+yy*s,y+yx*s,z1),.03,n,5)
    for i in range(int((z1-z0)/.6)): p.boru((x-yy*.22,y-yx*.22,z0+.3+i*.6),(x+yy*.22,y+yx*.22,z0+.3+i*.6),.018,n,4)
# ================================================= kule eki: kollar, vinç, borular
p=P();p.M=Matrix.Translation((-16.5,0,0))
for i,(z,R) in enumerate(((50.,5.37),(63.,5.37),(76.,5.37),(88.,5.37),(97.,5.37),(106.,3.73),(114.,3.73))):
    x0,x1=16.6,R+2.9;kafes(p,(x0,0,z),(x1,0,z),1.9,.10,KIR,2.1);p.kutu(((x0+x1)/2,0,z-.98),(x0-x1,1.5,.06),CEL)
    p.kutu((R+2.0,0,z+.1),(1.9,2.6,2.5),'ED_Beyaz');p.kutu((R+2.0,0,z+1.42),(2.1,2.8,.12),CEL);p.kutu((R+.95,0,z-.1),(.35,1.3,1.3),CEL)
    for s in(-1,1):
        korkuluk(p,(x1,s*1.0),(x0,s*1.0),z+.95,1.,SAR)
        L=[Vector((x0-.4,s*.7,z+.4)).lerp(Vector((R+1.9,s*.8,z-.6)),t)+Vector((0,s*.35,-2.6*4*t*(1-t))) for t in np.linspace(0,1,9)]
        for a,b in zip(L,L[1:]): p.boru(a,b,.11,KOY,6)
        p.hat([(R+1.0,s*.55,z-.5),(R+.55,s*.6,z-1.0),(R+.16,s*.6,z-.8)],.09,GAL,6)
    p.boru((16.5,-1.1,z-1.4),(16.5,-1.1,z+1.4),.22,CEL,10);p.boru((16.5,1.1,z-1.4),(16.5,1.1,z+1.4),.22,CEL,10)
    kafes(p,(16.6,0,z+5.),(R+4.5,0,z+1.1),.25,.03,KIR,1.4,4)
p.yaz('SM_US_Kollar');p=P()
for i,(y,r,n) in enumerate(((-5.6,.24,GAL),(-4.9,.18,GAL),(-4.3,.18,'ED_Beyaz'),(4.2,.30,'ED_Beyaz'),(5.0,.2,GAL),(5.6,.14,GAL))):
    p.boru((31.35,y,28.),(31.35,y,146.-i*3),r,n,10)
    for z in range(34,144,11): p.kutu((31.2,y,z),(.4,r*3,.16),CEL)
for k in range(17):                                                          # dış merdiven: zikzak
    z=30.+k*6.7;s=1 if k%2 else -1;a,b=Vector((32.4,-2.6*s,z)),Vector((32.4,2.6*s,z+6.7))
    for o in(-.45,.45): p.boru(a+Vector((o,0,0)),b+Vector((o,0,0)),.07,CEL,5);p.boru(a+Vector((o,0,1.)),b+Vector((o,0,1.)),.03,SAR,5)
    for t in range(12): c=a.lerp(b,(t+.5)/12);p.kutu(c,(.9,.34,.04),GAL)
    p.kutu((32.4,2.9*s,z+6.7),(1.2,1.,.08),GAL)
zt=150.2;p.kutu((23.7,0,zt+.2),(13.5,13.5,.4),CEL);[korkuluk(p,a,b,zt+.4,1.1,SAR) for a,b in(((17.2,-6.5),(30.2,-6.5)),((30.2,-6.5),(30.2,6.5)),((30.2,6.5),(17.2,6.5)),((17.2,6.5),(17.2,-6.5)))]
p.boru((23.7,0,zt),(23.7,0,zt+5.),1.3,SAR,16);p.kutu((23.7,0,zt+6.),(4.,5.5,3.),SAR);p.kutu((23.7,-6.8,zt+6.2),(3.4,5.,3.2),SAR);p.kutu((25.2,3.6,zt+5.6),(1.6,1.8,2.2),'ED_Pencere')
kafes(p,(23.7,2.5,zt+7.6),(23.7,30.,zt+7.6),1.9,.12,SAR,2.4);p.boru((23.7,0,zt+7.5),(23.7,0,zt+13.),.16,SAR,8);p.boru((23.7,0,zt+13.),(23.7,22.,zt+8.6),.05,KOY,5);p.boru((23.7,0,zt+13.),(23.7,-8.8,zt+7.8),.05,KOY,5)
p.kutu((23.7,24.,zt+6.4),(1.8,1.6,.5),KIR);p.boru((23.7,24.,zt+6.2),(23.7,24.,zt-3.),.04,KOY,5);p.boru((23.7,24.,zt-3.),(23.7,24.,zt-4.2),.35,SAR,8,.12);p.halka((23.7,24.,zt-4.7),.35,.09,KOY,10,5,'x')
kafes(p,(28.6,-5.,zt+.4),(28.6,-5.,zt+15.),.8,.05,KIR,1.6);p.boru((28.6,-5.,zt+15.),(28.6,-5.,zt+22.),.05,CEL,5,.015)
for s in(-1,1):                                                                # taban gövdesi: yan yürüyüş yolu ve borular
    y=s*24.95;p.kutu((10.5,y,19.6),(56.,1.3,.10),GAL);korkuluk(p,(-17.5,y+s*.62),(38.5,y+s*.62),19.65,1.1,SAR);[p.boru((-17,s*24.6,h),(38,s*24.6,h),r,GAL,8) for h,r in((22.3,.22),(23.0,.16),(23.6,.16),(18.7,.28))]
    for x in range(-16,39,6): p.kutu((x,s*24.65,19.),(.18,.9,1.1),CEL);p.kutu((x+3,s*24.45,22.),(.3,.25,5.6),CEL)
    for t in range(16): p.kutu((-19.-t*.48,y,19.4-t*.46),(.42,1.2,.05),GAL)
    for o in(-.6,.6): p.boru((-18.6,y+o,19.5),(-26.4,y+o,12.1),.08,CEL,5);p.boru((-18.6,y+o,20.5),(-26.4,y+o,13.1),.03,SAR,5)
# alev kanalı ve saptırıcı (platformun altı)
for s in(-1,1): p.kutu((0,s*10.2,14.2),(96.,2.6,4.4),BET);p.kutu((0,s*10.2,16.5),(96.4,3.,.25),BET)
for s in(-1,1): p.yuz([(0,-8.9,17.2),(0,8.9,17.2),(s*26,8.9,12.05),(s*26,-8.9,12.05)][::s],KOY)
p.yaz('SM_US_KuleEk')
# ================================================= tank sahası
def kure(p,cx,cy,R,yazi,yon):
    g=zem(cx,cy);cz=g+R+3.4;lat=20
    for j in range(lat):
        for i in range(36):
            q=lambda i,j:(cx+R*S(pi*j/lat)*C(2*pi*i/36),cy+R*S(pi*j/lat)*S(2*pi*i/36),cz+R*C(pi*j/lat));p.yuz([q(i,j+1),q(i+1,j+1),q(i+1,j),q(i,j)],TAN)
    for h in(.38,-.02,-.42): p.halka((cx,cy,cz+R*h),R*math.sqrt(1-h*h)+.02,.09,TAN,40,5)
    for i in range(10):
        a=2*pi*(i+.5)/10;x,y=cx+R*.985*C(a),cy+R*.985*S(a);p.boru((x,y,g+3.2),(x,y,cz+.8),.46,TAN,10);p.kutu((x,y,g+1.6),(1.5,1.5,3.2),BET,a);p.kutu((x,y,g+.2),(2.3,2.3,.5),BET,a)
        b=2*pi*(i+1.5)/10;X,Y=cx+R*.985*C(b),cy+R*.985*S(b);p.boru((x,y,g+3.4),(X,Y,cz-2.),.05,CEL,5);p.boru((X,Y,g+3.4),(x,y,cz-2.),.05,CEL,5)
    t=cz+R;p.boru((cx,cy,t-.35),(cx,cy,t+.25),2.6,CEL,20)
    for i in range(16):
        a,b=2*pi*i/16,2*pi*(i+1)/16;A,B=(cx+2.9*C(a),cy+2.9*S(a)),(cx+2.9*C(b),cy+2.9*S(b));korkuluk(p,A,B,t+.1,1.1,GAL)
    p.boru((cx+.6,cy,t),(cx+.6,cy,t+2.2),.28,GAL,10);p.top((cx+.6,cy,t+2.4),.42,CEL);p.hat([(cx-.7,cy,t),(cx-.7,cy,t+1.7),(cx-2.,cy-.4,t+1.7),(cx-R*.75,cy-R*.35,cz+R*.62),(cx-R-.6,cy-R*.45,cz-.5),(cx-R-.6,cy-R*.45,g+1.)],.17,GAL,8)
    e=Vector((C(yon+.75),S(yon+.75),0));L=[]                                      # kürenin sırtını izleyen merdiven
    for i in range(15): a=-.15+i*(pi/2-.12)/14;L.append(Vector((cx,cy,cz))+(e*C(a)+Vector((0,0,S(a))))*(R+.55))
    w=e.cross(Vector((0,0,1)))
    for a,b in zip(L,L[1:]):
        for s in(-.45,.45): p.boru(a+w*s,b+w*s,.05,GAL,5);p.boru(a+w*s+(a-Vector((cx,cy,cz))).normalized()*1.,b+w*s+(b-Vector((cx,cy,cz))).normalized()*1.,.028,GAL,5)
        for t_ in(.0,.33,.66): c=a.lerp(b,t_);p.boru(c-w*.45,c+w*.45,.03,GAL,4)
    merdiven(p,cx+e.x*(R+.6),cy+e.y*(R+.6),g,L[0].z,w.y,w.x)
    x0,y0,x1,y1=TU[yazi];W=R*.95;H=W*(y1-y0)/(x1-x0)/2;nu,nv=10,4                   # yazı küre üstünde bükülür
    for i in range(nu):
        for j in range(nv):
            def q(u,v): A=yon+(u-.5)*W/R;B=(.5-v)*H/R-.10;return (cx+(R+.03)*C(B)*C(A),cy+(R+.03)*C(B)*S(A),cz+(R+.03)*S(B))
            uv=lambda u,v:(x0+(x1-x0)*u,1-(y0+(y1-y0)*v));u0,u1,v0,v1=i/nu,(i+1)/nu,j/nv,(j+1)/nv;p.yuz([q(u0,v1),q(u1,v1),q(u1,v0),q(u0,v0)],TAB,[uv(u0,v1),uv(u1,v1),uv(u1,v0),uv(u0,v0)])
def kopru(p,A,B,h=5.2):                                                      # boru köprüsü; zemini izler
    A,B=Vector(A),Vector(B);D=(B-A);n=max(1,round(D.length/11));e=D.normalized();w=Vector((-e.y,e.x));T=[]
    for i in range(n+1):
        c=A+D*i/n;g=zem(c.x,c.y);T.append(Vector((c.x,c.y,g+h)));r=math.atan2(e.y,e.x)
        for s in(-1.5,1.5): q=c+w*s;p.kutu((q.x,q.y,g+h/2),(.28,.24,h),CEL,r);p.kutu((q.x,q.y,g+.3),(1.,1.,.7),BET,r)
        for z in(0,-1.6): p.kutu((c.x,c.y,g+h+z),(.22,3.4,.24),CEL,r)
        a,b=c+w*1.5,c-w*1.5;p.boru((a.x,a.y,g+.6),(b.x,b.y,g+h-1.7),.05,CEL,4)
    for a,b in zip(T,T[1:]):
        for s in(-1.5,1.5):
            o=Vector((w.x*s,w.y*s,0));p.boru(a+o,b+o,.09,CEL,5);p.boru(a+o-Vector((0,0,1.6)),b+o-Vector((0,0,1.6)),.09,CEL,5);p.boru(a+o,b+o-Vector((0,0,1.6)),.05,CEL,4)
        for s,z,r in((-1.05,.42,.30),(-.25,.34,.22),(.45,.34,.22),(1.1,.40,.28),(-.6,-1.3,.2),(.5,-1.28,.22)):
            o=Vector((w.x*s,w.y*s,z));p.boru(a+o,b+o,r,TAN if s<-1 else GAL,10);m=a.lerp(b,.5)+o;ee=(b-a).normalized();p.boru(m-ee*.12,m+ee*.12,r+.12,CEL,10)
def pompa(p,x,y,rz):
    g=zem(x,y);p.M=Matrix.Translation((x,y,g))@Matrix.Rotation(rz,4,'Z');p.kutu((0,0,.15),(6.4,3.,.3),BET);[p.kutu((0,s*1.1,.45),(5.8,.2,.32),CEL) for s in(-1,1)];p.boru((.6,0,1.5),(2.7,0,1.5),.72,YES,16);p.boru((2.7,0,1.5),(2.95,0,1.5),.72,YES,16,.45)
    for i in range(8): p.halka((.8+i*.24,0,1.5),.76,.03,YES,16,4,'z') if 0 else p.kutu((.8+i*.24,0,1.5),(.05,1.62,1.1),YES)
    p.boru((-.1,0,1.5),(.6,0,1.5),.4,KIR,12);p.boru((-1.9,0,1.5),(-.1,0,1.5),.46,YES,12);p.top((-1.7,0,1.45),.82,YES,14,8);p.hat([(-2.4,0,1.45),(-3.6,0,1.45)],.36,GAL,10);p.hat([(-1.7,0,2.1),(-1.7,0,3.4),(1.4,0,3.4),(1.4,1.9,3.4),(1.4,1.9,.8)],.26,GAL,10)
    p.boru((-.2,0,3.4),(-.2,0,4.),.06,CEL,6);p.halka((-.2,0,4.05),.38,.05,KIR,16,6);p.M=Matrix()
def dolap(p,x,y,rz,n):
    g=zem(x,y);p.M=Matrix.Translation((x,y,g))@Matrix.Rotation(rz,4,'Z');p.kutu((0,0,.12),(3.2,1.7,.24),BET);p.kutu((0,0,1.55),(2.6,1.1,2.6),n);p.kutu((0,-.57,1.55),(.03,.03,2.4),KOY);[p.kutu((s*.62,-.565,2.2),(.5,.03,.35),KOY) for s in(-1,1)];p.boru((.12,-.62,1.4),(.12,-.62,1.75),.025,GAL,5);p.kutu((0,0,2.92),(2.8,1.3,.1),CEL);p.M=Matrix()
def bina(p,x,y,rz,b):
    g=zem(x,y);p.M=Matrix.Translation((x,y,g))@Matrix.Rotation(rz,4,'Z');L,W,H=b;p.kutu((0,0,H/2),(L,W,H),'ED_Duvar');p.kutu((0,0,H+.15),(L+.8,W+.8,.3),BET);p.kutu((0,-W/2-.03,1.2),(1.1,.08,2.3),CEL);[p.kutu((q*L*.3,-W/2-.03,H*.6),(1.6,.08,1.),'ED_Pencere') for q in(-1,1)];p.kutu((L*.25,0,H+.8),(1.8,1.4,1.1),GAL);p.M=Matrix()
for ad,sy,yz in(('SM_US_TankLox',1,'lox'),('SM_US_TankLh2',-1,'lh2')):
    p=P();cx,cy=255.,sy*345.;yon=math.atan2(-cy,-cx)
    kure(p,cx,cy,9.6,yz,yon+.15);kure(p,cx+30,cy+sy*10,9.6,yz,yon+.25)
    kopru(p,(cx-13,cy-sy*8),(cx-32,cy-sy*36));kopru(p,(cx-32,cy-sy*36),(108,sy*118));kopru(p,(108,sy*118),(46,sy*52));p.hat([(46,sy*52,17.4),(42,sy*44,17.4),(42,sy*25,17.4)],.3,TAN,10)
    pompa(p,cx-20,cy-sy*2,.6);pompa(p,cx-22,cy+sy*9,.6);[dolap(p,cx-30+i*3.6,cy+sy*17,.3,n) for i,n in enumerate((YES,CEL,YES))];bina(p,cx-44,cy+sy*20,.4*sy,(14,8,4.2))
    for i in range(3): p.boru((cx+50+i*6,cy-sy*14,zem(cx+50,cy)+2.4),(cx+50+i*6,cy+sy*2,zem(cx+50,cy)+2.4),1.7,TAN,16);p.top((cx+50+i*6,cy-sy*14,zem(cx+50,cy)+2.4),1.7,TAN,16,8);p.top((cx+50+i*6,cy+sy*2,zem(cx+50,cy)+2.4),1.7,TAN,16,8);[p.kutu((cx+50+i*6,cy-sy*k,zem(cx+50,cy)+.6),(2.6,.6,1.2),BET) for k in(11,1)]
    p.yaz(ad)
# ================================================= tekil parçalar (çok kopya)
p=P();p.boru((0,0,0),(0,0,.5),1.6,BET,12)                                       # ışık kulesi, 32 m; +x'e bakar
for a,b in(((-1.9,-1.9),(-.8,-.8)),((1.9,-1.9),(.8,-.8)),((1.9,1.9),(.8,.8)),((-1.9,1.9),(-.8,.8))): p.boru((*a,0),(*b,27.),.13,CEL,6);p.kutu((*a,.25),(1.,1.,.6),BET)
for k in range(9):
    z0,z1=k*3.,(k+1)*3.;g=lambda z:1.9-1.1*z/27.;A,B=g(z0),g(z1);Q=[(-1,-1),(1,-1),(1,1),(-1,1)]
    for i in range(4): a,b=Q[i],Q[(i+1)%4];p.boru((a[0]*A,a[1]*A,z0),(b[0]*B,b[1]*B,z1),.06,CEL,4);p.boru((b[0]*A,b[1]*A,z0),(a[0]*B,a[1]*B,z1),.06,CEL,4);p.boru((a[0]*B,a[1]*B,z1),(b[0]*B,b[1]*B,z1),.06,CEL,4)
p.kutu((0,0,27.2),(2.6,7.6,.16),GAL);[korkuluk(p,a,b,27.3,1.1,GAL) for a,b in(((-1.3,-3.8),(1.3,-3.8)),((-1.3,3.8),(1.3,3.8)),((-1.3,-3.8),(-1.3,3.8)))];merdiven(p,-1.1,0,0,27.2,1,0)
for r_ in range(2):
    p.boru((1.2,-3.6,28.6+r_*1.6),(1.2,3.6,28.6+r_*1.6),.07,CEL,6)
    for i in range(5): y=-3.+i*1.5;p.kutu((1.45,y,28.6+r_*1.6),(.5,1.05,.95),CEL,0,.42);p.kutu((1.74,y,28.47+r_*1.6),(.05,.9,.8),PRJ,0,.42)
p.yaz('SM_US_Isik')
p=P();pano(p,'dokuz',(-34,161.6,122),(0,1,0),50);p.yaz('SM_US_MontajYazi')
p=P()                                                                         # çit, 12 m
for i in range(4): x=-6.+i*3.;p.boru((x,0,-.3),(x,0,2.5),.045,GAL,6);p.boru((x,0,2.5),(x,.38,2.95),.03,GAL,5);p.kutu((x,0,.02),(.4,.4,.3),BET)
p.boru((-6,0,2.45),(6,0,2.45),.03,GAL,5);p.boru((-6,0,.12),(6,0,.12),.015,GAL,4)
for k in(.1,.24,.38): p.boru((-6,k,2.5+k*1.18),(6,k,2.5+k*1.18),.012,KOY,3)
p.yuz([(-6,0,.1),(6,0,.1),(6,0,2.45),(-6,0,2.45)],TEL);p.yaz('SM_US_Cit')
p=P()                                                                         # kapı: iki kanat açık, tabelalar
for s in(-1,1):
    p.boru((0,s*6.2,0),(0,s*6.2,3.2),.11,GAL,8);p.kutu((0,s*6.2,.1),(.8,.8,.4),BET);e=Vector((C(s*1.25),S(s*1.25),0))*-1;a=Vector((0,s*6.1,0));b=a+Vector((-1.6,s*5.5,0))
    for z in(.25,1.3,2.4): p.boru(a+Vector((0,0,z)),b+Vector((0,0,z)),.035,GAL,5)
    p.boru(b+Vector((0,0,.2)),b+Vector((0,0,2.4)),.035,GAL,5);p.yuz([tuple(a+Vector((0,0,.25))),tuple(b+Vector((0,0,.25))),tuple(b+Vector((0,0,2.4))),tuple(a+Vector((0,0,2.4)))],TEL);p.boru(a+Vector((0,0,.3)),b+Vector((0,0,2.3)),.02,GAL,4)
pano(p,'ad',(-1.,17.,2.9),(-1,0,0),7.2,1.2);pano(p,'yasak',(-1.,-16.,2.4),(-1,0,0),4.6,1.)
p.kutu((3.,10.6,1.5),(2.4,2.4,3.),'ED_Beyaz');p.kutu((3.,10.6,2.),(2.5,2.5,.95),'ED_Pencere');p.kutu((3.,10.6,3.1),(3.2,3.2,.18),CEL);p.boru((3.,8.7,.0),(3.,8.7,1.1),.12,SAR,8);p.kutu((3.,4.9,1.),(.1,7.6,.14),SAR)
for i in range(4):
    x,y=-7.-i*5.2,9.4;[p.yuz(q,BET) for q in([(x-2.4,y-.35,0),(x+2.4,y-.35,0),(x+2.4,y-.14,.45),(x-2.4,y-.14,.45)],[(x-2.4,y-.14,.45),(x+2.4,y-.14,.45),(x+2.4,y-.09,1.05),(x-2.4,y-.09,1.05)],[(x+2.4,y+.35,0),(x-2.4,y+.35,0),(x-2.4,y+.14,.45),(x+2.4,y+.14,.45)],[(x+2.4,y+.14,.45),(x-2.4,y+.14,.45),(x-2.4,y+.09,1.05),(x+2.4,y+.09,1.05)],[(x-2.4,y-.09,1.05),(x+2.4,y-.09,1.05),(x+2.4,y+.09,1.05),(x-2.4,y+.09,1.05)])];p.kutu((x-2.4,y,.4),(.02,.4,.8),BET)
for i in range(4): p.boru((-3.-i*2.2,-7.6,0),(-3.-i*2.2,-7.6,1.1),.13,SAR,10);p.boru((-3.-i*2.2,-7.6,.5),(-3.-i*2.2,-7.6,.75),.135,KOY,10)
p.yaz('SM_US_Kapi')
p=P()                                                                         # trafo sahası 34 x 22
p.kutu((0,0,.1),(34,22,.25),BET)
for x in(-11,0,11):
    p.kutu((x,-5,1.6),(3.4,2.4,2.8),YES);[p.kutu((x+q*.42,-3.6,1.6),(.08,.6,2.2),YES) for q in range(-3,4)];p.boru((x-1.,-5,3.4),(x+1.,-5,3.4),.4,YES,10)
    for q in(-1,0,1): p.boru((x+q,-5.4,3.),(x+q,-5.4,4.4),.10,'ED_Kirmizi',8);[p.halka((x+q,-5.4,3.2+k*.25),.17,.05,'ED_Kirmizi',10,4) for k in range(5)];p.boru((x+q,-5.4,4.4),(x+q,3,8.6),.02,KOY,4)
for y in(3,9):
    for x in(-15,-5,5,15): kafes(p,(x,y,0),(x,y,10.5),.7,.05,GAL,1.4,4)
    kafes(p,(-15,y,9.),(15,y,9.),.7,.05,GAL,1.6,4)
    for x in range(-13,14,3): p.boru((x,y,8.6),(x,y,7.6),.09,'ED_Kirmizi',6)
for x in range(-13,14,3): p.boru((x,3,7.6),(x,9,7.6),.02,KOY,4)
pano(p,'volt',(-9.,-11.3,1.5),(0,-1,0),1.5,.6);p.yaz('SM_US_Trafo')
p=P();L,W,H=26.,20.,6.                                                         # sığınak: toprak örtülü beton
p.yuz([(-L,-W,0),(-L*.45,-W*.4,H),(-L*.45,W*.4,H),(-L,W,0)][::-1],BET);p.yuz([(-L*.45,-W*.4,H),(L*.45,-W*.4,H),(L*.45,W*.4,H),(-L*.45,W*.4,H)],BET)
for s in(-1,1): p.yuz([(-L,s*W,0),(L*.45,s*W*.75,0),(L*.45,s*W*.4,H),(-L*.45,s*W*.4,H)][::-s],BET);p.kutu((L*.45,s*5.6,H/2),(1.,1.4,H+.6),BET);p.yuz([(L*.45,s*W*.75,0),(L*.45,s*5,0),(L*.45,s*5,H),(L*.45,s*W*.4,H)][::-s],BET)
p.kutu((L*.45,0,H-.3),(1.2,12.4,1.4),BET);p.kutu((L*.45-3.,0,2.4),(.3,10.,4.8),KOY);p.kutu((L*.45-2.8,0,2.2),(.2,5.,4.2),CEL);p.yaz('SM_US_Siginak')
p=P();p.boru((0,0,0),(0,0,10.5),.17,'ED_Ahsap',8,.12);p.kutu((0,0,9.7),(.14,2.6,.16),'ED_Ahsap');p.kutu((0,0,8.7),(.14,2.,.14),'ED_Ahsap');[p.boru((0,s,9.8),(0,s,10.05),.06,'ED_Beyaz',6) for s in(-1.1,-.4,.4,1.1)];p.boru((.35,0,7.4),(.35,0,8.3),.26,CEL,10);
for y,z in((-1.1,10.05),(-.4,10.05),(.4,10.05),(1.1,10.05),(0,8.2)):
    L=[(45*i/10,y,z-1.1*4*(i/10)*(1-i/10)) for i in range(11)];[p.boru(a,b,.016,KOY,3) for a,b in zip(L,L[1:])]
p.yaz('SM_US_Direk')
