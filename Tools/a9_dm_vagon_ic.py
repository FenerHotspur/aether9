# YOLCU VAGONUNUN İÇİ (dışı: sahibin paftası demiryolu/11, tekerlek arası ve pencere yerleri oradan). İç için pafta yok: 1950-60'ların paslanmaz çelik gündüz vagonu düzeni,
# iki artı iki yatar koltuk, bavul rafı, okuma lambası. Kumaş ve döşeme desenleri kurgudur. -> Paket/Vagon/T_YV_Esya.png + /tmp/t/yv.blend     python3 Tools/a9_dm_vagon_ic.py;  python3 Tools/a9_oda_pisir.py yv pisir
# Eksen vagonun dış modeliyle aynı: x boy, y en, z = 0 ray üstü.
import sys,os,json;sys.argv=['x','hic']
kit_=open('/home/claude/aether9/Tools/a9_dm_e8.py',encoding='utf-8').read();exec(kit_[:kit_.index("S=cv2.resize(")])
gn=lambda h,w,k,s_:cv2.resize(rg.normal(0,1,(max(2,h//k),max(2,w//k))).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC)[...,None]*s_
s=bas('YV',2048)
[s.renk(*z) for z in(('celik',(150,152,150),75),('demir',(60,58,56),120),('siyah',(30,30,30),200),('krem',(214,206,184),190),('kol',(70,44,30),110),('lamba',(255,240,206),20),('kaucuk',(44,42,40),235))]
def kumas(w,h,c,c2):
    yy,xx=np.mgrid[:h,:w];z=((xx//6+np.abs((yy%48)-24)//6)%2)[...,None];t=np.float32(c[::-1])*(1-z)+np.float32(c2[::-1])*z;t=cv2.GaussianBlur(t.astype('f'),(0,0),.8);return t*(1+gn(h,w,60,.07)+rg.normal(0,.05,(h,w,1)))
k=kumas(520,620,(64,78,62),(52,64,52));[cv2.line(k,(x,0),(x,620),(34,42,34),3,cv2.LINE_AA) for x in(130,260,390)];s.koy('sirt',k,0,0,235);k=kumas(520,420,(70,84,66),(56,68,54));cv2.line(k,(260,0),(260,420),(36,44,34),3);s.koy('minder',k,524,0,235)
s.koy('arka',np.float32((120,150,148))[None,None]*(1+gn(420,520,50,.04)+rg.normal(0,.015,(420,520,1))),1048,0,120);cv2.rectangle(s.A,(1048+60,180),(1048+460,330),(96,120,118,130),-1);cv2.rectangle(s.A,(1048+60,180),(1048+460,330),(70,88,86,130),3)
zm=np.full((400,460,3),(66,74,70),np.float32);n_=rg.normal(0,1,(400,460));zm+=np.where(n_>2.1,60,0)[...,None]+np.where(n_<-2.1,-30,0)[...,None]+gn(400,460,70,4);s.koy('zemin',zm,1572,0,120)
du=np.float32((168,190,192))[None,None]*(1+gn(400,900,80,.03)+rg.normal(0,.010,(400,900,1)));cv2.line(du,(0,300),(900,300),(112,128,130),3);s.koy('duvar',du,0,624,140)
ta=np.float32((206,218,220))[None,None]*(1+gn(300,900,90,.02)+rg.normal(0,.008,(300,900,1)));[cv2.line(ta,(x,0),(x,300),(160,170,172),2) for x in range(0,900,225)];s.koy('tavan',ta,904,624,150)
le=np.full((90,900,3),(52,50,44),np.float32);im=Image.fromarray(le.astype(np.uint8));d=ImageDraw.Draw(im);f_=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'DejaVuSansCondensed-Bold.' in f][0];d.text((450,45),'WATCH YOUR STEP.  THE CAPE DOES NOT STOP.',font=ImageFont.truetype(f_,36),fill=(196,206,210),anchor='mm');s.koy('yazi',np.array(im),904,928,120)
Z0,ZT,HY=1.30,3.62,1.36;L=11.2;W0,W1=2.12,2.86                                 # döşeme, tavan, yarı en, yarı boy, pencere altı ve üstü
CX=[(p-505)*26/860. for p in(213,278,343,408,472,537,602,667,731,796)];HW=.72
def Ku(a,b,yz={},v='celik'): kutu(s,a,b,yz,v)
n=round(2*L/1.2)
for i in range(n):
    a,b=-L+2*L*i/n,-L+2*L*(i+1)/n
    for y0,y1 in((-HY,-.30),(-.30,.30),(.30,HY)): s.q([(a,y0,Z0),(b,y0,Z0),(b,y1,Z0),(a,y1,Z0)],[s.u('zemin' if abs(y0+y1)>.1 else 'kaucuk',*z) for z in((0,1),(1,1),(1,0),(0,0))])
    pr=[(-HY,3.00),(-1.18,3.34),(-.75,3.54),(0,ZT),(.75,3.54),(1.18,3.34),(HY,3.00)]                                          # kavisli tavan
    for j,((y0,z0),(y1,z1)) in enumerate(zip(pr,pr[1:])): s.q([(a,y1,z1),(b,y1,z1),(b,y0,z0),(a,y0,z0)],[s.u('tavan',*z) for z in((0,j/6),(1,j/6),(1,(j+1)/6),(0,(j+1)/6))])
for t in(-1,1):
    y=t*HY
    def d(a,b,z0,z1): Q=[(a,y,z0),(b,y,z0),(b,y,z1),(a,y,z1)];U=[s.u('duvar',(v[0]+L)/(2*L)*3%1 if 0 else (v[0]-a)/(b-a),1-(v[2]-Z0)/1.75) for v in Q];s.q(Q[::-t],U[::-t])
    ks=[-L]+[v for c in CX for v in(c-HW,c+HW)]+[L]
    for i in range(len(ks)-1):
        a,b=ks[i],ks[i+1];m=max(1,round((b-a)/1.6))
        for q in range(m):
            p0,p1=a+(b-a)*q/m,a+(b-a)*(q+1)/m
            if i%2==0: d(p0,p1,Z0,3.02)
            else: d(p0,p1,Z0,W0);d(p0,p1,W1,3.02)
    for c in CX:                                                              # pencere kasası, denizlik, güneşlik
        ya,yb=sorted((y,y+t*.10))
        for q in(((c-HW-.03,ya,W0-.03),(c-HW,yb,W1+.03)),((c+HW,ya,W0-.03),(c+HW+.03,yb,W1+.03)),((c-HW,ya,W1),(c+HW,yb,W1+.03)),((c-HW,ya,W0-.03),(c+HW,yb,W0))): Ku(*q)
        y0,y1=sorted((y-t*.05,y+t*.02));Ku((c-HW-.05,y0,W0-.045),(c+HW+.05,y1,W0-.015),{},'krem');y0,y1=sorted((y-t*.012,y));Ku((c-HW+.02,y0,W1-.15),(c+HW-.02,y1,W1+.02),{},'krem')
    y0,y1=sorted((y,y-t*.09));Ku((-L,y0,Z0),(L,y1,Z0+.20));                    # ısıtma kanalı
    ya,yb=sorted((y-t*.02,y-t*.46));Ku((-L,ya,3.03),(L,yb,3.055),{'z-':('tavan',0,0,1,1)},'celik')                                 # bavul rafı
    for z in(3.09,3.14): s.boru([(-L,y-t*.46,z),(L,y-t*.46,z)],.010,'celik',6)
    for c in np.arange(-L+.6,L,1.96): s.boru([(c,y-t*.46,3.04),(c,y-t*.46,3.15),(c,y-t*.30,3.27)],.010,'celik',5);Ku((c+.42,min(y-t*.30,y-t*.20),3.018),(c+.58,max(y-t*.30,y-t*.20),3.032),{'z-':'lamba'},'krem')
def yat(i0,x,z,a):
    c,d=math.cos(a),math.sin(a)
    for i in range(i0,len(s.V)): v=s.V[i];s.V[i]=(x+(v[0]-x)*c+(v[2]-z)*d,v[1],z-(v[0]-x)*d+(v[2]-z)*c)
def yastik(x0,x1,ya,yb,z0,z1,r,on,arka_,ust=None,sis=.0):
    """yuvarlak köşeli minder: kesit x-z düzleminde, en ya..yb; kenarlar pahlı. on: +x (ya da üst) kumaşı"""
    P=[]
    for cx,cz,a0 in((x1-r,z0+r,-90),(x1-r,z1-r,0),(x0+r,z1-r,90),(x0+r,z0+r,180)): P+=[(cx+r*math.cos(math.radians(a0+22.5*i)),cz+r*math.sin(math.radians(a0+22.5*i)),a0+22.5*i) for i in range(5)]
    n=len(P);b=.022;cxm,czm=(x0+x1)/2,(z0+z1)/2
    for i in range(n):
        A,B=P[i],P[(i+1)%n];a=(A[2]+(B[2] if B[2]>=A[2] else B[2]+360))/2%360;ad=(ust or on) if 45<a<135 else on if a<=45 or a>=315 else arka_
        f=lambda q:(q[1]-z0)/(z1-z0) if ad!=(ust if ust and ust!=on else None) else (q[0]-x0)/(x1-x0)
        va,vb=(1-f(A),1-f(B));kc=lambda q,y:(cxm+(q[0]-cxm)*(1-.0),y,czm+(q[1]-czm))
        s.q([(B[0],ya+b,B[1]),(A[0],ya+b,A[1]),(A[0],yb-b,A[1]),(B[0],yb-b,B[1])][::-1],[s.u(ad,0,vb),s.u(ad,0,va),s.u(ad,1,va),s.u(ad,1,vb)][::-1])
        for y,yi,t_ in((ya,ya+b,1),(yb,yb-b,-1)):
            i_=lambda q:(cxm+(q[0]-cxm)*(1-b/(x1-x0)*1.6),y,czm+(q[1]-czm)*(1-b/(z1-z0)*1.6));Q=[(A[0],yi,A[1]),(B[0],yi,B[1]),i_(B),i_(A)];s.q(Q[::t_],[s.u(on,.02,va),s.u(on,.02,vb),s.u(on,.05,vb),s.u(on,.05,va)][::t_]);T_=[i_(A),i_(B),(cxm,y,czm)];s.q(T_[::t_],[s.u(on,.05,va),s.u(on,.05,vb),s.u(on,.12,.5)][::t_])
def koltuk(x,t):
    """ikili yatar koltuk; yüzü +x. t: hangi yan"""
    ym=t*.86;h=.52;Ku((x-.05,ym-.42,Z0),(x+.05,ym+.42,Z0+.06),{},'demir');Ku((x-.04,ym-.30,Z0+.06),(x+.04,ym-.24,Z0+.30),{},'demir');Ku((x-.04,ym+.24,Z0+.06),(x+.04,ym+.30,Z0+.30),{},'demir')
    for q in(-1,1):
        a,b=sorted((ym+q*.015,ym+q*(h-.04)));yastik(x-.24,x+.28,a,b,Z0+.29,Z0+.455,.06,'minder','arka','minder')
        i0=len(s.V);yastik(x-.33,x-.19,a+.004,b-.004,Z0+.40,Z0+1.05,.055,'sirt','arka');yastik(x-.345,x-.175,a+.012,b-.012,Z0+1.03,Z0+1.23,.075,'sirt','arka');yat(i0,x-.26,Z0+.45,-.20)
    for y in(-h,0,h): Ku((x-.20,ym+y-.022,Z0+.60),(x+.18,ym+y+.022,Z0+.635),{'z+':('arka',0,0,1,.4)},'kol');Ku((x-.20,ym+y-.018,Z0+.40),(x-.14,ym+y+.018,Z0+.60));Ku((x+.12,ym+y-.018,Z0+.40),(x+.18,ym+y+.018,Z0+.60))
SX=[]
for c in CX:
    for o in(-.46,.52): SX.append(c+o);[koltuk(c+o,t) for t in(-1,1)]
for t in(-1,1):
    x=t*L
    for (y0,z0),(y1,z1) in zip(pr,pr[1:]):
        zb=3.40 if abs(y0+y1)<1. else 3.0
        for a,b in(((y0,z0),(y1,z1)),) if abs(y0+y1)>1. else (((y0,z0),(-.38 if y0<0 else .38,float(np.interp(.38,[0,.75],[ZT,3.54])))),((-.38 if y0<0 else .38,float(np.interp(.38,[0,.75],[ZT,3.54]))),(y1,z1))):
            zq=3.40 if max(abs(a[0]),abs(b[0]))<=.381 else 3.0;Q=[(x,a[0],zq),(x,b[0],zq),(x,b[0],b[1]),(x,a[0],a[1])];Q=sorted(Q[:2],key=lambda v:v[1])+sorted(Q[2:],key=lambda v:-v[1]);s.q(Q[::-t],[s.u('duvar',*z) for z in((0,1),(1,1),(1,0),(0,0))][::-t])
for t in(-1,1):                                                               # bölme duvarları, geçit kapısı açıklığı ve yazı
    x=t*L
    for y0,y1,z0,z1 in((-HY,-.38,Z0,3.0),(.38,HY,Z0,3.0),(-.38,.38,Z0+2.02,3.40)): Q=[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)];s.q(Q[::t*-1],[s.u('duvar',*z) for z in((0,1),(1,1),(1,0),(0,0))][::t*-1])
    Ku((x-.02,-.38,Z0),(x+.02,-.34,Z0+2.02));Ku((x-.02,.34,Z0),(x+.02,.38,Z0+2.02));Ku((min(x,x-t*.012),-.46,Z0+2.05),(max(x,x-t*.012),.46,Z0+2.14),{('x-' if t>0 else 'x+'):'yazi'},'siyah')
    Ku((x+t*1.2-.02,-.6,Z0),(x+t*1.2+.02,.6,3.5),{},'krem')
for x in np.arange(-9.8,10,1.96): Ku((x-.42,-.11,ZT-.055),(x+.42,.11,ZT-.03),{'z-':'lamba'},'celik')
import bpy,bmesh;KV='/home/claude/aether9/Kaynak_Varliklar/Paket/Vagon/';os.makedirs(KV,exist_ok=True);cv2.imwrite(KV+'T_YV_Esya.png',s.A)
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_YV_Oda');me.from_pydata(s.V,[],s.F);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for u in s.U for a,b in u for c in(a,1-b)]));me.materials.append(bpy.data.materials.new('M_YV_Esya'));o=bpy.data.objects.new('SM_YV_Oda',me);bpy.context.scene.collection.objects.link(o)
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(me);bm.free();[setattr(p,'use_smooth',False) for p in me.polygons]
json.dump([[float(x),0.,ZT-.08,1.] for x in np.arange(-9.8,10,1.96)],open('/tmp/t/yv_isik.json','w'));bpy.ops.wm.save_as_mainfile(filepath='/tmp/t/yv.blend')
print('ucgen',sum(len(f)-2 for f in s.F),'koltuk x',[round(v,2) for v in SX])
