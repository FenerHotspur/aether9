# Gözlem iskelesi, setli gölet, menfez, şamandıralar, sazlar (sahibin ek paketi 02) -> Paket/Dis/SM_DV_Iskele.fbx + T_DV_Iskele.png.  python3 Tools/a9_dv_iskele.py
# Kendi ekseni, metre: iskele x boyunca, gölet y<0 tarafında; seyirci -y'de. Zemin düz olduğundan su, alçak toprak setin içindedir (yağmur suyu havuzu).
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")])
def ac(k,w,h): return cv2.warpPerspective(S,cv2.getPerspectiveTransform(np.float32(k),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_AREA)
S=cv2.imread(G_+'28_iskele.jpg');A=np.zeros((2048,2048,4),'uint8');A[:]=(150,154,152,255);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
koy('ah0',ac([(1070,262),(1404,216),(1404,234),(1070,282)],800,70),0,0);koy('ah1',ac([(1428,222),(1784,176),(1784,190),(1428,238)],800,70),0,74);koy('ah2',ac([(790,556),(1056,494),(1056,524),(790,588)],800,90),0,148);koy('kazik',ac([(376,272),(424,272),(428,405),(374,405)],140,400),804,0);koy('kabuk',ac([(716,690),(770,690),(774,800),(716,800)],140,280),948,0)
koy('beton',ac([(1206,600),(1250,580),(1244,790),(1206,815)],200,420),1092,0);koy('kenar',ac([(1153,545),(1194,572),(1196,820),(1154,800)],120,420),1296,0);koy('bor',ac([(1268,640),(1310,600),(1330,770),(1272,745)],240,300),1420,0);koy('kaya',ac([(1562,748),(1636,732),(1644,772),(1574,778)],240,200),1664,0)
t=ac([(270,830),(420,872),(420,950),(270,905)],300,300).astype('f');t2=ac([(560,690),(690,740),(660,800),(540,740)],300,300).astype('f');yk=np.linspace(0,1,400)[:,None,None];o_=np.clip(.55+.5*np.sin((yk-.08)*3.4)+gur(400,600,6,2.2),0,1);t2=(np.float32((40,92,82))*o_+np.float32((62,84,102))*(1-o_))*(1+gur(400,600,1.,.45)+gur(400,600,3.,.8));koy('toprak',t2,0,242);r=ac([(1120,838),(1198,850),(1188,926),(1108,918)],240,240).astype('f');koy('kirmizi',r,604,404)
b=np.float32((206,214,216))+gur(240,300,1.2,10)
def yaz(t,x,y,s,h,c,Q=4): im=Image.new('L',(t.shape[1]*Q,t.shape[0]*Q),0);ImageDraw.Draw(im).text((x*Q,y*Q),s,font=F_(h*Q),fill=255,anchor='mm');a=np.asarray(im.resize((t.shape[1],t.shape[0]),Image.LANCZOS)).astype('f')[...,None]/255*.86;t[:]=t*(1-a)+np.float32(c[::-1])*a
yaz(b,150,76,'WARNING',84,(156,34,28));yaz(b,150,152,'RESTRICTED AREA',42,(156,34,28));yaz(b,150,204,'CAPE HALCYON',42,(60,58,56));b=np.where(gur(240,300,3.,9)>1.5,np.float32((52,70,120)),b);koy('bant',b,848,404)
l=np.float32((210,216,214))+gur(240,320,1.2,8);l[:86]=np.float32((36,38,158))+gur(86,320,1.2,8);yaz(l,160,46,'RESTRICTED',66,(232,228,218));yaz(l,160,130,'CAPE HALCYON',50,(150,34,28));yaz(l,160,186,'STATE PROPERTY',40,(70,66,64));koy('levha',l,1152,424);k=np.float32((198,212,216))+gur(60,500,1.2,8);yaz(k,250,31,'CAPE HALCYON  OBSERVATION POINT 03',36,(56,54,52));koy('tabela',k,1476,424)
w=np.float32((34,46,40))+gur(500,500,2,14)+gur(500,500,30,240);yo=cv2.GaussianBlur(rg.normal(0,1,(500,500)).astype('f'),(0,0),9)*22;m=np.clip((yo-1.15)*1.6,0,1)[...,None];koy('su',w*(1-m)+(np.float32((44,118,98))+gur(500,500,1.5,60))*m,0,650,(np.clip(m[...,0]*255,0,220)).astype('uint8'))
for i,(ad,c) in enumerate(dict(yesil=(84,112,46),sari=(128,122,60),kahve=(88,52,30),pas=(108,62,42),halat=(160,140,104),koyu=(34,32,30)).items()): koy(ad,np.float32(c[::-1])*(1+gur(90,90,4,.35)),504+i*94,650)
cv2.imwrite(K+'T_DV_Iskele.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Iskele'"));exec(s_[s_.index("def fbx(ad)"):s_.index("fbx('SM_DV_Sokak')")])
# --- gölet ve toprak set
n=40;cx,cy=.6,-3.0;rr=[1+.07*math.sin(3*t)+.05*math.cos(5*t+1) for t in np.arange(n)*2*math.pi/n];H=lambda s,z:[(cx+7.2*s*rr[j]*math.cos(2*math.pi*j/n),cy+4.8*s*rr[j]*math.sin(2*math.pi*j/n),z) for j in range(n)]
RZ=[H(1.62,0.),H(1.42,.22),H(1.24,.52),H(1.10,.50),H(.96,.15)]
for i,(a,b) in enumerate(zip(RZ,RZ[1:])):
    for j in range(n): k=(j+1)%n;u=[(j%5)/5,(j%5+1)/5];q([a[j],a[k],b[k],b[j]],[bol('toprak',u[0],1-i/4),bol('toprak',u[1],1-i/4),bol('toprak',u[1],.75-i/4),bol('toprak',u[0],.75-i/4)])
su=H(1.,.2);q(su,[bol('su',(x-cx)/16+.5,.5-(y-cy)/11) for x,y,z in su])
# --- iskele: 9 x 2,4 m
Z=1.25;L=4.6
for i in range(46): x=-L+.1+i*.2;ku((x,rg.uniform(-.02,.02),Z+rg.uniform(-.006,.006)),(.185,2.5,.05),'ah%d'%(i%2),cev=True)
[ku((0,y,Z-.15),(2*L-.1,.12,.22),'ah2') for y in(-1.05,0,1.05)]
for x in(-4.1,-1.4,1.4,4.1):
    [ku((x+o,0,Z-.36),(.10,3.0,.20),'ah2') for o in(-.18,.18)]
    for y in(-1.36,1.36): t=2.35 if x<0 or y>0 else 2.45;bo((x,y,.75),(x,y,t),.15,'kazik',12);bo((x,y,-.1),(x,y,.75),.155,'kabuk',12)
for y in(-1.36,1.36):
    for x0,x1 in((1.4,4.1),): xm=(x0+x1)/2;ku((xm,y,2.42),(x1-x0+.5,.26,.05),'ah1');ku((xm,y,2.30),(x1-x0+.3,.07,.16),'ah0');ku((xm,y,1.85),(x1-x0+.1,.07,.16),'ah0');ku((xm,y,1.8),(.10,.10,1.1),'ah2')
q([(1.9,-1.402,2.24),(3.6,-1.402,2.24),(3.6,-1.402,2.38),(1.9,-1.402,2.38)],[bol('tabela',*v) for v in((0,1),(1,1),(1,0),(0,0))])
for x,y in((-3.2,-.95),(-2.2,.95)): bo((x-.24,y,Z+.17),(x+.24,y,Z+.17),.028,'pas',6);[bo((x+o,y,Z+.02),(x+o,y,Z+.17),.03,'pas',6) for o in(-.08,.08)];ku((x,y,Z+.035),(.30,.12,.02),'pas')
for i in range(4): k=16;boru([(-4.1+.175*math.cos(t),-1.36+.175*math.sin(t),Z+.12+i*.045) for t in np.arange(k+1)*2*math.pi/k],.022,'halat',5)
# --- menfez
bx,by=5.6,-1.4;p=[(-2.0,0),(2.6,0),(2.6,.62),(.9,1.55),(-2.0,1.55)]
for v,o in((0,1),(.35,-1)): q([(bx+x,by+v,z) for x,z in p][::o],[bol('beton',(x+2)/4.6,1-z/1.6) for x,z in p][::o])
for (x0,z0),(x1,z1) in zip(p[1:],p[2:]+p[:1]): q([(bx+x0,by,z0),(bx+x0,by+.35,z0),(bx+x1,by+.35,z1),(bx+x1,by,z1)],[bol('kenar',*v) for v in((0,1),(1,1),(1,0),(0,0))])
c=(bx-.6,.0,.80);k=24
for y0,y1,r0,r1,ad in((by-.75,by+.05,.62,.62,'bor'),(by-.90,by-.68,.68,.68,'bor')): bo((c[0],y1,c[2]),(c[0],y0,c[2]),r0,ad,k)
C=lambda r,j,y:(c[0]+r*math.cos(2*math.pi*j/k),y,c[2]+r*math.sin(2*math.pi*j/k));q([C(.52,j,by-.905) for j in range(k)],[bol('koyu',.5,.5)]*k)
# --- kayalar, şamandıralar, levha, sazlar
def kaya(x,y,z,r):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);d=rg.normal(0,1,(7,3))
    for v in bm.verts: s=1+.16*sum(math.sin(3*(v.co.x*a+v.co.y*b_+v.co.z*c_)) for a,b_,c_ in d[:3])/2;v.co*=s
    for f in bm.faces: P=[(x+v.co.x*r*1.2,y+v.co.y*r,z+v.co.z*r*.72) for v in f.verts];q(P,[bol('kaya',.5+v.co.x*.4+.05*v.co.y,.5-.4*v.co.z) for v in f.verts])
    bm.free()
for x,y,z,r in((3.6,-2.5,.3,.34),(4.1,-2.9,.3,.26),(3.2,-2.9,.22,.22),(6.4,-2.4,.4,.36),(7.0,-2.9,.4,.30),(6.0,-3.0,.25,.2),(7.7,-2.3,.45,.28),(-5.6,-5.4,.4,.25)): kaya(x,y,z,r)
for x,y,z,a in((-2.6,-7.7,.80,.25),(-1.3,-8.2,.66,.05)):
    e=np.array((math.cos(a),math.sin(a),-.05));e/=np.linalg.norm(e);o=np.array((x,y,z));Q=[(-.62,.12,'kirmizi'),(-.52,.27,'kirmizi'),(-.20,.30,'kirmizi'),(.20,.30,'bant'),(.52,.27,'kirmizi'),(.62,.12,'kirmizi')]
    w=np.cross(e,(0,0,1));w/=np.linalg.norm(w);v_=np.cross(w,e);k=20;D=lambda s,r,j:o+e*s+(w*math.cos(2*math.pi*j/k)+v_*math.sin(2*math.pi*j/k))*r
    for (s0,r0,_),(s1,r1,ad) in zip(Q,Q[1:]):
        for j in range(k): u=lambda i:((j+i)/k*2+.0)%1. if not(((j+i)/k*2)%1.==0 and i) else 1.;q([D(s1,r1,j),D(s1,r1,j+1),D(s0,r0,j+1),D(s0,r0,j)],[bol(ad,1,u(0)),bol(ad,1,u(1)),bol(ad,0,u(1)),bol(ad,0,u(0))])
    for s in(-1,1): q([D(s*.62,.12,j) for j in range(k)][::-s],[bol('kirmizi',.5,.5)]*k);boru([o+e*(s*(.70+.09*math.cos(t)))+w*.09*math.sin(t) for t in np.linspace(0,2*math.pi,12)],.02,'pas',5)
bo((8.6,-4.6,.1),(8.6,-4.6,1.55),.03,'pas',6);q([(8.3,-4.64,1.15),(8.95,-4.64,1.15),(8.95,-4.64,1.6),(8.3,-4.64,1.6)],[bol('levha',*v) for v in((0,1),(1,1),(1,0),(0,0))])
def saz(x,y,z,m,h):
    for i in range(m):
        a=rg.uniform(0,2*math.pi);d=np.array((math.cos(a),math.sin(a),0));s=np.array((-d[1],d[0],0))*.014;o=np.array((x,y,z))+d*rg.uniform(0,.22);H_=h*rg.uniform(.6,1.1);eg=rg.uniform(.05,.45);P=[o+d*eg*H_*t*t+(0,0,H_*t*(1-.12*t*eg)) for t in(0,.4,.75,1)];ad='sari' if rg.random()<.22 else 'yesil'
        for (p0,w0),(p1,w1) in zip(zip(P,(1,.9,.6)),zip(P[1:],(.9,.6,.05))): q([p0-s*w0,p0+s*w0,p1+s*w1,p1-s*w1],[bol(ad,.5,.8),bol(ad,.6,.8),bol(ad,.6,.3),bol(ad,.5,.3)])
        if i%9==0: bo(o,o+(0,0,H_*1.08),.007,'yesil',3);bo(o+(0,0,H_*1.08),o+(0,0,H_*1.08+.17),.02,'kahve',6)
for x,y,m,h in((-1.5,-6.6,26,1.1),(.3,-7.0,30,1.3),(1.5,-6.4,22,1.),(6.2,-5.6,34,1.4),(6.9,-4.8,30,1.3),(5.2,-6.2,20,1.),(-5.4,-3.6,24,1.),(-5.9,-1.9,22,1.1),(7.4,-3.8,22,1.2)): saz(x,y,.15,m,h)
for t in np.arange(26)*2*math.pi/26: j=rg.uniform(1.2,1.5);saz(cx+7.2*j*math.cos(t),cy+4.8*j*math.sin(t),.2,9,.5)
fbx('SM_DV_Iskele')
