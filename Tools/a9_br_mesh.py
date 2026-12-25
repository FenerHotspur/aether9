# Brifing odası -> Paket/Brifing/ham/SM_BR_Oda.fbx (ışığı Tools/a9_tn_pisir.py brifing hesaplar). Tünel ekseni, metre: x -58,4..-52,2, orta y 1,1; kapısı koridorun arka duvarında.  python3 Tools/a9_br_mesh.py
import bpy,bmesh,math,json,os,numpy as np
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Brifing/';os.makedirs(K+'ham',exist_ok=True);Y=json.load(open(K+'yer.json'));rg=np.random.default_rng(4)
X0,X1,Y0,Y1,H=-58.4,-52.2,-1.7,3.7,2.88;K0,K1,KH=.56,1.64,2.16;V=[];F=[];U=[];M=[]
def q(p,uv,m='BR_Esya'): b=len(V);V.extend([tuple(map(float,v)) for v in p]);F.append(tuple(range(b,b+len(p))));U.append(uv);M.append(m)
def bol(ad,a,b,k=3): x,y,w,h=Y[ad];return ((x+k+min(max(a,0),1)*(w-2*k))/2048,(y+k+min(max(b,0),1)*(h-2*k))/2048)
def duz(o,u,v,w,h,ad,m='BR_Esya'): o,u,v=[np.array(t,float) for t in(o,u,v)];q([o,o+u*w,o+u*w+v*h,o+v*h],[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))],m)      # o: sol alt; u sağa, v yukarı, yüz u x v
def ku(c,s,ad,yz={},don=0,ust=None):
    c=np.array(c,float);s=np.array(s,float)/2;a=math.radians(don);D=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
    for no,(ax,sg) in enumerate([(0,1),(0,-1),(1,1),(1,-1),(2,1),(2,-1)]):
        n=np.zeros(3);n[ax]=sg;up=np.array((0,0,1.)) if ax<2 else np.array((0,1.,0));r=np.cross(up,n);ad_=yz.get(no,ust if no==4 and ust else ad);P=[(-1,-1),(1,-1),(1,1),(-1,1)];q([c+D@((n+i*r+j*up)*s) for i,j in P],[bol(ad_,(i+1)/2,(1-j)/2) for i,j in P])
def bo(a,b,r,ad,k=8,r2=None,m='BR_Esya',kap=True):
    a,b=np.array(a,float),np.array(b,float);r2=r if r2 is None else r2;t=(b-a)/np.linalg.norm(b-a);w=np.cross(t,(0,0,1) if abs(t[2])<.9 else (1,0,0));w/=np.linalg.norm(w);v=np.cross(t,w);c=lambda e,r_,j:e+r_*(math.cos(2*math.pi*j/k)*w+math.sin(2*math.pi*j/k)*v)
    for j in range(k): q([c(a,r,j),c(a,r,j+1),c(b,r2,j+1),c(b,r2,j)],[bol(ad,j/k,1),bol(ad,(j+1)/k,1),bol(ad,(j+1)/k,0),bol(ad,j/k,0)],m)
    if kap: q([c(b,r2,j) for j in range(k)],[bol(ad,.5,.5)]*k,m);q([c(a,r,j) for j in range(k)][::-1],[bol(ad,.5,.5)]*k,m)
def bk(P,r,ad,k=6): [bo(a,b,r,ad,k) for a,b in zip(P,P[1:])]
def lat(c,P,ad,k=20,ic=False):                                            # dikey döner cisim, P: (r,z)
    for (r0,z0),(r1,z1) in zip(P,P[1:]):
        for j in range(k):
            f0,f1=2*math.pi*j/k,2*math.pi*(j+1)/k;C=lambda f,r,z:(c[0]+math.cos(f)*r,c[1]+math.sin(f)*r,c[2]+z);p=[C(f0,r0,z0),C(f1,r0,z0),C(f1,r1,z1),C(f0,r1,z1)];q(p,[bol(ad,j/k,.8),bol(ad,(j+1)/k,.8),bol(ad,(j+1)/k,.2),bol(ad,j/k,.2)])
# --- kabuk; yüzler içeri bakar
def du(p0,p1,z0,z1,m,u0=0.):                                              # p0 bakanın solu
    L=math.dist(p0,p1);bu,bh=(3.2,2.88) if m=='BR_Duvar' else (1.6,1.6);q([(*p0,z0),(*p1,z0),(*p1,z1),(*p0,z1)],[(u0/bu,1-z0/bh),((u0+L)/bu,1-z0/bh),((u0+L)/bu,1-z1/bh),(u0/bu,1-z1/bh)],m)
du((X0,Y1),(X1,Y1),0,H,'BR_Duvar');du((X1,Y0),(X0,Y0),0,H,'BR_Duvar',.8);du((X0,Y0),(X0,Y1),0,H,'BR_Duvar',.4)
du((X1,Y1),(X1,K1),0,H,'BR_Ahsap');du((X1,K0),(X1,Y0),0,H,'BR_Ahsap',3.2);du((X1,K1),(X1,K0),KH,H,'BR_Ahsap',2.06)
q([(X0,Y0,0),(X1,Y0,0),(X1,Y1,0),(X0,Y1,0)],[(0,(Y1-Y0)/2.4),((X1-X0)/2.4,(Y1-Y0)/2.4),((X1-X0)/2.4,0),(0,0)],'BR_Karo')
q([(X0,Y1,H),(X1,Y1,H),(X1,Y0,H),(X0,Y0,H)],[(0,0),((X1-X0)/3.9,0),((X1-X0)/3.9,1.2),(0,1.2)],'TN_Tavan')
def kutu2(c,s,m): 
    n=len(M);ku(c,s,'celik');
    for i in range(n,len(M)): M[i]=m;U[i]=[(0,.3),(.9,.3),(.9,.18),(0,.18)]
for x in(-57.9,-55.2,-52.75): kutu2((x,(Y0+Y1)/2,H-.13),(.22,Y1-Y0,.26),'TN_Tavan')
d=.20;[q(p,[bol('koyu',.5,.5)]*4) for p in([(X1,K1,0),(X1+d,K1,0),(X1+d,K1,KH),(X1,K1,KH)],[(X1+d,K0,0),(X1,K0,0),(X1,K0,KH),(X1+d,K0,KH)],[(X1,K1,KH),(X1+d,K1,KH),(X1+d,K0,KH),(X1,K0,KH)],[(X1,K0,.003),(X1+d,K0,.003),(X1+d,K1,.003),(X1,K1,.003)])]
for y in(K0-.045,K1+.045): ku((X1-.012,y,KH/2),(.05,.09,KH),'celik')
ku((X1-.012,(K0+K1)/2,KH+.045),(.05,K1-K0+.18,.09),'celik')
# borular ve kanal
for y,z,r,ad in((3.42,2.42,.065,'krem'),(3.24,2.50,.04,'krem'),(-1.45,2.46,.05,'krem')):
    bo((X0,y,z),(X1,y,z),r,ad,12,kap=False);[bo((x,y,z),(x+.05,y,z),r*1.35,'celik',12) for x in(-57.2,-54.4)];[bo((x,y,z),(x,y,H),.008,'koyu',5) for x in(-56.4,-53.6)]
ku((X1-.24,1.0,2.60),(.42,5.38,.36),'celik');[ku((X1-.24,y,2.60),(.44,.03,.38),'kurek') for y in(-1.0,.2,2.6)];ku((X1-.455,1.4,2.58),(.02,.46,.20),'koyu')
# lambalar koridordakiyle aynı aralıkta: x -56,8 ve -53,6
def ek(m,n0): 
    for i in range(n0,len(M)): M[i]=m;U[i]=[(0,0)]*len(U[i])
for x in(-56.8,-53.6):
    n0=len(M);ku((x,1.1,2.575),(1.24,.24,.06),'krem');ek('TN_Boya',n0)
    for s in(-1,1): n0=len(M);bo((x-.59,1.1+s*.055,2.52),(x+.59,1.1+s*.055,2.52),.019,'krem',8);ek('TN_Tup',n0);bo((x+s*.45,1.1,2.60),(x+s*.45,1.1,H),.006,'koyu',5)
# --- yazı tahtası, kapının solunda
W,B=1.86,1.25;yc=2.66;duz((X1-.045,yc+W/2,.98),(0,-1,0),(0,0,1),W,B,'tahta')
for a,b in(((yc+W/2),1),((yc-W/2),-1)): q([(X1,a,.98),(X1-.045,a,.98),(X1-.045,a,.98+B),(X1,a,.98+B)][::1 if b>0 else -1],[bol('tepsi',.1,.5)]*4)
q([(X1-.045,yc+W/2,.98+B),(X1-.045,yc-W/2,.98+B),(X1,yc-W/2,.98+B),(X1,yc+W/2,.98+B)],[bol('tepsi',0,1),bol('tepsi',1,1),bol('tepsi',1,0),bol('tepsi',0,0)])
ku((X1-.075,yc,.965),(.15,W+.10,.035),'tepsi',yz={0:'tepsi'});[bo((X1-.09,y,.992),(X1-.09+.01,y+.07,.992),.008,'kagit',8) for y in(3.2,2.9,2.05)];ku((X1-.08,2.2,1.005),(.06,.15,.045),'siyah')
# --- çelik masa: solda, önü (çekmeceler) sağ duvara, -y'ye bakar; sandalye önünde
mx,my=-55.35,2.72;MW,MD,MH=1.62,.80,.75;ku((mx,my,MH-.02),(MW,MD,.045),'celik',ust='ust');ku((mx,my,MH-.075),(MW-.06,MD-.06,.07),'masayan')
for s,ad in((-1,'masasol'),(1,'masasag')):
    cx=mx+s*(MW/2-.03-.21);ku((cx,my,.42),(.42,MD-.08,.62),'masayan',yz={3:ad,5:'boya'});ku((cx,my,.055),(.10,MD-.16,.11),'boya')
ku((mx,my-.02,.655),(MW-.06-.84,MD-.12,.09),'boya',yz={3:'masaorta'});ku((mx,my+MD/2-.07,.44),(MW-.9,.02,.44),'masayan')
T=MH+.003
# klasörler, çizim rulosu ve açık çizim, lamba, telefon, kupa, kül tablası, tepsi, kalem, form
for i,(ad,dn) in enumerate((('mavi_k',4),('krem',-5),('krem',7))): z=T+.001+i*.062;ku((mx-.56,my+.12,z+.0035),(.32,.27,.006),ad,don=dn);ku((mx-.56,my+.12,z+.055),(.32,.27,.006),ad,don=dn);ku((mx-.56,my+.115,z+.029),(.295,.235,.046),'kagit',don=dn);a=math.radians(dn);ku((mx-.56+.132*math.sin(a),my+.12-.132*math.cos(a),z+.029),(.32,.008,.058),ad,don=dn)
a=math.radians(-6);u=np.array((math.cos(a),math.sin(a),0));v=np.array((-math.sin(a),math.cos(a),0));o=np.array((mx-.36,my-.27,T+.0015));n=8
for i in range(n):                                                       # sağ ucu hafif kalkık
    z=lambda k:np.array((0,0,.035*max(0,(k/n-.72)/.28)**2));s0,s1=i/n,(i+1)/n;q([o+u*.62*s0+z(i),o+u*.62*s1+z(i+1),o+u*.62*s1+v*.42+z(i+1),o+u*.62*s0+v*.42+z(i)],[bol('mavi',s0,1),bol('mavi',s1,1),bol('mavi',s1,0),bol('mavi',s0,0)])
bo(o-u*.02+(0,0,.022),o-u*.02+v*.42+(0,0,.022),.024,'mavi_k',12)
lx,ly=mx+.60,my+.24;lat((lx,ly,T),[(.0001,0),(.095,0),(.095,.012),(.07,.026),(.02,.034),(.0001,.034)],'yesil',22);e=(lx+.03,ly+.02,T+.40);bk([(lx,ly,T+.03),e],.008,'yesil');bk([(lx+.025,ly,T+.05),(e[0]+.02,e[1],e[2]-.03)],.005,'celik');bas=np.array((lx-.27,ly-.13,T+.47));bk([e,bas+(0.03,0.02,.03)],.008,'yesil');bk([(e[0],e[1],e[2]-.03),bas+(0.05,.03,.0)],.005,'celik');bo(np.array(e)-(0,.02,0),np.array(e)+(0,.02,0),.016,'celik',10)
bz=[(.030,.075),(.036,.045),(.055,.02),(.082,-.03),(.090,-.055)];bo(bas+(0,0,.075),bas+(0,0,.11),.031,'yesil',22)
lat(bas,bz[::-1],'yesil',22);lat(bas,[(r-.002,z) for r,z in bz],'krem',22);n0=len(M);lat(bas,[(.0001,-.022),(.026,-.012),(.026,.012),(.0001,.022)],'krem',12);ek('BR_Ampul',n0)
fx,fy=mx+.40,my-.10;h=[(-.10,.0),(.10,.0),(.10,.035),(.035,.105),(-.045,.115),(-.10,.075)]      # telefon: yan kesit (y,z), kadran öne eğik
an=.105;n1=len(F)
for s in(-1,1): p=[(fx+s*an*(1-.18*(b/.115)),fy+a_,T+b) for a_,b in h];p=[(x,fy-(y-fy),z) for x,y,z in p];q(p if s<0 else p[::-1],[bol('siyah',.5,.5)]*6)
for (a0,b0),(a1,b1) in zip(h,h[1:]+h[:1]): f_=lambda s,a_,b:(fx+s*an*(1-.18*(b/.115)),fy-a_,T+b);p=[f_(1,a0,b0),f_(-1,a0,b0),f_(-1,a1,b1),f_(1,a1,b1)];q(p,[bol('siyah',*t) for t in((0,1),(1,1),(1,0),(0,0))])
for i in range(n1,len(F)):                                                # telefon gövdesi dışbükey: yüzler merkezden dışarı bakar
    P=np.array([V[k] for k in F[i]]);nn=np.cross(P[1]-P[0],P[2]-P[0])
    if nn@(P.mean(0)-np.array((fx,fy,T+.05)))<0: F[i]=F[i][::-1];U[i]=U[i][::-1]
ko,kn=np.array((0,-.10,.035)),np.array((0,-.035,.105));eg=(kn-ko)/np.linalg.norm(kn-ko);nr=np.cross((1,0,0),eg);oc=np.array((fx,fy,T))+(ko+kn)/2+nr*.004;q([oc+.046*(math.cos(t)*np.array((1,0,0))+math.sin(t)*eg) for t in np.arange(20)*math.pi/10],[bol('kadran',.5+.49*math.cos(t),.5-.49*math.sin(t)) for t in np.arange(20)*math.pi/10])
z=T+.140;bk([(fx-.075,fy+.02,z),(fx-.04,fy+.02,z+.016),(fx+.04,fy+.02,z+.016),(fx+.075,fy+.02,z)],.013,'siyah',10);[bo((fx+s*.088,fy+.02,z-.022),(fx+s*.082,fy+.02,z+.012),.031,'siyah',14,.024) for s in(-1,1)];[ku((fx+s*.03,fy+.02,T+.122),(.012,.03,.03),'siyah') for s in(-1,1)]
bk([(fx-.09+.012*math.cos(t*2.6),fy+.03+t*.010-.012*math.sin(t*2.6),T+.12-.108*min(t/9,1)+.004) for t in np.linspace(0,14,70)],.003,'siyah',4)
kx,ky=mx+.13,my-.29;lat((kx,ky,T),[(.0001,0),(.036,0),(.040,.006),(.041,.094),(.037,.094),(.036,.070)],'krem',22);lat((kx,ky,T),[(.036,.070),(.0001,.070)],'kahve',22);bk([(kx+.039+.030*math.sin(t),ky-.012,T+.048+.030*math.cos(t)) for t in np.linspace(.1,3.04,9)],.006,'krem',6)
ax,ay=mx+.63,my-.24;lat((ax,ay,T),[(.0001,0),(.058,0),(.068,.03),(.060,.03),(.048,.010),(.0001,.010)],'cam',8);bk([(ax+.02,ay+.01,T+.014),(ax+.058,ay+.03,T+.034)],.004,'kagit',6);bk([(ax-.01,ay-.02,T+.013),(ax+.03,ay-.03,T+.016)],.004,'zarf',6)
duz((mx+.20,my-.36,T+.002),(.985,.17,0),(-.17,.985,0),.20,.15,'form');bo((mx+.22,my-.33,T+.007),(mx+.36,my-.25,T+.007),.0035,'sari',6)
# --- döner koltuk
sx,sy=mx-.05,my-.86;dn=math.radians(24);D=lambda x,y,z:(sx+x*math.cos(dn)-y*math.sin(dn),sy+x*math.sin(dn)+y*math.cos(dn),z)
def yast(c,s,n_=2.6,eg=0.,k=20,l=10):                                      # yuvarlatılmış minder
    f=lambda t:np.sign(t)*abs(t)**(2/n_);G=lambda i,j:(f(math.cos(math.pi*(j/l-.5)))*f(math.cos(2*math.pi*i/k)),f(math.cos(math.pi*(j/l-.5)))*f(math.sin(2*math.pi*i/k)),f(math.sin(math.pi*(j/l-.5))))
    def P(i,j): x,y,z=[a*b/2 for a,b in zip(G(i,j),s)];y,z=y*math.cos(eg)-z*math.sin(eg),y*math.sin(eg)+z*math.cos(eg);return D(c[0]+x,c[1]+y,c[2]+z)
    for i in range(k):
        for j in range(l): g=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)];g=g[:1]+g[2:] if j==0 else g[:3] if j==l-1 else g;q([P(*t) for t in g],[bol('deri',.5+.42*G(*t)[0],.45+.38*(G(*t)[1] if s[2]<s[1] else -G(*t)[2])) for t in g])
yast((0,0,.475),(.50,.48,.095));yast((0,-.235,.80),(.47,.075,.32),eg=.13)
for s in(-1,1):
    bk([D(s*.235,.12,.44),D(s*.275,.12,.47),D(s*.275,.12,.64)],.012,'celik');bk([D(s*.235,-.17,.43),D(s*.262,-.21,.50),D(s*.255,-.245,.80)],.012,'celik');bk([D(s*.275,.12,.64),D(s*.275,-.20,.655)],.012,'celik');yast((s*.275,-.03,.672),(.055,.27,.035))
ku(D(0,0,.415),(.42,.40,.025),'celik',don=24);bo(D(0,0,.13),D(0,0,.41),.022,'celik',12);bo(D(0,0,.10),D(0,0,.17),.042,'celik',14)
for i in range(4): t=math.pi/4+i*math.pi/2;p=D(.27*math.cos(t),.27*math.sin(t),.085);bo(D(.03*math.cos(t),.03*math.sin(t),.14),p,.022,'celik',8,.014);bo((p[0],p[1],.05),p,.007,'celik');bo((p[0]-.011,p[1],.027),(p[0]+.011,p[1],.027),.027,'siyah',14)
# --- dosya dolabı: kapının sağında, yüzü -x'e; üst çekmece aralık
dx,dy=X1-.36,-1.28;ku((dx,dy,.67),(.68,.47,1.34),'dolapyan',yz={5:'koyu'})
for i in range(4):
    z=.075+i*.31;c=.16 if i==3 else .016;xf=dx-.34-c;duz((xf,dy+.21,z),(0,-1,0),(0,0,1),.42,.29,'dolapon')
    for s in(-1,1): p=[(xf,dy+s*.21,z),(dx-.34,dy+s*.21,z),(dx-.34,dy+s*.21,z+.29),(xf,dy+s*.21,z+.29)];q(p if s<0 else p[::-1],[bol('boya' if i==3 else 'dolapyan',.5,.5)]*4)
    if i<3: q([(xf,dy+.21,z+.29),(xf,dy-.21,z+.29),(dx-.34,dy-.21,z+.29),(dx-.34,dy+.21,z+.29)],[bol('dolapyan',.5,.4)]*4)
    else: [ku((xf+.022+k*.015,dy,z+.14+.006*(k%3)),(.006,.38,.25+.012*(k%3)),'zarf' if k%4 else 'kagit') for k in range(9)];q([(xf+.012,dy-.21,z),(xf+.012,dy+.21,z),(xf+.012,dy+.21,z+.29),(xf+.012,dy-.21,z+.29)],[bol('dolapyan',.4,.4)]*4)
ku((dx+.02,dy+.02,1.46),(.42,.33,.23),'zarf',don=5);ku((dx+.02,dy+.02,1.555),(.44,.35,.05),'zarf',don=5)
# --- sağ duvarda pano: harita ve uçuş planı; solda masa üstünde plan yok, duvar çıplak kalmaz
px=-54.9;py=Y0+.02;ku((px,Y0+.012,1.55),(2.10,.024,1.05),'mantar');[ku((px,Y0+.018,1.55+s*.54),(2.16,.036,.035),'tepsi') for s in(-1,1)];[ku((px+s*1.065,Y0+.018,1.55),(.035,.036,1.10),'tepsi') for s in(-1,1)]
# yüz +y'ye bakar: bakanın solu +x
duz((px+.98,Y0+.027,1.22),(-1,.0,.012),(.012,0,1),1.12,.66,'harita');duz((px-.24,Y0+.028,1.14),(-1,0,-.010),(-.010,0,1),.72,.80,'plan')
for a,b in((px+.94,1.86),(px-.10,1.87),(px-.28,1.92),(px-.93,1.91)): bo((a,Y0+.026,b),(a,Y0+.036,b),.007,'kirmizi',8)
# çöp kovası
lat((mx+1.02,my-.30,0),[(.0001,.004),(.105,.004),(.135,.30),(.130,.30),(.102,.012),(.0001,.012)],'yesil',20);yk=(mx+1.02,my-.30)
for i in range(4): t=i*1.6;c=np.array((yk[0]+.05*math.cos(t),yk[1]+.05*math.sin(t),.06+.035*i));bo(c-(.02,0,.02),c+(.02,.01,.02),.036,'kagit',7,.025)
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_BR_Oda');me.from_pydata([tuple(100*c for c in p) for p in V],[],F);ml=sorted(set(M));[me.materials.append(bpy.data.materials.new(x)) for x in ml];me.polygons.foreach_set('material_index',[ml.index(x) for x in M]);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for k in U for (a,b) in k for c in(a,1-b)]))
b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.03);[x.__setattr__('smooth',True) for x in b.faces];[e_.__setattr__('smooth',e_.calc_face_angle(0)<.75) for e_ in b.edges];b.to_mesh(me);b.free()
o=bpy.data.objects.new('SM_BR_Oda',me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=K+'ham/SM_BR_Oda.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('üçgen',sum(len(p.vertices)-2 for p in me.polygons),ml)
